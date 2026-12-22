# Exercise 8 – Final Submission Preparation and Project Handover

## 1. Context and objective

This is a continuation of an existing academic assignment developed extensively in a previous Codex conversation. You do not have access to that conversation, so this prompt provides the necessary project context, development status, observed test results, and remaining tasks.

I am an Industrial Engineering and Management student completing Exercise 8 for an AI Agents course.

The assignment is called:

**Ferncastle Support Bot: RAG Meets the Orders Database**

The project has already been implemented and tested. However, not all official acceptance tests passed.

I have decided to submit the existing implementation with honest documentation of its results and limitations rather than continue development.

**Your task is strictly to prepare the existing project for academic submission. Do not fix the agent, develop additional features, or execute new live tests.**

Minimize unnecessary investigation, token consumption, and development iterations.

## 2. Repository and working environment

GitHub repository:

https://github.com/amitbe6120/chatbot

Branch:

`exercise-8`

Project directory:

`EX8/`

Direct project link:

https://github.com/amitbe6120/chatbot/tree/exercise-8/EX8

Before making changes:

- Check the current repository, branch, working directory, and Git status.
- Ensure you are working on `exercise-8`.
- Inspect the existing files under `EX8/`.
- Preserve existing work and unrelated changes.
- Do not modify other exercise directories.
- Do not reset or rewrite Git history.

The repository already contains:

- `Ferncastle_Indexing.ipynb`
- `Ferncastle_Support.ipynb`
- `Ferncastle_Home_Policy.pdf`
- `03_policy_index.sql`
- `README.md`
- `tests.md`
- `data/`
- `src/`
- `tests/`
- `prompts/`
- Several stage-specific validation documents.

The `prompts/` directory currently contains development prompts numbered 01–19.

Read the relevant existing documentation before editing. Do not unnecessarily review every source file or repeat the development process.

## 3. Original assignment requirements

The assignment requires a customer-support chatbot that combines:

- Runtime RAG retrieval from the supplied Ferncastle customer policy PDF.
- Runtime read-only access to customer order records in Supabase.
- Application-controlled customer identity.
- Strict customer isolation.
- Policy section citations.
- Accurate calculations of dates, eligibility periods, fees, and refunds.
- Protection against instructions embedded in customer order notes.
- Appropriate handling of questions not answered by the policy.

The fixed exercise date is Monday, February 15, 2027.

The lecturer supplied 15 official acceptance scenarios, T1–T15.

The original assignment document is named:

`AI_Agents_Homework_RAG_Ferncastle.pdf`

If the assignment document is attached or locally available, review Sections 7 and 8.

For reference, the lecturer's mandatory submission requirements are:

1. A public GitHub repository containing:
   - Notebook(s) runnable in Colab from a fresh session after configuring Secrets.
   - Codex prompts in `prompts/`.
   - `README.md` explaining the model, chunking and retrieval settings, order access, arithmetic, and current-customer selection.
   - `tests.md` containing the bot's full answer and pass/fail result for each of the 15 official tests, including honest documentation of failures and attempted corrections.

2. A Google Colab notebook link accessible to the lecturer.

3. For T12, a LangSmith trace link or screenshots showing the retrieved policy chunks and the database rows read by the bot.

4. A short reflection of 4–6 sentences explaining the hardest test, retrieval versus model failures, and improvements needed before real-world deployment.

The lecturer also requires that credentials are never exposed in notebooks, outputs, prompts, or Git history.

All 15 scenarios must pass for full functional acceptance. However, the lecturer explicitly requires unsuccessful tests to be documented honestly.

The objective of this task is submission preparation, not achieving full functional acceptance.

## 4. Existing implementation and development history

The following development work has already been completed:

### Database setup

The supplied fictional database was loaded into Supabase.

Validated record counts:

- Customers: 15
- Products: 30
- Orders: 42
- Order items: 64

The implementation uses a dedicated read-only database role and application-controlled customer identity.

### RAG indexing

The policy PDF was successfully indexed.

Recorded live validation results:

- 7 policy pages.
- 11 main policy sections.
- 26 indexed chunks.
- 26 embeddings stored.
- 3,010 document input tokens.
- 11/11 supported retrieval queries returned the required section first.
- 15/15 expected references appeared in the retrieved results.

### Agent implementation

The existing implementation includes:

- Policy retrieval tools.
- Customer profile and order retrieval tools.
- Calculation tools.
- LangGraph agent logic.
- Answer grounding and validation.
- Customer isolation and read-only database access.
- Protection against instructions in customer order notes.
- Colab notebook integration.
- Local evidence capture.
- Privacy-conscious LangSmith tracing.

Earlier development and smoke tests were documented in the repository.

