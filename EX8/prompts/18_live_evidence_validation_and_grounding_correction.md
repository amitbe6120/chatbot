# Exercise 8 — Stage 5.2C: Live Validation Documentation and Grounding Correction

Continue on branch `exercise-8` in repository `amitbe6120/chatbot`.



Published baseline:\
74243ceadd0b8a5eeed3b0e04fac0e7395e1aa0f



Stage 5.2A and 5.2B were successfully published, with 163/163 automated tests passing.

## 1. Actual live validation results

The updated Colab interface was tested using a newly enabled customer fixture.



Customer: C-114



Non-official test question:



"Can I return the items in order FC-24116 under the standard return policy?"



Capture next turn was enabled.

### Actual assistant answer

"I couldn't confirm the answer against the records. Please contact customer care."

### Actual diagnostics
```yaml
get_order_details: ok
search_policy: ok
get_policy_section: ok
get_order_details · invoked
get_order_details · recorded
search_policy · invoked
search_policy · recorded
get_policy_section · invoked
get_policy_section · recorded
grounding · invalid_quote
answer · validation_rejected
LangSmith · accepted · 91bc990a-cbd4-40cc-867c-bc1fe66ec098
```

### Actual local evidence

Execution UUID:\
91bc990a-cbd4-40cc-867c-bc1fe66ec098



Active fixture: C-114



Tool sequence:

1. get_order_details
2. search_policy
3. get_policy_section

The database evidence contained two authorized projected rows from order FC-24116, captured before grouping.



Order facts:

- Order date: August 1, 2026.
- Delivered date: August 5, 2026.
- Status: delivered.
- Delivery method: white_glove.
- Delivery fee: $149.

Item 1:

- SKU: FH-ARM-130
- Wren armchair, moss velvet
- Category: sofas
- Quantity: 1
- Unit price: $649
- Clearance: false
- Made to order: false

Item 2:

- SKU: FH-LGT-805
- Dune table lamp
- Category: lighting
- Quantity: 1
- Unit price: $89
- Clearance: false
- Made to order: false

Actual semantic retrieval ranking:

| Rank | Section | Similarity |
| ---- | ------- | ---------- |
| 1    |         |            |

## Continuation of Stage 5.2C instructions

### Actual semantic retrieval ranking

| Rank | Section | Similarity |
| --- | --- | --- |
| 1 | 5.2 | 0.483418451605795 |
| 2 | 5.1 | 0.477632728339168 |
| 3 | 5.5 | 0.447720828154077 |
| 4 | 5.3 | 0.44443373543496 |
| 5 | 5.4 | 0.439081014210528 |

Direct section lookup returned Section 1.3, How we count days.

The local evidence included complete retrieved chunk contents, section identifiers, titles, source metadata, retrieval ranks and similarity scores.

No calculation tool was invoked.

### Additional user-confirmed live checks

- Capture next turn was automatically unchecked after submission.
- The corresponding trace was found in the EU LangSmith dashboard.
- The execution UUID matched the local evidence and diagnostics.
- Detailed evidence contents were absent from the inspected LangSmith Inputs and Outputs.
- Reset Conversation cleared conversation history, diagnostics and local evidence.

The local evidence mechanism passed the observed live checks.

The final support answer failed.

Do not classify this execution as an overall successful answer.

## 2. Expected answer

Based on the actual retrieved records and policy:

- Both items have a standard 30-day return window under Section 5.1.
- Section 1.3 establishes the applicable calendar-day counting convention.
- Both items were delivered on August 5, 2026.
- The return deadline was September 4, 2026.
- As of February 15, 2027, the standard change-of-mind return window has expired for both items.

The answer should communicate this clearly and cite the relevant retrieved policy sections.

Do not hardcode these facts into the application.

## 3. Investigate the grounding failure

Inspect the existing agent, grounding validator, structured response schema, policy evidence handling and return-window logic.

Determine why a response can be rejected with invalid_quote even when the required policy sections and order records were successfully retrieved.

Investigate:

- Exact quotation validation.
- Whitespace and PDF line-break normalization.
- Policy table row formatting.
- Section-to-quotation association.
- Multiple policy citations.
- Multiple order items and product categories.
- Interaction between quote validation and deterministic return-window verification.
- Whether the model can recover from a correctable citation-validation failure.

Reproduce the observed failure class using controlled offline fixtures.

The actual rejected model draft and invalid quotation were not captured during the live execution.

Do not claim that the exact live root cause has been established unless supported by evidence.

Clearly distinguish confirmed causes from plausible explanations.

### Incorporate the two findings already confirmed during your initial investigation

