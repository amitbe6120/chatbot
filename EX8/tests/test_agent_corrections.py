"""Regression tests through the compiled graph. No live credentials or network."""
import io
import logging
import unittest
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

from test_agent import Script, calls, final, EVIDENCE, POLICY_REPLY, SEARCH
from src.agent import Conversation, STOP, DENIED
from src.policy_tools import search_policy as real_search

PROFILE = ("get_customer_profile", {})
LIST = ("get_my_orders", {})
DETAIL = ("get_order_details", {"order_id": "FC-12345"})
SUMMARY = dict(order_id="FC-12345", status="processing", delivery_slot=None,
               order_date=date(2027, 1, 2), delivered_date=None, payment_method="card")
ROW = dict(SUMMARY, items=[dict(sku="FH-DEC-915", quantity=2, unit_price=Decimal("8.90"),
                                current_price=Decimal("11.00"), clearance=False, assembly_fee=None)])
# Generated stand-ins only. No connection is created.
SAMPLES = ("sk-" + "aaa-bbb-ccc-ddd", "sk-" + "proj-fake-part_a-b_c-d",
           "sk_" + "fake_example_credential", "postgresql" + "://fixture:fake-pass@host.invalid/db",
           "Bearer " + "synthetic.ab_cd-456", "sb_secret_" + "dummy-example",
           "api_key=" + "fixture_123", "host=example.invalid password=fixture",
           "eyJ" + "fixture.abc.def", "mysql" + "://user:dummy@host.invalid/db")


