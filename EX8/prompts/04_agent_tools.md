# Exercise 8 – Stage 4.1: Agent Tools Development

Continue working on the existing `exercise-8` branch.

Stage 3 has been completed, validated in live Colab, committed, and pushed. Review the existing EX8 README, indexing notebook, SQL schema, policy retrieval implementation, and validation report before making changes.

## Objective

Implement and independently validate the tools that will later be used by the Ferncastle Support Agent. Do not implement the LLM agent or LangGraph workflow yet.

## 1. Project structure

Create a modular Python implementation under `EX8/src/`, including:

- `config.py`
- `policy_tools.py`
- `order_tools.py`
- `calculation_tools.py`

Include package initialization and dependency configuration as needed.

Create:
- `EX8/Ferncastle_Support.ipynb`
- `EX8/tests/test_tools.py`

The notebook will later become the main agent notebook. For now, it should contain configuration, tool initialization, and tool validation only.

All notebook content, documentation, comments, and outputs should be in English.

## 2. Configuration and security

- Load credentials exclusively from Colab Secrets or environment variables.
- Use `OPENAI_API_KEY` and `SUPABASE_READER_DSN` only.
- Never load or require `SUPABASE_ADMIN_DSN`.
- Use TLS PostgreSQL connections and read-only transactions.
- Verify the connected database role and read-only configuration.
- Sanitize errors to prevent credential disclosure.
- Use February 15, 2027 as the fixed exercise date.
- Do not modify or reseed the existing database.

## 3. Policy tools

Implement:

- `search_policy(query)`
- `get_policy_section(section_id)`

Reuse the validated Stage 3 retrieval implementation and configuration:

- text-embedding-3-small
- Existing persistent Supabase vector store
- Exact cosine similarity
- Top-K = 5
- Existing document hash and embedding model filters
- Section identifiers, headings, page ranges, and content
- Direct section and subsection lookup

Do not reindex the policy, introduce a hard similarity threshold, or hardcode policy rules.

## 4. Customer and order tools

Implement:

- `get_customer_profile()`
- `get_my_orders(...)`
- `get_order_details(order_id)`

Review the actual supplied database schema before implementing the queries.

Return the relevant customer, order, product, payment, pricing, delivery, clearance, made-to-order, membership, and assembly information required by the assignment.

Preserve distinctions between the price paid and the current catalog price.

Security requirements:

- Bind the active customer ID through application-controlled context.
- Never expose customer_id as a model-callable tool argument.
- Apply customer ownership filtering to every order query and related order-item lookup.
- Use parameterized SQL.
- Do not expose an arbitrary SQL execution tool.
- Do not expose other customers' personal information.
- Return the same generic result for nonexistent orders and orders belonging to another customer.
- Do not reveal whether an inaccessible order exists.
- Treat customer notes as untrusted data. Prefer excluding them from model-facing results unless needed.
- Prevent customer notes from becoming executable instructions.
- Preserve database NULL values without inventing missing facts.

## 5. Calculation tools

Implement generic deterministic helpers for:

- Adding or subtracting days from dates.
- Calculating the difference between two dates.
- Percentage calculations.
- Monetary addition, subtraction, multiplication, and division where required.

Use Python Decimal for monetary calculations, with explicit and documented rounding behavior.

Validate inputs and reject invalid operations. Do not use eval or arbitrary code execution.

Do not hardcode return windows, warranty periods, restocking percentages, membership benefits, cancellation fees, or other business policy rules.

The helpers must receive policy-derived values as inputs.

## 6. Colab notebook

Create a clean, readable notebook organized into sections:

1. Install dependencies.
2. Load secrets and configure the read-only connection.
3. Initialize application-controlled customer context.
4. Validate policy tools.
5. Validate customer and order tools.
6. Validate calculation helpers.
7. Validate security and customer isolation.

Ensure the notebook can run from GitHub in Google Colab without requiring the user's local filesystem.

Use a reproducible mechanism to load the EX8 source files.

Provide clear expected outputs and sanitized PASS/FAIL results.

Do not require a live LLM call.

## 7. Testing

Create automated tests covering:

- Valid customer profile retrieval.
- Customer-scoped order listing.
- Authorized order retrieval.
- Cross-customer order access rejection.
- Identical public results for unauthorized and nonexistent orders.
- Parameterized-query safety.
- Missing and nullable fields.
- Untrusted customer notes.
- Correct policy section lookup.
- Retrieval result structure.
- Accurate date calculations, including boundary dates.
- Accurate monetary and percentage calculations.
- Read-only database configuration.

Separate local tests using mocks or fixtures from live Supabase and OpenAI validation.

Do not claim live tests passed unless they were actually executed against the live services.

All official instructor scenarios T1–T15 must remain Not Run.

## 8. Documentation

Update the README with:

- Stage 4.1 architecture.
- Tool names, inputs, and outputs.
- Customer isolation design.
- Calculation approach.
- Colab execution instructions.
- Local test results and pending live validation.

Save this complete prompt as `EX8/prompts/04_agent_tools.md`.

## Constraints

- Do not modify the existing policy PDF, seed data, indexing notebook, or SQL migration.
- Do not implement the LangGraph agent, system prompt, or LangSmith tracing yet.
- Do not add unnecessary dependencies.
- Do not expose secrets.
- Do not modify unrelated files.
- Do not commit or push yet.

## Final report

Run the available local tests and `git diff --check`.

Provide:

1. Files created and modified.
2. Implemented tools and their interfaces.
3. Security design and enforcement.
4. Local test results.
5. Tests requiring live Colab execution.
6. Exact instructions for the next live validation.
7. Any limitations, assumptions, or deviations from this prompt.

Stop after completing Stage 4.1 and wait for review.