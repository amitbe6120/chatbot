"""Bind one instance per authenticated session. Expose only its three bound methods."""
from dataclasses import dataclass, field
import re

from .config import reader

ORDER_KEYS = ("order_id", "order_date", "status", "delivery_method", "delivery_slot",
              "delivered_date", "delivery_fee", "payment_method")
ORDER = ", ".join("o." + key for key in ORDER_KEYS)


@dataclass(frozen=True)
class OrderTools:
    _customer: str = field(repr=False)

    def __post_init__(self):
        if not isinstance(self._customer, str) or not re.fullmatch(r"C-[0-9]+", self._customer):
            raise ValueError("Missing or invalid application identity.")

    def get_customer_profile(self):
        """Return the active profile without email or internal identity."""
        with reader() as db:
            return db.execute("""
                SELECT full_name, city, delivery_zone, club_member, club_since
                FROM ferncastle.customers WHERE customer_id = %s
            """, (self._customer,)).fetchone()

    def get_my_orders(self):
        """List all order summaries, newest first."""
        with reader() as db:
            return db.execute(f"""
                SELECT {ORDER} FROM ferncastle.orders o
                WHERE o.customer_id = %s ORDER BY o.order_date DESC, o.order_id
            """, (self._customer,)).fetchall()

    def get_order_details(self, order_id: str):
        """Return one owned order with line items, or the same generic absence."""
        unavailable = {"error": "Order unavailable."}
        if not isinstance(order_id, str) or not order_id.strip() or "\x00" in order_id:
            return unavailable
        with reader() as db:
            rows = db.execute(f"""
                SELECT {ORDER}, i.line_no, i.sku, i.quantity, i.unit_price,
                       i.clearance, i.assembly_fee, p.name, p.category,
                       p.made_to_order, p.list_price, p.current_price
                FROM ferncastle.orders o
                LEFT JOIN ferncastle.order_items i ON i.order_id = o.order_id
                LEFT JOIN ferncastle.products p ON p.sku = i.sku
                WHERE o.customer_id = %s AND o.order_id = %s
                ORDER BY i.line_no
            """, (self._customer, order_id)).fetchall()
        if not rows:
            return unavailable
        result = {key: rows[0][key] for key in ORDER_KEYS}
        result["items"] = [{k: v for k, v in row.items() if k not in ORDER_KEYS}
                           for row in rows if row["line_no"] is not None]
        return result
