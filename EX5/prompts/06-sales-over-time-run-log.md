# Exercise 6 Task 2 run log

Built on the existing `exercise-6` branch, including Task 1 (`7e5e9e0`) and its two follow-up fixes. The repository uses timestamped migrations. The requested seed and receipt definitions are in `20261129201334_inventory_stage1_fixtures.sql` and `20261129201338_inventory_stage1_rpc.sql`. The existing equivalents of the demand and stockout helpers are `average_daily` and `stockout_date` in `stage3/inventory_tools.py`.

## Changes

- `20261207200000_inventory_exercise6_daily_sales.sql` adds `unmet_units` to the existing daily sales history. The owner-only clock RPC takes a target date and holds the active run's row lock. Each day receives due deliveries, records sales and unmet demand for every SKU, deducts actual sales, then moves the clock. All changes commit together. Replaying the same target leaves the clock and sales unchanged. Reset still restores the starting stock and historical seed data and clears orders and simulated sales.
- The seed provides each SKU's daily baseline. The acceptance quantities define the future weekday multipliers, from Sunday through Saturday, as 1.0, 1.1, 1.0, 1.0, 1.1, 1.2, 0.6. Fractional demand is rounded to the nearest whole unit with halves rounded up. The same weekly pattern repeats after March 15.
- The demand estimate counts actual sales plus recorded unmet demand to avoid treating stockouts as a drop in demand. It retains the existing previous-90-calendar-day bounds and supports older rows without an unmet quantity.
- Exercise 6 and Stages 2–4 use the target-date RPC. Gradio calculates the target from the date displayed at the time of the click. The Stage 1 notebook labels its original migration and demonstration as historical. The shared function definitions were synchronized into the later notebooks and Stage 3 was regenerated with its existing builder.
- `Inventory_Agent_Sales_Tests.ipynb` and `pytest.ini` collect seven notebook cells with nbval, including setup. They cover dates and counts for all products, the paper totals, unmet demand, sales after the deadline, same-day use of a receipt, the estimator window, rollback and retry, reset, and operator permissions.

## Verification

- Disposable PostgreSQL 17.4 with repository migrations and seed data. `python -m pytest -q` passed all seven collected cells. The updated Stage 2 suite passed 13 unit tests with fixtures and four PostgreSQL integration tests. The archived Stage 1 audit, transaction, and role checks passed on a Stage 1-only database, and the updated Stage 4 rollback-only order lifecycle passed against PostgreSQL.
- `python stage3/build_notebook.py`, its `--check` mode, and notebook schema and code compilation checks passed. `python stage3/verify_notebook.py` passed its scripted graph, mocked Data API preflight, and real local PostgreSQL checkpoint reconnect checks.
- Local Chrome and Gradio exercised the Exercise 6 clock and reset buttons using the real server-side operator and disposable PostgreSQL. The inventory service read the SQL snapshot directly in this test, and the graph checkpoint was stubbed. March 8 showed the updated date with 84 daily sales rows in PostgreSQL. The West order was received on March 4, paper stock was 120 after the 100-unit receipt and 140 units of sales, and reset cleared the simulated sales.
- The operator confirmed the live sales check in Supabase and Colab through Gradio. After resetting disruption, 20 paper reams remained on March 8 and 22 reams of unmet demand were recorded on March 9. The separate hosted delivery check remains unconfirmed.

## Reproduce locally

From `EX5`, use Python 3.12 or 3.13 and install the notebook dependencies in your test environment. For pytest alone, install `pytest nbval ipykernel pydantic 'psycopg[binary]'`. Set `TEST_DATABASE_URL` privately to an empty disposable PostgreSQL database with permission to create the demo roles, then run `python -m pytest -q`. The notebook rolls back its setup and tests. Use separate empty databases for the existing Stage 2 and Stage 3 integration checks.

## Verify in Supabase and Colab

1. In the existing demo project, confirm that its Stage 1–3 migrations are present. Apply `supabase/migrations/20261207200000_inventory_exercise6_daily_sales.sql` once through the project's migration workflow. The migration preserves the current run and does not backfill dates skipped before Task 2. Reset the demo from the UI to start this acceptance check on March 1.
2. Open the `exercise-6` version of `Inventory_Agent_Exercise_6.ipynb` in Colab and grant it access to its existing secrets. Run through **Launch**, including that cell. In Gradio, select **disruption** and click **Reset selected scenario**.
3. With no orders, advance 7 days. Confirm the displayed date is March 8. Ask for the paper sales on March 1–7 and the current on-hand quantity. Expect `20, 22, 20, 20, 22, 24, 12` and 20 reams on hand. Advance 2 more days. Confirm March 10, 20 paper reams sold March 8, 22 unmet March 9, and no March 10 sales row. Ask the agent to estimate paper demand. Expect `1802 / 90` reams per day across December 10–March 9.
4. To verify deliveries, reset **disruption** again. Enable order writes and give the agent a request to draft and send a 100-ream West paper order on March 1. Confirm the order has a March 4 due date. Advance 3 days to March 4 and verify that it is still pending. Advance 1 more day. The order should show receipt on March 4, the display should show March 5, and paper stock should be 178 after March 4 sales. Reset again to verify March 1, 160 paper reams, and no orders.
