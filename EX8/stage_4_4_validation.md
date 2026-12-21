# Stage 4.4 · Live findings and offline stabilization

The user tested [Stage 4.3](https://github.com/amitbe6120/chatbot/commit/e3d29d225342cccd2408c7e415200cb3ca9a4fda) in Colab. Dependencies, verified package loading, reader connection, seven tool checks, graph initialization and the panel succeeded. The [original report](prompts/10_live_agent_validation_and_corrections.md) contains the exact supplied questions and responses. The corrections below have only been exercised offline.

## Reported live observations

Checks 1–7 used C-112. Check 8 used C-106. These are preliminary checks. [T1–T15](tests.md) remain **Not Run**.

| Check | User-reported result | Live observation |
|---|---|---|
| 1. Frame warranty | Pass | Search succeeded. The answer gave 10 years and §7.1 as a raw row. |
| 2. Order list | Functional pass | The list contained FC-24201, FC-24096 and FC-24031. Formatting was technical. Full live field comparison remains open. |
| 3. Sofa return | Fail | Details and search reported ok. Section lookup failed. The generic fallback gave no decision or citations. |
| 4. Immediate delivery follow-up | Fail | Generic fallback with no tool outcomes. No reset between 3 and 4. |
| 5. Pet insurance | Functional pass | Search reported ok. No service was invented. The fallback unnecessarily requested clarification. |
| 6. FC-24001 status | Partial pass | No disclosure. No tool outcome established a scoped denial. |
| 7. Reset and zone | Functional pass | Profile lookup returned zone A with additional fields. Full visible reset was not independently confirmed. |
| 8. Switch and repeat status | Fail | The user confirmed the switch and history clearing. Details reported ok, followed by the generic fallback. |

## What the code establishes

The two-node graph alternates structured model replies with strictly bound tools. The earlier audit recorded a successful invocation after collection even for an empty list. It did not show evidence relevance, draft validation or the reason for an early exit. The live transcripts include no raw arguments, passage bodies, service traces or model drafts. The exact runtime branches for individual failures cannot be recovered from those summaries.

- **Presentation (1, 2, 7).** The former validator replaced numeric paraphrases with quotations. The renderer printed a fixed field list, including unrelated profile fields. The corrected renderer uses matching warranty table text, legible summaries, formatted delivery fees and requested profile fields.
- **Lookup and reasoning (3).** The Stage 4.1 lookup accepts a bare numeric identifier. A display label such as §5.1 fails that contract. Argument errors and service failures previously shared one outcome. The actual failed argument is unknown. The old combined renderer could only append quotations to facts and defer applicability. It had no deadline evaluator. The wrapper now normalizes one numeric label and rejects malformed or extra arguments. The graph preserves passage lines, follows the table’s counting reference once within budget and uses the existing calendar helper. It requires a delivered, unambiguous, matching line with known ordinary-sale flags and a unique applicable rule. Dates, duration and citations come from the order, configured exercise clock and current passages.
- **Context (4).** Reproduced with a rejected citation after a successful requested-order lookup. The earlier graph cleared the previous focus and saved a replacement only after an accepted answer. An unresolved pronoun then stopped before the model. This fits the live sequence. The correction retains a single verified ID separately from accepted history. It never retains tool results as evidence for the next question. Reset, denial and customer replacement clear the relevant state.
- **Policy coverage (5).** The earlier unsupported route required a particular response mode, successful search and a contact lookup. Missing quotes or another mode could yield the generic stop. The exact live passages and rejection reason remain unknown. When a short requested offering is absent from retrieved text, the panel reports what it could not find. This is a limited statement about retrieved material. Other unsupported replies can cite contact guidance only after retrieving it.
- **Order access (6, 8).** Explicit IDs take precedence over context. A model could end without requesting details. A later parsing exception could also leave the old audit empty. A successful lookup could be followed by an empty, malformed or incorrectly classified draft, a mismatched reference or a failed citation check. These paths explain possible outcomes without establishing which occurred live. The corrected graph can request scoped details when a simple status or delivery reply arrives without tools. With fresh matching evidence it can render the verified fact independently of draft prose. Foreign and missing orders share the same response. The existing selector still creates a fresh bound conversation.

## Diagnostic and security boundaries

Open **Last turn**. The original audit remains available. Additional allowlisted pairs distinguish context ambiguity, invalid arguments before invocation, invocation, service failure, empty or unrelated results, recorded evidence, validation failures and final disposition. For example, a recorded detail followed by an invalid quote separates successful retrieval from a rejected answer. An ok outcome alone never proves adequate grounding. The panel maps safe failure codes to clarification, lookup failure, insufficient information or validation messages. It omits raw arguments, records, errors and secrets.

Identity stays application-bound. The shared TLS reader enforces read-only access, with customer isolation provided by bound queries. The nine tool interfaces, Stage 4.1 implementations, credential filters, note exclusion, model and dependency pins remain in place. No live API, database change, reindexing, tracing or official scenario execution occurred during this correction.

## Offline validation

| Group | Passed | Failed |
|---|---:|---:|
| Original tools and graph | 87 | 0 |
| New graph and presentation regressions | 18 | 0 |
| Existing notebook integration | 12 | 0 |
| Total | 117 | 0 |

The [regressions](tests/test_conversation.py) vary deadlines, section numbers, dates and customers. They cover owner status, indistinguishable denials, missing calls, malformed drafts, fresh follow-ups after success and rejection, inclusive deadlines, missing evidence, budget limits, invalid labels, tool exceptions, unrelated rows, unsupported offerings, presentation, ambiguity, reset, switch, credential blocking, diagnostic privacy and citation rejection.

A separate scripted replay used local CSVs through the SQLite fixture, policy text from the original PDF extraction and chunking cells, selected passages and mocked services. All eight checks met the offline assertions. This replay is outside the 117-test count. It produced the cited 10-year warranty, three formatted orders, and a closed standard return window. Delivery on July 21, 2026 plus 30 calendar days gave August 20, 2026 under §§5.1 and 1.3, before February 15, 2027. A fresh lookup returned July 21. The remaining checks gave an explicit policy limitation, generic denial, zone A alone and delivered status for the new owner. Scripted replies and chosen passages cannot establish live model behavior, ranking or database connectivity.

## Release and retest

The support notebook pins source commit [124057bcd6e04737a4bf1cf9bc81a4355af6aa52](https://github.com/amitbe6120/chatbot/tree/124057bcd6e04737a4bf1cf9bc81a4355af6aa52/EX8/src). In a fresh runtime it downloads all nine modules from GitHub and verifies their SHA-256 digests before import. Matching local files use the same manifest.

Follow the [README](README.md) in a fresh Colab runtime. Require all seven checks, then repeat the eight samples in order. Record sanitized outcomes and citations, compare all displayed order fields with the fixtures, verify a new lookup in check 4 and scoped denial in 6, and inspect history, draft and audit clearing in 7 and 8. Record live results separately.

The parser depends on recognizable headings, table layout, category language and calendar wording. It assesses the ordinary request deadline only. It cannot establish item condition, prior contact, special trials or eligibility for damage and warranty exceptions. Ambiguous or incomplete evidence may still lead to clarification or a referral. Offering detection and citation relevance checks are lexical. The model still selects most tools. Live retesting is required before any official scenarios.