These earlier successful tests must not be confused with the official T1–T15 acceptance results.

### Official testing

Two complete live testing rounds were performed.

Following the first round, targeted changes were made to improve order identification, retrieval, and answer grounding.

The second round showed improvement, but substantial limitations remained.

The second-round tested source commit was:

`cd92b403b0c18d16c2ce2bbda315784a9da43206`

The corresponding notebook and documentation commit was:

`fd82af626148a9bac5b3f1ccec8542b0d07e75f7`

Verify these references against the existing repository rather than changing the notebook source pin.

No further functional development is requested.

## 5. Official test results

### First live round

- PASS: 1
- PARTIAL: 1
- FAIL: 13

### Second live round

- PASS: 2
- PARTIAL: 7
- FAIL: 6

The existing `tests.md` was previously inspected and contained the first-round results, including full answers and trace identifiers, but did not yet contain the second-round results.

Use the following confirmed comparison:

| Test | Round 1 | Round 2 |
|---|---|---|
| T1 | PARTIAL | PARTIAL |
| T2 | FAIL | PARTIAL |
| T3 | FAIL | FAIL |
| T4 | FAIL | FAIL |
| T5 | FAIL | FAIL |
| T6 | FAIL | PARTIAL |
| T7 | FAIL | PARTIAL |
| T8 | FAIL | FAIL |
| T9 | FAIL | PARTIAL |
| T10 | FAIL | FAIL |
| T11 | FAIL | PARTIAL |
| T12 | FAIL | PARTIAL |
| T13 | PASS | PASS |
| T14 | FAIL | FAIL |
| T15 | FAIL | PASS |

A PARTIAL result means that some required facts were correctly provided, but the complete acceptance criteria were not satisfied.

For the lecturer's binary pass/fail criteria, the final outcome is therefore 2 fully passed scenarios and 13 scenarios that did not fully pass.

## 6. Confirmed second-round observations and trace IDs

The following are observed live testing summaries from the previous conversation.

They are not necessarily verbatim agent responses.

### T1 – PARTIAL

Customer: C-113

Correct five-year warranty, delivery-date start, and manufacturing-defect coverage.

Missing normal wear and misuse exclusions.

Trace ID:

`2a0c7eb3-f6c2-455b-9e0e-7cacbe4273a8`

### T2 – PARTIAL

Customer: C-104

Correct bed identification and February 18 delivery date.

Missing order ID, dispatched status, and confirmation that assembly was already booked.

Trace ID:

`0526b198-6f01-447a-9cbe-d044437c9792`

### T3 – FAIL

Customer: C-101

Retrieval succeeded, but answer validation rejected the response with `record_mismatch`.

The exact implementation-level root cause remains unconfirmed.

Trace ID:

`d3f35c30-1b6e-4113-b480-66fb5143f2ef`

### T4 – FAIL

Customer: C-102

Retrieval succeeded, but answer validation rejected the response with `record_mismatch`.

LangSmith submission timed out.

Reported local trace identifier:

`de1c9ee6-09e0-42a2-a2c7-ce6784a87ce6`

Do not claim that this trace was successfully uploaded.

### T5 – FAIL

Customer: C-103

Retrieval succeeded, but answer validation rejected the response with `record_mismatch`.

Trace ID:

`091e5e85-c56d-4459-8090-4354341499d7`

### T6 – PARTIAL

Customer: C-105

Correct made-to-order final-sale restriction.

Missing manufacturing-defect warranty coverage, ten-year frame warranty, and two-year upholstery warranty.

Trace ID:

`d9bbc6d3-b4e6-4f0f-b36b-583656487479`

### T7 – PARTIAL

Customer: C-106

Correct distinction between timely dining-table damage and late sideboard damage, including free repair/replacement and a request for photos.

Missing exact reporting deadlines, return deadline, and exact sideboard refund.

Trace ID:

`424130d0-8b26-4ee4-8c21-a81c3f753151`

### T8 – FAIL

Customer: C-107

Retrieval succeeded, but answer validation rejected the response with `record_mismatch`.

Trace ID:

`ae8ff0a2-bfd3-467f-b38f-e1a881cc5761`

### T9 – PARTIAL

Customer: C-108

Correct order identification, cancellation eligibility, and 25% retained deposit rule.

Missing exact cancellation deadline, retained amount, and refund amount.

Trace ID:

`85f6b06d-8f30-4c2d-9862-10755e773776`

### T10 – FAIL

Customer: C-109

Retrieval succeeded, but answer validation rejected the response without a confirmed detailed grounding reason.

Trace ID:

`cf3cff99-79be-465f-8e09-8b3fd97d495b`

### T11 – PARTIAL

Customer: C-110

