Continue in amitbe6120/chatbot on the existing exercise-6 branch.
Use the completed Task 3 implementation as the baseline. Implement
only Task 4: make reorder_point and plan_orders account for incoming
orders from their arrival dates. Save this full prompt as
EX5/prompts/08-orders-by-arrival-date.md.

Inspect reorder_point, plan_orders, and project_stockout in
inventory_tools.py, along with the existing order fixtures and tests.
Reuse the date-aware projection logic where it fits. Preserve the
public tool interfaces and the simulation's day convention: a delivery
is available before demand on its arrival day. A later delivery cannot
cover demand on earlier days.

Add regression tests for all of the following:

1. Starting March 1, paper has 80 reams on hand and a sent order of
   200 reams due March 12. The projection shows a stockout on March 5.
   With a 3-day lead time, reorder_point reports paper below its reorder
   point. It must not use 280 reams as the inventory position for that
   decision.
2. Starting March 1, paper has its usual 160 reams, a sent order of
   200 reams due March 12, and $300 of remaining budget. plan_orders
   warns that its proposed quantity covers less than the deadline needs.
   Verify that the warning also appears with no sent order and when
   the sent order arrives after the March 15 deadline.
3. With no outstanding orders, the existing disruption scenario with
   North's reported delay still proposes 520 reams from West for $2,937.
   Keep this fixture deterministic so random messages from Task 3 do
   not change the inputs.

Run python -m pytest -q and confirm that all earlier tests still pass.
Regenerate and validate Inventory_Agent_Exercise_6.ipynb using the
repository's existing workflow. If a database change is necessary,
add a new migration and explain why.

Report the changed files and the result of each acceptance test.
Include the steps for reproducing the checks in the notebook, and
identify any live checks that are still pending. Stop after Task 4.
