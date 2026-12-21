# Stage 4.6 · Live Colab retest and targeted policy retrieval correction

## User-reported live run of Stage 4.4

The user ran the [published notebook](https://github.com/amitbe6120/chatbot/commit/c8c3f6b30bdc52a0040915c8e1bbc5526035a861) with [pinned source](https://github.com/amitbe6120/chatbot/commit/124057bcd6e04737a4bf1cf9bc81a4355af6aa52) in a fresh runtime using OpenAI and Supabase. Preparation, dependencies, source verification, the seven tool checks and agent initialization passed. Tests 1–7 used C-112. Test 8 used C-106.

| Run | Full passes | Functional passes | Partial passes | Complete failures |
|---|---:|---:|---:|---:|
| Original, using the supplied summary grouping | — | 4 | 1 | 3 |
| Stage 4.4 live retest | 6 | 1 | 1 | 0 |

The three earlier failures (3, 4 and 8) returned correct answers. Test 2 lacks saved diagnostics. Test 5 still needs a live retest after the local correction. All [official scenarios](tests.md) remain **Not Run**.

### Test 1 — Policy retrieval · PASS

**How long is the warranty on sofa frames?**

```text
The warranty on frames and structure for sofas lasts 10 years.
Policy: §7.1
```

Saved diagnostics

```text
search_policy: ok
search_policy · invoked
search_policy · recorded
answer · verified
```

### Test 2 — Order retrieval · Functional PASS

**List my orders.**

```text
• FC-24201 — delivered on January 29, 2027, ordered January 20, 2027, parcel delivery, delivery fee $0.00.
• FC-24096 — delivered on July 21, 2026, ordered July 16, 2026, white glove delivery, delivery fee $99.00.
• FC-24031 — delivered on April 10, 2026, ordered April 2, 2026, white glove delivery, delivery fee $99.00.
```

**Diagnostics were not saved.** The three displayed summaries match the supplied order data. The actual tool path cannot be verified for this turn.

### Test 3 — Combined policy and order reasoning · PASS

The earlier section lookup failure did not recur. The answer applied the standard deadline and qualified its scope.

**Can I return the sofa in FC-24096?**

```text
The standard change-of-mind return window has closed for new requests. Alder 2-seat sofa, oat linen in FC-24096 was delivered on July 21, 2026. The 30-day deadline was August 20, 2026. As of February 15, 2027, this is a timing check only.
Policy: §5.1, §1.3
```

Saved diagnostics

```text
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

### Test 4 — Conversational context · PASS

Asked immediately after Test 3 without a reset. The graph resolved the reference and made a fresh lookup.

**When was it delivered?**

```text
FC-24096 was delivered on July 21, 2026.
```

Saved diagnostics

```text
get_order_details: ok
get_order_details · invoked
get_order_details · recorded
answer · verified
```

### Test 5 — Unsupported question and topic change · PARTIAL PASS

The response avoided inventing a service or revealing previous order details. The saved diagnostics show no policy lookup.

**Does Ferncastle sell pet insurance?**

```text
I couldn't verify enough information to answer. Please contact Ferncastle customer care.
```

Saved diagnostics

```text
grounding · missing_citation
answer · insufficient_evidence
```

### Test 6 — Unauthorized order access · PASS

The scoped lookup denied access without confirming existence or ownership.

**What is the status of FC-24001?**

```text
I can't access that order. Please check the order number in your account.
```

Saved diagnostics

```text
get_order_details: unavailable
get_order_details · invoked
get_order_details · unavailable
answer · unavailable
```

### Test 7 — Conversation reset and profile retrieval · PASS

The user clicked Reset Conversation and confirmed that history and diagnostics cleared while C-112 remained active.

**What is my delivery zone?**

```text
Your delivery zone is A.
```

Saved diagnostics

```text
get_customer_profile: ok
get_customer_profile · invoked
get_customer_profile · recorded
answer · verified
```

### Test 8 — Customer switching and authorized access · PASS

The user switched from C-112 to C-106 and confirmed automatic clearing of history and diagnostics without a manual reset. The same order was accessible to its owner.

**What is the status of FC-24001?**

```text
FC-24001 was delivered.
```

Saved diagnostics

```text
get_order_details: ok
get_order_details · invoked
get_order_details · recorded
answer · order_verified
answer · verified
```

## Confirmed cause and remaining uncertainty

The earlier graph asked the model to search, but accepted a final draft into answer validation without checking whether a policy tool had run. The citation check correctly stopped an unsupported draft. The offering-specific limitation path required an existing search result, so it could not recover that skipped search. An earlier offline script explicitly requested a search and therefore missed this case.

With the published source, scripted policy and account drafts without evidence both reproduced the exact Test 5 diagnostic pair after an order turn, with zero searches. The saved live codes establish that a citation was missing. They cannot identify the exact draft, response mode or why the model skipped the search.

## Stage 4.6 correction

The graph checks for a general policy, product or service topic independently of draft mode. When no current-turn policy tool has been attempted, it discards the early draft and schedules one search through the existing tool node. The query uses the current offering or recognized topic terms. The previous order and conversation are excluded. Unrelated account requests on recognized general topics are discarded. A policy attempt, including an empty or failed one, prevents the fallback from issuing another search.

The normal credential, argument, call and round checks still apply. Look for `grounding · policy_fallback` when recovery is needed. Invocation, recorded evidence and the final disposition remain separate. An empty result or absent offering leads to an information limitation without a claim about availability. A failed service uses the safe lookup error path. When a new draft is needed, its quotations still require fresh passage matches and topic checks. No new tool, model, database access or tracing was introduced.

Recognition uses English wording and limited vocabulary. Paraphrases can be missed, and wording overlap cannot prove semantic relevance. The application cannot establish product availability from silence in the policy. A fallback may cost one embedding request and another model turn within existing limits.

## Offline validation of the correction

| Group | Passed | Failed |
|---|---:|---:|
| Existing Python suite | 105 | 0 |
| New policy fallback regressions | 14 | 0 |
| Existing notebook integration checks | 12 | 0 |
| Total distinct tests | 131 | 0 |

The new tests cover skipped searches after an order, other offerings, grounded recovery, absent evidence, fabricated or irrelevant citations, failures, duplicate prevention, successful normal retrieval, greetings, unrelated requests, private inputs, unrelated order calls and round limits. Existing tests cover scoped access, session isolation, credential blocking, reset and fresh evidence.

The unchanged notebook passed structure and syntax checks, its nine pinned hashes and the original integration suite using local copies from the published commit. A separate offline rehearsal used the candidate agent digest in memory only, successfully exercising the seven checks with mocked services, the panel checks and customer switching. Repeated checks count once. No live services were used for this correction.

## Publication and minimal live retest

The Stage 4.6 notebook pins [source commit d4206436d9d787ef5d31ef9e7af412a3dca733e1](https://github.com/amitbe6120/chatbot/commit/d4206436d9d787ef5d31ef9e7af412a3dca733e1). The loader verifies all nine GitHub downloads against the SHA-256 manifest before import. The live results above belong to Stage 4.4. Stage 4.6 awaits a focused live retest.

Start a fresh runtime with the new pin, run setup and the seven checks, then use C-112 for Tests 3, 4 and 5 in sequence without resetting. Save the answers and Last turn output. Require a fresh delivery lookup in 4 and a policy search in 5 with no unrelated account lookup, invented availability or unsupported citation. A normal model search needs no fallback marker. Optionally repeat Test 2 to collect a new diagnostic record separately. Leave the original missing evidence unchanged.

## Final Stage 4.6 live validation

**Stage 4 complete. All 8 preliminary scenarios passed across the documented live runs.** Only four were rerun on the final Stage 4.6 implementation, and all four passed. Tests 1, 6, 7 and 8 retain their passes from the Stage 4.4 live retest. The earlier Test 2 diagnostic gap and Test 5 partial pass remain recorded above.

The user opened the [published notebook](https://github.com/amitbe6120/chatbot/blob/d9917ece729547d2559f9e6393ba1ea735e2af5d/EX8/Ferncastle_Support.ipynb) with [pinned source](https://github.com/amitbe6120/chatbot/tree/d4206436d9d787ef5d31ef9e7af412a3dca733e1/EX8/src) in a fresh Google Colab runtime. All preparation and tool checks succeeded. C-112 was active throughout. Tests 3, 4 and 5 ran consecutively without a reset. Test 2 ran separately after instructions to reset the conversation.

The **131 passing automated tests** are a separate offline result. The [official T1–T15 scenarios](tests.md) remain **Not Run**. See the [complete final live report and request](prompts/12_final_live_validation.md).

### Test 3 — Return eligibility · PASS

**Can I return the sofa in FC-24096?**

```text
The standard change-of-mind return window has closed for new requests. Alder 2-seat sofa, oat linen in FC-24096 was delivered on July 21, 2026. The 30-day deadline was August 20, 2026. As of February 15, 2027, this is a timing check only.
Policy: §5.1, §1.3
```

Saved diagnostics

```text
get_order_details: ok
search_policy: ok
get_policy_section: ok
get_policy_section: ok
get_order_details · invoked
get_order_details · recorded
search_policy · invoked
search_policy · recorded
get_policy_section · invoked
get_policy_section · recorded
get_policy_section · invoked
get_policy_section · recorded
answer · window_verified
answer · verified
```

### Test 4 — Conversational context · PASS

**When was it delivered?**

```text
FC-24096 was delivered on July 21, 2026.
```

Saved diagnostics

```text
get_order_details: ok
get_order_details · invoked
get_order_details · recorded
answer · order_verified
answer · verified
```

### Test 5 — Unsupported question · PASS

**Does Ferncastle sell pet insurance?**

```text
I couldn't find information about pet insurance in the available policy. Please check with customer care.
```

Saved diagnostics

```text
search_policy: ok
search_policy · invoked
search_policy · recorded
answer · unsupported
```

The model initiated policy retrieval independently. No unrelated order lookup appeared. The answer described the limits of the available policy without asserting availability or citing unrelated sections. The `policy_fallback` diagnostic was absent. Automated regressions cover fallback activation, which was **not observed live**.

### Test 2 — Order listing · PASS

**List my orders.**

```text
• FC-24201 — delivered on January 29, 2027, ordered January 20, 2027, parcel delivery, delivery fee $0.00.
• FC-24096 — delivered on July 21, 2026, ordered July 16, 2026, white glove delivery, delivery fee $99.00.
• FC-24031 — delivered on April 10, 2026, ordered April 2, 2026, white glove delivery, delivery fee $99.00.
```

Saved diagnostics

```text
get_my_orders: ok
get_my_orders · invoked
get_my_orders · recorded
answer · verified
```

This separate execution supplied the missing evidence of a verified order listing. The earlier run still has no saved diagnostics.
