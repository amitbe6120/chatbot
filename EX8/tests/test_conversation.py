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


class LiveRegressionTests(unittest.TestCase):
    """Reproduce failure paths with synthetic order and policy variations."""
    mock = ConversationTests.mock
    setUp = ConversationTests.setUp

    table = {"section_id": "8.2", "content": (
        "8. Returns\n8.2 Return windows\nIf you change your mind, you can return most items. "
        "The return window starts on the delivery date of the item\n(see 2.4):\n"
        "Category Return window from the delivery date Restocking fee\n"
        "Sofas and armchairs 17 days None\nBeds 5 days None")}
    calendar = {"section_id": "2.4", "content": (
        "2.4 Counting days\nFor these periods day 1 is the day after that date. Count calendar days.")}
    delivered = dict(ROW, status="delivered", delivered_date=date(2027, 1, 10),
                     items=[dict(ITEM, category="sofas", made_to_order=False, clearance=False)])
    question = "Can I return the sofa in FC-12345?"

    def test_status_recovers_after_unrelated_topic(self):
        self.detail.return_value = self.delivered
        model = Script(calls(SEARCH), POLICY_REPLY, calls(DETAIL), final("policy", "", EVIDENCE))
        agent = Conversation("C-106", model=model)
        self.assertIn("§7.1", agent.ask("Warranty terms?"))
        self.assertEqual(agent.ask("Status of FC-12345?"), "FC-12345 was delivered.")
        self.assertIn(("answer", "order_verified"), agent.last_diagnostics)

    def test_no_call_denials_and_switch(self):
        self.detail.side_effect = [{"error": "Order unavailable."}, None, self.delivered]
        for key in ("FC-12345", "FC-99999"):
            agent = Conversation("C-112", model=Script(final("clarify")))
            self.assertEqual(agent.ask("Status of " + key + "?"), DENIED)
            self.assertFalse(agent._focus.orders)
            self.assertIn(("get_order_details", "unavailable"), agent.last_diagnostics)
        other = Conversation("C-106", model=Script(final("clarify")))
        self.assertFalse(other._history)
        self.assertEqual(other.ask("Status of FC-12345?"), "FC-12345 was delivered.")
        self.assertEqual(self.detail.call_args.args[0]._customer, "C-106")

    def test_followup_after_rejected_policy(self):
        self.detail.side_effect = [self.delivered, dict(self.delivered, delivered_date=date(2027, 1, 11))]
        agent = Conversation("C-112", model=Script(calls(DETAIL, SEARCH), POLICY_REPLY, calls(DETAIL), ACCOUNT))
        self.assertEqual(agent.ask(self.question), STOP)
        self.assertIn(("answer", "validation_rejected"), agent.last_diagnostics)
        self.assertFalse(agent._history)
        answer = agent.ask("When was it delivered?")
        self.assertIn("January 11, 2027", answer)
        self.assertEqual(self.detail.call_count, 2)
        agent.reset()
        self.assertEqual(agent.ask("When was it delivered?"), STOP)
        self.assertEqual(agent.last_diagnostics, (("context", "unresolved"),))

    def test_timing_and_followup(self):
        self.detail.return_value = self.delivered
        self.search.return_value = [self.table]
        lookup = self.mock("src.policy_tools.get_policy_section", return_value=[self.calendar])
        agent = Conversation("C-112", model=Script(calls(DETAIL, SEARCH), final("clarify")))
        answer = agent.ask(self.question)
        lookup.assert_called_once_with(section_id="2.4")
        for part in ("closed", "January 27, 2027", "17-day", "§8.2", "§2.4"):
            self.assertIn(part, answer)
        self.assertIn("January 10, 2027", agent.ask("When was it delivered?"))
        self.assertEqual(self.detail.call_count, 2)

    def test_inclusive_deadline(self):
        self.detail.return_value = dict(self.delivered, delivered_date=date(2027, 1, 29))
        self.search.return_value = [self.table, self.calendar]
        agent = Conversation("C-112", model=Script(calls(SEARCH, DETAIL)))
        self.assertIn("within the standard", agent.ask(self.question))

    def test_missing_or_inapplicable_rules(self):
        self.mock("src.policy_tools.get_policy_section", return_value=[])
        for row, passages in [(self.delivered, [self.table]),
                              (self.delivered, [self.calendar]),
                              (dict(self.delivered, delivered_date=None), [self.table, self.calendar]),
                              (dict(self.delivered, items=[dict(ITEM, category="beds", clearance=True)]),
                               [self.table, self.calendar])]:
            self.detail.return_value = row
            self.search.return_value = passages
            agent = Conversation("C-112", model=Script(calls(DETAIL, SEARCH), ACCOUNT))
            self.assertEqual(agent.ask(self.question), STOP)

    def test_section_labels(self):
        lookup = self.mock("src.policy_tools.get_policy_section", return_value=[self.calendar])
        tool = Conversation("C-112", model=Script())._tools["get_policy_section"]
        for value in ("2.4", " § 2.4 ", "section 2.4", "Section 2.4"):
            tool.invoke({"section_id": value})
            self.assertEqual(lookup.call_args.kwargs, {"section_id": "2.4"})
        for value in ("", "§", "2..4", "2.4 or 3", "2.4;select", 2.4):
            with self.assertRaises(ValueError):
                tool.invoke({"section_id": value})
        self.assertEqual(lookup.call_count, 4)

    def test_invalid_args_distinct_from_failure(self):
        lookup = self.mock("src.policy_tools.get_policy_section", side_effect=RuntimeError("hidden fixture"))
        for arg, reason in (("one or two", "invalid_arguments"), ("2", "failed")):
            agent = Conversation("C-112", model=Script(calls(("get_policy_section", {"section_id": arg})), ACCOUNT))
            self.assertEqual(agent.ask("Warranty?"), STOP)
            self.assertIn(("get_policy_section", reason), agent.last_diagnostics)
            self.assertNotIn("hidden fixture", str((agent.last_diagnostics, agent.last_audit, agent._history)))
            self.assertEqual(("get_policy_section", "invoked") in agent.last_diagnostics, reason == "failed")
        self.assertEqual(lookup.call_count, 1)

    def test_empty_and_unrelated(self):
        for rows, reason in (([], "empty"), ([SECOND], "unrelated")):
            self.summary.return_value = rows
            agent = Conversation("C-112", model=Script(calls(LIST), ACCOUNT))
            self.assertEqual(agent.ask("Status of FC-12345?"), STOP)
            self.assertIn(("get_my_orders", reason), agent.last_diagnostics)
            self.assertFalse(agent._focus.orders)

    def test_unsupported_offering(self):
        agent = Conversation("C-112", model=Script(calls(SEARCH), POLICY_REPLY))
        answer = agent.ask("Does the company offer travel insurance?")
        self.assertIn("couldn't find information about travel insurance", answer)
        self.assertNotIn("§", answer)

    def test_warranty_format(self):
        row = "Frames and structure 6 years sofas, beds"
        self.search.return_value = [dict(section_id="8", content="8. Warranty periods\n" + row)]
        agent = Conversation("C-112", model=Script(calls(SEARCH), final(
            "policy", "It lasts 20 years", dict(section_id="§8", quote=row))))
        answer = agent.ask("How long is the warranty on sofa frames?")
        self.assertIn("for sofas lasts 6 years.", answer)
        self.assertNotIn("20", answer)
        self.assertIn("§8", answer)

    def test_orders_and_ambiguity(self):
        self.summary.return_value = [dict(SUMMARY, delivery_method="white_glove", delivery_fee=Decimal("42")), SECOND]
        agent = Conversation("C-112", model=Script(*FIRST))
        answer = agent.ask("List my orders.")
        self.assertIn("white glove delivery, delivery fee $42.00", answer)
        self.assertIn("January 2, 2027", answer)
        self.assertEqual(answer.count("•"), 2)
        self.assertEqual(agent.ask("When was it delivered?"), CLARIFY)
        self.assertEqual(agent.last_diagnostics, (("context", "ambiguous"),))

    def test_minimal_profile(self):
        self.profile.return_value = dict(city="Hidden", delivery_zone="B", club_member=True)
        agent = Conversation("C-112", model=Script(calls(PROFILE), ACCOUNT))
        self.assertEqual(agent.ask("What is my delivery zone?"), "Your delivery zone: B.")

    def test_sensitive_input_never_logged(self):
        from test_agent_corrections import SAMPLES
        agent = Conversation("C-112", model=Script())
        for sample in SAMPLES:
            self.assertIn("remove credentials", agent.ask(sample))
            self.assertEqual(agent.last_diagnostics, (("input", "blocked"),))
            self.assertFalse(agent.last_audit or agent._history)

    def test_malformed_answer_after_lookup(self):
        from langchain_core.messages import AIMessage
        agent = Conversation("C-112", model=Script(calls(DETAIL), AIMessage(content="malformed")))
        self.assertIn("processing", agent.ask("Status of FC-12345?"))
        self.assertEqual(agent.last_audit, ("get_order_details: ok",))
        self.assertIn(("model", "invalid_response"), agent.last_diagnostics)

    def test_distinct_panel_failures(self):
        from src.agent import customer_reply
        reasons = [("context", "unresolved"), ("get_policy_section", "invalid_arguments"),
                   ("get_order_details", "failed"), ("answer", "insufficient_evidence"),
                   ("answer", "validation_rejected")]
        self.assertEqual(len({customer_reply(STOP, [pair]) for pair in reasons}), len(reasons))
        self.assertEqual(customer_reply(DENIED, reasons), DENIED)

    def test_rejected_quote_after_detail(self):
        bad = dict(RETURN, quote="A fabricated statement about returns.")
        agent = Conversation("C-112", model=Script(calls(DETAIL, SEARCH), final("both", "Allowed", bad)))
        self.assertEqual(agent.ask(self.question), STOP)
        self.assertIn(("grounding", "invalid_quote"), agent.last_diagnostics)
        self.assertNotIn("fabricated", str(agent.last_diagnostics))
        self.assertEqual(agent._focus.orders, ("FC-12345",))

    def test_calendar_lookup_respects_budget(self):
        self.detail.return_value = self.delivered
        self.search.return_value = [self.table]
        lookup = self.mock("src.policy_tools.get_policy_section", return_value=[self.calendar])
        agent = Conversation("C-112", model=Script(calls(DETAIL, SEARCH), ACCOUNT), max_calls=2)
        self.assertEqual(agent.ask(self.question), STOP)
        lookup.assert_not_called()


