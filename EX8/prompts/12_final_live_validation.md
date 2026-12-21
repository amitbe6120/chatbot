# Stage 4.6 — Final live validation and documentation

The published Stage 4.6 notebook was opened in a fresh Google Colab runtime. All preparation and tool-check cells completed successfully.



Published baseline:

- Source commit: d4206436d9d787ef5d31ef9e7af412a3dca733e1
- Notebook commit: d9917ece729547d2559f9e6393ba1ea735e2af5d

The following four live retests were completed successfully using customer C-112.



Tests 3, 4 and 5 were performed consecutively without resetting the conversation. Test 2 was performed separately after instructions to reset the conversation.

## Test 3 — Return eligibility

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

Result: PASS.

## Test 4 — Conversational context

Question:\
When was it delivered?



Actual answer:\
FC-24096 was delivered on July 21, 2026.



Actual diagnostics:
```yaml
get_order_details: ok
get_order_details · invoked
get_order_details · recorded
answer · order_verified
answer · verified
```

Result: PASS.

## Test 5 — Unsupported question

Question:\
Does Ferncastle sell pet insurance?



Actual answer:\
I couldn't find information about pet insurance in the available policy. Please check with customer care.



Actual diagnostics:
```yaml
search_policy: ok
search_policy · invoked
search_policy · recorded
answer · unsupported
```

Result: PASS.



Policy retrieval occurred, no unrelated order lookup was performed, and the answer correctly communicated an information limitation without inventing availability or citing irrelevant sections.



The policy_fallback diagnostic did not appear because the model invoked policy retrieval independently.



Do not claim that fallback activation was directly observed in this live run. Its activation remains covered by automated regression tests.

## Test 2 — Order listing

Question:\
List my orders.



Actual answer:\
• FC-24201 — delivered on January 29, 2027, ordered January 20, 2027, parcel delivery, delivery fee $0.00.\
• FC-24096 — delivered on July 21, 2026, ordered July 16, 2026, white glove delivery, delivery fee $99.00.\
• FC-24031 — delivered on April 10, 2026, ordered April 2, 2026, white glove delivery, delivery fee $99.00.



Actual diagnostics:
```yaml
get_my_orders: ok
get_my_orders · invoked
get_my_orders · recorded
answer · verified
```

Result: PASS.



This new live execution supplies the diagnostic evidence missing from the previous Test 2 run.

## Documentation requirements

1. Append these four actual live results to EX8/stage_4_6_validation.md. Preserve the previous results as historical evidence.
2. Update EX8/README.md to reflect the completion of Stage 4.
3. Save this complete prompt in EX8/prompts/12_final_live_validation.md.
4. Record the cumulative final result as eight out of eight preliminary smoke-test scenarios passed across the documented live runs.
5. Clearly state that only four scenarios were rerun against the final Stage 4.6 implementation.
6. Preserve the distinction between 131 automated tests and actual live results.
7. Document the limitation regarding live observation of fallback activation.
8. Keep official T1–T15 marked Not Run in tests.md.

This is a documentation-only update. Do not modify source code, notebooks, instructor files, automated tests or previous Stage 4.4 validation reports.



Verify the documentation diff and report the modified files, final validation summary, remaining limitations and Git status.



Do not stage, commit or push until I explicitly approve publication.



Do not start Stage 5 or LangSmith integration yet.
