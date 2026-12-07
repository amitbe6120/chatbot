Continue the inventory agent project in the existing repository,
amitbe6120/chatbot. Implement only Task 1 of the extension exercise:
a Gradio interface for the existing inventory agent.

Before making changes, inspect the Git status and repository structure.
Identify the completed version of the previous exercise and the existing
workflow for regenerating and validating the notebook. Create or reuse
an exercise-6 branch based on that completed version. If local changes
or an ambiguous base make switching branches unsafe, report the Git state
before switching. Save this full prompt in prompts/05-gradio-ui.md.

Review inventory_agent.py and the notebook sections for resetting a scenario
and advancing the simulated clock. Reuse open_agent, new_thread_id,
turn_config, and run_turn as appropriate. Connect Gradio to the same
LangGraph graph, tools, and Supabase project used by the notebook.

Requirements

1. A user can type a request in the browser and receive the agent's response.
2. Reloading the page restores the conversation and lets the user continue
   in the same thread. Reuse the existing checkpoint mechanism and persist
   the thread ID across page reloads.
3. Provide a scenario selector, a button to reset the selected scenario,
   and a control to advance the simulated clock. Reuse the existing
   simulation operations. Reset and clock advancement must be available
   through the UI only as human controls and must never be registered
   as model tools.
4. Display the simulated date, the remaining budget, and the orders for
   the current run. Refresh these values after each agent answer, scenario
   reset, and clock advance.
5. Load API keys and the database password from Colab Secrets or environment
   variables. Do not request secrets through the UI or include real credentials
   in the code, notebook, documentation, or output. Use placeholders such as
   <your-project-ref> in shared examples. The model must never be able to
   execute arbitrary SQL.
6. Check whether the existing conversation persistence is sufficient before
   changing the database. If a database change is required, add a new migration
   using the repository's existing naming and numbering conventions.

Add brief launch instructions and update the project's dependencies as needed.
Run python -m pytest -q, then regenerate and validate the notebook using the
repository's existing workflow.

Verify that the UI returns an agent response, continues the same conversation
after a browser reload, resets the selected scenario, advances the clock,
and refreshes the displayed simulation state. If a live check requires
credentials or a runtime you do not have, report which checks passed, which
remain pending, and how to run the pending checks in Colab.

Finish by reporting the branch name, the files changed, the verification
results, and how to launch the interface. Stop after Task 1.
