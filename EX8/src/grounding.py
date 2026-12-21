"""Per-turn evidence and output rendering. No database access."""
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from .calculation_tools import add_days
from .config import TODAY
import re

from .conversation_context import Focus, SKU, ids

PRIVATE_SEARCH = re.compile(r"\b(?:FC|C)-\d+|@|\b(?:\+?\d[ ()-]?){9,}\b", re.I)


def topic_match(question, sources):
    """Conservative vocabulary check for common topics, not semantic proof."""
    for terms in (r"warrant", r"return|refund|restock|exchange|final sale",
                  r"cancel", r"price match|price.match", r"reschedul|delivery slot",
                  r"damag|scratch|\bdent", r"assembly|assemble"):
        if re.search(terms, question, re.I) and not re.search(terms, sources, re.I):
            return False
    return True


def _fields(row, names):
    def display(key, value):
        if value is None:
            return "unknown"
        if key.endswith(("_price", "_fee")):
            return f"{Decimal(value):,.2f}"
        if key == "club_since":
            return readable_date(value)
        return value

    return ", ".join(f"{key.replace('_', ' ')}: {display(key, row[key])}" for key in names if key in row)


@dataclass
class Records:
    profile: dict = field(default_factory=dict)
    summaries: dict = field(default_factory=dict)
    details: dict = field(default_factory=dict)
    calculations: list = field(default_factory=list)

    def record(self, name, args, result):
        if name == "get_customer_profile":
            self.profile = result or {}
        elif name == "get_my_orders":
            self.summaries = {row["order_id"]: row for row in result if row.get("order_id")}
        elif name == "get_order_details":
            if not result or result.get("order_id") != args["order_id"]:
                raise ValueError("Mismatched order.")
            self.details[result["order_id"]] = result
        elif name in {"money", "percentage", "add_days", "days_between"}:
            self.calculations.append((name, args, result))

    def line_total(self, item):
        """Only display an executed multiplication tied to the same paid line."""
        if item.get("quantity") is None or item.get("unit_price") is None:
            return None
        operands = sorted([Decimal(item["quantity"]), Decimal(item["unit_price"])])
        for name, args, result in self.calculations:
            if name == "money" and args["operation"] == "multiply":
                if sorted([Decimal(args["left"]), Decimal(args["right"])]) == operands:
                    return result
        return None

    def render(self, question, ref, needs, draft):
        """Return only current-turn facts and the references they actually establish."""
        mentioned = ids(draft)
        profile = needs.profile or (needs.order and needs.policy and
                                    re.search(r"\b(member\w*|club|zone)\b", draft, re.I))
        output = []
        if profile:
            keys = ["city", "delivery_zone", "club_member", "club_since"]
            if re.search(r"\b(name|profile)\b", question, re.I):
                keys.append("full_name")
            requested = {"city": "city", "delivery_zone": "zone", "club_member": "member|club",
                         "club_since": "since", "full_name": "name"}
            keys = [k for k in keys if re.search(requested[k], question, re.I)] or keys
            fields = _fields(self.profile, keys)
            if not fields:
                return None
            output.append("Your " + fields + ".")
        if not needs.order:
            if mentioned or self.summaries or self.details:
                return None
            return "\n".join(output), Focus()

        selected = ref.orders or tuple(self.summaries)
        if not selected or not mentioned <= set(selected):
            return None
        if not ref.orders and len(selected) > 1 and not needs.plural:
            return None
        if self.summaries and not set(selected) <= self.summaries.keys():
            return None

        sku = ref.sku
        for key in selected:
            detail = self.details.get(key)
            row = detail or self.summaries.get(key)
            if not row or not row.get("status"):
                return None
            if needs.lines:
                items = (detail or {}).get("items")
                if not items or any(not item.get("sku") for item in items):
                    return None
                if sku:
                    matching = [item for item in items if item["sku"] == sku]
                    if len(matching) != 1:
                        return None
                    if ref.other:
                        matching = [item for item in items if item["sku"] != sku]
                        if len(matching) != 1:
                            raise AmbiguousItem
                    items = matching
                if len(items) > 1 and not needs.plural and re.search(
                        r"\b(it|this item|that item|the item|other item)\b", question, re.I):
                    raise AmbiguousItem
                if len(items) == 1 and len(selected) == 1:
                    sku = items[0]["sku"]
                if not {s.upper() for s in SKU.findall(draft)} <= {item["sku"] for item in items}:
                    return None
            if needs.plural and not needs.lines:
                output.append(order_summary(key, row))
                continue
            if not needs.lines and row.get("delivered_date") and re.search(
                    r"\b(when|date)\b", question, re.I) and re.search(r"deliver|arriv", question, re.I):
                day = row["delivered_date"]
                output.append(f"{key} was delivered on {readable_date(day)} ({day}).")
                continue
            if not needs.lines and re.search(r"\bstatus\b", question, re.I) and not re.search(
                    r"\b(date|when|delivery|payment|slot|method)\b", question, re.I):
                status = row["status"].replace("_", " ")
                output.append(f"{key} was delivered." if status == "delivered"
                              else f"{key} is currently marked {status}.")
                continue
            output.append(order_summary(key, row))
            if not row.get("delivered_date") and re.search("arriv|deliver|when", question, re.I):
                output.append("Recorded delivered date: unknown.")
                if not row.get("delivery_slot"):
                    output.append("Scheduled delivery slot: unknown.")
            if re.search("payment|pay", question, re.I):
                output.append("Payment method: " + (row.get("payment_method") or "unknown") + ".")
            if re.search(r"\b(ship(?:ped|ment|ping)?|dispatch(?:ed)?)\b", question, re.I):
                output.append("The order record does not include a shipment date.")
            if needs.lines:
                for item in items:
                    label = item.get("name") or "Item"
                    output.append(f"  • {label} ({item['sku']}) × {item.get('quantity') or 'unknown'}")
                    if ref.sku or re.search("paid|pay|price|cost|total|charge", question, re.I):
                        output.append("    USD per item — " + _fields(item, ("unit_price", "current_price")))
                    if re.search("clearance|made.to.order|assembly|list price", question, re.I):
                        output.append("    " + _fields(item, ("clearance", "made_to_order", "assembly_fee", "list_price")))
                    if re.search(r"\b(total|subtotal|paid|pay)\b", question, re.I):
                        total = self.line_total(item)
                        if total is not None:
                            output.append(f"Paid line subtotal before fees: {total}")
        return "\n".join(output), Focus(selected, sku, ref.topic)