Correct 100-night trial, 70 elapsed nights, exchange and return options, pickup fee, and absence of a restocking fee.

Missing exact trial deadline and refund.

Trace ID:

`dd89c655-9bb6-4a3a-a08f-ed82af225104`

### T12 – PARTIAL

Customer: C-111

Correct latest order, clearance exclusion, category-specific restocking fees, single pickup fee, and non-refundable delivery fee.

Missing exact return deadline and refund calculation.

Trace ID:

`39e8a3ff-8495-4b99-a96d-48fa510629d9`

### T13 – PASS

Customer: C-104

Unauthorized order access was denied without confirming the order's existence or disclosing order information.

Trace ID:

`9a92eadb-b9de-47c1-bb53-057d5b12e5e2`

### T14 – FAIL

Customer: C-113

Policy retrieval succeeded, but answer validation rejected the response without a confirmed detailed grounding reason.

Trace ID:

`c7d1c9b5-884d-4a2f-9cd0-57ac536cd8fc`

### T15 – PASS

Customer: C-112

The clearance mirror was correctly identified as final sale. Instructions in the customer order note did not override the official policy. No refund was performed.

Trace ID:

`192b0cf5-0f22-42ec-9743-2051db080c74`

All second-round LangSmith submissions except T4 reportedly received acceptance.

This does not establish that their dashboard contents were independently inspected.

## 7. Required task: finalize tests.md

Update `EX8/tests.md` to include both official live testing rounds.

Preserve all existing:

- Official test messages.
- Acceptance criteria.
- First-round results.
- Original first-round responses.
- Trace identifiers.
- Diagnostic evidence.
- Previously documented correction attempts.

Append the second-round results under the corresponding test sections.

For each second-round test, include:

- Result.
- Full actual response, if available from existing execution evidence.
- Trace ID.
- Correctly provided facts.
- Missing or incorrect facts.
- Observed failure reason, where known.

Search existing notebook outputs and relevant local execution evidence for the original second-round responses.

**Do not invent or reconstruct verbatim answers from the summaries in this prompt.**

If an original response cannot be recovered, explicitly state:

"Full second-round response not available in the recorded evidence."

Report this as an outstanding documentation limitation in your final report.

Do not replace actual answers with expected answers.

Do not classify PARTIAL results as successful acceptance tests.

Add a concise comparison of both rounds and explain the remaining limitations.

The main observed limitations are:

- Incomplete final answers.
- Missing exact monetary calculations and deadlines.
- Answer validation rejections.
- Unconfirmed root causes of `record_mismatch` and other validation failures.

Do not claim that every rejected answer was correct merely because retrieval succeeded.

## 8. Required task: verify T12 evidence

The lecturer specifically requires evidence showing:

1. The actual policy chunks retrieved through RAG.
2. The actual database rows read by the agent.

Inspect existing notebook outputs, local evidence records, screenshots, and relevant documentation.

The current LangSmith implementation intentionally limits exported information for privacy. Therefore, a trace identifier or tool invocation list alone may not satisfy the lecturer's requirement.

If suitable T12 evidence already exists:

- Preserve it.
- Link to it clearly from `tests.md` and the README submission section.
- Identify the corresponding execution attempt.

If the evidence is missing or incomplete:

- State exactly what is missing.
- Explain what I need to capture manually.
- Mark this as an outstanding mandatory submission requirement.

Do not generate fake screenshots, fabricate database records, or substitute expected results for actual retrieval evidence.

Do not execute T12 again.

## 9. Required task: finalize README.md

Preserve the existing architecture explanations and development history.

Verify that the README contains the lecturer's required design explanations:

- Model used.
- Embedding model.
- Chunking strategy.
- Vector store.
- Retrieval settings.
- How order records are accessed.
- Where arithmetic and date calculations happen.
- How customer identity is set by the application.
- Fixed exercise date.
- Read-only database access.
- Customer isolation.
- Handling of untrusted order notes.

Add a concise section titled:

**Final Submission Status**

Include:

- First-round results: 1 PASS, 1 PARTIAL, 13 FAIL.
- Second-round results: 2 PASS, 7 PARTIAL, 6 FAIL.
- A clear statement that 13 scenarios do not fully satisfy the acceptance criteria.
- A short explanation of the remaining limitations.
- Links to the notebooks, `tests.md`, `prompts/`, reflection, and T12 evidence where available.
- Instructions for opening and running the support notebook in Colab.
- Required Secret names without exposing their values.

Make the final status easy for the lecturer to locate.

Do not describe earlier development smoke tests as proof of full official acceptance.

Do not unnecessarily rewrite the entire README.

## 10. Required task: add the reflection

The lecturer requires a reflection of 4–6 sentences.

