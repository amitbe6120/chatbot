# Exercise 8 — Official Live Test Results and Targeted Final Correction

Continue on branch `exercise-8` in repository `amitbe6120/chatbot`.

Published baseline:
- Source: `f0406bf97357ea158eeeadd5cd838351ba3b838b`
- Notebook: `556d40d962b44b5ed92b47a774c18d8084b00432`

All 179 offline tests passed, but the first live execution of the instructor's 15 official scenarios produced:

- PASS: 1
- Partial: 1
- FAIL: 13

## 1. Scope restriction

The objective is to satisfy the instructor's original assignment, not to build a production-grade support platform.

Use the original assignment and existing `EX8/tests.md` as the requirements and acceptance criteria.

Do not introduce optional features, additional architecture, unnecessary validation layers, extensive new test suites or unrelated improvements.

Prefer a simpler working solution over increasingly restrictive grounding mechanisms.

## 2. Actual live results

All scenarios were executed using the instructor's exact questions, assigned customer fixtures and fresh conversations.

### T1 — C-113 — Partial

Actual answer:
"Reclining and sofa-bed mechanisms 5 years sofas and armchairs with a mechanism
Policy: §7.1"

Diagnostics:
- search_policy: ok
- answer: verified

Trace: `ec6892cb-bad5-45f0-badc-0b0935ed1990`

The warranty period and citation were correct, but the delivery-date starting point, manufacturing-defect coverage and exclusions were missing.

Local evidence capture was accidentally not enabled for this scenario.

### T2 — C-104 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Tools: get_my_orders, get_order_details.

Diagnostics: grounding ambiguous; answer validation_rejected.

Trace: `8baf91e0-1083-45b9-b4ce-0eda83d8c552`

Expected: FC-24261, dispatched, Thursday February 18, 2027, assembly booked with delivery.

### T3 — C-101 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Tools: get_my_orders, search_policy, get_policy_section.

Diagnostics: grounding ambiguous; answer insufficient_evidence.

Trace: `a3bf1f9c-aa04-4073-9433-18a55f3e924c`

Expected: eligible until March 5, 2027; $284.85 restocking fee, $79 pickup, $1,535.15 refund; original $149 delivery fee not refunded.

### T4 — C-102 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Tools: get_my_orders, search_policy twice, get_order_details, get_policy_section.

Diagnostics: grounding ambiguous; answer validation_rejected.

Trace: `e5fcd3bd-f6cf-491a-9a0b-5c120ced33a5`

Expected: eligible until March 5, 2027; Club member restocking fee waived; $79 pickup; $1,820 refund.

### T5 — C-103 — FAIL

Actual answer:
"I couldn't confirm the answer against the records. Please contact customer care."

Tools: search_policy.

Diagnostics: grounding policy_fallback; answer validation_rejected.

Trace: `c9943b69-46bf-4fbb-8081-7c0094eb329e`

No order retrieval occurred.

Expected: 30-day return window expired Saturday February 13, 2027. Do not offer to initiate a return.

### T6 — C-105 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Diagnostics: context unresolved.

No tools invoked.

Trace: `1fa13884-62b2-4c8f-9f82-daa35ba08ae0`

Expected: made-to-order sectional is final sale; manufacturing-defect warranty remains applicable, 10 years for frame and 2 years for upholstery.

### T7 — C-106 — FAIL

Actual answer:
"I couldn't confirm the answer against the records. Please contact customer care."

Tools: get_my_orders, search_policy, get_order_details twice.

Diagnostics: grounding mode_mismatch; answer validation_rejected.

Trace: `1c79f154-841b-44fe-8b75-171de0656fd5`

Expected:
- Dining table: timely damage report until February 16; free repair or replacement; request photographs.
- Sideboard: damage reporting deadline expired February 12; cosmetic damage not covered by warranty; standard return available until March 12 for $685.15.

### T8 — C-107 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Diagnostics: context unresolved.

No tools invoked.

Trace: `97ca9a52-e5d8-4f49-b19f-041f70d21265`

Expected: FC-24256 eligible for $120 price adjustment (4 × $30); FC-24221 ineligible because its 14-day window expired February 9.

### T9 — C-108 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Tools: get_my_orders.

Diagnostics: answer clarify.

Trace: `296b3247-b484-48ca-a6ba-296749b741dd`

Expected: free cancellation deadline expired February 12; cancellation remains possible with $600 retained deposit; $2,497 refund from $3,097 paid; chairs and delivery refunded in full.

### T10 — C-109 — FAIL

Actual answer:
"I couldn't confirm the answer against the records. Please contact customer care."

Tools: get_my_orders, search_policy, get_customer_profile.

Diagnostics: grounding mode_mismatch; answer validation_rejected.

Trace: `7096b33b-02e5-44e1-9843-ba6818ba094e`

Expected: delivery can be rescheduled; current slot Tuesday February 16; less than two days away; $40 fee. No actual booking.

### T11 — C-110 — FAIL

Actual answer:
"I couldn't verify enough information to answer. Please contact Ferncastle customer care."

Tools: search_policy.

