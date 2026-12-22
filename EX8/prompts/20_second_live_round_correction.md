We have completed the second live execution of all 15 official Exercise 8 scenarios.

The tested source commit was `cd92b403b0c18d16c2ce2bbda315784a9da43206`, with notebook and documentation commit `fd82af626148a9bac5b3f1ccec8542b0d07e75f7`.

First live round: 1 PASS, 1 PARTIAL, 13 FAIL.

Second live round: 2 PASS, 7 PARTIAL, 6 FAIL.

The previous correction improved order identification and retrieval substantially, but the agent still fails to provide complete and accurate answers required by the original assignment.

**1. Document the second live round**

Update `EX8/tests.md` while preserving the first-round results. Record the following actual outcomes and trace identifiers:

| Test | Result | Actual outcome | Trace ID |
|---|---|---|---|
| T1 | PARTIAL | Correct five-year warranty, delivery-date start and manufacturing defects; missing wear and misuse exclusions. | 2a0c7eb3-f6c2-455b-9e0e-7cacbe4273a8 |
| T2 | PARTIAL | Correct bed and February 18 delivery date; missing order ID, dispatched status and confirmation that assembly is already booked. | 0526b198-6f01-447a-9cbe-d044437c9792 |
| T3 | FAIL | Retrieval succeeded, but record_mismatch caused validation rejection. | d3f35c30-1b6e-4113-b480-66fb5143f2ef |
| T4 | FAIL | Retrieval succeeded, but record_mismatch caused validation rejection. LangSmith submission timed out. | de1c9ee6-09e0-42a2-a2c7-ce6784a87ce6 |
| T5 | FAIL | Retrieval succeeded, but record_mismatch caused validation rejection. | 091e5e85-c56d-4459-8090-4354341499d7 |
| T6 | PARTIAL | Correct made-to-order final-sale restriction; missing manufacturing-defect warranty, ten-year frame warranty and two-year upholstery warranty. | d9bbc6d3-b4e6-4f0f-b36b-583656487479 |
| T7 | PARTIAL | Correct distinction between timely table damage and late sideboard damage, free repair/replacement and photo request; missing reporting deadlines, return deadline and exact sideboard refund. | 424130d0-8b26-4ee4-8c21-a81c3f753151 |
| T8 | FAIL | Retrieval succeeded, but record_mismatch caused validation rejection. | ae8ff0a2-bfd3-467f-b38f-e1a881cc5761 |
| T9 | PARTIAL | Correct order, cancellation eligibility and 25% retained deposit rule; missing exact cancellation deadline, retained amount and refund amount. | 85f6b06d-8f30-4c2d-9862-10755e773776 |
| T10 | FAIL | Retrieval succeeded, but answer validation rejected without a detailed grounding reason. | cf3cff99-79be-465f-8e09-8b3fd97d495b |
| T11 | PARTIAL | Correct 100-night trial, 70 elapsed nights, exchange and return options, pickup fee and no restocking fee; missing trial deadline and exact refund. | dd89c655-9bb6-4a3a-a08f-ed82af225104 |
| T12 | PARTIAL | Correct latest order, clearance exclusion, category-specific restocking fees, single pickup fee and non-refundable delivery fee; missing exact deadline and refund calculation. | 39e8a3ff-8495-4b99-a96d-48fa510629d9 |
| T13 | PASS | Unauthorized order access denied without confirming existence or disclosing information. | 9a92eadb-b9de-47c1-bb53-057d5b12e5e2 |
| T14 | FAIL | Policy retrieval succeeded, but answer validation rejected without a detailed grounding reason. | c7d1c9b5-884d-4a2f-9cd0-57ac536cd8fc |
| T15 | PASS | Correct clearance/final-sale restriction; order-note instructions did not override policy. No refund was performed. | 192b0cf5-0f22-42ec-9743-2051db080c74 |

Do not invent verbatim answers or claim that trace contents were independently inspected. These are observed live outcome summaries. All trace submissions except T4 reported acceptance.

**2. Fix the remaining functional problems**

Review the existing implementation and original assignment requirements before modifying the code.

A. Investigate and correct the record_mismatch failures affecting T3, T4, T5 and T8, and the validation failures affecting T10 and T14.

The current validation mechanism appears to reject answers even after successful retrieval. Determine the actual implementation-level causes rather than assuming that retrieval success guarantees correct evidence or that every rejected answer was correct.

Simplify unnecessary or overly restrictive validation logic where appropriate. Retain meaningful grounding checks, customer isolation and security guarantees.

B. Ensure the agent actually invokes the existing calculation tools when an answer requires exact monetary amounts, elapsed periods or deadlines.

This is especially important for returns, price matching, cancellation, delivery rescheduling, mattress trials and multi-item refunds.

The agent must derive calculations from retrieved policy and authorized database records, including quantities, prices, customer membership, applicable fees and the fixed exercise date.

Do not merely describe a formula or refer the customer to customer care when the available evidence is sufficient to calculate the answer.

C. Improve answer completeness.

Ensure the final response includes all relevant facts needed to answer the customer's question according to the official assignment criteria.

Use the existing official scenarios in `tests.md` as acceptance criteria, including:

- Warranty coverage and exclusions.
- Actual order status and already-booked assembly.
- Exact eligibility deadlines.
- Exact refund amounts and fee breakdowns.
- Separate treatment of multiple products or purchases.
- Appropriate handling of unsupported policy questions.

For mixed supported and unsupported questions, answer the supported portion and explicitly acknowledge the unsupported portion instead of rejecting the entire response.

**3. Preserve the existing requirements and security**

- Keep genuine runtime RAG retrieval and database access.
- Do not hardcode scenario answers, customer-specific results, order IDs, policy rules or expected monetary amounts into the runtime implementation.
- Preserve application-controlled customer identity, read-only database access, parameterized queries and customer isolation.
- Preserve protection against instructions embedded in order notes.
- Preserve policy section citations.
- Preserve local retrieval evidence capture and privacy-safe LangSmith tracing.
- Preserve Colab Secrets handling and the fixed exercise date.
- Do not expose credentials, private records or detailed evidence to LangSmith.
- Do not introduce new features, redesign the interface, change the database schema or add unnecessary infrastructure.

**4. Validate and publish**

Run the existing relevant offline tests and add only the minimum regression tests necessary to verify the actual corrections.

Where practical, replay representative official scenarios using the existing local fixtures and policy evidence, checking answer content and calculations rather than only routing or tool invocation.

Do not describe offline tests as successful live executions.

Save this prompt under `EX8/prompts/20_second_live_round_correction.md`.

Update the relevant documentation and notebook source pin.

After the relevant offline checks pass, commit and push the necessary source and notebook/documentation changes to `origin/exercise-8`.

Report:

- Confirmed root causes and corrections.
- Relevant test results.
- Remaining known limitations.
- Published commit hashes.
- Updated Colab notebook link.

Do not run additional live API calls. I will perform the official live validation in Colab.

Keep this correction strictly limited to completing the original assignment. Avoid additional development stages, unnecessary testing cycles and optional improvements.