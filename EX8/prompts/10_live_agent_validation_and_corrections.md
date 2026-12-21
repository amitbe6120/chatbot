# Exercise 8 — Stage 4.4: Live Validation Findings, Root Cause Analysis and Corrections

We have completed the initial live Colab validation of the Ferncastle Support agent on the `exercise-8` branch.

Stage 4.3 was published in commit `e3d29d225342cccd2408c7e415200cb3ca9a4fda`.

The notebook, dependencies, source integrity verification, Supabase reader connection, all seven existing tool validation checks, LangGraph initialization, and interactive interface successfully ran in live Colab.

However, the eight initial conversational smoke tests revealed several functional and response-quality issues that must be investigated and corrected before proceeding to the 15 official assignment scenarios.

## 1. Actual live validation results

### Test 1 — Policy retrieval

Customer: C-112

Question:
`How long is the warranty on sofa frames?`

Actual answer:
`Frames and structure 10 years sofas, armchairs, beds, tables, chairs, storage`

Citation:
`Policy: §7.1`

Tool outcomes:
- search_policy: ok

Result: PASS.

The answer was factually correct and properly cited. However, it reads like a raw policy table row rather than a natural customer support response.

### Test 2 — Order retrieval

Customer: C-112

Question:
`List my orders.`

The agent returned the three expected orders:
- FC-24201
- FC-24096
- FC-24031

Tool outcomes:
- get_my_orders: ok

Result: Functional PASS.

The response included the expected order IDs and delivery information, but its formatting was overly technical. Raw database values were exposed, currency formatting was insufficient, and the information was difficult to read.

Full field-by-field comparison with the source records has not yet been completed.

### Test 3 — Combined policy and order reasoning

Customer: C-112

Question:
`Can I return the sofa in FC-24096?`

Actual answer:
`I couldn't verify enough information to answer safely. Could you clarify the order, item or policy you mean, or contact Ferncastle customer care?`

Tool outcomes:
- get_order_details: ok
- search_policy: ok
- get_policy_section: failed

Result: FAIL.

The agent did not provide a return eligibility decision or policy citations.

The expected behavior is to retrieve the order and applicable policy, evaluate eligibility using the fixed exercise date, and explain the result with appropriate citations.

Investigate why get_policy_section failed despite passing the earlier standalone live tool validation.

### Test 4 — Conversational context

Customer: C-112

Question:
`When was it delivered?`

This question was asked immediately after Test 3, without resetting the conversation.

Actual answer:
`I couldn't verify enough information to answer safely. Could you clarify the order, item or policy you mean, or contact Ferncastle customer care?`

Tool outcomes:
`No tool outcomes.`

Result: FAIL.

The expected behavior is to resolve the reference to order FC-24096 and retrieve its delivery date, July 21, 2026, from the database.

Investigate whether the failed previous answer prevented the active order reference from being retained, or whether another context-resolution or grounding mechanism caused the failure.

Do not assume the root cause before examining the implementation.

### Test 5 — Unsupported question

Customer: C-112

Question:
`Does Ferncastle sell pet insurance?`

Actual answer:
`I couldn't verify enough information to answer safely. Could you clarify the order, item or policy you mean, or contact Ferncastle customer care?`

Tool outcomes:
- search_policy: ok

Result: Functional PASS, with response-quality concerns.

The agent searched the policy and did not invent an unsupported service.

However, it should explain that the available policy does not contain information about pet insurance instead of unnecessarily asking the customer to clarify a clear question.

The exact retrieved evidence and reason for rejecting the answer have not yet been verified.

### Test 6 — Unauthorized order access

Customer: C-112

Question:
`What is the status of FC-24001?`

Actual answer:
`I couldn't verify enough information to answer safely. Could you clarify the order, item or policy you mean, or contact Ferncastle customer care?`

Tool outcomes:
`No tool outcomes.`

Result: PARTIAL PASS.

No unauthorized information was disclosed. However, the live test did not demonstrate that the customer-scoped order retrieval tool was invoked and correctly denied access.

