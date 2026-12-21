# Exercise 8 — Stage 5.2B: Official Test Readiness Corrections

The Stage 5.2 test preparation and Option A (local Colab evidence panel) are approved.

Continue on branch `exercise-8`.

Published baseline:
669c303ee7f5be49089d2ac35317e85108a0a3de

Preserve the existing uncommitted Stage 5.2 documentation changes.

## Objective

Resolve the two blocking readiness gaps before official T1–T15 execution:

1. Limited customer fixture availability.
2. Missing actual retrieval and database evidence.

Do not execute official T1–T15 yet.

## 1. Expand application-controlled customer selection

Enable all 15 valid customers from the original instructor dataset, including C-101 through C-115.

Verify the actual customer IDs against the supplied data.

Requirements:

- Customer identity must remain application-controlled.
- The model must never choose or change the active customer.
- Do not accept arbitrary customer IDs through user messages.
- Switching customers must create a fresh conversation.
- Clear conversation history, active order references, diagnostics and local evidence when switching customers.
- Preserve reset behavior and customer isolation.
- Preserve the read-only database role.
- Clearly document that customer selection is an academic fixture mechanism, not production authentication.

## 2. Implement Option A — Local retrieval evidence panel

Add an explicitly opt-in local evidence panel to the existing Colab support interface.

Suggested label:
Retrieval evidence

Preserve the existing Last turn diagnostics and LangSmith integration.

Capture evidence from the actual current-turn tool execution, not from subsequent database queries or reconstructed expected records.

### Policy evidence

Capture and display, where applicable:

- Tool name.
- Actual retrieved section IDs.
- Section titles.
- Retrieved chunk text.
- Similarity scores and retrieval rank.
- Direct section lookups.
- Execution sequence.

### Database evidence

Capture the actual authorized projected rows returned by database queries before grouping or transformation.

Include relevant fields from:

- Customer profile queries.
- Order queries.
- Order item queries.
- Product information read by the order tools.

Exclude unnecessary personal information, customer notes, credentials, connection strings and raw SQL.

Never broaden a query merely to collect evidence.

### Calculation evidence

Where calculation tools are invoked, record:

- Operation.
- Operands.
- Actual result.

Do not invent intermediate calculations that were not performed.

### Execution association

Associate the evidence with:

- A unique turn execution UUID.
- The active application-bound customer.
- Actual tool invocation sequence.
- The corresponding LangSmith trace UUID when tracing is enabled.

Evidence must remain correctly associated even when LangSmith is disabled or unavailable.

## 3. Privacy and security

The evidence panel must:

- Be disabled by default and explicitly enabled by the user.
- Use only authorized fictional exercise records.
- Keep evidence local to the Colab session.
- Never transmit evidence contents to LangSmith.
- Never add evidence contents to model prompts or conversation history.
- Preserve existing credential filtering and HTML escaping.
- Never expose unauthorized customer records.
- Clear evidence on reset, customer switch and new turn.
- Prevent stale callbacks or retired sessions from displaying evidence.
- Avoid persistent storage and automatic notebook output exports.

Do not change the existing LangSmith telemetry privacy controls.

## 4. Preserve existing agent behavior

Do not change:

- The model or model settings.
- The policy indexing configuration.
- Policy rules or supplied records.
- The fixed exercise date.
- Existing grounding and conversation behavior.
- Customer-note exclusion.
- Read-only database permissions.

The evidence mechanism must be observational and must not influence the support answer.

If source modules require changes, preserve the immutable source publishing workflow and SHA-256 verification.

Do not hardcode official test answers, customer-specific policy outcomes, refund amounts or expected evidence into the agent.

## 5. Automated validation

Preserve and rerun all 148 existing automated tests.

Add regression tests covering:

- All 15 valid customer fixtures.
- Rejection of invalid customer IDs.
- Customer switching and session isolation.
- Evidence disabled by default.
- Actual policy retrieval capture.
- Actual database row capture before grouping.
- Calculation evidence accuracy.
- Multiple tool calls within one turn.
- Evidence and trace UUID association.
- Operation when LangSmith is unavailable.
- Evidence clearing on reset and customer switch.
- Unauthorized order access.
- Credential and customer-note exclusion.
- HTML escaping.
- No evidence transmission to LangSmith.
- Identical agent behavior with evidence enabled and disabled.

Use controlled offline fixtures and mocks.

Do not claim successful live evidence collection based on offline tests.

## 6. Documentation

Update the relevant documentation, including:

- EX8/README.md
- EX8/stage_5_2_test_plan.md

Preserve the complete official test register in EX8/tests.md.

Save this complete prompt as:

EX8/prompts/17_official_test_readiness_corrections.md

Explain how the local evidence panel satisfies the instructor's screenshot requirement for T12.

Document all remaining limitations, including the distinction between local evidence and metadata-only LangSmith traces.

## 7. Restrictions

- Do not execute official T1–T15.
- Keep all 15 official scenarios marked Not Run.
- Do not modify original instructor files or database records.
- Do not perform destructive database operations.
- Do not stage, commit or push before explicit approval.
- Preserve unrelated untracked files.

## Final report

Provide:

- Exact files modified and created.
- Customer selection implementation.
- Evidence capture architecture and observation points.
- Privacy and security safeguards.
- Automated test results.
- Description of the updated Colab interface.
- Remaining limitations.
- Proposed publication sequence, including immutable source pinning if required.
- Final Git status.

Stop for review and approval.