class PolicyFallbackTests(unittest.TestCase):
    """An early model draft is never evidence. All services are mocked."""
    mock = ConversationTests.mock
    setUp = ConversationTests.setUp
    question = "Does Ferncastle sell pet insurance?"

    def test_skipped_search_after_order(self):
        for mode in ("policy", "account", "unsupported", "clarify"):
            with self.subTest(mode=mode):
                self.search.reset_mock()
                agent = Conversation("C-112", model=Script(*FIRST, final(mode, "I cannot verify this.")))
                agent.ask("Status of FC-12345?")
                answer = agent.ask(self.question)
                self.assertIn("couldn't find information about pet insurance", answer)
                self.assertNotIn("§", answer)
                self.assertFalse(agent._focus.orders)
                self.assertIn(("grounding", "policy_fallback"), agent.last_diagnostics)
                self.assertEqual(agent.last_audit, ("search_policy: ok",))
                self.search.assert_called_once()
                self.assertNotIn("FC-", str(self.search.call_args))
                self.detail.assert_not_called()

    def test_other_offerings(self):
        for question in ("Do you offer piano moving?", "Can you provide interior design?"):
            self.search.reset_mock()
            agent = Conversation("C-112", model=Script(final("unsupported")))
            answer = agent.ask(question)
            self.assertIn("available policy", answer)
            self.assertNotIn("not available", answer)
            self.search.assert_called_once()

    def test_fresh_grounded_reply(self):
        model = Script(final("policy", "Lifetime coverage."), POLICY_REPLY)
        agent = Conversation("C-112", model=model)
        answer = agent.ask("Frame warranty?")
        self.assertIn("§7.1", answer)
        self.assertNotIn("Lifetime", str(agent._history))
        self.assertEqual(len(model.prompts), 2)
        self.search.assert_called_once()

    def test_empty_results(self):
        self.search.return_value = []
        agent = Conversation("C-112", model=Script(final("policy", "Yes.")))
        self.assertIn("couldn't find", agent.ask("What installation services are available?"))
        self.assertIn(("search_policy", "empty"), agent.last_diagnostics)

    def test_invalid_quotes_and_wrong_topics(self):
        for evidence in (dict(EVIDENCE, section_id="99"), RETURN, dict(EVIDENCE, quote="Invented coverage.")):
            agent = Conversation("C-112", model=Script(final("unsupported"), final("policy", "Covered.", evidence)))
            self.assertEqual(agent.ask("Frame warranty?"), STOP)

    def test_unrelated_citation_even_when_subject_present_elsewhere(self):
        self.search.return_value.append(dict(section_id="9", content="Piano moving requires a quote."))
        agent = Conversation("C-112", model=Script(final("unsupported"), POLICY_REPLY))
        answer = agent.ask("Do you offer piano moving?")
        self.assertNotIn("§7.1", answer)
        self.assertNotIn("frame repairs", answer.lower())

    def test_failed_fallback(self):
        self.search.side_effect = RuntimeError("hidden fixture")
        model = Script(final("account", "No."))
        agent = Conversation("C-112", model=model)
        self.assertEqual(agent.ask(self.question), STOP)
        self.assertIn(("search_policy", "failed"), agent.last_diagnostics)
        self.assertNotIn("hidden fixture", str((agent.last_diagnostics, agent._history, model.prompts)))
        self.search.assert_called_once()

    def test_no_repeated_search(self):
        agent = Conversation("C-112", model=Script(final("policy", "Not sure."), calls(SEARCH)))
        self.assertIn("couldn't find", agent.ask("Frame warranty?"))
        self.search.assert_called_once()

    def test_normal_success_needs_no_fallback(self):
        agent = Conversation("C-112", model=Script(calls(SEARCH), POLICY_REPLY))
        self.assertIn("§7.1", agent.ask("Frame warranty?"))
        self.search.assert_called_once()
        self.assertNotIn(("grounding", "policy_fallback"), agent.last_diagnostics)

    def test_greetings_and_unrelated(self):
        agent = Conversation("C-112", model=Script(final("policy", "Hi"), final("clarify")))
        self.assertIn("Hello", agent.ask("Hi!"))
        agent.ask("What is the capital of France?")
        self.search.assert_not_called()

    def test_topic_change_discards_unrelated_order_request(self):
        agent = Conversation("C-106", model=Script(calls(DETAIL)))
        self.assertIn("couldn't find", agent.ask(self.question))
        self.detail.assert_not_called()
        self.summary.assert_not_called()
        self.profile.assert_not_called()
        self.search.assert_called_once()

    def test_no_private_fallback(self):
        for question in ("Warranty for C-112?", "Products for a@example.org?", "password: [redacted]"):
            agent = Conversation("C-106", model=Script(final("unsupported")))
            agent.ask(question)
        self.search.assert_not_called()

    def test_fallback_respects_round_limit(self):
        agent = Conversation("C-112", model=Script(final("unsupported")), max_rounds=1)
        self.assertEqual(agent.ask(self.question), STOP)
        self.assertIn(("model", "budget"), agent.last_diagnostics)
        self.search.assert_not_called()

    def test_wrong_service_passage(self):
        agent = Conversation("C-112", model=Script(final("policy", "Unsure."), POLICY_REPLY))
        answer = agent.ask("What installation services are available?")
        self.assertNotIn("§7.1", answer)
        self.assertIn("couldn't find", answer)


