# Stage 5.1 · Optional LangSmith tracing

**Local implementation and offline verification only.** No live trace has been verified. The [request](prompts/13_langsmith_integration.md) starts from [Stage 4 completion](https://github.com/amitbe6120/chatbot/commit/0378bc79f2aebe9fc861cf56fa0df72213a08301). The [support notebook](Ferncastle_Support.ipynb) still verifies nine modules from [the Stage 4.6 source](https://github.com/amitbe6120/chatbot/tree/d4206436d9d787ef5d31ef9e7af412a3dca733e1/EX8/src).

## Setup and scope

Use a fresh runtime for this exercise. In Colab Secrets grant the notebook access to the following settings. In local Jupyter the corresponding environment variables take precedence. Never print the settings, paste a key into a cell or put credentials in a chat.

| Setting | Behavior |
|---|---|
| LANGSMITH_TRACING | Only true, ignoring case and outer spaces, opts in. Missing or other values leave tracing disabled. |
| LANGSMITH_PROJECT | Use `ferncastle-ex8-validation`. Missing or blank selects that same default. A different name disables export. |
| LANGSMITH_API_KEY | Use a dedicated key for the intended US workspace with permission to ingest traces. Missing or rejected configuration leaves support available. |

Run sections 1–7 in order, including the adapter cell in 6A. The original reader and OpenAI settings remain necessary for live use. The original ranking check spends an embedding request. Only eligible support turns in this panel create traces. Standalone setup checks, sample selection and reset do not. The base Python Conversation remains unchanged. The wrapper runs its graph with automatic tracing disabled. In a shared environment a global tracing flag can enable unrelated instrumented software, so prefer Colab Secrets and a dedicated runtime.

## What crosses the boundary

The adapter creates one root per turn with nested LangGraph agent and tool nodes, model calls, invoked tool names and a validation summary. The model and tool wrappers surround the bound invocations and pass their original arguments and return values through locally. A fresh context prevents inheriting an ambient trace. Separate conversations never share a run tree. The configuration is reused across the panel's fictional customer switch.

| Visible to the tracing service | Excluded from run content |
|---|---|
| Fixed project and operation names, run types, random UUIDs, parent relationships, execution order, UTC timestamps and durations | Customer IDs, reusable conversation identifiers, order IDs, SKUs, profile fields, addresses and customer notes |
| Empty inputs, allowlisted diagnostic codes and final outcome, generic operation failure marker | Prompts, chat text, answers, messages, search queries, retrieved passages, record values, calculation operands and results, SQL, exception details and stack traces |
| Authentication header and normal network metadata at the HTTPS endpoint | Keys in run data, reader connection strings, environment dumps and arbitrary metadata |

A tool invocation can finish normally while access is denied. Inspect validation events for the distinction. Operation names and outcome codes can reveal the general topic or a denial. Restrict workspace access and retention accordingly. Reset and switch clear the local correlation display. They do not delete remote runs. The application-controlled reader scope and existing model data flow are unchanged.

## Delivery and limitations

The notebook constructs a small JSON batch using the [LangSmith run format](https://docs.langchain.com/langsmith/run-data-format) and [manual API instrumentation](https://docs.langchain.com/langsmith/trace-with-api). It posts once per eligible turn to the fixed US host `api.smith.langchain.com` at `/runs/batch`. It uses the Python HTTPS client with certificate verification, a three-second socket timeout, no redirects and no retries. The key is used for authentication only. No background queue or disk trace file is created. This synchronous request can add latency. A socket timeout is not a total deadline for DNS and all network operations.

The panel reports **configured**, **disabled** or **unavailable** at initialization. Configuration does not prove connectivity. **Last turn** shows a random root UUID and **accepted** for HTTP 2xx or **unavailable** for delivery failure. An acknowledgement does not establish that the trace was indexed or displayed. No raw response body is shown. The base agent still answers if delivery fails. Empty and credential-blocked inputs do not produce exported traces.

No token counts, costs, model contents or tool payloads are exported. The traced model span covers the bound chat invocation. Embedding and SQL operations are represented by their enclosing tools. The adapter uses the pinned graph's internal node methods and bound invocation interfaces. Review those interfaces when changing the source pin. Use a US workspace key that does not require an additional workspace selector. Other regional endpoints and self-hosting are outside this setup.

## Offline evidence

| Suite | Passed |
|---|---:|
| Existing Python tests | 119 |
| Existing panel tests | 12 |
| New tracing tests | 11 |
| Distinct checks | 142 |

The new checks exercise opt-in and disabled modes, missing and invalid settings, Colab lookup, sanitized nested payloads, blocked credentials, timeouts, redirects, safe tool and model errors, customer switching, reset and independent turn IDs. The full panel rehearsal used scripted replies, local fixtures and a mock transport. The installed LangSmith Run schema accepted the eight run objects from the simulated order-list turn. Repeated checks count once.

During an additional rehearsal an HTTP mock ended before the simulated Send click. This attempted a connection with a synthetic key and sanitized fixture telemetry. Delivery was not established. The corrected rehearsal kept the mock active through the click and blocked socket connections, with zero socket attempts. These checks do not establish real authentication, ingestion or dashboard visibility.

## Live verification after approval

1. Start a fresh Colab runtime with the three settings above. Require the original seven checks and a configured status. Use fictional fixtures only.
2. Submit a general warranty question. Expand Last turn, copy the UUID, then find that run in the intended LangSmith project. Inspect the root, LangGraph steps, chat, policy lookup and validation events. Check inputs and outputs for prohibited data.
3. Request an order list. Check for an owned-order tool and a different root UUID. Try a calculation request and check for a calculation span only if the agent actually called that tool. No tool call is guaranteed by the wording alone.
4. Switch customers and verify the cleared display. Submit another fictional question and confirm that no parent or identifier links it to the prior turn. Never paste a credential as a live test.
5. Set tracing to false, restart and repeat a benign question. Confirm that the agent answers without a trace ID. Record sanitized observations separately. Leave [T1–T15](tests.md) unexecuted.

If unavailable, check Colab access grants, the exact project name, key scope, US endpoint access and the network. If accepted but absent, check the workspace, time range, project filters and ingestion delay. Restart after changes. Do not print secrets, request headers or raw service errors.