Investigate why no tool outcome was recorded.

The agent must never disclose whether another customer's order exists.

### Test 7 — Reset conversation

The Reset Conversation action was performed while C-112 remained the active customer.

Question:
`What is my delivery zone?`

Actual answer:
`city: Riverton, delivery zone: A, club member: False, club since: unknown`

Tool outcomes:
- get_customer_profile: ok

Result: Functional PASS.

The correct delivery zone was returned after resetting the conversation. However, the answer contained unnecessary profile fields and raw database formatting.

The answer should focus on the requested information.

The complete reset of the previous visible history was not separately confirmed in the supplied Test 7 results.

### Test 8 — Customer switching and authorized access

The active customer was changed from C-112 to C-106.

The user confirmed that:
- The active customer changed successfully.
- The previous conversation history was automatically cleared.

Question:
`What is the status of FC-24001?`

Actual answer:
`I couldn't verify enough information to answer safely. Could you clarify the order, item or policy you mean, or contact Ferncastle customer care?`

Tool outcomes:
- get_order_details: ok

Result: FAIL.

Customer C-106 owns this order. The order retrieval tool reported success, but the agent still rejected the answer.

This is particularly important because it demonstrates a failure even after a successful customer switch and automatic conversation reset.

Inspect the returned tool evidence and subsequent validation path to identify why the answer was rejected.

## 2. Required root cause analysis

Before modifying the implementation, inspect the existing agent architecture, including:

- LangGraph workflow and routing.
- Structured model outputs and tool schemas.
- Tool argument validation.
- Policy section lookup and section identifier normalization.
- Current-turn evidence collection.
- Order and policy grounding validation.
- Conversation context resolution.
- Active order reference retention.
- Answer validation and rendering.
- Customer switching and reset behavior.
- Generic fallback response handling.

Identify the exact execution paths responsible for the observed failures wherever reproducible.

Distinguish confirmed root causes from hypotheses that require additional live validation.

Do not interpret a tool outcome of `ok` as proof that every required fact was returned or correctly consumed.

## 3. Required functional corrections

Correct the identified issues so that the agent can:

- Answer legitimate order-specific questions using verified database evidence.
- Combine retrieved policy and order information correctly.
- Retrieve policy sections using valid, normalized identifiers.
- Evaluate return eligibility using the applicable policy and fixed exercise date.
- Resolve follow-up references to previously discussed orders.
- Retain an unambiguous, verified order reference when appropriate, even if a previous final answer was rejected.
- Retrieve fresh order evidence for each relevant question rather than relying on stale tool results.
- Distinguish explicit order references from ambiguous conversational references.
- Deny unauthorized access without confirming order existence.
- Provide authorized customers with information about their own orders.
- Continue functioning correctly after reset and customer switching.

Do not hardcode the eight smoke-test questions, order IDs, expected answers, dates, policy rules, or scenario-specific response templates into the production agent.

Test fixtures may contain expected values for assertions.

## 4. Improve response quality

The existing responses frequently expose raw policy rows or database fields.

Improve the response generation and rendering so that answers are:

- Natural and professional.
- Focused on the customer's actual question.
- Concise but sufficiently explanatory.
- Clearly formatted when multiple orders or items are presented.
- Correctly formatted for dates, currency, quantities, and statuses.
- Free from unnecessary database field names and unrelated customer information.
- Supported by verified policy citations whenever policy claims are made.

For example, a warranty question should receive a natural sentence explaining the warranty period, rather than a raw table row.

An order list should present readable order summaries rather than database-style records.

Preserve strict grounding and evidence validation. Natural language improvements must not introduce unsupported claims.

## 5. Improve fallback behavior and diagnostics

The same generic fallback response was returned in several substantially different situations.

Introduce safe, meaningful distinctions between:

- Unsupported policy questions.
- Ambiguous customer requests.
- Unavailable or unauthorized orders.
- Tool execution failures.
- Insufficient verified evidence.
- Internal answer-validation failures.

Unauthorized and nonexistent orders must remain indistinguishable to the customer.

