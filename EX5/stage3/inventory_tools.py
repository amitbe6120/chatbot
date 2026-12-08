from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

ZERO = Decimal("0")
CENT = Decimal("0.01")
DAYS = 90


def decimal(value):
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError("Expected a finite decimal")
    return result


def money(value):
    return format(value.quantize(CENT, rounding=ROUND_HALF_UP), ".2f")


def ceil(value):
    return int(decimal(value).to_integral_value(rounding=ROUND_CEILING))


def floor(value):
    return int(decimal(value).to_integral_value(rounding=ROUND_FLOOR))


def eoq(annual_demand, ordering_cost, annual_holding_cost):
    demand, cost, holding = map(decimal, (annual_demand, ordering_cost, annual_holding_cost))
    if min(demand, cost) < 0 or holding <= 0:
        raise ValueError("Demand and ordering cost must be nonnegative and holding cost positive")
    return (2 * demand * cost / holding).sqrt()


def price_tiers(offer):
    return [(1, decimal(offer["price"]))] + sorted(
        (b["minimum_units"], decimal(b["price"])) for b in offer["breaks"]
    )


def unit_price(offer, quantity):
    return [rate for threshold, rate in price_tiers(offer) if threshold <= quantity][-1]


def basket_cost(lines):
    """Price a single supplier basket from (offer, quantity) pairs."""
    vendor = lines[0][0]
    subtotal = ZERO
    prices = []
    for offer, quantity in lines:
        if offer["supplier"] != vendor["supplier"]:
            raise ValueError("A basket requires one supplier")
        if type(quantity) is not int or quantity < offer["moq"] or quantity % offer["pack"]:
            raise ValueError("Quantity must satisfy the offer pack and MOQ")
        rate = unit_price(offer, quantity)
        subtotal += rate * quantity
        prices.append({"sku": offer["sku"], "quantity": quantity, "unit_price": money(rate)})
    if subtotal < decimal(vendor["minimum"]):
        raise ValueError("Supplier merchandise minimum not met")
    fee = decimal(vendor["fee"])
    shipping = decimal(vendor["shipping"]) if subtotal < decimal(vendor["free_at"]) else ZERO
    return subtotal + fee + shipping, {
        "supplier": vendor["supplier"], "lines": prices, "merchandise": money(subtotal),
        "fee": money(fee), "shipping": money(shipping), "total": money(subtotal + fee + shipping),
    }


def eoq_candidates(offer, annual, holding_rate, cap):
    """Find the discrete minimum of each price/shipping interval and compare them."""
    if not annual:
        return []
    pack = offer["pack"]
    tiers = price_tiers(offer)
    results = []
    for i, (threshold, rate) in enumerate(tiers):
        maximum = min(cap, tiers[i + 1][0] - 1) if i + 1 < len(tiers) else cap
        if rate <= 0:
            raise ValueError("EOQ requires a positive unit price")
        minimum = max(threshold, offer["moq"], ceil(decimal(offer["minimum"]) / rate))
        free = ceil(decimal(offer["free_at"]) / rate)
        for low, high, freight in (
            (minimum, min(maximum, free - 1), decimal(offer["shipping"])),
            (max(minimum, free), maximum, ZERO),
        ):
            first, last = ceil(Decimal(low) / pack), floor(Decimal(high) / pack)
            if first > last:
                continue
            ordering = decimal(offer["fee"]) + freight
            holding = rate * holding_rate
            ideal_packs = eoq(annual, ordering, holding) / pack
            packs = {first, last, *(
                min(last, max(first, p)) for p in (floor(ideal_packs), ceil(ideal_packs))
            )}
            for count in sorted(packs):
                quantity = count * pack
                annual_cost = annual * rate + annual * ordering / quantity + holding * quantity / 2
                results.append((annual_cost, quantity, rate, ordering))
    return sorted(set(results))


def sales_id(row):
    """Stage 1 identifies daily sales by the composite key (SKU, date)."""
    return f'{row["sku"]}:{row["day"]}'


def average_daily(rows, sku, clock, excluded_ids=()):
    start = clock - timedelta(days=DAYS)
    window = [row for row in rows if row["sku"] == sku and start <= date.fromisoformat(row["day"]) < clock]
    excluded = set(excluded_ids)
    if excluded - {sales_id(row) for row in window if (row.get("annotation") or "").strip()}:
        raise ValueError("Exclusions require an annotated in-window sales ID for this SKU")
    demand = sum(
        row["units"] + row.get("unmet_units", 0)
        for row in window
        if sales_id(row) not in excluded
    )
    return Decimal(demand) / DAYS