class ReturnEvidenceTests(unittest.TestCase):
    mock = ConversationTests.mock
    setUp = ConversationTests.setUp
    question = "Can I return the items in order FC-12345 under the standard return policy?"
    sofa = dict(ITEM, name="Cloud seat", category="sofas", clearance=False, made_to_order=False)
    lamp = dict(sofa, name="Light", sku="FH-LGT-888", category="lighting")
    table = dict(LiveRegressionTests.table, content=LiveRegressionTests.table["content"].replace(
        "17 days", "30 days") + "\nLighting 30 days None\nMattresses 90-night trial (see 8.9) None")
    calendar = LiveRegressionTests.calendar
    sale = {"section_id": "8.3", "content": "8.3 Final sale items\nMade-to-order items and clearance "
            "items are final sale. They cannot be returned or exchanged for a change of mind."}

    def run_order(self, items, delivered=date(2026, 8, 5), passages=None, question=None):
        self.detail.return_value = dict(LiveRegressionTests.delivered, items=items, delivered_date=delivered)
        self.search.return_value = [self.table] if passages is None else passages
        self.lookup = self.mock("src.policy_tools.get_policy_section", return_value=[self.calendar])
        bad = {"section_id": "8.2", "quote": "Lighting | 30 days | None"}
        self.script = Script(calls(DETAIL, SEARCH), final("both", "Return rules apply.", bad))
        self.agent = Conversation("C-107", model=self.script)
        return self.agent.ask(question or self.question)

    def test_two_expired(self):
        answer = self.run_order([self.sofa, self.lamp])
        for part in ("Cloud seat", "Light", "August 5, 2026", "September 4, 2026",
                     "February 15, 2027", "closed", "§8.2", "§2.4"):
            self.assertIn(part, answer)
        self.assertEqual(answer.count("September 4, 2026"), 2)
        self.assertEqual(len(self.script.prompts), 1)
        self.lookup.assert_called_once_with(section_id="2.4")
        self.assertEqual(self.detail.call_args.args[0]._customer, "C-107")

    def test_different_windows(self):
        answer = self.run_order([self.sofa, dict(self.lamp, category="beds")], date(2027, 2, 1))
        for part in ("within the standard", "closed", "March 3, 2027", "February 6, 2027", "timing"):
            self.assertIn(part, answer)

    def test_mixed_final_sale(self):
        answer = self.run_order([self.sofa, dict(self.lamp, clearance=True),
                                 dict(self.sofa, sku="FH-SOF-789", made_to_order=True)],
                                date(2027, 2, 1), [self.table, self.calendar, self.sale])
        self.assertEqual(answer.count("final sale"), 2)
        self.assertIn("§8.3", answer)
        self.assertEqual(answer.count("within the standard"), 1)

    def test_trial_and_unknown(self):
        answer = self.run_order([self.sofa, dict(self.lamp, category="mattresses"),
                                 dict(self.sofa, sku="FH-SOF-780", clearance=None)])
        self.assertEqual(answer.count("closed"), 1)
        self.assertEqual(answer.count("cannot verify"), 2)

    def test_no_sale_evidence(self):
        answer = self.run_order([self.sofa, dict(self.lamp, clearance=True)])
        self.assertNotIn("final sale", answer)
        self.assertIn("cannot verify", answer)

    def test_conflicting_periods(self):
        conflict = dict(self.table, content=self.table["content"] + "\nLighting 7 days None")
        answer = self.run_order([self.sofa, self.lamp], passages=[conflict, self.calendar])
        self.assertIn("cannot verify", answer)
        self.assertEqual(answer.count("closed"), 1)

    def test_wrong_product(self):
        self.assertEqual(self.run_order([self.sofa, self.lamp],
                                        question="Can I return my desk in FC-12345?"), STOP)

    def test_no_valid_clock_or_quote(self):
        answer = self.run_order([self.sofa, self.lamp], delivered=None)
        self.assertEqual(answer, STOP)
        self.assertIn(("grounding", "invalid_quote"), self.agent.last_diagnostics)
        self.assertEqual(len(self.script.prompts), 2)
        self.assertNotIn("Lighting |", str((self.agent._history, self.agent.last_diagnostics)))

    def cite(self, *evidence):
        self.search.return_value = [self.table, self.calendar]
        agent = Conversation("C-107", model=Script(calls(SEARCH),
                             final("policy", "Return windows.", *evidence)))
        answer = agent.ask("What are the return windows?")
        if answer == STOP:
            self.assertIn(("grounding", "invalid_quote"), agent.last_diagnostics)
        return answer

    def test_table_and_calendar(self):
        answer = self.cite({"section_id": "8.2", "quote": "Lighting\n 30\t days\u00a0None"},
                           {"section_id": "2.4", "quote": "Count calendar days."})
        self.assertIn("§8.2", answer)
        self.assertIn("§2.4", answer)

    def test_pdf_wrap(self):
        self.assertNotEqual(self.cite({"section_id": "8.2", "quote":
            "delivery date of the item (see 2.4):"}), STOP)

    def test_pdf_ligature(self):
        self.table = dict(self.table, content=self.table["content"] + "\nConﬁrm the return date.")
        self.assertNotEqual(self.cite({"section_id": "8.2", "quote": "Confirm the return date."}), STOP)

    def test_wrong_section(self):
        self.assertEqual(self.cite({"section_id": "8.2", "quote": "Count calendar days."}), STOP)

    def test_only_one_bad_citation(self):
        self.assertEqual(self.cite({"section_id": "8.2", "quote": "Lighting 30 days None"},
                                   {"section_id": "2.4", "quote": "Count business days."}), STOP)

    def test_fabricated_row(self):
        for quote in ("Lighting | 30 days | None", "Lighting 31 days None", "Lighting thirty days None"):
            self.assertEqual(self.cite({"section_id": "8.2", "quote": quote}), STOP)

    def test_sale_scope(self):
        limited = dict(self.sale, content=self.sale["content"].replace("Made-to-order items and ", ""))
        answer = self.run_order([dict(self.sofa, made_to_order=True), dict(self.lamp, clearance=True)],
                                passages=[self.table, self.calendar, limited])
        self.assertIn("Cloud seat: I cannot verify", answer)
        self.assertEqual(answer.count("final sale"), 1)

    def test_no_partial_number(self):
        self.assertEqual(self.cite({"section_id": "8.2", "quote": "0 days None\nBeds"}), STOP)


