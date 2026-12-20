# Exercise 8 – Stage 4.3: Colab Integration and Interactive Support Interface

Continue Exercise 8 on branch `exercise-8`.

Stage 4.2 has been published and verified at commit:
`c9a5baa76ae4be23d3841e209148e69a59703ddf`

Your task is to integrate the existing validated LangGraph agent into the runnable Google Colab support notebook and build a clean, interactive customer-support testing interface.

Do not redesign or reimplement the agent.

## 1. Review the existing implementation

Inspect:

- `EX8/Ferncastle_Support.ipynb`
- `EX8/src/config.py`
- `EX8/src/policy_tools.py`
- `EX8/src/order_tools.py`
- `EX8/src/calculation_tools.py`
- `EX8/src/agent.py`
- `EX8/src/agent_tools.py`
- `EX8/src/grounding.py`
- `EX8/src/conversation_context.py`
- `EX8/README.md`
- Existing automated tests and Stage 4.1 validation report.

Preserve the validated components and their existing interfaces.

## 2. Extend the existing support notebook

Modify `EX8/Ferncastle_Support.ipynb`. Do not create a separate agent notebook.

Preserve the seven validated Stage 4.1 checks, but organize the notebook into understandable sections:

1. Introduction and setup.
2. Install pinned dependencies.
3. Securely load and verify source modules.
4. Configure secrets and validate read-only access.
5. Validate existing policy and order tools.
6. Initialize the LangGraph support agent.
7. Interactive support interface.
8. Initial live validation.
9. Reset and troubleshooting instructions.

Ensure the notebook is fully runnable from its GitHub Colab link in a fresh runtime.

## 3. Dependencies and verified source loading

Install compatible, explicitly pinned versions of:

- `psycopg[binary]`
- `langgraph`
- `langchain-openai`
- `langchain-core`
- `pydantic`

Preserve any required transitive packages.

Extend the existing SHA-256 source manifest to include all newly published Stage 4.2 modules.

Verify every source file before importing it.

Prefer a commit-pinned raw GitHub source URL corresponding to the published revision to avoid mixing incompatible notebook and module versions.

If a later commit changes the source modules, update the manifest explicitly and document the change.

Do not disable hash verification.

Ensure Colab runtime restarts or repeated cell execution cannot silently mix old and new module versions.

## 4. Secrets and database access

Use only:

- `OPENAI_API_KEY`
- `SUPABASE_READER_DSN`

Load secrets exclusively from Colab Secrets or environment variables.

Do not request or use `SUPABASE_ADMIN_DSN`.

Do not create tables, alter schemas, reseed data or refresh the policy index.

Keep PostgreSQL connections read-only and retain the existing role and TLS verification.

Never display secrets, connection strings or raw database errors.

Provide clear, sanitized PASS/FAIL messages for setup failures.

## 5. Application-controlled customer context

Create the agent using the validated `Conversation(customer_id)` interface.

For this academic testing notebook, provide a small documented selection of fictional fixture customers.

The selected identity must be assigned by the trusted notebook application code, never by a model-selected tool argument or natural-language instruction.

Explicitly state in the notebook that selecting a fictional customer is a testing mechanism, not real authentication.

When changing the selected customer:

- Discard the previous Conversation instance.
- Create a new customer-bound Conversation.
- Clear the visible chat history.
- Clear prior audit information.
- Do not retain contextual references or evidence across customers.

Never expose arbitrary database credentials, SQL execution or customer identity setters to the model.

## 6. Interactive interface

Build a clean, easy-to-use interface suitable for demonstrating the assignment in Google Colab.

Prefer a lightweight interface compatible with Colab, such as Gradio, if it can be implemented reliably without unnecessary dependencies.

The interface should include:

- A clear Ferncastle Home Support heading.
- Fictional customer selection.
- A chat area showing customer questions and assistant answers.
- A text input for new questions.
- A Send interaction.
- A Reset Conversation control.
- A clear indication of the active fictional customer.
- Readable multi-line answers and policy citations.
- A compact, optional diagnostic view showing only sanitized tool names and outcomes.

Keep visual styling professional, simple and consistent.

Do not display full customer records, secrets, hidden system prompts, raw LangChain messages or database connection information.

Ensure interface callbacks reuse the current Conversation instance for normal follow-ups and create a fresh instance after customer changes.

Do not claim that the notebook authenticates users.

## 7. Initial live validation workflow

Prepare a small, clearly labeled initial smoke-test section covering:

- A general policy question.
- A factual question about an authorized customer's orders.
- An order-specific policy question requiring both sources.
- A follow-up question referring to the previous order.
- A genuinely unsupported policy question.
- A request for an inaccessible order.
- A conversation reset followed by a new question.
- A switch between fictional customers.

These are preliminary functional checks, not the instructor's official T1–T15 evaluation.

Do not hardcode expected answers in the agent.

Make the tests easy to run individually and inspect.

Prefer manual or explicitly triggered live checks to avoid unnecessary paid model calls.

Do not automatically execute all smoke tests when the notebook is opened.

## 8. Accuracy and security

Preserve all Stage 4.2 controls:

- Application-bound customer identity.
- Strict tool schemas.
- Credential filtering.
- Customer isolation.
- Conversation context resolution.
- Current-turn evidence requirements.
- Verified factual rendering.
- Policy citation provenance.
- Execution budgets.
- Safe error handling.

Do not weaken these controls merely to make the interface more conversational.

Do not modify the existing agent logic during notebook integration without reporting the need for a separate correction.

## 9. Documentation and testing

Update `EX8/README.md` with:

- Notebook execution instructions.
- Required Colab Secrets.
- Dependency versions.
- Source verification method.
- Customer selection and reset behavior.
- Interface usage.
- Initial live validation procedure.
- Known limitations.

Save the complete prompt to:

`EX8/prompts/09_colab_integration.md`

Add or update appropriate offline notebook integration tests where practical.

Run all existing 87 automated tests and any new tests.

Validate notebook structure, Python syntax and Git whitespace.

Clearly distinguish offline results from live results.

Do not mark official T1–T15 scenarios as passed.

## 10. Scope and publication constraints

- Do not stage, commit or push changes yet.
- Do not perform live OpenAI or Supabase requests during implementation.
- Do not modify the original instructor PDF, seed SQL or CSV files.
- Do not modify `Ferncastle_Indexing.ipynb` or its migration.
- Do not modify the existing validated agent or tools unless absolutely necessary; report any blocker first.
- Do not implement LangSmith tracing yet.
- Do not begin the official T1–T15 evaluation.
- Do not modify unrelated files.

## 11. Completion report

Report:

1. Files created and modified.
2. Notebook sections and execution flow.
3. Dependency versions and hash verification.
4. Interface features and customer isolation behavior.
5. Offline test results.
6. Exact steps for opening and running the notebook in Colab.
7. Pending live validation.
8. Known limitations or blockers.
9. Final Git status.

Stop after completing the local implementation and offline validation.

Wait for explicit approval before committing or pushing anything.