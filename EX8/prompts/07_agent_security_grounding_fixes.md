# Exercise 8 – Stage 4.2 Security and Grounding Corrections

Your recommendation is approved. Correct both identified issues before publication.

Continue working on the existing uncommitted Stage 4.2 implementation on branch `exercise-8`.

## 1. Correct insufficient order-specific grounding

The current implementation incorrectly accepts order-specific factual claims after retrieving only the customer profile.

Strengthen the grounding mechanism to distinguish between:

- Customer profile evidence.
- Order summary evidence.
- Order detail and line-item evidence.
- Policy evidence.
- Calculation evidence.

Requirements:

- Customer profile retrieval alone must never authorize claims about order status, shipment, delivery dates, purchased products, payments or order-specific eligibility.
- Require successful and relevant order retrieval before accepting order-specific factual claims.
- Require detailed order and line-item evidence when the answer depends on purchased products, quantities, prices, clearance status, made-to-order status or assembly fees.
- Require both relevant policy and order evidence for order-specific policy decisions.
- Failed, empty, unauthorized or unrelated order retrieval must not count as valid evidence.
- Where a question identifies a particular order, ensure that the evidence corresponds to that order.
- Do not accept invented order facts merely because an order tool was called successfully.
- Preserve NULL values and never infer missing shipment or delivery dates.
- If sufficient evidence is unavailable, retrieve the necessary information within the existing execution budget or return a safe, transparent response.
- Do not require order retrieval for legitimate profile-only or general policy questions.

Avoid hardcoding official scenario answers or relying exclusively on exact question wording.

Document the distinction between evidence availability, factual consistency and semantic interpretation.

## 2. Correct incomplete credential filtering

Strengthen sensitive credential detection consistently across:

- User input before any model request.
- Policy search queries before any embedding request.
- Model responses before customer-facing output.
- Audit records and error handling.

Prefer a centralized, reusable filtering mechanism.

Requirements:

- Detect supported API key formats, including synthetic key-shaped values containing multiple hyphens and underscores.
- Detect database connection strings containing embedded credentials.
- Cover relevant bearer-token and secret formats.
- Where practical, prevent accidental exposure of configured secret values without passing them to the model or logging them.
- Ensure sensitive input cannot reach the model or embedding service.
- Never include the detected secret in rejection messages, logs, audit records or exceptions.
- Preserve legitimate order IDs, customer IDs, product identifiers, dates and ordinary support questions.
- Preserve the existing restrictions against sending private customer and order information to the embedding service.
- Use synthetic credentials exclusively in tests.
- Do not claim that pattern-based detection can identify every possible secret.

## 3. Add regression tests

Add meaningful automated tests covering at least:

### Order grounding

- The exact reproduced failure: "Where is my order?" followed only by customer profile retrieval.
- Equivalent questions with different wording.
- Order status claims without order retrieval.
- Successful and relevant order retrieval.
- Successful retrieval followed by an invented status or date.
- Retrieval of an unrelated order.
- Empty or failed order retrieval.
- Unauthorized and nonexistent orders.
- Line-item claims supported only by order summaries.
- Missing policy evidence for order-specific policy decisions.
- Legitimate profile-only questions.
- Legitimate general policy questions.

### Credential filtering

- Synthetic API keys containing multiple hyphens.
- Synthetic project-style API keys.
- Synthetic credentials containing underscores.
- Synthetic database connection strings with passwords.
- Synthetic bearer tokens.
- Credentials embedded within ordinary user questions.
- Credentials generated in model-selected policy search queries.
- Credentials appearing in simulated model responses.
- Verification that blocked credentials never reach mocked model or embedding services.
- Verification that blocked credentials never appear in logs or audit records.
- Legitimate order IDs, customer IDs, SKUs and normal support questions remain usable.

Tests must exercise the relevant execution paths, not merely test isolated regular expressions.

## 4. Documentation

Update EX8/README.md to document:

- The two issues identified during final review.
- Their root causes.
- The implemented corrections.
- The additional regression tests.
- The remaining limitations of grounding and credential filtering.
- Updated offline validation results.

Save this complete correction prompt as:

`EX8/prompts/07_agent_security_grounding_fixes.md`

## 5. Final validation

Rerun:

- All 15 Stage 4.1 automated tool tests.
- All existing 19 Stage 4.2 agent tests.
- All new regression tests.
- Python syntax validation.
- Dependency compatibility checks.
- Git diff and whitespace checks.

Report:

1. Root cause of each issue.
2. Exact implementation changes.
3. Files created and modified.
4. Regression test cases and outcomes.
5. Total number of tests passed and failed.
6. Evidence that sensitive values cannot reach mocked external services through the tested paths.
7. Remaining limitations.
8. Final Git status.

## Constraints

- Do not stage, commit or push anything yet.
- Do not perform live OpenAI or Supabase requests.
- Preserve the validated Stage 4.1 tools and their interfaces.
- Do not modify either existing notebook.
- Do not modify instructor files, database records or the policy index.
- Do not expose credentials.
- Do not modify unrelated files.
- Keep all official T1–T15 scenarios as Not Run.
- Do not begin Stage 4.3 or implement LangSmith tracing.

If correcting either issue requires changing the validated Stage 4.1 implementation, stop and explain why before making that change.

Stop after the corrections, documentation and offline validation. Wait for explicit approval before publication.