class Corrections(unittest.TestCase):
    def setUp(self):
        self.settings = self.mock("src.agent.secret", return_value="synthetic-configured-value")
        self.embed = self.mock("src.policy_tools.embed", return_value=["fixture"])
        self.profile = self.mock("src.order_tools.OrderTools.get_customer_profile",
                                 return_value={"city": "Riverton", "delivery_zone": "A"})
        self.summary = self.mock("src.order_tools.OrderTools.get_my_orders", return_value=[SUMMARY])
        self.detail = self.mock("src.order_tools.OrderTools.get_order_details", return_value=ROW)
        self.search = self.mock("src.policy_tools.search_policy", return_value=[
            {"section_id": "7.1", "content": "7.1 Warranty periods\n" + EVIDENCE["quote"]}])

    def mock(self, target, **kwargs):
        mock = patch(target, autospec=True, **kwargs)
        self.addCleanup(mock.stop)
        return mock.start()

    def ask(self, question, *steps):
        self.model = Script(*steps)
        self.session = Conversation("C-112", model=self.model)
        return self.session.ask(question)

    def test_profile_only_reproduction(self):
        result = self.ask("Where is my order?", calls(PROFILE), final("account", "Your order shipped yesterday."))
        self.profile.assert_called_once()
        self.assertEqual(result, STOP)

    def test_profile_only_variants(self):
        for question in ("Has the parcel left?", "How did I pay?", "What did I buy?",
                         "When will it arrive?", "Which items were in my purchase?"):
            with self.subTest(question=question):
                self.assertEqual(self.ask(question, calls(PROFILE), final("account", "Yesterday.")), STOP)

    def test_no_order_or_calculation_only(self):
        math = ("money", {"operation": "add", "left": "1", "right": "2"})
        for steps in [(), (calls(math),)]:
            self.assertEqual(self.ask("Shipment status?", *steps, final("account", "Sent.")), STOP)

    def test_order_summary(self):
        result = self.ask("Where is my order?", calls(LIST), final("account", "Processing."))
        self.assertIn("processing", result)
        self.assertIn("FC-12345", result)

    def test_status_and_date_replaced(self):
        result = self.ask("When did FC-12345 arrive?", calls(DETAIL),
                          final("account", "Delivered on 2027-01-02 and shipped yesterday."))
        self.assertIn("delivered date: unknown", result)
        self.assertIn("processing", result)
        self.assertNotIn("Delivered on", result)
        self.assertNotIn("yesterday", result)

    def test_wrong_status(self):
        result = self.ask("Status of FC-12345?", calls(LIST), final("account", "Cancelled."))
        self.assertNotIn("cancelled", result.lower())
        self.assertIn("processing", result)

    def test_wrong_order(self):
        self.assertEqual(self.ask("Status of FC-98765?", calls(LIST), final("account", "Sent.")), STOP)
        self.detail.return_value = dict(ROW, order_id="FC-98765")
        self.assertEqual(self.ask("Status of FC-12345?", calls(DETAIL), final("account", "Sent.")), STOP)

    def test_empty_and_failed(self):
        self.summary.return_value = []
        for error in (None, RuntimeError("fixture error")):
            self.summary.side_effect = error
            self.assertEqual(self.ask("Order status?", calls(LIST), final("account", "Sent.")), STOP)

    def test_unavailable(self):
        self.detail.return_value = {"error": "Order unavailable."}
        for key in ("FC-12345", "FC-98765"):
            self.assertEqual(self.ask(key, calls(("get_order_details", {"order_id": key}))), DENIED)

    def test_lines_need_details(self):
        for topic in ("unit price", "quantity", "SKU", "assembly fee", "clearance", "made-to-order"):
            self.assertEqual(self.ask(f"FC-12345 {topic}?", calls(LIST), final("account", "Yes.")), STOP)
        self.detail.return_value = dict(ROW, items=[])
        self.assertEqual(self.ask("FC-12345 items?", calls(DETAIL), final("account", "One.")), STOP)

    def test_line_facts(self):
        result = self.ask("FC-12345 price for FH-DEC-915?", calls(DETAIL), final("account", "It was $999."))
        self.assertIn("unit price: 8.90", result)
        self.assertIn("current price: 11.00", result)
        self.assertNotIn("999", result)
        self.assertEqual(self.ask("FC-12345 price for FH-DEC-111?", calls(DETAIL),
                                  final("account", "Yes.")), STOP)

    def test_policy_decision_needs_both(self):
        for request in (DETAIL, SEARCH, LIST):
            self.assertEqual(self.ask("Warranty on FC-12345?", calls(request),
                                      final("both", "Covered.", EVIDENCE)), STOP)
        self.assertEqual(self.ask("Can I return FC-12345?", calls(DETAIL), final("account", "Yes.")), STOP)

    def test_profile(self):
        result = self.ask("What is my delivery zone?", calls(PROFILE), final("account", "Zone A."))
        self.assertIn("delivery zone: A", result)
        self.summary.assert_not_called()
        self.detail.assert_not_called()

    def test_general_policy(self):
        self.assertIn("§7.1", self.ask("General warranty terms?", calls(SEARCH), POLICY_REPLY))
        self.summary.assert_not_called()
        self.detail.assert_not_called()

    def test_block_before_model(self):
        for token in SAMPLES:
            result = self.ask("Where is my order? " + token + " Thanks.")
            self.assertIn("remove credentials", result)
            self.assertFalse(self.model.prompts)
            self.assertFalse(self.session._history)
            self.assertNotIn(token, result)
        self.embed.assert_not_called()

    def test_configured_secret_and_dsn_password(self):
        self.settings.side_effect = ["synthetic-configured-value", SAMPLES[3]] * 2
        for value in ("synthetic-configured-value", "fake-pass"):
            self.ask("question " + value)
            self.assertFalse(self.model.prompts)

    def test_model_generated_queries(self):
        for token in (*SAMPLES, "C-112", "FC-12345", "fixture@example.invalid"):
            request = ("search_policy", {"query": "warranty " + token})
            self.assertEqual(self.ask("Warranty?", calls(request), POLICY_REPLY), STOP)
            self.assertEqual(len(self.model.prompts), 1)
            self.assertNotIn(token, str(self.model.prompts))
            self.assertNotIn(token, str(self.session.last_audit))
        self.search.assert_not_called()
        self.embed.assert_not_called()

    def test_model_output(self):
        for token in SAMPLES:
            result = self.ask("Warranty?", calls(SEARCH), final("policy", token, EVIDENCE))
            self.assertEqual(result, STOP)
            self.assertNotIn(token, str(self.session._history))
            self.assertNotIn(token, str(self.session.last_audit))

    def test_result_and_error_sanitization(self):
        token = SAMPLES[1]
        stream = io.StringIO()
        handler = logging.StreamHandler(stream)
        root = logging.getLogger()
        root.addHandler(handler)
        self.addCleanup(root.removeHandler, handler)
        self.profile.return_value = {"city": token}
        with redirect_stderr(stream), redirect_stdout(stream):
            for failure in (None, RuntimeError(token)):
                self.profile.side_effect = failure
                result = self.ask("My city?", calls(PROFILE), final("account", "Riverton"))
                self.assertEqual(result, STOP)
                self.assertNotIn(token, str(self.model.prompts))
                self.assertNotIn(token, str(self.session.last_audit))
            self.ask(token)
            self.ask("Warranty?", calls(("search_policy", {"query": token})))
            self.ask("Warranty?", calls(SEARCH), final("policy", token, EVIDENCE))
        self.assertNotIn(token, stream.getvalue())

    def test_legitimate_identifiers(self):
        question = "C-112 asks about the price of FH-DEC-915 on FC-12345 from 2027-01-02"
        result = self.ask(question, calls(DETAIL), final("account", "See the line."))
        self.assertIn("FH-DEC-915", result)
        self.assertEqual(self.model.prompts[0][-1].content, question)

    def test_real_search_boundary_with_mock_transport(self):
        self.search.side_effect = real_search
        db = MagicMock()
        db.execute.return_value.fetchall.return_value = self.search.return_value
        with patch("src.policy_tools.reader", return_value=nullcontext(db)), patch("src.policy_tools.vector_path"):
            for token in SAMPLES:
                self.ask("Warranty?", calls(("search_policy", {"query": token})), POLICY_REPLY)
                self.assertEqual(len(self.model.prompts), 1)
            self.embed.assert_not_called()
            self.assertIn("§7.1", self.ask("Warranty?", calls(SEARCH), POLICY_REPLY))
            self.embed.assert_called_once_with(["frame warranty"])

    def test_unrelated_passage(self):
        self.assertEqual(self.ask("Can I cancel FC-12345?", calls(DETAIL, SEARCH),
                                  final("both", "Cancellation allowed.", EVIDENCE)), STOP)

    def test_ambiguous_and_follow_up(self):
        self.summary.return_value = [SUMMARY, dict(SUMMARY, order_id="FC-54321")]
        self.assertEqual(self.ask("Where is my order?", calls(LIST), final("account", "Processing.")), STOP)
        model = Script(calls(DETAIL), final("account", "Processing."),
                       calls(LIST), final("account", "Processing."))
        session = Conversation("C-112", model=model)
        self.assertIn("FC-12345", session.ask("Status of FC-12345?"))
        self.summary.return_value = [dict(SUMMARY, order_id="FC-54321")]
        self.assertEqual(session.ask("Where is it now?"), STOP)

    def test_policy_mode_cannot_bypass_profile(self):
        result = self.ask("Where is my order?", calls(PROFILE, SEARCH),
                          final("policy", "Your order shipped yesterday.", EVIDENCE))
        self.assertEqual(result, STOP)

    def test_failed_lookup_cannot_use_old_data(self):
        model = Script(calls(LIST), final("account", "Processing."),
                       calls(LIST), final("account", "Processing."))
        session = Conversation("C-112", model=model)
        self.assertIn("processing", session.ask("Status of FC-12345?"))
        self.summary.side_effect = RuntimeError("unavailable")
        self.assertEqual(session.ask("Status of FC-12345?"), STOP)

    def test_profile_membership_status(self):
        self.profile.return_value = {"club_member": True, "club_since": None}
        result = self.ask("What is my membership status?", calls(PROFILE), final("account", "Active"))
        self.assertIn("club member: True", result)
        self.summary.assert_not_called()

    def test_shipment_date_is_unavailable(self):
        result = self.ask("When was FC-12345 shipped?", calls(LIST), final("account", "Yesterday"))
        self.assertIn("does not include a shipment date", result)
        self.assertNotIn("Yesterday", result)
