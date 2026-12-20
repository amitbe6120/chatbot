# Exercise 8 – Stage 4.1 Live Colab Validation

Stage 4.1 has been successfully validated in a live Google Colab runtime using the published implementation from commit `8be8366bab6becc48c4c7b555191f37be6d98ac1`.



Update the Exercise 8 documentation on the existing `exercise-8` branch.

## Verified live outputs

Section 1:
```
PASS | Verified support package in a fresh runtime
```

Section 2:
```
PASS | Credentials available and reader session verified
```

Section 3:
```
PASS | Exercise date and bound context
```

Section 4:
```less
Ranked sections [('7.1', 0.7149), ('7.2', 0.5881), ('5.1', 0.4837), ('10', 0.4718), ('7.3', 0.4382)]
PASS | Policy ranking and direct lookup
```

Section 5:
```
PASS | Profile, ownership, nullable fields and pricing
```

Section 6:
```
PASS | Calendar and decimal calculations
```

Section 7:
```
PASS | Customer isolation and note exclusion
```

## Document the following results

- All seven live Colab validation sections passed.
- All 15 previously executed offline automated tool tests passed.
- GitHub source loading and fingerprint verification succeeded.
- Supabase reader connection, TLS, role verification and read-only transaction checks passed.
- Application-controlled customer context and the fixed exercise date were verified.
- Live semantic retrieval and direct policy section lookup passed.
- The required warranty section 7.1 ranked first with a similarity score of 0.7149.
- Retrieval results were consistent with Stage 3.
- Customer profile and customer-owned order retrieval passed.
- Nullable fields and paid versus current catalog prices were preserved.
- Deterministic calendar and Decimal monetary calculations passed.
- Cross-customer access rejection passed.
- Unauthorized and nonexistent orders returned identical generic responses.
- SQL injection rejection passed.
- Customer note exclusion passed.

## Documentation requirements

1. Update `EX8/README.md` to mark Stage 4.1 implementation and live validation as complete.
2. Create `EX8/stage_4_1_validation.md` with the detailed live outputs, results, and limitations.
3. Save this complete prompt as `EX8/prompts/05_live_tool_validation.md`.
4. Clearly distinguish the 15 offline automated tests from the seven live validation sections and the instructor's official T1–T15 scenarios.
5. Document that customer isolation is enforced by application-bound tools, not per-customer database authentication.
6. Document that agent-level reasoning, policy application, citations, refusal behavior and LangSmith tracing have not yet been validated.

## Constraints

- Do not modify the existing tool implementation or notebooks.
- Do not modify the database or reindex the policy.
- Do not expose credentials.
- Do not mark any official T1–T15 scenario as passed.
- Do not begin Stage 4.2.
- Do not modify unrelated files.
- Do not commit or push yet.

Run `git diff --check` and provide a summary of the documentation changes for review.