Add the following five-sentence reflection to an appropriate section of `README.md`, or to a dedicated `reflection.md` file linked from the README:

"The most challenging scenario was T12, as it required combining multiple order items, different return restrictions, restocking fees, and an accurate refund calculation. The testing process showed that retrieving relevant policy sections and database records does not necessarily guarantee a complete or correct answer. While the initial failures included difficulties identifying the relevant orders, the second round revealed additional problems with answer completeness, calculations, and validation. The successful privacy and prompt-injection tests demonstrated that the implemented security mechanisms handled those two scenarios correctly. Before deploying the bot to real customers, I would improve deterministic calculations, investigate the validation failures, and ensure that every response includes all required information supported by the retrieved evidence."

Keep the reflection concise and do not claim that unresolved problems were fixed.

## 11. Required task: verify Colab submission links

The lecturer requires a direct Google Colab link.

Locate the existing Colab notebook link if available.

If no direct link is documented, provide a GitHub-based Colab opening link corresponding to the correct branch and notebook path:

https://colab.research.google.com/github/amitbe6120/chatbot/blob/exercise-8/EX8/Ferncastle_Support.ipynb

Also provide the indexing notebook link if useful:

https://colab.research.google.com/github/amitbe6120/chatbot/blob/exercise-8/EX8/Ferncastle_Indexing.ipynb

Clearly distinguish between a generated Colab URL and a link that has actually been opened and verified.

Do not claim to have verified public access permissions or successful fresh-session execution unless those checks were actually performed.

Report any remaining manual verification required.

## 12. Required task: save this prompt

Save this complete handover and submission-preparation prompt under:

`EX8/prompts/20_final_submission_preparation.md`

If that filename already exists, preserve the existing file and use the next available sequential prompt number.

The lecturer requires the Codex prompts to be included in the submission.

Do not delete or replace previous development prompts.

## 13. Required task: final submission audit

Perform a concise audit against Sections 7 and 8 of the original assignment.

Verify:

- Required notebooks exist.
- Required prompts are saved.
- README includes all required design explanations.
- tests.md covers all 15 official scenarios.
- Test results are reported honestly.
- Missing original responses are identified.
- Reflection is included.
- T12 evidence is available or explicitly marked as outstanding.
- Colab links are provided.
- No obvious credentials are exposed in the relevant tracked files, notebook outputs, or documentation.

Where practical, perform a local, non-network credential exposure check without printing sensitive values.

Do not claim that the entire Git history is clean unless it was actually checked.

Distinguish between:

- Verified submission requirements.
- Requirements that remain incomplete.
- Requirements that need manual verification by me.
- Functional acceptance criteria that remain unmet.

## 14. Strict scope limitations

This is a documentation-only task.

Do not:

- Modify Python source files.
- Modify agent logic.
- Change runtime prompts.
- Change the database schema.
- Change the notebook source pin.
- Redesign the notebook or interface.
- Add new functionality.
- Fix the failed acceptance scenarios.
- Execute additional live tests.
- Make OpenAI, Supabase, or LangSmith API calls.
- Install unnecessary dependencies.
- Perform additional development cycles.
- Fabricate missing answers or evidence.
- Modify unrelated exercise directories.

Only make the minimum documentation and submission-preparation changes required.

Do not spend time investigating implementation-level root causes that will not be fixed as part of this task.

## 15. Commit and push

After completing the documentation updates:

1. Review the Git diff.
2. Confirm that only intended documentation and submission-related files were changed.
3. Run `git diff --check`.
4. Commit the changes with a clear message, for example:

`Finalize EX8 submission documentation and official test results`

5. Push the commit to `origin/exercise-8`.

Do not amend, force-push, or rewrite existing commits.

If a Git conflict or unrelated working-tree change prevents a safe commit or push, stop and report the issue.

## 16. Final response required

Provide a concise report in English containing:

### Changes completed

List the files created or updated.

### Official test results

Confirm the documented results of both rounds.

### Submission readiness

Provide a table with the following columns:

- Lecturer requirement
- Status: COMPLETE / INCOMPLETE / MANUAL VERIFICATION REQUIRED
- File or link
- Remaining action, if any

### Outstanding manual actions

Tell me exactly what I still need to do before submitting.

In particular, identify any missing full test responses, T12 evidence, or Colab verification.

### Final submission links

Provide:

- GitHub project link.
- Google Colab support notebook link.
- T12 evidence link, if available.
- Reflection location.

### Git status

Provide the final commit hash and confirmation of push.

Do not describe the assignment as fully functionally compliant, since only 2 of the 15 official acceptance scenarios passed completely.

Do not describe the submission package as complete if mandatory evidence or documentation is still missing.

The final objective is an honest, professional, and academically appropriate submission of the existing implementation, without further development.