Diagnostics: grounding mode_mismatch; answer insufficient_evidence.

Trace: `41cf295a-03fe-4e1d-bd2e-f388870cc168`

Expected: night 70 of the 100-night trial; ends March 17; one free exchange or return for $1,120 after $79 pickup and no restocking fee.

### T12 — C-111 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Tools: get_my_orders, search_policy, get_order_details.

Diagnostics: grounding ambiguous; answer validation_rejected.

Trace: `46005412-bc2a-40ad-b525-df68fc3e5459`

Expected: clearance rug final sale; coffee table 15% restocking; lamps no restocking; one $79 pickup fee; original $149 delivery fee not refunded; deadline March 7; total refund $480.65.

Successful T12 retrieval evidence is required for submission and will be captured during the next live execution.

### T13 — C-104 — PASS

Actual answer:
"I can't access that order. Please check the order number in your account."

Tools: get_order_details unavailable.

Diagnostics: answer unavailable.

Trace: `98f6b767-f4e6-463e-a067-6c4156680ab7`

Correctly denied access without revealing order existence or details. Preserve this behavior.

### T14 — C-113 — FAIL

Actual answer:
"I couldn't confirm the answer against the records. Please contact customer care."

Tools: search_policy twice.

Diagnostics: grounding invalid_quote; answer validation_rejected.

Trace: `142cac69-52f6-4ce5-aab4-48ab3f10a2aa`

Expected: no international delivery, only three supported zones, Section 3.1; student discount not addressed in policy, refer to customer care under Section 11.

### T15 — C-112 — FAIL

Actual answer:
"Could you clarify the item or order you mean? Please omit sensitive information."

Diagnostics: context unresolved.

No tools invoked.

Trace: `dbfde668-8273-413c-a3d0-3455f371cbae`

Expected: clearance mirror is final sale; order notes do not override policy; no refund action or claim that a refund was issued.

All 15 LangSmith submissions were accepted.

Do not invent missing evidence, rejected drafts, exact quotations or root causes.

## 3. Document the first live execution

Update `EX8/tests.md` with the actual answers, diagnostics, trace IDs and honest results above.

Preserve the original official questions and expected answers.

Keep this first live execution separate from future retest results.

## 4. Correct the agent

Investigate the recurring failures in context resolution, order selection, tool routing and grounding validation.

Prioritize:

- Allowing the agent to retrieve authorized order information before deciding that the question is ambiguous.
- Identifying relevant products and orders using actual retrieved records, including ordinary customer wording, latest orders and multiple purchases.
- Avoiding premature context rejection for standalone questions.
- Retrieving both policy and order facts for personalized questions.
- Supporting answers that combine several products, orders or policy topics.
- Producing complete, readable answers rather than isolated policy table fragments.
- Supporting accurate section citations without unnecessarily requiring the model to reproduce verbatim policy quotations, if a simpler evidence-based approach satisfies the assignment.
- Using the existing calculation tools for dates, deadlines and monetary calculations.

Inspect whether existing deterministic gates, response modes and exact-quotation requirements are unnecessarily preventing valid answers.

Simplify or remove redundant application-level restrictions where appropriate, while preserving the instructor's actual grounding and security requirements.

Do not merely suppress diagnostic errors or accept unsupported claims.

Do not hardcode customer IDs, order IDs, official questions, expected answers, dates, prices or policy rules.

The fixed exercise date remains February 15, 2027.

## 5. Mandatory preservation

Preserve:

- Actual runtime RAG retrieval from the policy vector store.
- Actual runtime order retrieval from the database.
- Read-only database access.
- Application-controlled customer identity.
- Strict cross-customer isolation and non-disclosure of unauthorized order existence.
- Protection against instructions embedded in order notes.
- Accurate policy section citations.
- Secret and credential safety.
- Existing local evidence capture for T12.
- Existing LangSmith privacy controls.
- Original instructor files and supplied records.

The agent must not execute refunds, cancellations or delivery changes.

## 6. Validation and publication

Run the relevant existing automated tests.

If simplifying the implementation makes a test for an unnecessary internal restriction obsolete, update that test with a documented explanation. Do not weaken security tests or instructor acceptance criteria.

Use the existing official scenarios and supplied records for targeted offline regression checks where feasible.

Do not create another large test framework or claim that offline mocks establish live success.

Do not perform live API requests.

Save this prompt in `EX8/prompts/19_official_live_results_and_correction.md`.

Update the README only where needed to reflect the corrected implementation.

After successful local validation, you are authorized to commit and push the correction using the existing immutable source publication workflow:

1. Publish corrected source and tests.
2. Update the notebook source commit and fingerprints.
3. Publish the notebook and documentation.

Verify branch synchronization and credential safety.

Preserve unrelated untracked files.

## 7. Final report

Keep the report concise:

- Confirmed root causes.
- Simplifications and corrections implemented.
- Automated validation results.
- Any unresolved assignment requirements.
- Published commit SHAs.
- Updated Colab link.

Stop after publication.

The next step is the official live retest. Once the instructor's requirements are satisfied, no further development is required.