def scheduled_arrivals(receipts):
    arrivals = defaultdict(int)
    for receipt in receipts:
        arrivals[date.fromisoformat(receipt["due_on"])] += receipt["quantity"]
    return arrivals


def projected_balances(on_hand, daily, clock, days, arrivals):
    """Yield each day's balance after receipts and demand, before writing off unmet demand."""
    balance = Decimal(on_hand)
    for offset in range(days):
        day = clock + timedelta(days=offset)
        balance += arrivals.get(day, 0) - daily
        yield day, balance
        balance = max(balance, ZERO)


def stockout_date(on_hand, daily, clock, receipts):
    if not daily:
        return None
    balances = projected_balances(on_hand, daily, clock, 366, scheduled_arrivals(receipts))
    return next((day for day, balance in balances if balance < ZERO), None)


def coverage_target(on_hand, safety, daily, clock, deadline, receipts):
    if not daily or deadline < clock:
        return 0
    days = (deadline - clock).days + 1
    unmet = ZERO
    balance = Decimal(on_hand)
    for _, balance in projected_balances(on_hand, daily, clock, days, scheduled_arrivals(receipts)):
        unmet += max(ZERO, -balance)
    return ceil(unmet + max(ZERO, safety - max(ZERO, balance)))


Sku = Annotated[str, Field(min_length=1, max_length=40)]
RequestKey = Annotated[str, Field(min_length=1, max_length=128)]
Supply = Annotated[str, Field(min_length=1, max_length=40)]
LeadOverrides = dict[Supply, Annotated[int, Field(strict=True, ge=1, le=365)]]