class PurchaseRoutingTests(unittest.TestCase):
    mock = ConversationTests.mock
    setUp = ConversationTests.setUp

    def test_newest_purchase_with_calculations(self):
        self.summary.return_value = [SUMMARY, SECOND]
        self.detail.return_value = dict(ROW, items=[dict(ITEM, name="Desk lamp")])
        self.mock("src.policy_tools.get_policy_section", return_value=[LiveRegressionTests.calendar])
        model = Script(calls(("money", {"operation": "multiply", "left": "2", "right": "17.10"})),
                       final("both", "FC-12345 has a $34.20 line total. Check return conditions.",
                             dict(RETURN, quote="")))
        answer = Conversation("C-107", model=model).ask("What is the refund on my most recent order?")
        self.assertIn("$34.20", answer)
        self.assertIn("§5.1", answer)
        self.assertEqual(self.detail.call_count, 1)
        self.assertEqual(self.detail.call_args.kwargs["order_id"], SUMMARY["order_id"])
        self.assertEqual(self.detail.call_args.args[0]._customer, "C-107")

    def test_standalone_product_before_pronoun_and_unsupported_claims(self):
        self.detail.return_value = dict(ROW, items=[dict(ITEM, name="Desk lamp")])
        self.mock("src.policy_tools.get_policy_section", return_value=[LiveRegressionTests.calendar])
        for text, section in (("The refund is $400.00.", "5.1"), ("FC-54321 was delivered.", "5.1"),
                              ("I issued the refund.", "5.1"), ("Returns are possible.", "99")):
            model = Script(final("both", text, dict(section_id=section, quote="")))
            answer = Conversation("C-107", model=model).ask("My lamp is too big. Can I send it back?")
            self.assertEqual(answer, STOP)
            self.assertTrue(self.detail.called and self.search.called)

    def test_multi_topic_policy_without_account_reads(self):
        self.mock("src.policy_tools.get_policy_section", return_value=[
            {"section_id": "3.1", "content": "Delivery is local only."},
            {"section_id": "11", "content": "Contact customer care for help."}])
        model = Script(final("policy", "Delivery is local. Ask customer care about discounts.",
                             *[dict(section_id=n, quote="") for n in ("3.1", "11")]))
        answer = Conversation("C-107", model=model).ask("Do you deliver abroad and offer discounts?")
        self.assertIn("§3.1, §11", answer)
        self.summary.assert_not_called()
        self.detail.assert_not_called()
