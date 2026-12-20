# Exercise 8 – Stage 4.2 Conversational Grounding Correction

The additional grounding issue is confirmed. Your recommendation to correct it before publication is approved.



Continue working on the existing uncommitted Stage 4.2 implementation on branch `exercise-8`.

## 1. Address the architectural root cause

Do not implement only a narrow fix for the reproduced question.



The underlying problem is that model-selected response modes can bypass evidence requirements when conversational references are unresolved.



Separate the following responsibilities:

- Conversation context resolution.
- Evidence requirement determination.
- Tool execution and evidence collection.
- Final answer validation.

Preserve the existing minimal LangGraph architecture wherever possible.

## 2. Conversation context resolution

Implement reliable handling of conversational references to previously discussed orders and products.



Support follow-up questions such as:

- Where is it now?
- Has it shipped yet?
- When will it arrive?
- Can I return it?
- How much would I get back?
- What about the other item?

Requirements:

- Resolve references using the relevant conversation context.
- Maintain the active order or product reference where appropriate.
- Distinguish a genuine topic change from a follow-up question.
- Allow explicit references to replace the previous active reference.
- Ask a clarification question when multiple references are plausible.
- Do not silently select an arbitrary order.
- Keep conversational context isolated per customer session.
- Clear contextual references when a conversation is reset.
- Never allow conversation context to override the application-controlled customer identity.

## 3. Independent evidence requirements

Evidence requirements must not depend solely on the response mode selected by the language model.



A model-selected general-policy mode must never bypass order-specific grounding requirements.



Requirements:

- Resolve the relevant conversational context before accepting a final answer.
- Require fresh and relevant order evidence for order-specific factual follow-ups.
- Require detailed line-item evidence for product-specific claims.
- Require relevant policy evidence for order-specific policy decisions.
- Reject empty, failed, unauthorized, unrelated or stale evidence.
- Do not treat prior conversation answers as current factual evidence.
- Preserve legitimate general-policy and profile-only questions.
- Do not require unnecessary order retrieval after a genuine topic change.

## 4. Final answer validation

Apply mandatory grounding checks consistently across all final response modes.



Requirements:

- Prevent unsupported order claims even when the model labels its answer as general policy.
- Prevent unrelated policy citations from legitimizing invented order facts.
- Ensure personal factual information matches authorized retrieved records.
- Preserve unknown and NULL values.
- Reject unsupported shipment events, delivery dates, statuses and monetary claims.
- When evidence is insufficient, attempt appropriate retrieval within the execution budget or return a safe clarification or limitation.

Review all response paths for similar grounding bypasses, not just the reproduced example.



Do not hardcode instructor scenario answers.

## 5. Regression and adversarial testing

Add offline tests covering at least:

- The exact reproduced multi-turn failure.
- Order-status follow-ups using pronouns.
- Delivery and shipment follow-ups.
- Return and refund follow-ups.
- Product-specific follow-ups.
- Model-selected general-policy mode containing unsupported order claims.
- Empty, failed and unrelated order retrieval.
- Unrelated policy citations.
- Fresh evidence replacing previous-turn facts.
- Multiple plausible order references requiring clarification.
- Explicit switching to another authorized order.
- Genuine topic changes to general policy questions.
- Conversation reset.
- Isolation between customer sessions.
- Valid multi-turn conversations that should remain supported.
Test both negative and positive cases.
Additionally, review the existing grounding implementation for other response-mode bypasses and add targeted tests for any material issue discovered.
Use mocked services and scripted model responses only.
6. Documentation
Update EX8/README.md with:
- Root cause of the conversational grounding issue.
- Context resolution design.
- Separation of conversational references from current-turn factual evidence.
- Independent evidence requirements.
- Regression test results.
- Remaining limitations.
Save this complete prompt as:
EX8/prompts/08_conversational_grounding_fixes.md
7. Final validation
Rerun all existing 61 offline automated tests and all new tests.
Run Python syntax validation, dependency compatibility checks and Git whitespace checks.
Report:
1. Root cause.
2. Architectural changes.
3. Context and evidence lifecycle.
4. Files created and modified.
5. New regression tests and exact results.
6. Total test count.
7. Results of the broader grounding bypass review.
8. Remaining limitations.
9. Final Git status.
Constraints
- Do not stage, commit or push anything.
- Do not perform live OpenAI or Supabase requests.
- Preserve the validated Stage 4.1 tools and their interfaces.
- Preserve existing notebooks and instructor files.
- Do not modify the database or policy index.
- Do not expose credentials.
- Do not modify unrelated files.
- Keep all official T1–T15 scenarios as Not Run.
- Do not begin Stage 4.3.
- Do not implement LangSmith tracing.
Stop after implementation, documentation and offline validation. Wait for explicit approval before publication.
