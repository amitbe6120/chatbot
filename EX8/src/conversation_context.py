"""Resolve the user's referent first. No model decisions, tool results or customer IDs here."""
from dataclasses import dataclass
import re

ORDER_ID = re.compile(r"\bFC-\d+\b", re.I)
RULE = re.compile(
    r"\b(return\w*|refund\w*|warrant\w*|cancel(?:lation|ling|ing|s)?|eligib\w*|reschedul\w*|"
    r"price match\w*|deadline\w*|exchange\w*|trial|policy|damag\w*|restocking|qualif\w*|"
    r"entitled|allowed|coverage|permitted|waiv\w*|entitlement)\b", re.I)
PERSONAL = re.compile(
    r"\b(?:my|our|your) (?:\w+ ){0,2}(?:orders?|purchases?|deliveries|delivery(?! zone)|items?|"
    r"sofas?|beds?|mattresses|mattress|tables?|chairs?|furniture|refund|products?|"
    r"packages?|parcels?|shipments?|payments?|tracking|card|invoice|assembly)\b|"
    r"\b(?:i|we|you) (?:bought|ordered|paid|purchased|received)\b|"
    r"\b(?:it|they|this|that|order|package|shipment|parcel) (?:has |was |is |already )*"
    r"(?:shipped|dispatched|delivered|arrived|in transit|on its way|in production|processing)\b", re.I)
LINE = re.compile(
    r"\b(?:items?|products?|sku|quantit\w*|how many|totals?|subtotal|prices?|cost\w*|paid|charged|"
    r"clearance|made.to.order|assembly|bought|purchased|ordered|contents?|units?|"
    r"sofas?|beds?|mattress\w*|chairs?|tables?|furniture|FH-\S+)\b|\$", re.I)
PROFILE = re.compile(r"\b(?:city|zone|membership|member|club|profile|name)\b", re.I)

SKU = re.compile(r"\bFH-[A-Z0-9]+(?:-[A-Z0-9]+)*\b", re.I)
REFERENCE = re.compile(r"\b(it|its|them|they|those|these|this|that|same|other|another|the item|the order)\b", re.I)
EVENT = re.compile(r"\b(tracking|status|shipment|shipped|arrive[ds]?|dispatched|whereabouts|"
                   r"on the way|in transit|left the warehouse|delivery date|when will|eta)\b", re.I)
REFUND = re.compile(r"\b(get|receive|give|pay)\b.{0,40}\bback\b|\bmoney back\b", re.I)
GENERAL = re.compile(r"\b(general(?:ly)?|in general|company policy|standard|usually|normally|"
                     r"your policy|as a rule|unrelated question|different topic)\b", re.I)
PLURAL = re.compile(r"\b(all|both|orders|list|history|purchases)\b", re.I)
OTHER = re.compile(r"\b(other|another|remaining) (?:item|product|one|line)\b", re.I)


def ids(text):
    return {match.upper() for match in ORDER_ID.findall(text)}


@dataclass(frozen=True)
class Focus:
    orders: tuple[str, ...] = ()
    sku: str = ""
    topic: str = ""


@dataclass(frozen=True)
class Reference:
    orders: tuple[str, ...]
    sku: str
    other: bool
    followup: bool
    ambiguous: bool
    topic: str


@dataclass(frozen=True)
class Requirements:
    order: bool
    profile: bool
    policy: bool
    lines: bool
    plural: bool


def resolve(question: str, active: Focus) -> Reference:
    explicit = tuple(sorted(ids(question)))
    products = {value.upper() for value in SKU.findall(question)}
    other = bool(OTHER.search(question))
    profile = PROFILE.search(question) and not PERSONAL.search(question)
    pointer = bool(REFERENCE.search(question) or REFUND.search(question) or other)
    general = GENERAL.search(question) and not PERSONAL.search(question)
    topic_change = bool(re.search(r"\b(policy|rules?|terms|how does|how do|how long|what is the)\b",
                                  question, re.I) and RULE.search(question) and not pointer)
    continuation = bool(pointer or products or (not topic_change and (
        (EVENT.search(question) and not RULE.search(question)) or
        re.search(r"\b(how much|price|quantity|refund|paid|cost|eligible|clearance|made.to.order)\b",
                  question, re.I))))
    follow = bool(not explicit and not general and not (profile and not pointer)
                  and continuation and not re.search(r"\b(my orders|order history)\b", question, re.I))
    orders = explicit or (active.orders if follow else ())
    same_order = bool(orders and orders == active.orders)
    sku = next(iter(products)) if len(products) == 1 else ""
    if not sku and same_order and (follow or other):
        sku = active.sku
    unresolved = not orders and not general and not products and not profile and bool(
        re.search(r"\b(it|its|them|they|those|same one)\b", question, re.I)
        and not re.search(r"\b(how does it work|is it possible|does it cost to)\b", question, re.I))
    ambiguous = (unresolved or len(products) > 1 or (follow and len(orders) > 1 and not PLURAL.search(question))
                 or (other and (not sku or len(orders) != 1 or bool(products)))
                 or (len(orders) > 1 and bool(sku)))
    topic = ""
    if REFUND.search(question):
        topic = "refund"
    elif RULE.search(question):
        topic = " ".join(RULE.findall(question)).lower()
    elif same_order and (other or (products and not LINE.search(SKU.sub("", question)))):
        topic = active.topic
    return Reference(orders, sku, other, follow, ambiguous, topic)


def requirements(question: str, ref: Reference) -> Requirements:
    """The model cannot weaken these minima by changing the reply mode."""
    profile = bool(PROFILE.search(question) and re.search(
        r"\b(my|me|i|our|account|profile)\b", question, re.I))
    general = bool(GENERAL.search(question) and not PERSONAL.search(question))
    order = bool(ref.orders or ref.sku or PERSONAL.search(question) or
                 (not general and not profile and ((EVENT.search(question) and not ref.topic) or
                  REFUND.search(question) or (ref.followup and (LINE.search(question) or ref.topic)) or
                  re.search(r"\b(orders?|parcel|package)\b", question, re.I) and not ref.topic)))
    policy = bool(ref.topic or (not order and not profile))
    # Keep the selected product for future turns, but delivery is an order-level fact.
    order_event = EVENT.search(question) or re.search(r"\bdelivered\b", question, re.I)
    lines = bool(order and (policy or LINE.search(question) or ref.other or
                           (ref.sku and not order_event)))
    return Requirements(order, profile, policy, lines, bool(PLURAL.search(question)))
