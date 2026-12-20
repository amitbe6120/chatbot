"""Per-turn evidence and output rendering. No database access or policy decisions."""
from dataclasses import dataclass, field
from decimal import Decimal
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
    return ", ".join(f"{key.replace('_', ' ')}: {row[key] if row[key] is not None else 'unknown'}"
                     for key in names if key in row)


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
            fields = _fields(self.profile, keys)
            if not fields:
                return None
            output.append(fields)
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
            if not needs.lines and re.search(r"\bstatus\b", question, re.I) and not re.search(
                    r"\b(date|when|delivery|payment|slot|method)\b", question, re.I):
                status = row["status"]
                output.append(f"{key} was delivered." if status == "delivered" else f"{key} status: {status}.")
                continue
            output.append(f"{key} — " + _fields(row, (
                "status", "order_date", "delivery_method", "delivery_slot", "delivered_date",
                "delivery_fee", "payment_method")))
            if re.search(r"\b(ship(?:ped|ment|ping)?|dispatch(?:ed)?)\b", question, re.I):
                output.append("The order record does not include a shipment date.")
            if needs.lines:
                for item in items:
                    output.append(_fields(item, ("line_no", "sku", "name", "category", "quantity",
                                                 "unit_price", "list_price", "current_price",
                                                 "clearance", "made_to_order", "assembly_fee")))
                    if re.search(r"\b(total|subtotal|paid|pay)\b", question, re.I):
                        total = self.line_total(item)
                        if total is not None:
                            output.append(f"Paid line subtotal before fees: {total}")
        return "\n".join(output), Focus(selected, sku, ref.topic)


class AmbiguousItem(Exception):
    """The authorized order does not uniquely identify the requested item."""
