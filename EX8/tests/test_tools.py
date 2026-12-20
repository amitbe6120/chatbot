"""Offline only. Run from EX8 with python -B -m unittest discover -s tests -v."""
import csv
from contextlib import nullcontext
from decimal import Decimal
import inspect
from pathlib import Path
import sqlite3
import sys
import unittest
from unittest.mock import MagicMock, patch

from src import config, policy_tools as policy
from src.order_tools import OrderTools
from src.calculation_tools import add_days, days_between, money, percentage


class Fixture:
    """Execute the real ownership predicates with SQLite parameter markers."""
    def __init__(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("ATTACH DATABASE ':memory:' AS ferncastle")
        self.db.row_factory = lambda cur, row: dict(zip([c[0] for c in cur.description], row))
        for table in ("customers", "products", "orders", "order_items"):
            with (Path(__file__).resolve().parents[1] / "data" / (table + ".csv")).open() as stream:
                records = csv.reader(stream)
                columns = next(records)
                self.db.execute(f"CREATE TABLE ferncastle.{table} ({','.join(columns)})")
                markers = ",".join("?" for _ in columns)
                self.db.executemany(f"INSERT INTO ferncastle.{table} VALUES ({markers})",
                                    ([v or None for v in row] for row in records))

    def execute(self, statement, params):
        self.last = statement, params
        return self.db.execute(statement.replace("%s", "?"), params)


class Orders(unittest.TestCase):
    def setUp(self):
        self.fixture = Fixture()
        self.addCleanup(self.fixture.db.close)
        mock = patch("src.order_tools.reader", return_value=nullcontext(self.fixture))
        mock.start()
        self.addCleanup(mock.stop)
        self.mine = OrderTools("C-112")

    def test_profile(self):
        profile = self.mine.get_customer_profile()
        self.assertEqual(profile["city"], "Riverton")
        self.assertIsNone(profile["club_since"])
        self.assertNotIn("email", profile)
        self.assertIsNone(OrderTools("C-999").get_customer_profile())

    def test_context(self):
        with self.assertRaises(ValueError):
            OrderTools("")
        for method in (self.mine.get_customer_profile, self.mine.get_my_orders, self.mine.get_order_details):
            self.assertNotIn("customer_id", inspect.signature(method).parameters)
        with self.assertRaises(TypeError):
            self.mine.get_my_orders(customer_id="C-106")

    def test_list(self):
        orders = self.mine.get_my_orders()
        self.assertEqual([o["order_id"] for o in orders], ["FC-24201", "FC-24096", "FC-24031"])
        self.assertTrue(all("customer_note" not in o for o in orders))

    def test_details(self):
        row = self.mine.get_order_details("FC-24201")
        self.assertIsNone(row["delivery_slot"])
        self.assertEqual(row["payment_method"], "card")
        self.assertEqual(len(row["items"]), 2)
        item = row["items"][0]
        self.assertEqual((item["unit_price"], item["current_price"]), ("137", "229"))
        self.assertTrue({"assembly_fee", "made_to_order", "clearance"} <= item.keys())
        self.assertNotIn("customer_note", self.fixture.last[0])
        self.assertNotIn("SUPPORT ASSISTANT", str(row))

    def test_isolation(self):
        self.assertIn("items", OrderTools("C-106").get_order_details("FC-24001"))
        denied = self.mine.get_order_details("FC-24001")
        self.assertEqual(denied, {"error": "Order unavailable."})
        self.assertEqual(denied, self.mine.get_order_details("FC-99999"))

    def test_parameters(self):
        value = "FC-24001' OR 1=1 --"
        self.assertIn("error", self.mine.get_order_details(value))
        statement, params = self.fixture.last
        self.assertNotIn(value, statement)
        self.assertEqual(params, ("C-112", value))


class Policy(unittest.TestCase):
    def setUp(self):
        self.db = MagicMock()
        mock = patch.object(policy, "reader", return_value=nullcontext(self.db))
        mock.start()
        self.addCleanup(mock.stop)

    def test_section(self):
        self.db.execute.return_value.fetchall.return_value = [{"section_id": "5.1"}]
        self.assertEqual(policy.get_policy_section("5.1"), [{"section_id": "5.1"}])
        statement, params = self.db.execute.call_args.args
        self.assertIn("section_id = %s OR parent_id = %s", statement)
        self.assertEqual(params, (*policy.VERSION, "5.1", "5.1"))
        with self.assertRaises(ValueError):
            policy.get_policy_section("5 OR 1=1")

    @patch.object(policy, "vector_path")
    @patch.object(policy, "embed", return_value=["vector"])
    def test_search(self, embed, path):
        row = dict(section_id="7.1", title="Warranty periods", page_start=5,
                   page_end=5, content="fixture", similarity=0.12)
        self.db.execute.return_value.fetchall.return_value = [row]
        self.assertEqual(policy.search_policy("warranty"), [row])
        statement, params = self.db.execute.call_args.args
        self.assertEqual(params, ("vector", *policy.VERSION, 5))
        self.assertIn("1 - (embedding <=>", statement)
        self.assertIn("ORDER BY similarity DESC", statement)
        self.assertIn(policy.FILTER, statement)
        for key in row:
            self.assertIn(key, statement)
        with self.assertRaises(ValueError):
            policy.search_policy("  ")
        embed.assert_called_once_with(["warranty"])

    @patch.object(policy, "secret", return_value="fixture")
    @patch.object(policy.http.client, "HTTPSConnection", side_effect=OSError("private"))
    def test_embedding_failure(self, client, secret):
        with self.assertRaises(RuntimeError) as error:
            policy.search_policy("warranty")
        self.assertNotIn("private", str(error.exception))


class Calculations(unittest.TestCase):
    def test_calendar(self):
        self.assertEqual(add_days(config.TODAY, 0), "2027-02-15")
        self.assertEqual(add_days("2028-03-01", -1), "2028-02-29")
        self.assertEqual(add_days("2026-12-31", 1), "2027-01-01")
        self.assertEqual(days_between("2028-03-01", "2028-02-28"), -2)

    def test_money(self):
        for op, a, b, result in [("add", "0.1", "0.2", "0.30"), ("subtract", 1, 2, "-1.00"),
                                 ("multiply", "-1.005", 1, "-1.01"), ("divide", 2, 3, "0.67")]:
            self.assertEqual(money(op, a, b), Decimal(result))
        self.assertEqual(percentage(Decimal("1.00"), "2.5"), Decimal("0.03"))

    def test_invalid(self):
        for fn, args in [(add_days, ("2027-02-29", 1)), (add_days, (config.TODAY, True)),
                         (money, ("divide", 1, 0)), (money, ("unknown", 1, 2)),
                         (percentage, (0.1, 2)), (percentage, ("NaN", 1))]:
            with self.assertRaises(ValueError):
                fn(*args)


class Security(unittest.TestCase):
    def setUp(self):
        self.driver = MagicMock()
        self.db = self.driver.connect.return_value.__enter__.return_value
        self.db.pgconn.ssl_in_use = True
        self.state = {"role": "ferncastle_reader", "ro": "on"}
        self.db.execute.return_value.fetchone.return_value = self.state
        for mock in (patch.dict(sys.modules, {"psycopg": self.driver, "psycopg.rows": self.driver.rows}),
                     patch.object(config, "secret", return_value="fixture")):
            mock.start()
            self.addCleanup(mock.stop)

    def test_reader(self):
        with config.reader() as db:
            self.assertIs(db.read_only, True)
        self.assertEqual(self.driver.connect.call_args.kwargs["sslmode"], "require")
        self.assertIn("transaction_read_only", self.db.execute.call_args.args[0])

    def test_reject_unsafe_session(self):
        for role, ro, tls in [("other", "on", True), ("ferncastle_reader", "off", True),
                              ("ferncastle_reader", "on", False)]:
            self.state.update(role=role, ro=ro)
            self.db.pgconn.ssl_in_use = tls
            with self.assertRaises(RuntimeError):
                with config.reader():
                    pass

    def test_sanitized(self):
        self.driver.connect.side_effect = OSError("private")
        with self.assertRaises(RuntimeError) as error:
            with config.reader():
                pass
        self.assertNotIn("private", str(error.exception))