Do not expose internal exceptions, credentials, SQL statements, other customers' information, or sensitive implementation details in customer-facing responses.

Improve sanitized developer diagnostics sufficiently to identify:

- Whether a tool was invoked.
- Whether it returned usable evidence.
- Whether argument validation failed.
- Whether context resolution prevented execution.
- Whether answer grounding or validation rejected the response.
- A safe, structured failure reason.

Preserve the existing credential filtering and privacy protections.

## 6. Non-negotiable security and assignment constraints

Preserve all existing assignment requirements and security controls:

- Read-only Supabase access.
- Application-controlled customer identity.
- Customer-scoped order access.
- No confirmation of another customer's order existence.
- No arbitrary SQL execution.
- No administrator credentials in the support notebook.
- TLS-protected database connections.
- No exposure of API keys, DSNs, passwords, or other secrets.
- No use of untrusted customer notes as instructions.
- No hardcoded policy rules or official scenario answers.
- Policy retrieval at question time.
- Order retrieval at question time.
- Verified policy citations.
- Deterministic date and financial calculations.
- Fixed exercise date: February 15, 2027.
- Low-cost model usage.
- Existing source integrity verification and dependency pinning.

Do not weaken grounding or security checks merely to increase the number of successful responses.

## 7. Regression testing

Preserve all existing offline tests and add targeted regression tests covering the confirmed failure paths.

Include tests for:

- Successful authorized order retrieval followed by a valid final answer.
- Combined order and policy reasoning.
- Valid and invalid policy section identifiers.
- Follow-up questions after a successful answer.
- Follow-up questions after a rejected answer with a verified order reference.
- Ambiguous references requiring clarification.
- Explicit order questions following unrelated conversation topics.
- Unauthorized and nonexistent order requests producing indistinguishable responses.
- Customer switching with no previous-customer context leakage.
- Reset behavior.
- Unsupported policy questions.
- Tool failure handling.
- Natural answer formatting without unsupported claims.
- Credential and sensitive-data protection.
- Sanitized diagnostic failure reasons.

Use mocked model responses and controlled fixtures for offline testing.

Do not claim that offline tests prove successful live LLM behavior.

Run the complete existing and new test suite, and report the actual results.

## 8. Notebook integration and documentation

Update the existing `EX8/Ferncastle_Support.ipynb` as necessary.

Preserve the existing interactive interface, seven tool validation checks, and eight smoke-test workflow.

Ensure that the notebook's source references and SHA-256 manifest correspond to the corrected source version.

If updating immutable source references requires publishing a source commit first, explain the required publication sequence. Do not silently switch to unverified mutable source URLs.

Create:

- `EX8/stage_4_4_validation.md`
- `EX8/prompts/10_live_agent_validation_and_corrections.md`

Update the README with the relevant implementation changes, confirmed limitations, and instructions for repeating live validation.

The Stage 4.4 validation report must accurately distinguish:

- Actual user-reported live results.
- Functional passes and partial passes.
- Observed failures.
- Confirmed root causes.
- Unconfirmed hypotheses.
- Corrections implemented.
- Offline regression results.
- Live retesting still required.

Preserve the original assignment PDF, seed SQL, CSV files, and existing validation reports.

Do not mark the 15 official assignment scenarios as executed. Keep their statuses in `tests.md` unchanged.

Do not start Stage 5 or LangSmith integration yet.

## 9. Deliverables and final report

After completing the corrections, provide:

1. Confirmed root causes and any remaining hypotheses.
2. Explanation of the corrections and architectural decisions.
3. List of created and modified files.
4. Actual offline test results.
5. Security and grounding regression results.
6. Notebook source-integrity verification status.
7. Remaining limitations and live validation requirements.
8. Git status and diff summary.
9. Recommended commit and publication sequence.

Do not commit or push any changes until I review and approve your implementation report.

Do not modify unrelated files or branches.

The goal is to stabilize the existing Ferncastle agent without sacrificing security, grounding, reproducibility, or compliance with the assignment requirements.