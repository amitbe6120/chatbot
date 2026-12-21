# Stage 5.1 — LangSmith Integration

Stage 4 is complete and published.



Branch: exercise-8\
Baseline commit: 0378bc79f2aebe9fc861cf56fa0df72213a08301



Integrate LangSmith tracing into the existing Ferncastle support agent and Google Colab notebook.



Requirements:

1. Use secure, optional configuration through LANGSMITH_API_KEY, LANGSMITH_TRACING and LANGSMITH_PROJECT. Use ferncastle-ex8-validation as the project name.
2. Enable inspection of model calls, LangGraph execution, policy retrieval, order tools, calculations and validation outcomes.
3. Inspect and control what information is transmitted to LangSmith. Protect credentials, personal information, customer isolation and sensitive database content. Use non-sensitive trace correlation identifiers.
4. Preserve existing agent behavior, security controls, notebook interface, seven tool checks, dependency pins and immutable source integrity verification.
5. Add a clearly labeled LangSmith setup section to the existing Colab notebook. The agent must remain functional when tracing is disabled or unavailable.
6. Preserve and rerun all 131 existing automated tests. Add offline tests for tracing configuration, privacy, credential filtering, customer isolation and notebook integration. Mock external network operations.
7. Create EX8/stage_5_1_langsmith.md and EX8/prompts/13_langsmith_integration.md. Update EX8/README.md with setup instructions, trace verification, privacy controls and troubleshooting.
8. Preserve all instructor files and previous validation reports. Keep official T1–T15 marked Not Run.

Report the implementation, modified files, test results, visible and hidden trace information, remaining limitations, Git status, proposed publication sequence and instructions for live verification.



Do not claim successful live tracing based on offline tests.



Implement and test locally. Do not stage, commit or push until I explicitly approve.



Do not start official T1–T15 testing yet.
