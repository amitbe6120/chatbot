# Stage 5.1 — Final Live LangSmith Validation Documentation

The controlled live EU LangSmith validation was completed successfully.



Published baseline commit:\
17a5a11a8dea8ec0c1aaada6a00a9b69df8a9860

## 1. Configuration troubleshooting

The initial EU configuration returned:



Optional LangSmith tracing · unavailable · invalid



A temporary Colab diagnostic produced:

- Environment variable exists: False
- Environment matches EU: False
- Secret accessible: True
- Secret matches EU: False
- Secret matches after trimming: True
- Detected region: invalid

This confirmed that the LANGSMITH_ENDPOINT secret contained leading or trailing whitespace.



The secret was corrected manually without modifying the application code.



Successful initialization:



PASS | Support agent initialized for C-112\
Optional LangSmith tracing · configured · EU

## 2. Actual live validation

Customer: C-112



Question:\
How long is the warranty on sofa frames?



Actual answer:



Frames and structure 10 years sofas, armchairs, beds, tables, chairs, storage Our warranty covers defects in materials and workmanship, counted from the delivery date Under the warranty we repair or replace the defective part or item, at our choice.\
Policy: §7.1



Actual diagnostics:



search_policy: ok\
search_policy · invoked\
search_policy · recorded\
answer · verified\
LangSmith · accepted · 43575bdf-bf49-4ce3-a746-a7f3bcf5fe6c



The answer was factually correct and cited the relevant policy section. However, its wording was somewhat raw and should be evaluated during official testing.

## 3. Dashboard verification

The user manually confirmed the following in the EU LangSmith dashboard:

- Project: ferncastle-ex8-validation
- Root run: Ferncastle support
- Trace UUID: 43575bdf-bf49-4ce3-a746-a7f3bcf5fe6c
- Exact UUID match between Colab and LangSmith.
- Successful trace visibility.
- Root outcome: answer.verified

Observed trace hierarchy and timings:

- LangGraph.agent: 2.71 seconds
  - chat: 2.71 seconds
- LangGraph.tools: 1.57 seconds
  - search_policy: 1.57 seconds
- LangGraph.agent: 5.28 seconds
  - chat: 5.27 seconds
- validation: 0.00 seconds

## 4. Privacy verification

The user inspected the search_policy run in the LangSmith dashboard.



Observed:

- Input: No inputs
- Output: No outputs

This confirms that the inspected tool's displayed inputs and outputs do not expose the search query or retrieved policy content.



Do not claim that every field of every live run was manually inspected.



The dashboard also displayed a deprecated API endpoint warning associated with the existing API key. Its relationship to the current tracing implementation has not been established.



Document this as an open compatibility consideration.

## 5. Documentation requirements

Update:

- EX8/README.md
- EX8/stage_5_1_langsmith.md

Save this complete prompt as:

- EX8/prompts/15_final_langsmith_live_validation.md

Document the actual results, troubleshooting process, confirmed UUID, dashboard observations and remaining limitations.



The user has retained screenshots of the live dashboard. Do not fabricate or claim to have inspected screenshot files that are not available locally.



Preserve the distinction between the 148 automated tests and the successful controlled live validation.



Also document that the privacy-controlled traces do not display retrieved policy chunks or database rows. Review the assignment's evidence requirements during Stage 5.2 so that the required T12 evidence can be collected safely.

## 6. Restrictions

- Documentation changes only.
- Do not modify the agent, tools or notebooks.
- Preserve all previous validation evidence.
- Do not expose credentials.
- Keep official T1–T15 marked Not Run.
- Do not start Stage 5.2 yet.
- Do not stage, commit or push until explicitly approved.

Report the exact documentation changes, verification results, remaining limitations and final Git status.
