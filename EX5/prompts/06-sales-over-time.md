Continue in the existing amitbe6120/chatbot repository on the exercise-6
branch, building on the completed Task 1 commit 7e5e9e0. Implement only
Task 2: continue selling inventory as the simulated clock advances.
Save this complete prompt as EX5/prompts/06-sales-over-time.md.

Inspect the existing clock-advance flow in the notebook and the Gradio UI.
Read the seed migration (002_inventory_seed.sql), inventory_receive_due
in migration 003, and project_stockout and demand_from_sales in
inventory_tools.py. Identify the existing sales schema, test commands,
and notebook generation workflow before editing.

Implement daily sales in the shared clock-advance flow so the notebook
and Gradio use the same behavior. Add a new migration for database
changes. Use the existing Supabase project and seed data.

Acceptance criteria

1. The simulated date is "today, not yet sold." Advancing from A to B
   processes days A through B-1. On each processed day, receive deliveries
   due that day before applying that day's sales.
2. For each processed day, record one sales row per product. Calculate
   demand from the seed's base amount and weekday factor. Sell up to the
   available stock, record the unmet portion, and never let stock go
   below zero. Continue the same pattern beyond March 15.
3. Starting March 1 with no orders, advancing to March 8 records daily
   sales for March 1–7. Paper sells 20, 22, 20, 20, 22, 24, and 12 reams,
   totaling 140, and has 20 reams left on March 8.
4. Advancing again to March 10 sells the remaining 20 reams on March 8
   and records 22 reams of unmet demand on March 9.
5. A delivery due on a processed day can be sold that same day.
6. estimate_demand on March 10 uses the preceding 90 days, excluding
   March 10 and including the newly recorded sales.

Keep clock advancement and scenario reset as human controls. Ensure
clock advancement keeps the clock, receipts, sales, and inventory
consistent if a write fails or the operation is retried. Verify that
resetting a scenario gives a clean starting state for a new run.

Add discoverable pytest tests for the acceptance criteria. Task 1's
python -m pytest -q collected no tests, so confirm that this command
now collects and runs the new tests. Also run the existing checks.
Update any earlier tests or demonstrations that assumed the clock
could move without sales. In the run log, list what changed and why.

Regenerate and validate Inventory_Agent_Exercise_6.ipynb and any other
notebook affected by the shared code, using the repository's existing
workflow. Check that Gradio's clock control still works with the updated
flow. Report which checks ran against a live database and which used
fixtures or mocks. If live Supabase or Colab verification is pending,
provide the exact steps to verify it and keep credentials out of the
repository and logs.

Finish by reporting the migration, changed files, test results, and
any remaining verification steps. Stop after Task 2.