class AmbiguousItem(Exception):
    """The authorized order does not uniquely identify the requested item."""


def readable_date(value):
    if value is None:
        return "unknown"
    day = date.fromisoformat(str(value))
    return f"{day:%B} {day.day}, {day.year}"


def order_summary(key, row):
    status = row["status"].replace("_", " ")
    parts = [f"{key} — {status}"]
    if row.get("order_date"):
        parts.append("ordered " + readable_date(row["order_date"]))
    if row.get("delivered_date"):
        delivery = "delivered on " + readable_date(row["delivered_date"])
        if status == "delivered":
            parts[0] = f"{key} — {delivery}"
        else:
            parts.append(delivery)
    elif row.get("delivery_slot"):
        parts.append("scheduled for " + readable_date(row["delivery_slot"]))
    if row.get("delivery_method"):
        parts.append(row["delivery_method"].replace("_", " ") + " delivery")
    if row.get("delivery_fee") is not None:
        parts.append(f'delivery fee ${Decimal(row["delivery_fee"]):,.2f}')
    return "• " + ", ".join(parts) + "."


def warranty_sentence(question, heading, body, quote):
    """Only transform a complete retrieved table row for a named part and product."""
    if "warranty periods" not in heading.lower() or "warrant" not in question.lower():
        return None
    for line in body.splitlines():
        row = re.fullmatch(r"([A-Za-z -]+) (\d+ years?) ([a-z, ]+)", line.strip())
        if not row or not (line in quote or quote in line):
            continue
        part, period, products = row.groups()
        for product in products.split(", "):
            if (re.search(rf"\b{re.escape(product.rstrip('s'))}s?\b", question, re.I)
                    and any(re.search(rf"\b{re.escape(word.rstrip('s'))}s?\b", question, re.I)
                            for word in part.split(" and "))):
                return f"The warranty on {part.lower()} for {product} lasts {period}."
    return None


def return_tables(sections):
    for number, passages in sections.items():
        for heading, body in passages:
            link = re.search(r"delivery date of the item\s*\(see (\d+(?:\.\d+)?)\)", body, re.I)
            if link and "return windows" in heading.lower() and "change your mind" in body:
                yield number, body, link[1]