1. The deterministic return-window evaluator currently requires exactly one matching item. This prevents it from evaluating the complete FC-24116 order, which contains two items.
2. The invalid_quote diagnostic confirms that a proposed citation failed exact validation against the retrieved passage. The precise mismatch remains unknown.

Treat these as separate findings. Do not assume that the single-item limitation directly caused the invalid_quote rejection.

## 4. Implement a targeted, general correction

Correct the confirmed failure mechanisms without weakening grounding or customer isolation.

Requirements:

- Preserve evidence-based answers.
- Preserve strict rejection of fabricated or unsupported quotations.
- Preserve section-to-evidence association.
- Support legitimate formatting differences only when textual equivalence can be established safely.
- Handle multiple retrieved sections and multiple order items.
- Preserve deterministic date calculations.
- Preserve policy citations in the final answer.
- If appropriate, implement a bounded evidence-based correction or retry for recoverable validation errors.
- Preserve safe refusal when evidence remains insufficient.
- Avoid unnecessary model calls and unbounded retries.

### Multi-item return-window evaluation

Extend the deterministic evaluator to support multiple relevant items rather than requiring exactly one.

Evaluate each relevant item independently using its verified order facts and applicable retrieved policy.

Account for:

- Different product categories.
- Different return windows.
- Clearance and made-to-order exclusions.
- Different eligibility outcomes within the same order.
- Missing or ambiguous information.
- Special policy exceptions that cannot safely be evaluated using the standard return-window logic.

Do not assume that all items in an order share the same return eligibility.

Do not present a timing-only evaluation as complete return eligibility when other applicable conditions remain unverified.

Do not implement blanket acceptance of paraphrases as exact quotations.

Do not bypass validation merely because retrieval succeeded.

Do not hardcode FC-24116, C-114, official test answers or customer-specific policy outcomes.

Keep the correction as small as reasonably possible.

## 5. Preserve existing functionality

Do not change:

- The supplied policy or database records.
- The fixed exercise date.
- Application-controlled customer identity.
- Read-only database permissions.
- Customer-note exclusion.
- Existing LangSmith privacy controls.
- Local evidence capture behavior.
- Evidence clearing and session isolation.
- Model selection unless separately justified and approved.

Ensure that any additional recovery calls are represented accurately in local evidence and sanitized diagnostics.

Do not expose rejected model drafts, credentials or sensitive data through LangSmith.

## 6. Automated validation

Preserve and rerun all 163 existing automated tests.

Add regression tests covering:

- The observed invalid_quote failure class.
- Valid quotations containing PDF line breaks.
- Safe whitespace normalization.
- Policy table quotations.
- Incorrect or fabricated quotations remaining rejected.
- Incorrect section-to-quotation associations remaining rejected.
- Multiple policy sections in one answer.
- Multiple products in one order.
- Orders containing items with different return windows.
- Orders containing both eligible and ineligible items.
- Clearance and made-to-order exclusions.
- Special return-policy exceptions.
- Correct expired return-window reasoning using retrieved policy and order facts.
- Safe behavior when recovery fails.
- Bounded retry behavior, if implemented.
- Unchanged customer isolation.
- Unchanged local evidence and LangSmith privacy controls.

Use offline fixtures and mocked services.

Do not perform live OpenAI, Supabase or LangSmith requests.

## 7. Documentation

Create:

EX8/stage_5_2_c_validation.md

Document:

- The actual live answer and diagnostics.
- The actual retrieved order facts and policy evidence.
- The matching execution UUID.
- The successful local evidence checks.
- The failed final answer.
- The investigation findings and their certainty.
- The implemented correction.
- Automated regression results.
- Remaining limitations.
- The required focused live retest.

Update README.md and stage_5_2_test_plan.md as appropriate.

Save the complete original prompt and this continuation together in:

EX8/prompts/18_live_evidence_validation_and_grounding_correction.md

Preserve the official test register.

All T1–T15 scenarios must remain Not Run.

## 8. Publication restrictions

Do not stage, commit or push before explicit approval.

If Python source modules are modified, propose the existing two-step immutable publication workflow:

1. Publish the corrected source modules and regression tests.
2. Update and publish the notebook with the new immutable source commit and verified SHA-256 fingerprints.

Preserve unrelated untracked files.

## Final report

Provide:

- Confirmed findings and unresolved hypotheses.
- Root cause reproduction results.
- Exact implementation changes.
- Security implications.
- Existing and new automated test results.
- Files modified and created.
- Proposed publication sequence.
- Remaining limitations.
- Final Git status.

Stop for review and approval.

Do not execute official T1–T15 or begin Stage 5.3.
