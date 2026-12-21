# Stage 5.1 — LangSmith regional endpoint correction

The first live Colab verification was completed.



All preparation checks passed, including:\
Optional LangSmith tracing · configured



Customer: C-112



Question:\
How long is the warranty on sofa frames?



Actual answer:\
The warranty on frames and structure for sofas lasts 10 years.\
Policy: §7.1



Actual diagnostics:\
search_policy: ok\
search_policy · invoked\
search_policy · recorded\
answer · verified\
LangSmith · unavailable · 90d428fb-a687-4990-a967-94145ca17b2b



The agent works correctly, but trace delivery could not be confirmed.



The LangSmith dashboard screenshot confirms that my account uses the EU region (eu.smith.langchain.com). The current implementation targets the US API endpoint. The ferncastle-ex8-validation project is not visible.



Investigate this regional mismatch as the leading hypothesis, without claiming it is the confirmed cause until verified.



Requirements:

- Support LANGSMITH_ENDPOINT through Colab Secrets or environment variables.
- Support the official EU endpoint: [https://eu.api.smith.langchain.com](https://eu.api.smith.langchain.com)
- Preserve US endpoint compatibility.
- Restrict endpoints to explicitly trusted official HTTPS hosts to prevent credential leakage.
- Preserve redirect rejection and existing telemetry privacy controls.
- Add sanitized failure categories for authentication, permission, timeout, network and API request errors. Never expose credentials or raw response bodies.
- Review the current tracing API for compatibility with supported LangSmith endpoints.
- Preserve existing agent behavior and source integrity.
- Rerun all 142 existing tests and add regional configuration and security regression tests.
- Document the actual failed live verification and targeted correction.
- Update README and save this prompt as EX8/prompts/14_langsmith_endpoint_correction.md.

Keep official T1–T15 marked Not Run.



Implement and test locally. Do not stage, commit or push until I explicitly approve.



Report the findings, changes, test results, remaining limitations and exact Colab configuration required for the next live retest.
