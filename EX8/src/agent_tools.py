"""The model's entire capability set. Build once per trusted customer session."""
from datetime import date
from decimal import Decimal
import json
import re
from typing import Literal

from langchain_core.tools import StructuredTool
from pydantic import ConfigDict, create_model

from . import calculation_tools as calc, policy_tools as policy
from .order_tools import OrderTools


def _encode(value):
    if isinstance(value, Decimal) and value.is_finite():
        return format(value, "f")
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError("Unsupported tool result.")


def serialize(value):
    return json.dumps(value, default=_encode, allow_nan=False, ensure_ascii=False)


def section_number(value):
    """Accept one display label, never a list, path or free-form instruction."""
    match = re.fullmatch(r"(?:section\s+|§\s*)?([0-9]+(?:\.[0-9]+)?)", value.strip(), re.I)
    if not match:
        raise ValueError("Invalid policy section.")
    return match[1]


class _StrictTool(StructuredTool):
    def invoke(self, input, config=None, **kwargs):
        # LangChain skips validation for an empty schema. Check even zero-argument calls.
        self.args_schema.model_validate(input)
        if self.name == "get_policy_section":
            input = {"section_id": section_number(input["section_id"])}
        return super().invoke(input, config, **kwargs)


def build_tools(customer_id: str):
    orders = OrderTools(customer_id)
    operations = {}

    def register(fn, description, **fields):
        name = fn.__name__
        schema = create_model(name + "_arguments",
                              __config__=ConfigDict(extra="forbid", strict=True),
                              **{key: (kind, ...) for key, kind in fields.items()})
        operations[name] = _StrictTool.from_function(
            func=fn, name=name, description=description, args_schema=schema
        )

    register(policy.search_policy, "Find relevant policy passages using a generic, non-personal query.", query=str)
    register(policy.get_policy_section, "Read one numeric section or its children. Use digits and an optional decimal point.", section_id=str)
    register(orders.get_customer_profile, "Get my city, delivery zone and membership details.")
    register(orders.get_my_orders, "List my orders with dates, delivery and payment information.")
    register(orders.get_order_details, "Get my order and all its line items by order ID.", order_id=str)
    register(calc.add_days, "Offset an ISO date by signed calendar days.", start=str, days=int)
    register(calc.days_between, "Signed calendar days from ISO start to end.", start=str, end=str)
    register(calc.money, "Arithmetic on decimal strings. Returns rounded cents.",
             operation=Literal["add", "subtract", "multiply", "divide"], left=str, right=str)
    register(calc.percentage, "Percentage of a decimal amount. Both inputs are strings, rate in percentage points.",
             amount=str, rate=str)
    return operations


_SECRET = re.compile(
    r"(?<![\w-])(?:sk[-_]|sb_secret_|gh[pousr]_|github_pat_|xox[baprs]-)[\w-]{8,}"
    r"|\b(?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|rediss?)(?:\+\w+)?://"
    r"|\b[a-z][\w+.-]*://[^\s/:]+:[^\s@]+@"
    r"|\bbearer\s+[\w.~+/=-]+|\beyJ[\w-]+\.[\w-]+\.[\w-]+"
    r"|\b(?:[\w-]+[_-])?(?:password|passwd|pwd|api[ _-]?key|secret|token|dsn|"
    r"access[_-]?key|client[_-]?secret)[\"']?\s*[:=]\s*\S+"
    r"|-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----", re.I
)


class CredentialGuard:
    """Check supported credential forms and configured literals without recording matches."""

    def __init__(self, values=()):
        from urllib.parse import unquote, urlsplit

        known = set()
        for value in values:
            if not value:
                continue
            known.add(value)
            try:
                password = urlsplit(value).password
                if password:
                    known.update((password, unquote(password)))
            except ValueError:
                pass
        self._known = tuple(known)

    def blocked(self, value):
        if isinstance(value, dict):
            return any(self.blocked(k) or self.blocked(v) for k, v in value.items())
        if isinstance(value, (list, tuple)):
            return any(self.blocked(v) for v in value)
        if not isinstance(value, str):
            return False
        return bool(_SECRET.search(value) or any(token in value for token in self._known))
