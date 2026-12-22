# EX8 – Complete Mandatory T12 Retrieval Evidence

The original T12 retrieval evidence from the second official live testing round has been recovered.

Repository: `amitbe6120/chatbot`

Branch: `exercise-8`

Project directory: `EX8/`

Latest documentation commit:

`e5f424812fad7ae96c8f6dbc08685439feb2efb3`

The attached file, `turn.docx`, contains the original captured retrieval payload from T12.

The evidence includes:

- Customer fixture: C-111.
- Turn ID: `39e8a3ff-8495-4b99-a96d-48fa510629d9`.
- Matching accepted LangSmith trace identifier.
- Actual retrieved policy chunks, including complete text, section IDs, ranks and similarity scores where applicable.
- Actual database rows returned by `get_my_orders`.
- Actual order-item rows returned by `get_order_details`.
- Customer profile rows returned by `get_customer_profile`.

## Required tasks

1. Extract and validate the original retrieval payload from the attached document.
2. Confirm that the turn ID matches the existing T12 second-round response and trace identifier in `EX8/tests.md`.
3. Preserve the original document under `EX8/evidence/T12_round2_retrieval.docx`.
4. Save the extracted payload as a readable, formatted JSON file under `EX8/evidence/T12_round2_retrieval.json`, without changing any values or removing repeated retrieval results.
5. Create readable visual evidence from the original document or payload for the lecturer, clearly identifying it as a rendering of the recovered original capture, not a new live screenshot.
6. Verify that the evidence contains actual policy chunk content and database row values, rather than only tool invocation metadata.
7. Review all evidence files for accidental credential exposure before committing.
8. Update the T12 evidence section in `tests.md` with direct links to the recovered evidence.
9. Update `README.md` to reflect the recovery of the original T12 retrieval evidence.
10. Remove outdated statements claiming that the T12 retrieval payload is missing. Distinguish recovered payload evidence from independently verified LangSmith dashboard evidence.
11. Preserve all previous test answers, diagnostics and acceptance assessments.
12. Save this prompt under the next available sequential filename in `EX8/prompts/`.

## Acceptance results

Do not change the official test results merely because the missing retrieval evidence has been recovered.

The final strict assessment remains:

- PASS: 1
- PARTIAL: 8
- FAIL: 6

T12 remains PARTIAL because its original response omitted the exact deadline and refund amount.

The recovered evidence demonstrates actual retrieval, not full answer correctness.

## Scope restrictions

This is a documentation-only task.

Do not modify source code, notebooks, runtime prompts, agent logic or database configuration.

Do not execute additional tests or make live API calls.

Do not fabricate screenshots, trace contents, retrieved records or execution results.

## Finalization

Run `git diff --check`, review the intended documentation changes, commit and push to `origin/exercise-8`.

Suggested commit message:

`Complete mandatory T12 retrieval evidence for EX8 submission`

Return a concise final report containing:

- Evidence files added.
- Confirmation of the matching T12 turn ID.
- Confirmation that actual retrieved chunks and database rows are documented.
- README and tests.md updates.
- Final test results.
- Any remaining submission requirements.
- Final commit hash and successful push.
- Final GitHub and Google Colab submission links.

Clearly distinguish between verified evidence, remaining accessibility checks and unmet functional acceptance criteria.
