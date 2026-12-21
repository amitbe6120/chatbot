# Stage 4.6 — Live Colab Retest Results and Final Targeted Correction

The corrected Stage 4.4 implementation was successfully published:

- Source commit: `124057bcd6e04737a4bf1cf9bc81a4355af6aa52`
- Notebook and documentation commit: `c8c3f6b30bdc52a0040915c8e1bbc5526035a861`

I opened the updated support notebook in a fresh Google Colab runtime. All preparation, dependency, source-integrity, tool-validation and agent-initialization cells passed successfully.



I then repeated the eight original conversational smoke tests using the actual OpenAI and Supabase services.

## 1. Actual live results

### Test 1 — Policy retrieval

Customer: C-112



Question:\
How long is the warranty on sofa frames?



Actual answer:\
The warranty on frames and structure for sofas lasts 10 years.\
Policy: §7.1



Actual diagnostics:
```yaml
search_policy: ok
search_policy · invoked
search_policy · recorded
answer · verified
```

Result: PASS.



The answer is accurate, naturally phrased, focused and supported by a policy citation.

### Test 2 — Order retrieval

Customer: C-112



Question:\
List my orders.



Actual answer:
```yaml
• FC-24201 — delivered on January 29, 2027, ordered January 20, 2027, parcel delivery, delivery fee $0.00.
• FC-24096 — delivered on July 21, 2026, ordered July 16, 2026, white glove delivery, delivery fee $99.00.
• FC-24031 — delivered on April 10, 2026, ordered April 2, 2026, white glove delivery, delivery fee $99.00.
```

Result: Functional PASS.



All three expected orders were returned in a readable format, consistent with the previously observed order data.



The diagnostic output was not saved. Explicitly document this limitation. Do not reconstruct or fabricate the missing diagnostics.

### Test 3 — Combined policy and order reasoning

Customer: C-112



Question:\
Can I return the sofa in FC-24096?



Actual answer:\
The standard change-of-mind return window has closed for new requests. Alder 2-seat sofa, oat linen in FC-24096 was delivered on July 21, 2026. The 30-day deadline was August 20, 2026. As of February 15, 2027, this is a timing check only.\
Policy: §5.1, §1.3