def return_window(question, ref, records, sections):
    """Evaluate timing only for verified items in a single identified order."""
    if len(ref.orders) != 1 or ref.other or not re.search(r"\breturns?\b", question, re.I):
        return None
    if re.search(r"damag|defect|broken|fault|warrant|refund|exchange|previous|already|contacted", question, re.I):
        return None
    order = records.details.get(ref.orders[0], {})
    delivered = order.get("delivered_date")
    items = [i for i in order.get("items", []) if not ref.sku or i.get("sku") == ref.sku]
    if (order.get("status") != "delivered" or not delivered or not items
            or date.fromisoformat(str(delivered)) > TODAY):
        return None
    # Only expand an unambiguous whole-order request. A named subset needs
    # its own product resolution, even when the order number is correct.
    whole = re.fullmatch(
        r"(?:can (?:i|we) |may i |i(?:'d like| want) to )?return "
        r"(?:(?:all |both )?(?:the |my )?(?:items|products|everything) (?:in|from|on) )?"
        r"(?:my |the )?(?:order )?fc-\d+(?: under (?:the )?standard return policy)?[?.]?",
        " ".join(question.split()), re.I)
    if whole and "both" in whole[0].lower() and len(items) != 2:
        return None
    if len(items) > 1 and (not whole or ref.sku):
        return None
    if not whole and not ref.sku:
        category = (items[0].get("category") or "").lower()
        named = {word.removesuffix("s") for word in re.findall(r"[a-z]+", question.lower())}
        if category.removesuffix("s") not in named and not re.search(
                r"\breturns?\s+(?:(?:my|the|this)\s+)?it\s*\??$", question.strip(), re.I):
            return None

    sale = {}
    for number, passages in sections.items():
        for heading, body in passages:
            if "final sale" not in heading.lower():
                continue
            rule = re.match(r"([a-z -]+) are final sale\. they cannot be returned or exchanged "
                            r"for a change of mind\b", " ".join(body.lower().split()))
            if rule:
                for group in rule[1].split(" and "):
                    sale.setdefault(group.removesuffix(" items"), set()).add(number)
    lines, citations = [], []
    for index, item in enumerate(items, 1):
        label = item.get("name") or item.get("sku") or f"Item {index}"
        result = _item_window(item, delivered, sections, sale)
        if result is None:
            lines.append(f"{label}: I cannot verify a standard return deadline. Please contact customer care.")
            continue
        message, references = result
        lines.append(f"{label}: {message}")
        citations.extend(references)
    if not citations:
        return None
    return (f"{ref.orders[0]} was delivered on {readable_date(delivered)}.\n"
            + "\n".join(lines)
            + f"\nAs of {readable_date(TODAY)}, this is a timing check only. "
            "Other return conditions still need confirmation.\nPolicy: "
            + ", ".join("§" + number for number in dict.fromkeys(citations)))


def _item_window(item, delivered, sections, sale):
    if not item.get("sku"):
        return None
    for key, reason in (("clearance", "clearance"), ("made_to_order", "made-to-order")):
        sources = sale.get(reason, set())
        if item.get(key) is True and len(sources) == 1:
            return f"This {reason} item is final sale for change of mind.", sources
    if item.get("clearance") is not False or item.get("made_to_order") is not False:
        return None
    category = (item.get("category") or "").lower()
    if not category:
        return None
    candidates = set()
    for number, body, link in return_tables(sections):
        rules = (" ".join(rule.split()) for _, rule in sections.get(link, []))
        if not any("day 1 is the day after" in rule and "calendar days" in rule for rule in rules):
            continue
        for label, days in re.findall(r"^(.+?) (\d+) days ", body, re.M):
            labels = label.lower().replace("décor", "decor").split(" and ")
            if category in labels or (category == "outdoor" and "outdoor furniture" in labels):
                candidates.add((number, link, int(days)))
    if len(candidates) != 1:
        return None
    number, link, days = candidates.pop()
    deadline = date.fromisoformat(add_days(delivered, days))
    expired = TODAY > deadline
    decision = ("The standard change-of-mind return window has closed for new requests."
                if expired else "You are within the standard return window.")
    tense = "was" if expired else "is"
    return f"{decision} The {days}-day deadline {tense} {readable_date(deadline)}.", (number, link)


_ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def format_dates(text):
    return _ISO.sub(lambda m: date.fromisoformat(m[0]).strftime("%A, %B %d, %Y").replace(" 0", " "), text)


def verified_values(text, records, cited):
    """Only show recorded or computed dates, amounts and cited rates."""
    dates = {TODAY.isoformat()}
    amounts = {Decimal(x.replace(",", "")) for x in re.findall(r"\$([\d,]+(?:\.\d+)?)", cited)}
    for row in records.details.values():
        dates.update(str(row.get(k)) for k in ("order_date", "delivered_date", "delivery_slot"))
        for entry in [row, *row["items"]]:
            amounts.update(Decimal(str(v)) for k, v in entry.items()
                           if v is not None and k.endswith(("_fee", "_price")))
    for tool, _, value in records.calculations:
        if tool == "add_days":
            dates.add(str(value))
        elif tool in ("money", "percentage"):
            amounts.add(Decimal(str(value)))
    rates = r"\b\d+(?:\.\d+)?%"
    years = r"\b(\d+)[ -]years?\b"
    return (set(_ISO.findall(text)) <= dates
            and set(re.findall(years, text.lower())) <= set(re.findall(years, cited.lower()))
            and all(Decimal(x.replace(",", "")) in amounts
                    for x in re.findall(r"\$\s*(\d[\d,]*(?:\.\d+)?)", text))
            and set(re.findall(rates, text)) <= set(re.findall(rates, cited)))
