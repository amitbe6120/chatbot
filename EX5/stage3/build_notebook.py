"""Build the self-contained stage 3 notebook from its reviewed Python sources."""

import argparse
import ast
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "Inventory_Agent_Stage_3.ipynb"
MIGRATION_GLOB = "*_inventory_stage3_order_snapshot.sql"

INTRO = """# Inventory Agent Exercise · Stage 3

Run in a Python 3.12 or 3.13 Colab runtime. Grant notebook access to five Colab Secrets: `OPENAI_API_KEY`, `OPENAI_MODEL`, `SUPABASE_URL`, `SUPABASE_KEY`, and `SUPABASE_DB_URI`. Set a tool-calling model available to your account and use the service-role key for your selected Supabase project. Use its **session pooler** URI on port **5432**, with SSL and a URL-encoded password. Keep all secret values in Colab Secrets.

The initialization cell makes one small OpenAI tool-call preflight request and verifies the database schemas. Re-run initialization after a runtime restart. For a new scenario, reset the demo and save the printed thread ID. For an existing conversation, skip reset and paste that saved ID into the restore cell. Reset gives the demo a new run UUID and leaves earlier conversation history readable. Tools bound to an earlier run cannot operate on the new run. Use a single notebook session per active demo run.

The example cells carry explicit per-turn analysis or replenishment settings. The graph displays agent replies, tool arguments, and tool results. Scenario sends are simulated in the database. Run the outcome check before retrying after an error.
"""

SETUP = """import sys

if sys.version_info[:2] not in {(3, 12), (3, 13)}:
    raise RuntimeError(f"Python {sys.version.split()[0]} detected. Choose a Python 3.12 or 3.13 Colab runtime.")
%pip install -q langgraph==1.2.12 langgraph-prebuilt==1.1.3 langchain-core==1.8.5 langchain-openai==1.1.12 openai==2.54.0 langgraph-checkpoint==4.3.0 langgraph-checkpoint-postgres==3.2.1 supabase==2.27.2 pydantic==2.14.4 'psycopg[binary]==3.3.3' psycopg-pool==3.3.3 orjson==3.13.0
"""

OPERATOR_CELLS = [
    ("Initialize and preflight", "session = InventoryGraphSession.from_colab()\n"),
    ("Reset a scenario and create a new thread", """
selected_scenario = "disruption"  # disruption, anomaly, consolidation, budget, injection
message_seed = None  # Set an integer to replay supplier messages (requires the Task 3 migration).
reset_selected_scenario = False  # @param {type:"boolean"}
if reset_selected_scenario:
    run_id = session.reset_scenario(selected_scenario, message_seed)
    thread_id = make_thread_id(run_id)
    graph = session.graph(thread_id)
    print("Save this thread ID for future notebook sessions:", thread_id)
else:
    print("Reset skipped. Set reset_selected_scenario = True or tick its checkbox, then rerun this cell.")
"""),
    ("Run the scenario prompt", """
run_selected_prompt = False  # Set True once for the new scenario.
if run_selected_prompt:
    case = SCENARIOS[selected_scenario]
    run_turn(graph, thread_id, case["prompt"], allow_orders=case["allow_orders"])
"""),
    ("Check persisted outcomes", """
# Uncomment after a scenario run or if a write outcome is uncertain.
# display(outcome_checks(session, graph, thread_id))
"""),
    ("Restore a saved conversation after a restart", """
saved_thread_id = ""  # Paste the full saved thread ID.
if saved_thread_id:
    thread_id = saved_thread_id
    graph = session.graph(thread_id)
    show_saved_conversation(graph, thread_id)
"""),
    ("Follow up in the same thread", """
follow_up = ""  # An empty prompt leaves the conversation unchanged.
follow_up_requests_replenishment = False  # Enable only when this prompt requests order writes.
if follow_up.strip():
    run_turn(graph, thread_id, follow_up, allow_orders=follow_up_requests_replenishment)
"""),
    ("Advance the clock, receive deliveries, and sell inventory", """
target_date = ""  # ISO date, such as 2026-03-05 to process March 1–4.
if target_date:
    print("Simulated date:", session.advance_clock(thread_id, date.fromisoformat(target_date)))
else:
    print("Clock unchanged. Enter the target date explicitly.")
"""),
    ("Close connections", """
# Uncomment when finished with the graph session.
# session.close()
"""),
]

VERIFICATION = """The isolated inline graph test passed with Python 3.12 and a scripted model. It covered visible messages and tool results, the exact 13-tool allowlist, analysis policy, stable keys, and uncertain writes. The PostgreSQL test restored the conversation on a fresh connection, isolated a new thread, and refused checkpoint version drift. The hosted service-role snapshot exposed the expected order during a rolled-back transaction.

Run the scripted tests locally with `python3.12 stage3/verify_notebook.py`. To repeat checkpoint testing, explicitly set `TEST_DATABASE_URL` to a fresh empty disposable PostgreSQL database. The hosted OpenAI preflight, session-pooler connection from Colab, and five live-model scenario runs still require execution with your Colab Secrets.
"""


def markdown(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(keepends=True)}


def code(source):
    compilable = "".join(line for line in source.splitlines(keepends=True) if not line.startswith("%pip"))
    ast.parse(compilable)
    return {"cell_type": "code", "metadata": {}, "source": source.splitlines(keepends=True),
            "execution_count": None, "outputs": []}


def source_file(name):
    text = (ROOT / "stage3" / name).read_text(encoding="utf-8")
    return re.sub(r"(?ms)^# BEGIN LOCAL IMPORTS\n.*?^# END LOCAL IMPORTS\n", "", text)


def build():
    migrations = list((ROOT / "supabase" / "migrations").glob(MIGRATION_GLOB))
    ledger = "Install the stage 3 order snapshot before running the notebook."
    if migrations:
        migration, = migrations
        ledger = (f"The stage 3 order snapshot is stored as `EX5/supabase/migrations/{migration.name}`. "
                  "It adds existing orders to the service-role snapshot for reconciliation. "
                  "The checkpoint schema uses the pre-applied stage 1 version 0–9. Apply the Exercise 6 daily-sales migration before using the clock control. The target date becomes today and is processed on the next advance.")
    cells = [markdown(INTRO), code(SETUP), markdown(ledger)]
    for title, filename in (
        ("Deterministic inventory calculations and Supabase tools", "inventory_tools.py"),
        ("System instructions and explicit LangGraph graph", "inventory_graph.py"),
        ("Checkpoint persistence and notebook controls", "inventory_runtime.py"),
        ("Scenario prompts and acceptance checks", "scenarios.py"),
    ):
        cells.extend((markdown(f"## {title}"), code(source_file(filename))))
    for title, source in OPERATOR_CELLS:
        cells.extend((markdown(f"## {title}"), code(source.lstrip("\n"))))
    cells.append(markdown(f"## Verification\n\n{VERIFICATION}"))
    return {
        "nbformat": 4, "nbformat_minor": 4, "cells": cells,
        "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                     "colab": {"provenance": []}},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    payload = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if parser.parse_args().check:
        if DESTINATION.read_text(encoding="utf-8") != payload:
            raise SystemExit("Regenerate Inventory_Agent_Stage_3.ipynb from the Python sources.")
    else:
        DESTINATION.write_text(payload, encoding="utf-8")


if __name__ == "__main__":
    main()