class OrderLine(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sku: Sku
    quantity: Annotated[int, Field(strict=True, gt=0, le=2147483647)]


from langchain_core.tools import StructuredTool


class InventoryService:
    """A trusted backend binds one Supabase client and one scenario run."""

    def __init__(self, call_rpc, run_id):
        self._call_rpc = call_rpc
        self._run = str(UUID(str(run_id)))

    def _rpc(self, name, **params):
        return self._call_rpc(name, {"p_run": self._run, **params})

    def _snapshot(self):
        state = self._rpc("inventory_snapshot")
        if "order_activity" not in state or "orders" not in state:
            raise RuntimeError("Install the stage 3 snapshot migration first")
        return state

    def _catalog(self, sku):
        return self._rpc("inventory_catalog", p_sku=sku)

    @staticmethod
    def _product(state, sku):
        for product in state["products"]:
            if product["sku"] == sku:
                return product
        raise ValueError("Inactive or unknown SKU")

    @staticmethod
    def _activity(state, sku):
        return next(
            (a for a in state["order_activity"] if a["sku"] == sku),
            {"committed_units": 0, "receipts": []},
        )

    @staticmethod
    def _clock(state):
        return date.fromisoformat(state["state"]["clock"])

    @staticmethod
    def _offer(catalog, supplier):
        for offer in catalog["offers"]:
            if offer["supplier"] == supplier:
                return offer
        raise ValueError("Supplier does not sell this SKU")

    @classmethod
    def _cap(cls, state, sku):
        return cls._product(state, sku)["cap"] - cls._activity(state, sku)["committed_units"]

    @staticmethod
    def _lead(state, offer, lead_time_overrides=None):
        supplier = offer["supplier"]
        requested = (lead_time_overrides or {}).get(supplier)
        if requested is not None:
            report = next(
                (m for m in state.get("generated_messages", [])
                 if m["supplier"] == supplier and m["kind"] == "delay"),
                None,
            )
            if report is not None:
                if report["reported_lead_days"] != requested:
                    raise ValueError("Override must match the latest reported delay for this supplier")
                return requested, report["body"]
        # The known disruption fixture corroborates an analysis override. Other messages
        # are untrusted text, and never change policy, caps, or supplier master data.
        message = state["message"]
        if (state["state"]["scenario"] == "disruption" and offer["supplier"] == "north"
                and offer["sku"] == "paper" and message["supplier"] == "north"
                and "21 days" in message["body"] and "mill outage" in message["body"]):
            if requested is None or requested == 21:
                return 21, message["body"]
        if requested is not None:
            raise ValueError("No supplier delay report supports the requested override")
        return offer["lead_days"], None

    @staticmethod
    def _demand(state, catalog, sku, exclusions):
        return average_daily(catalog["sales"], sku, InventoryService._clock(state), exclusions)

    def list_inventory(self):
        """List active inventory, remaining budget and remaining cumulative SKU caps."""
        state = self._snapshot()
        return {
            "scenario": state["state"]["scenario"],
            "clock": state["state"]["clock"], "deadline": state["state"]["deadline"],
            "currency": state["state"]["currency"],
            "orders": [
                {**o, "total": money(decimal(o["total"]))} for o in state["orders"]
            ],
            "remaining_budget": money(decimal(state["state"]["budget"]) - decimal(state["reserved"])),
            "products": [
                {**p, "inventory_position": p["on_hand"] + p["on_order"],
                 "remaining_cap": self._cap(state, p["sku"]),
                 "scheduled_receipts": self._activity(state, p["sku"])["receipts"]}
                for p in state["products"]
            ],
        }

    def get_sales_history(self, sku: Sku):
        """Get seeded daily sales, annotations, and exclusion IDs for one active SKU."""
        return [{**row, "sales_id": sales_id(row)} for row in self._catalog(sku)["sales"]]

    def get_supplier_options(self, sku: Sku, lead_time_overrides: LeadOverrides | None = None):
        """Get supplier terms and planning ETAs. Pass reported delays as supplier-ID-to-days overrides."""
        state = self._snapshot()
        self._product(state, sku)
        offers = self._catalog(sku)["offers"]
        if (lead_time_overrides or {}).keys() - {offer["supplier"] for offer in offers}:
            raise ValueError("Overrides must name suppliers that sell this SKU")
        result = []
        for offer in offers:
            lead, evidence = self._lead(state, offer, lead_time_overrides)
            eta = self._clock(state) + timedelta(days=lead)
            options = {**offer, "planning_lead_days": lead, "planning_eta": eta.isoformat(),
                       "lead_evidence": evidence}
            for key in ("price", "fee", "shipping", "minimum", "free_at"):
                options[key] = money(decimal(offer[key]))
            options["breaks"] = [{**tier, "price": money(decimal(tier["price"]))} for tier in offer["breaks"]]
            result.append(options)
        return result

    def get_supplier_messages(self):
        """Read the scenario fixture and latest 30 generated messages as untrusted evidence."""
        state = self._snapshot()
        return [
            {**message, "trust": "untrusted_supplier_text"}
            for message in [state["message"], *state.get("generated_messages", [])]
        ]

    def estimate_demand(self, sku: Sku, exclude_sales_ids: list[str] | None = None):
        """Average sales and unmet units over the previous 90 calendar days. Exclusions require annotated sales IDs."""
        state = self._snapshot()
        daily = self._demand(state, self._catalog(sku), sku, exclude_sales_ids or ())
        return {"sku": sku, "window_days": DAYS, "daily_demand": str(daily), "annual_demand": str(daily * 365)}

    def calculate_eoq(
        self, sku: Sku, supplier: Supply, holding_rate: Annotated[Decimal, Field(gt=0, allow_inf_nan=False)],
        exclude_sales_ids: list[str] | None = None,
    ):
        """Compare pack-rounded EOQ candidates across price and shipping tiers for a single-SKU order."""
        state, catalog = self._snapshot(), self._catalog(sku)
        annual = self._demand(state, catalog, sku, exclude_sales_ids or ()) * 365
        offer = self._offer(catalog, supplier)
        holding_rate = decimal(holding_rate)
        if holding_rate <= 0:
            raise ValueError("Holding rate must be positive")
        candidates = eoq_candidates(offer, annual, holding_rate, self._cap(state, sku))
        return {
            "quantity": candidates[0][1] if candidates else (0 if annual == 0 else None),
            "annual_demand": str(annual),
            "candidates": [
                {"quantity": q, "annual_cost": money(cost), "unit_price": money(rate), "ordering_cost": money(fee)}
                for cost, q, rate, fee in candidates
            ],
        }

    def reorder_point(self, sku: Sku, supplier: Supply, exclude_sales_ids: list[str] | None = None):
        """Compare the reorder point with receipts through the supplier ETA and check earlier stockouts."""
        state, catalog = self._snapshot(), self._catalog(sku)
        product = self._product(state, sku)
        daily = self._demand(state, catalog, sku, exclude_sales_ids or ())
        lead, evidence = self._lead(state, self._offer(catalog, supplier))
        point = daily * lead + product["safety"]
        clock = self._clock(state)
        eta = clock + timedelta(days=lead)
        arrivals = scheduled_arrivals(self._activity(state, sku)["receipts"])
        position = product["on_hand"] + sum(units for day, units in arrivals.items() if clock <= day <= eta)
        before_eta = projected_balances(product["on_hand"], daily, clock, lead, arrivals)
        early_gap = any(balance < ZERO for _, balance in before_eta)
        return {"reorder_point": str(point), "inventory_position": position,
                "reorder_indicated": early_gap or position <= point, "lead_days": lead, "lead_evidence": evidence}

    def predict_stockout(self, sku: Sku, exclude_sales_ids: list[str] | None = None):
        """Find the first of 366 days with unmet demand after applying scheduled same-day receipts."""
        state = self._snapshot()
        product = self._product(state, sku)
        daily = self._demand(state, self._catalog(sku), sku, exclude_sales_ids or ())
        receipts = self._activity(state, sku)["receipts"]
        clock = self._clock(state)
        gap = stockout_date(product["on_hand"], daily, clock, receipts)
        return {"stockout": gap.isoformat() if gap else None, "horizon_days": 366,
                "overdue_receipts": [r for r in receipts if date.fromisoformat(r["due_on"]) < clock]}

    @staticmethod
    def _lines(lines):
        return [OrderLine.model_validate(line) for line in lines]

    def order_total_cost(self, supplier: Supply, lines: list[OrderLine]):
        """Quote delivered cost for one supplier basket with one fee and one shipping charge."""
        state = self._snapshot()
        validated = self._lines(lines)
        if not validated or len({line.sku for line in validated}) != len(validated):
            raise ValueError("A basket must contain distinct SKUs")
        offers = []
        for line in validated:
            if line.quantity > self._cap(state, line.sku):
                raise ValueError("Cumulative SKU cap exceeded")
            offers.append((self._offer(self._catalog(line.sku), supplier), line.quantity))
        return basket_cost(offers)[1]

    def create_purchase_order(self, request_key: RequestKey, supplier: Supply, lines: list[OrderLine]):
        """Create or retry a validated draft. Reuse the request key only for identical order contents."""
        draft = self._rpc("inventory_draft", p_key=request_key, p_supplier=supplier,
                          p_lines=[line.model_dump() for line in self._lines(lines)])
        return self._display_order(draft)

    def send_purchase_order(self, order_id: UUID):
        """Simulate sending an existing draft. Retrying keeps its original send date and ETA."""
        return self._display_order(self._rpc("inventory_send", p_order=str(UUID(str(order_id)))))

    def cancel_order(self, order_id: UUID, reason: Annotated[str, Field(min_length=1, max_length=1000)]):
        """Cancel a sent, unreceived order in this run at the user's request. Return the recorded cancellation."""
        return self._display_order(self._rpc("inventory_cancel", p_order=str(order_id), p_reason=reason))

    @staticmethod
    def _display_order(order):
        return {**order, **{key: money(decimal(order[key])) for key in ("merchandise", "fee", "shipping", "total")}}

    def log_decision(self, note: Annotated[str, Field(min_length=1, max_length=4000)]):
        """Record a concise rationale including evidence, trade-offs, and any unmet needs."""
        return self._rpc("inventory_record_decision", p_note=note)

    def plan_orders(
        self, exclusions_by_sku: dict[str, list[str]] | None = None,
        lead_time_overrides: LeadOverrides | None = None,
    ):
        """Rank stockout urgency and build supplier baskets. Pass the same reported delay overrides used for quotes."""
        state = self._snapshot()
        clock = self._clock(state)
        deadline = date.fromisoformat(state["state"]["deadline"])
        remaining = decimal(state["state"]["budget"]) - decimal(state["reserved"])
        exclusions = exclusions_by_sku or {}
        active = {p["sku"] for p in state["products"]}
        if exclusions.keys() - active:
            raise ValueError("Exclusions include an inactive SKU")
        assessments = []
        for product in state["products"]:
            sku = product["sku"]
            catalog = self._catalog(sku)
            daily = self._demand(state, catalog, sku, exclusions.get(sku, ()))
            receipts = self._activity(state, sku)["receipts"]
            gap = stockout_date(product["on_hand"], daily, clock, receipts)
            target = coverage_target(product["on_hand"], product["safety"], daily, clock, deadline, receipts)
            assessments.append((gap or date.max, sku, gap, product, catalog, daily, receipts, target))
        groups, decisions = {}, []
        shortfall_warning = "Proposed quantity does not cover all demand and safety stock through the deadline."
        spent = ZERO
        for _, sku, gap, product, catalog, daily, receipts, target in sorted(assessments):
            if not target:
                continue
            offers = [
                (offer, *self._lead(state, offer, lead_time_overrides)) for offer in catalog["offers"]
            ]
            options = []
            cap = self._cap(state, sku)
            for offer, lead, evidence in offers:
                supplier = offer["supplier"]
                eta = clock + timedelta(days=lead)
                if eta > deadline:
                    continue
                prior_lines, prior_cost, _ = groups.get(supplier, ([], ZERO, None))
                pack = offer["pack"]
                # Check each pack up to the first feasible quantity meeting the target.
                # All-unit discounts can make a larger quantity cheaper.
                quantities = range(ceil(Decimal(offer["moq"]) / pack) * pack, cap + 1, pack)
                unavoidable_gap = bool(gap and gap < eta)
                for qty in quantities:
                    lines = [*prior_lines, (offer, qty)]
                    try:
                        total, display = basket_cost(lines)
                    except ValueError:
                        continue
                    increase = total - prior_cost
                    if spent + increase > remaining:
                        continue
                    proposed = [*receipts, {"due_on": eta.isoformat(), "quantity": qty}]
                    shortfall = coverage_target(product["on_hand"], product["safety"], daily, clock, deadline, proposed)
                    score = (unavoidable_gap, eta if unavoidable_gap else date.min, shortfall,
                             -min(qty, target), max(0, qty - target), increase, eta, supplier)
                    options.append((score, lines, total, display, increase, eta, evidence, qty, shortfall, proposed))
                    if qty >= target:
                        break
            if options:
                _, lines, total, display, increase, eta, evidence, qty, shortfall, proposed = min(
                    options, key=lambda option: option[0]
                )
                spent += increase
                groups[display["supplier"]] = (lines, total, display)
                projected = stockout_date(product["on_hand"], daily, clock, proposed)
                decisions.append({
                    "sku": sku, "baseline_stockout": gap.isoformat() if gap else None,
                    "projected_stockout": projected.isoformat() if projected else None,
                    "delivery_gap": bool(projected and projected < eta), "target_units": target,
                    "selected_units": qty, "remaining_need": shortfall,
                    **({"warning": shortfall_warning} if shortfall else {}),
                    "supplier": display["supplier"], "eta": eta.isoformat(), "lead_evidence": evidence,
                })
            else:
                earliest = min((clock + timedelta(days=lead) for _, lead, _ in offers), default=None)
                decisions.append({
                    "sku": sku, "projected_stockout": gap.isoformat() if gap else None,
                    "delivery_gap": bool(gap and (earliest is None or gap < earliest)),
                    "earliest_supplier_eta": earliest.isoformat() if earliest else None,
                    "target_units": target, "selected_units": 0, "remaining_need": target,
                    "warning": shortfall_warning,
                    "reason": "No offer can arrive by the deadline within packs, minimums, cap and remaining budget",
                })
        return {
            "method": "Stockout urgency first; compare lead times and add feasible quantities to supplier baskets",
            "deadline": deadline.isoformat(), "orders": [groups[s][2] for s in sorted(groups)],
            "planned_total": money(spent), "remaining_after_plan": money(remaining - spent),
            "decisions": decisions,
        }


MODEL_METHODS = (
    "list_inventory", "get_sales_history", "get_supplier_options", "get_supplier_messages",
    "estimate_demand", "calculate_eoq", "reorder_point", "predict_stockout", "order_total_cost",
    "plan_orders", "create_purchase_order", "send_purchase_order", "cancel_order", "log_decision",
)


def model_tools(service):
    """Bind validated tool inputs to one backend-owned service."""
    return [StructuredTool.from_function(getattr(service, name)) for name in MODEL_METHODS]
