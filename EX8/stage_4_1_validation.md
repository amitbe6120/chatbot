# Stage 4.1 · Support tool validation

All seven sections passed in a fresh Google Colab runtime using the [published support notebook](https://github.com/amitbe6120/chatbot/blob/8be8366bab6becc48c4c7b555191f37be6d98ac1/EX8/Ferncastle_Support.ipynb) at commit `8be8366bab6becc48c4c7b555191f37be6d98ac1`. The [validation prompt](prompts/05_live_tool_validation.md) records the supplied results.

## Live Colab output

The seven PASS lines follow notebook order. The ranked results belong to section 4.

```text
PASS | Verified support package in a fresh runtime
PASS | Credentials available and reader session verified
PASS | Exercise date and bound context
Ranked sections [('7.1', 0.7149), ('7.2', 0.5881), ('5.1', 0.4837), ('10', 0.4718), ('7.3', 0.4382)]
PASS | Policy ranking and direct lookup
PASS | Profile, ownership, nullable fields and pricing
PASS | Calendar and decimal calculations
PASS | Customer isolation and note exclusion
```

## What the live checks verified

| Section | Evidence |
|---|---|
| 1. Package loading | Colab fetched the five Python modules from GitHub and verified their SHA-256 fingerprints before import. |
| 2. Reader connection | Supabase accepted the TLS connection. The session used the `ferncastle_reader` role and a read-only transaction. |
| 3. Application context | The application bound the tools to the fictional customer C-112 and used the fixed date 2027-02-15. |
| 4. Policy retrieval | The warranty question ranked the required section 7.1 first at 0.7149 cosine similarity, consistent with [Stage 3](stage_3_validation.md). Direct lookup of section 5 returned 5.1 through 5.5. Lookup of 5.1 returned only 5.1. |
| 5. Customer and orders | The profile and three owned orders were accessible. The membership start date and the delivery slot for FC-24201 remained null. The first line retained a paid unit price of $137 and a current catalog price of $229. |
| 6. Calculations | Calendar arithmetic handled leap day and a year boundary. Decimal division rounded 1/8 to 0.13 and the percentage helper rounded 2.5% of 1.00 to 0.03. |
| 7. Isolation | C-112 and C-106 could access their own test orders. Cross-customer requests, a nonexistent order and the SQL injection probe returned the same generic response, `{"error": "Order unavailable."}`. The order summaries and tested detail excluded customer notes. |

## Scope and limitations

The database uses a shared reader role with access to multiple customers. Application-bound tools enforce isolation by binding the customer ID to the session and filtering queries by ownership. The exercise used fixture identities without per-customer database authentication. The injection check covers the tested input only.

The earlier **15/15 offline automated tool tests** used [fixtures and mocks](tests/test_tools.py). They are separate from the **7/7 live Colab sections**. The instructor’s [official T1–T15 scenarios](tests.md) all remain **Not Run**.

The live run checked a single semantic query and direct lookups. It did not repeat the full Stage 3 diagnostic suite. Agent-level reasoning, policy application, citations, refusal behavior and LangSmith tracing have not been validated.
