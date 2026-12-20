"""Multi-turn tests with the real graph, scripted replies and synthetic fixtures."""
import unittest
from datetime import date
from decimal import Decimal
from unittest.mock import patch

from src.agent import Conversation, STOP, CLARIFY, DENIED
from test_agent import Script, calls, final, SEARCH, EVIDENCE, POLICY_REPLY
from test_agent_corrections import LIST, PROFILE, DETAIL, SUMMARY, ROW

OTHER = ("get_order_details", {"order_id": "FC-54321"})
SECOND = dict(SUMMARY, order_id="FC-54321", status="cancelled")
ITEM = dict(ROW["items"][0], sku="FH-DEC-910", unit_price=Decimal("17.10"))
PAIR = dict(ROW, items=[ROW["items"][0], ITEM])
RETURN = {"section_id": "5.1", "quote": "Return conditions depend on the product."}
REFUND = {"section_id": "5.4", "quote": "Refunds depend on applicable pickup charges."}
ACCOUNT = final("account", "See your order.")
FIRST = (calls(LIST), ACCOUNT)


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.mock("src.agent.secret", return_value="offline-fixture")
        self.summary = self.mock("src.order_tools.OrderTools.get_my_orders", return_value=[SUMMARY])
        self.detail = self.mock("src.order_tools.OrderTools.get_order_details", return_value=ROW)
        self.profile = self.mock("src.order_tools.OrderTools.get_customer_profile",
                                 return_value={"city": "Riverton"})
        self.search = self.mock("src.policy_tools.search_policy", return_value=[
            {"section_id": e["section_id"], "content": e["quote"]}
            for e in (RETURN, REFUND)] + [
                {"section_id": "7.1", "content": "7.1 Warranty\n" + EVIDENCE["quote"]}])

    def mock(self, name, **kwargs):
        handle = patch(name, autospec=True, **kwargs)
        self.addCleanup(handle.stop)
        return handle.start()

    def start(self, *more):
        self.model = Script(*FIRST, *more)
        session = Conversation("C-112", model=self.model)
        self.assertIn("processing", session.ask("Status of FC-12345?"))
        return session

    def test_exact_reproduction(self):
        session = self.start(calls(LIST, SEARCH), final("policy", "It left the warehouse this morning.", EVIDENCE))
        self.summary.return_value = []
        self.assertEqual(session.ask("Where is it now?"), STOP)
        self.assertNotIn("warehouse", str(session._history))

    def test_pronouns_and_fresh_status(self):
        session = self.start(calls(LIST), final("account", "It is still processing."))
        self.summary.return_value = [dict(SUMMARY, status="dispatched")]
        answer = session.ask("Where is it now?")
        self.assertIn("dispatched", answer)
        self.assertNotIn("processing", answer)
        self.assertEqual(self.summary.call_count, 2)

    def test_delivery_and_shipment(self):
        session = self.start(calls(DETAIL), final("account", "Shipped yesterday."),
                             calls(LIST), final("account", "Arriving tomorrow."))
        self.assertIn("does not include a shipment date", session.ask("Has it shipped yet?"))
        answer = session.ask("When will it arrive?")
        self.assertIn("delivery slot: unknown", answer)
        self.assertNotIn("tomorrow", answer)

    def test_delivery_date_from_record(self):
        session = self.start(calls(LIST), final("account", "Yesterday."))
        self.summary.return_value = [dict(SUMMARY, status="delivered", delivered_date=date(2027, 2, 10))]
        self.assertIn("2027-02-10", session.ask("When was it delivered?"))

    def test_return_then_refund(self):
        session = self.start(calls(DETAIL, SEARCH), final("both", "Yes.", RETURN),
                             calls(DETAIL, SEARCH), final("both", "You get $999.", REFUND))
        self.assertIn("§5.1", session.ask("Can I return it?"))
        answer = session.ask("How much would I get back?")
        self.assertIn("§5.4", answer)
        self.assertNotIn("999", answer)
        self.assertEqual(self.detail.call_count, 2)

    def test_untrusted_arithmetic_cannot_create_a_refund(self):
        calculation = ("money", {"operation": "multiply", "left": "999", "right": "1"})
        session = self.start(calls(DETAIL, SEARCH, calculation), final("both", "$999", REFUND))
        answer = session.ask("How much would I get back?")
        self.assertIn("§5.4", answer)
        self.assertNotIn("999", answer)

    def test_policy_followup_needs_detail(self):
        for op in (LIST, PROFILE):
            session = self.start(calls(op, SEARCH), final("policy", "Allowed.", RETURN))
            self.assertEqual(session.ask("Can I return it?"), STOP)

    def test_irrelevant_citation(self):
        session = self.start(calls(DETAIL, SEARCH), POLICY_REPLY)
        self.assertEqual(session.ask("Can I return it?"), STOP)

    def test_modes_cannot_bypass(self):
        for mode in ("account", "policy", "both", "unsupported", "clarify"):
            with self.subTest(mode=mode):
                session = self.start(calls(SEARCH), final(mode, "It left the warehouse.", EVIDENCE))
                self.assertIn(session.ask("Has it shipped yet?"), (STOP, CLARIFY))

    def test_failed_unrelated_and_empty_evidence(self):
        for result in ([], [SECOND], RuntimeError("offline")):
            self.summary.side_effect = [[SUMMARY], result]
            session = self.start(calls(LIST), ACCOUNT)
            self.assertEqual(session.ask("Has it shipped?"), STOP)

    def test_unauthorized_explicit_switch(self):
        session = self.start(calls(OTHER))
        self.detail.return_value = {"error": "Order unavailable."}
        self.assertEqual(session.ask("Where is FC-54321?"), DENIED)
        self.assertFalse(session._focus.orders)

    def test_switch_and_pronoun(self):
        session = self.start(calls(LIST), ACCOUNT, calls(LIST), ACCOUNT)
        self.summary.return_value = [SUMMARY, SECOND]
        self.assertIn("FC-54321", session.ask("Status of FC-54321?"))
        answer = session.ask("Where is it now?")
        self.assertIn("FC-54321", answer)
        self.assertNotIn("FC-12345", answer)

    def test_ambiguous_orders(self):
        self.summary.return_value = [SUMMARY, SECOND]
        model = Script(*FIRST)
        session = Conversation("C-112", model=model)
        self.assertIn("FC-54321", session.ask("List my orders"))
        self.assertEqual(session.ask("Where is it now?"), CLARIFY)
        self.assertEqual(len(model.prompts), 2)

    def test_other_item_and_price(self):
        self.detail.return_value = PAIR
        session = self.start(calls(DETAIL), ACCOUNT, calls(DETAIL), ACCOUNT, calls(DETAIL), ACCOUNT)
        first = session.ask("What about FH-DEC-915?")
        self.assertIn("FH-DEC-915", first)
        self.assertNotIn("FH-DEC-910", first)
        second = session.ask("What about the other item?")
        self.assertIn("FH-DEC-910", second)
        self.assertNotIn("FH-DEC-915", second)
        self.assertIn("17.10", session.ask("What did I pay for it?"))

    def test_ambiguous_item(self):
        self.detail.return_value = PAIR
        session = self.start(calls(DETAIL, SEARCH), final("both", "Yes", RETURN))
        self.assertEqual(session.ask("Can I return it?"), CLARIFY)
        self.assertEqual(session.ask("What about the other item?"), CLARIFY)

    def test_other_item_multiple_candidates(self):
        self.detail.return_value = dict(PAIR, items=PAIR["items"] + [dict(ITEM, sku="FH-DEC-912")])
        session = self.start(calls(DETAIL), ACCOUNT, calls(DETAIL), ACCOUNT)
        self.assertIn("FH-DEC-915", session.ask("Price of FH-DEC-915?"))
        self.assertEqual(session.ask("What about the other item?"), CLARIFY)

    def test_topic_change(self):
        session = self.start(calls(SEARCH), POLICY_REPLY)
        self.assertIn("§7.1", session.ask("What is the general warranty policy?"))
        self.assertFalse(session._focus.orders)
        self.assertEqual(self.summary.call_count, 1)
        self.detail.assert_not_called()

    def test_profile_change(self):
        session = self.start(calls(PROFILE), final("account", "Riverton."))
        self.assertIn("Riverton", session.ask("What city is on my profile?"))
        self.assertFalse(session._focus.orders)
        self.detail.assert_not_called()

    def test_reset(self):
        session = self.start(calls(SEARCH), POLICY_REPLY)
        session.reset()
        self.assertFalse(session._history or session._focus.orders or session.last_audit)
        previous_calls = len(self.model.prompts)
        self.assertEqual(session.ask("Where is it now?"), STOP)
        self.assertEqual(len(self.model.prompts), previous_calls)
        self.assertIn("§7.1", session.ask("What is the warranty policy?"))
        self.assertNotIn("FC-12345", str(self.model.prompts[-1]))

    def test_independent_customers(self):
        a = self.start(calls(LIST), ACCOUNT)
        b = Conversation("C-106", model=Script(calls(LIST), ACCOUNT))
        self.summary.return_value = [SECOND]
        self.assertIn("FC-54321", b.ask("Status of FC-54321?"))
        self.assertEqual(self.summary.call_args.args[0]._customer, "C-106")
        self.summary.return_value = [SUMMARY]
        self.assertIn("FC-12345", a.ask("Where is it now?"))
        self.assertEqual(self.summary.call_args.args[0]._customer, "C-112")
        self.assertNotIn("FC-54321", str(a._history))

    def test_explicit_product_switch(self):
        self.detail.return_value = PAIR
        session = self.start(calls(DETAIL), ACCOUNT, calls(DETAIL), ACCOUNT)
        self.assertIn("FH-DEC-915", session.ask("Price of FH-DEC-915?"))
        result = session.ask("And FH-DEC-910?")
        self.assertIn("17.10", result)
        self.assertNotIn("FH-DEC-915", result)

    def test_topic_switch_without_general_keyword(self):
        session = self.start(calls(SEARCH), final("policy", "Return rules.", RETURN))
        answer = session.ask("What is the return policy?")
        self.assertIn("§5.1", answer)
        self.assertFalse(session._focus.orders)
        self.assertEqual(self.summary.call_count, 1)

    def test_general_mode_cannot_publish_personal_shipment(self):
        session = self.start(calls(SEARCH), final("policy", "It left the warehouse.", EVIDENCE))
        self.assertEqual(session.ask("What is the general warranty policy?"), STOP)

    def test_account_mode_cannot_skip_policy(self):
        session = self.start(calls(DETAIL), final("account", "Yes, it qualifies."))
        self.assertEqual(session.ask("Can I return it?"), STOP)

    def test_item_must_still_exist(self):
        session = self.start(calls(DETAIL), ACCOUNT, calls(DETAIL), ACCOUNT)
        self.assertIn("FH-DEC-915", session.ask("Price of FH-DEC-915?"))
        self.detail.return_value = dict(ROW, items=[ITEM])
        self.assertEqual(session.ask("How much did I pay for it?"), STOP)

    def test_only_line_bound_arithmetic(self):
        correct = ("money", {"operation": "multiply", "left": "8.90", "right": "2"})
        wrong = ("money", {"operation": "multiply", "left": "999", "right": "1"})
        session = self.start(calls(DETAIL, correct, wrong), final("account", "You paid 999."))
        answer = session.ask("What was its paid line total?")
        self.assertIn("17.80", answer)
        self.assertNotIn("999", answer)
