# Stage 5.2C · Live evidence validation and return grounding

## Controlled live run reported by the user

Baseline `74243ceadd0b8a5eeed3b0e04fac0e7395e1aa0f`. This was a non-official test with Capture next turn enabled. **Evidence checks passed. The support answer failed.** No official scenario was executed.

Customer: C-114

Non-official test question:

"Can I return the items in order FC-24116 under the standard return policy?"

Capture next turn was enabled.

### Actual assistant answer

"I couldn't confirm the answer against the records. Please contact customer care."

### Actual diagnostics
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
grounding · invalid_quote
answer · validation_rejected
LangSmith · accepted · 91bc990a-cbd4-40cc-867c-bc1fe66ec098
```

### Actual local evidence

Execution UUID —
91bc990a-cbd4-40cc-867c-bc1fe66ec098

Active fixture: C-114

Tool sequence:

1. get_order_details
2. search_policy
3. get_policy_section

The database evidence contained two authorized projected rows from order FC-24116, captured before grouping.

Order facts:

- Order date: August 1, 2026.
- Delivered date: August 5, 2026.
- Status: delivered.
- Delivery method: white_glove.
- Delivery fee: $149.

Item 1:

- SKU: FH-ARM-130
- Wren armchair, moss velvet
- Category: sofas
- Quantity: 1
- Unit price: $649
- Clearance: false
- Made to order: false

Item 2:

- SKU: FH-LGT-805
- Dune table lamp
- Category: lighting
- Quantity: 1
- Unit price: $89
- Clearance: false
- Made to order: false


### Actual semantic retrieval ranking

| Rank | Section | Similarity |
| --- | --- | --- |
| 1 | 5.2 | 0.483418451605795 |
| 2 | 5.1 | 0.477632728339168 |
| 3 | 5.5 | 0.447720828154077 |
| 4 | 5.3 | 0.44443373543496 |
| 5 | 5.4 | 0.439081014210528 |

Direct lookup returned §1.3, How we count days. The user observed complete retrieved text, section IDs, titles, source metadata, ranks and similarities. No calculation tool ran. The UUID above matched the local panel, diagnostics and EU LangSmith dashboard. The inspected LangSmith inputs and outputs omitted the detailed evidence. This observation covers only those inspected fields. Capture disarmed automatically. Reset cleared history, diagnostics and evidence.

## Investigation

**Confirmed independently.** The published deterministic path required exactly one selected line. With both lines in scope it could not evaluate the order. Its product wording check also did not recognize a general request for the items in an order. Separately, the live invalid_quote event means at least one proposed citation failed validation. No rejected draft or individual failing quote was captured. The single-line constraint does not establish the cause of that mismatch.

The structured reply supplies a list of section IDs and quotations with a minimum raw length of 12. The validator normalizes section labels, strips numbered headings from retrieved bodies and compares each quote with an individual current-turn body under the cited ID. It collapses whitespace on both sides and checks normalized length. Ordinary spaces, tabs and line breaks alone should therefore match. A missing section, heading included in a quote, added table separators, changed wording, a quote spanning chunks or the wrong section could cause rejection. One bad entry rejects the entire response. The original path ends on rejection without asking the model to repair its draft. The live mismatch remains unknown.

## Local correction and reproduction

Before correction a scripted two-line order and a table quote with invented vertical bars produced the limitation response. A separate missing-date case reproduced invalid_quote and validation_rejected. These are synthetic failures, not a reconstruction of the live draft.

The evaluator now recognizes explicit whole-order requests for one authorized order and assesses each line separately. It uses retrieved category rows and the linked counting rule, calculates inclusive deadlines from the verified delivery date and cites the sections used. A final-sale decision requires both a matching retrieved exclusion and a positive item flag. Unknown flags, conflicting periods and special trials do not receive invented standard deadlines. When some lines are verified, unresolved lines get an explicit limitation. When none can be evaluated the existing validated answer path remains in force. Timing alone does not establish complete eligibility.

Quotations still require literal matching within their own section and passage. Five Latin print ligatures can match their expanded letters. Word boundaries prevent matches inside longer words or numbers. No blanket punctuation removal, paraphrase acceptance, extra model retry or evidence logging was added. An unsupported quote still fails closed. A verified deterministic decision ends the turn before any draft is requested. Date arithmetic uses the existing local helper and does not generate a separate calculation-tool invocation.

## Offline checks

All **179 tests passed** (163 prior and 16 new). The 135 Python checks include regressions for two expired lines, different deadlines, partial final-sale coverage, missing flags, ambiguous periods, special trials, unrelated products, failed validation, multi-section quotes, whitespace, line wraps, ligatures, fabricated rows, partial numbers and wrong sections. The 44 notebook checks cover the panel (12), tracing (17) and local evidence (15). The offline harness verified the original nine hashes against the pinned Git revision and loaded the candidate with a temporary in-memory manifest. The publication notebook now pins `f0406bf97357ea158eeeadd5cd838351ba3b838b` with all nine source fingerprints verified.

A separate scripted replay used the supplied order and product CSVs and locally extracted §§5.1 and 1.3 with mocked tools. Both lines were delivered August 5, 2026. Each 30-day deadline was September 4, 2026. Both standard windows were closed as of February 15, 2027. The response cited both sections and emitted window_verified and verified. This replay did not repeat vector search or call live services.

## Limits and focused retest

The parser depends on recognizable table labels, rule wording and unambiguous scope. It does not resolve every named subset, special trial, damage claim, refund or condition question. Model tool selection and live passage formatting can vary. Evidence is local and transient. No corrected live result has been observed.

After approved source publication and notebook repinning, start fresh Colab, verify all preparation checks and EU tracing, select C-114, reset and arm capture. Submit the exact non-official question above once. Save the full answer, diagnostics and numbered screenshots before reset. Check both rows, relevant retrieved sections, both deadlines, citations and the timing qualification. Confirm UUID agreement with the EU trace, absence of detailed payloads in inspected trace fields, automatic disarming and clearing on reset. Record the new result separately even if it fails. Leave the official register untouched.