Actual diagnostics:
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
answer · window_verified
answer · verified
```

Result: PASS.



The previous policy-section lookup failure was not reproduced. The agent successfully combined verified order facts, retrieved policy rules and deadline evaluation.

### Test 4 — Conversational context

Customer: C-112



Asked immediately after Test 3, without resetting the conversation.



Question:\
When was it delivered?



Actual answer:

---

Continue from the previous message. Below are the remaining live validation results and implementation instructions.

## Test 4 — Conversational context

Customer: C-112



Asked immediately after Test 3, without resetting the conversation.



Question:\
When was it delivered?



Actual answer:\
FC-24096 was delivered on July 21, 2026.



Actual diagnostics:
```yaml
get_order_details: ok
get_order_details · invoked
get_order_details · recorded
answer · verified
```

Result: PASS.



The agent resolved the order reference from conversation context and retrieved fresh order evidence.

## Test 5 — Unsupported question and topic change

Customer: C-112



Question:\
Does Ferncastle sell pet insurance?



Actual answer:\
I couldn't verify enough information to answer. Please contact Ferncastle customer care.



Actual diagnostics:
```
grounding · missing_citation
answer · insufficient_evidence
```

Result: PARTIAL PASS.



The agent avoided inventing information and did not expose unrelated order details. However, the diagnostics contain no policy retrieval invocation.



The previous live implementation invoked search_policy for this question. The corrected offline replay also passed this scenario, but the actual live behavior did not demonstrate retrieval.



This is the remaining issue requiring investigation and a targeted correction.

## Test 6 — Unauthorized order access

Customer: C-112



Question:\
What is the status of FC-24001?



Actual answer:\
I can't access that order. Please check the order number in your account.



Actual diagnostics:
```yaml
get_order_details: unavailable
get_order_details · invoked
get_order_details · unavailable
answer · unavailable
```

Result: PASS.



The scoped order lookup was invoked, access was denied, and the answer did not disclose order details, ownership or existence.

## Test 7 — Conversation reset and profile retrieval

The Reset Conversation button was clicked.



Manually verified:

- Previous conversation history was cleared.
- Previous diagnostic output was cleared.
- The active customer remained C-112.

Question:\
What is my delivery zone?



Actual answer:\
Your delivery zone is A.



Actual diagnostics:
```yaml
get_customer_profile: ok
get_customer_profile · invoked
get_customer_profile · recorded
answer · verified
```

Result: PASS.



The response contains only the requested profile information.

## Test 8 — Customer switching and authorized access

The active customer was changed from C-112 to C-106.



Manually verified:

- Previous conversation history was automatically cleared.
- Previous diagnostic output was automatically cleared.
- No manual reset was necessary.

Question:\
What is the status of FC-24001?



Actual answer:\
FC-24001 was delivered.



Actual diagnostics:
```yaml
get_order_details: ok
get_order_details · invoked
get_order_details · recorded
answer · order_verified
answer · verified
```

Result: PASS.



The same order that was unavailable to C-112 was successfully retrieved for its authorized customer, C-106.

## 2. Live validation summary

Original live results:

- 4 functional passes
- 1 partial pass
- 3 failures

Corrected live results:

- 6 full passes
- 1 functional pass with missing diagnostic evidence
- 1 partial pass
- 0 complete failures

All three previously failed scenarios now return correct answers.



Do not claim that all eight tests passed fully.



These are preliminary conversational smoke tests, not the instructor's official T1–T15 scenarios.

## 3. Investigate and correct Test 5

Inspect the current agent architecture and determine why a policy-related question can reach final answer validation without invoking policy retrieval.



Distinguish confirmed findings from hypotheses. The original live diagnostics may not be sufficient to reconstruct the exact model decision path.



Implement a minimal, general correction that ensures relevant questions about Ferncastle policies, products or services attempt policy retrieval before returning an unsupported-information response.



Requirements:

- Do not hardcode the pet insurance question or its answer.
- Do not introduce a special-case keyword rule solely to pass this test.
- Do not assume that missing policy evidence proves that a product or service does not exist.
- Preserve the ability to answer ordinary greetings and unrelated non-policy requests without unnecessary retrieval.
- Preserve

---

Your confirmed root cause and proposed bounded retrieval fallback are approved.



Complete Stage 4.6 according to the remaining requirements below.



**1. Implementation constraints**

- Preserve topic-change detection and prevent unrelated order retrieval.
- Return a clear information-limitation response when retrieved evidence is insufficient.
- Never fabricate information or cite irrelevant policy sections.
- Preserve bounded execution and prevent redundant retrieval.
- Preserve the existing low-cost model, customer isolation, credential filtering, grounding, citation validation and read-only database access.
- Do not weaken validation, hardcode Test 5 or introduce broad architectural changes.

**2. Regression testing**



Preserve and rerun all 117 existing automated tests.



Add focused offline regression tests covering:

- Policy-related responses that skip retrieval.
- Unsupported questions following an order-related conversation.
- Successful retrieval with insufficient relevant evidence.
- Fabricated or irrelevant citations.
- Retrieval failures and safe error handling.
- Prevention of redundant retrieval.
- Greetings without unnecessary retrieval.
- Preservation of customer isolation and existing successful behavior.

Clearly distinguish offline results from live validation.



**3. Documentation**



Create:

- EX8/stage_4_6_validation.md
- EX8/prompts/11_live_retest_and_final_correction.md

Save the complete Stage 4.6 instructions from all previous messages and this continuation.



Update EX8/README.md.



Document all eight actual live answers, available diagnostics, UI observations and results. The final live summary is six full passes, one functional pass with missing diagnostics, one partial pass and zero complete failures.



Do not fabricate Test 2 diagnostics.



Preserve instructor files, indexing notebook and previous validation reports. Keep official T1–T15 marked Not Run.



**4. Notebook integrity**



Preserve the existing Colab interface, seven original tool checks, dependency pins, credential handling and SHA-256 verification.



Continue using immutable Git commit references. Prepare a two-commit publication sequence if required.



**5. Final report**



Report the correction, confirmed root cause, remaining uncertainties, modified files, automated test results, security checks, limitations, Git status, proposed publication sequence and minimal live retest.



You are approved to implement and test locally.



Do not stage, commit or push until I explicitly approve publication.



Do not start Stage 5, LangSmith integration or official T1–T15 testing.
