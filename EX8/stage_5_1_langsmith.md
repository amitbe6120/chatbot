# Stage 5.1 · Optional LangSmith tracing

**[Controlled EU delivery and dashboard visibility verified](#controlled-live-eu-validation).** See the [first live result and correction](#first-live-verification-and-regional-correction). The [request](prompts/13_langsmith_integration.md) starts from [Stage 4 completion](https://github.com/amitbe6120/chatbot/commit/0378bc79f2aebe9fc861cf56fa0df72213a08301). The [support notebook](Ferncastle_Support.ipynb) still verifies nine modules from [the Stage 4.6 source](https://github.com/amitbe6120/chatbot/tree/d4206436d9d787ef5d31ef9e7af412a3dca733e1/EX8/src).

## Setup and scope

Use a fresh runtime for this exercise. In Colab Secrets grant the notebook access to the following settings. In local Jupyter the corresponding environment variables take precedence. Never print the settings, paste a key into a cell or put credentials in a chat.

| Setting | Behavior |
|---|---|
| LANGSMITH_TRACING | Only true, ignoring case and outer spaces, opts in. Missing or other values leave tracing disabled. |
| LANGSMITH_PROJECT | Use `ferncastle-ex8-validation`. Missing or blank selects that same default. A different name disables export. |
| LANGSMITH_API_KEY | Use a dedicated key for the intended regional workspace with permission to ingest traces. Missing or rejected configuration leaves support available. |

Run sections 1–7 in order, including the adapter cell in 6A. The original reader and OpenAI settings remain necessary for live use. The original ranking check spends an embedding request. Only eligible support turns in this panel create traces. Standalone setup checks, sample selection and reset do not. The base Python Conversation remains unchanged. The wrapper runs its graph with automatic tracing disabled. In a shared environment a global tracing flag can enable unrelated instrumented software, so prefer Colab Secrets and a dedicated runtime.

For the corrected adapter, set `LANGSMITH_ENDPOINT` explicitly to the API origin listed below. The setup checks and trace privacy rules still apply.

## What crosses the boundary

The adapter creates one root per turn with nested LangGraph agent and tool nodes, model calls, invoked tool names and a validation summary. The model and tool wrappers surround the bound invocations and pass their original arguments and return values through locally. A fresh context prevents inheriting an ambient trace. Separate conversations never share a run tree. The configuration is reused across the panel's fictional customer switch.

| Visible to the tracing service | Excluded from run content |
|---|---|
| Fixed project and operation names, run types, random UUIDs, parent relationships, execution order, UTC timestamps and durations | Customer IDs, reusable conversation identifiers, order IDs, SKUs, profile fields, addresses and customer notes |
| Empty inputs, allowlisted diagnostic codes and final outcome, generic operation failure marker | Prompts, chat text, answers, messages, search queries, retrieved passages, record values, calculation operands and results, SQL, exception details and stack traces |
| Authentication header and normal network metadata at the HTTPS endpoint | Keys in run data, reader connection strings, environment dumps and arbitrary metadata |

A tool invocation can finish normally while access is denied. Inspect validation events for the distinction. Operation names and outcome codes can reveal the general topic or a denial. Restrict workspace access and retention accordingly. Reset and switch clear the local correlation display. They do not delete remote runs. The application-controlled reader scope and existing model data flow are unchanged.

## Delivery and limitations

The notebook constructs a small JSON batch using the [LangSmith run format](https://docs.langchain.com/langsmith/run-data-format) and [manual API instrumentation](https://docs.langchain.com/langsmith/trace-with-api). The initial release posted to the fixed US host. The regional correction posts once per eligible turn to the configured allowlisted API host at `/runs/batch`. It uses the Python HTTPS client with certificate verification, a three-second socket timeout, no redirects and no retries. The key is used for authentication only. No background queue or disk trace file is created. This synchronous request can add latency. A socket timeout is not a total deadline for DNS and all network operations.

The panel reports **configured**, **disabled** or **unavailable** at initialization. Configuration does not prove connectivity. **Last turn** shows a random root UUID and **accepted** for HTTP 2xx or **unavailable** for delivery failure. An acknowledgement does not establish that the trace was indexed or displayed. No raw response body is shown. The base agent still answers if delivery fails. Empty and credential-blocked inputs do not produce exported traces.

No token counts, costs, model contents or tool payloads are exported. The traced model span covers the bound chat invocation. Embedding and SQL operations are represented by their enclosing tools. The adapter uses the pinned graph's internal node methods and bound invocation interfaces. Review those interfaces when changing the source pin. Use a single-workspace key that does not require an additional workspace selector. Only EU and US are supported.

## Original offline evidence

| Suite | Passed |
|---|---:|
| Existing Python tests | 119 |
| Existing panel tests | 12 |
| New tracing tests | 11 |
| Distinct checks | 142 |

The new checks exercise opt-in and disabled modes, missing and invalid settings, Colab lookup, sanitized nested payloads, blocked credentials, timeouts, redirects, safe tool and model errors, customer switching, reset and independent turn IDs. The full panel rehearsal used scripted replies, local fixtures and a mock transport. The installed LangSmith Run schema accepted the eight run objects from the simulated order-list turn. Repeated checks count once.

During an additional rehearsal an HTTP mock ended before the simulated Send click. This attempted a connection with a synthetic key and sanitized fixture telemetry. Delivery was not established. The corrected rehearsal kept the mock active through the click and blocked socket connections, with zero socket attempts. These checks do not establish real authentication, ingestion or dashboard visibility.

## General live verification procedure

1. Start a fresh Colab runtime with the four settings above. Require the original seven checks and a configured status. Use fictional fixtures only.
2. Submit a general warranty question. Expand Last turn, copy the UUID, then find that run in the intended LangSmith project. Inspect the root, LangGraph steps, chat, policy lookup and validation events. Check inputs and outputs for prohibited data.
3. Request an order list. Check for an owned-order tool and a different root UUID. Try a calculation request and check for a calculation span only if the agent actually called that tool. No tool call is guaranteed by the wording alone.
4. Switch customers and verify the cleared display. Submit another fictional question and confirm that no parent or identifier links it to the prior turn. Never paste a credential as a live test.
5. Set tracing to false, restart and repeat a benign question. Confirm that the agent answers without a trace ID. Record sanitized observations separately. Leave [T1–T15](tests.md) unexecuted.

If unavailable, check Colab access grants, the exact project name, key scope, US endpoint access and the network. If accepted but absent, check the workspace, time range, project filters and ingestion delay. Restart after changes. Do not print secrets, request headers or raw service errors.

## First live verification and regional correction

The user tested [the first published notebook](https://github.com/amitbe6120/chatbot/commit/cc359ed7b43f0ed9e002ada69676b0de61aca261) in Colab. All preparation checks passed, including `Optional LangSmith tracing · configured`. C-112 asked **How long is the warranty on sofa frames?**

Actual answer

```text
The warranty on frames and structure for sofas lasts 10 years.
Policy: §7.1
```

Actual diagnostics

```text
search_policy: ok
search_policy · invoked
search_policy · recorded
answer · verified
LangSmith · unavailable · 90d428fb-a687-4990-a967-94145ca17b2b
```

**Agent answer passed. Trace delivery failed verification.** The user reported that the dashboard was at eu.smith.langchain.com and the project was absent. The previous transport always selected api.smith.langchain.com. The [official region mapping](https://docs.langchain.com/langsmith/javascript/managed-agents-deploy#select-a-saas-region) associates the EU dashboard with eu.api.smith.langchain.com. This discrepancy is the leading hypothesis. The original diagnostic did not distinguish HTTP rejection from a transport exception. It cannot establish the cause or whether the service received the batch.

### Endpoint and API review

The [manual tracing guide](https://docs.langchain.com/langsmith/trace-with-api) describes single-run and multipart ingestion and API-key authentication. The [official Python client](https://github.com/langchain-ai/langsmith-sdk/blob/main/python/langsmith/client.py) also uses JSON POST to `/runs/batch` in `_post_batch_ingest_runs`. The adapter retains this one-request route, the [run hierarchy](https://docs.langchain.com/langsmith/run-data-format), project field and authentication header. This avoids changing the payload during the region retest. Live compatibility of this account, key and ingestion route remains to be established. Keys requiring an additional workspace header are outside this adapter's scope.

The adapter reads `LANGSMITH_ENDPOINT` from the environment first, then Colab Secrets. Exact strings select fixed hosts. One trailing slash is allowed. Omission defaults to US for compatibility. A blank or untrusted value disables export. Denied access to a Colab endpoint secret also disables export. Credentials in URLs, ports, paths, queries, fragments, alternate domains, dashboard URLs and plain HTTP are rejected. Redirects are never followed. No fallback to another region occurs on failure. Only a region label is displayed at setup.

### Failure categories

| Last turn category | Meaning and next check |
|---|---|
| authentication | HTTP 401. Check key validity and region. |
| permission | HTTP 403. Check workspace membership and ingestion permission. |
| timeout | Socket timeout or HTTP 408/504. Check service latency and connectivity. |
| network | DNS, TLS, connection or HTTP transport failure. Check access without disabling TLS. |
| api_request | Other rejected statuses including 400, 404, 429 and 5xx outside the timeout mapping, or an unexpected local request error. Check route, quotas and service status. |
| redirect | HTTP 3xx. The request stopped without forwarding the key. Check the configured origin. |

These are diagnostic categories, not definitive causes. The panel displays a category and UUID without response bodies, raw errors, redirects or credentials. If setup is unavailable, no request is sent. Check secret grants, project name and endpoint spelling before retrying.

### Regional offline results and next live check

**148 tests passed offline** including 119 Python, 12 panel, 11 original tracing and six regional tests. The previous tracing fixture now selects an allowed US host. A new negative test verifies that the old untrusted test URL prevents any connection. Other cases cover EU routing, Colab and environment precedence, missing or denied settings, malformed origins, redirects, status and exception categories, privacy and continued support responses. The EU panel rehearsal used mocked transport and blocked sockets. Live EU delivery was still unverified at that point.

Use a fresh runtime with the corrected notebook and the existing reader and OpenAI secrets. Set `LANGSMITH_TRACING=true`, `LANGSMITH_PROJECT=ferncastle-ex8-validation`, `LANGSMITH_ENDPOINT=https://eu.api.smith.langchain.com` and grant access to a dedicated EU workspace key under `LANGSMITH_API_KEY`. Run sections 1–7 including 6A. Require **configured · EU** before sending the same question as C-112. Save the safe outcome and new UUID. In the [EU dashboard](https://eu.smith.langchain.com/), confirm that the project contains that exact trace, inspect the graph, chat, policy search and validation steps, and check that private payloads are absent. A 2xx alone is insufficient. Record the new observation separately from the original attempt.

## Controlled live EU validation

**PASS for one live trace.** The user ran the [published regional notebook](https://github.com/amitbe6120/chatbot/blob/17a5a11a8dea8ec0c1aaada6a00a9b69df8a9860/EX8/Ferncastle_Support.ipynb) in Colab and manually verified the result in the EU dashboard. This observation is separate from the 148 automated tests above. The [user’s report](prompts/15_final_langsmith_live_validation.md) is the source of these observations. The user retained the screenshots. They were not independently reviewed here.

### Configuration troubleshooting

The first EU initialization displayed `Optional LangSmith tracing · unavailable · invalid`. A temporary Colab diagnostic returned these values.

- Environment variable exists: False
- Environment matches EU: False
- Secret accessible: True
- Secret matches EU: False
- Secret matches after trimming: True
- Detected region: invalid

The accessible `LANGSMITH_ENDPOINT` secret matched the EU origin only after trimming. The user manually removed surrounding whitespace without changing application code. This explains the invalid EU configuration. The earlier US-only delivery failure had no error category and its exact cause remains unknown.

```text
PASS | Support agent initialized for C-112
Optional LangSmith tracing · configured · EU
```

### Live exchange

C-112 asked **How long is the warranty on sofa frames?**

Actual answer

```text
Frames and structure 10 years sofas, armchairs, beds, tables, chairs, storage Our warranty covers defects in materials and workmanship, counted from the delivery date Under the warranty we repair or replace the defective part or item, at our choice.
Policy: §7.1
```

Colab diagnostics

```text
search_policy: ok
search_policy · invoked
search_policy · recorded
answer · verified
LangSmith · accepted · 43575bdf-bf49-4ce3-a746-a7f3bcf5fe6c
```

The response correctly gave the 10-year frame warranty and cited §7.1. Its wording read like a table row and ran several sentences together. Evaluate clarity and focus during official testing.

### EU dashboard verification

The user found the root run **Ferncastle support** in **ferncastle-ex8-validation**. The dashboard UUID `43575bdf-bf49-4ce3-a746-a7f3bcf5fe6c` exactly matched the Colab acknowledgement. The root outcome was `answer.verified`.

Observed run hierarchy and displayed durations

- LangGraph.agent: 2.71 seconds
  - chat: 2.71 seconds
- LangGraph.tools: 1.57 seconds
  - search_policy: 1.57 seconds
- LangGraph.agent: 5.28 seconds
  - chat: 5.27 seconds
- validation: 0.00 seconds

### Privacy and open questions

- The user inspected the `search_policy` run. The dashboard displayed **No inputs** and **No outputs**. Neither the search query nor the retrieved text appeared in those fields. The manual privacy check did not cover every run or field.
- The adapter deliberately excludes retrieved policy chunks and database rows from trace payloads. This warranty turn did not exercise a database lookup. During Stage 5.2, review the assignment’s T12 evidence requirements and determine how to collect the required evidence safely without exposing private records. All [T1–T15](tests.md) remain **Not Run**.
- The dashboard displayed a deprecated API endpoint warning associated with the existing API key. Whether the warning applies to this tracing implementation remains an open compatibility question.
