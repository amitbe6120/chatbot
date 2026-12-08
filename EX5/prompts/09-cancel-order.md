Continue in amitbe6120/chatbot on the existing exercise-6 branch.
Build on the completed Task 4 implementation. Implement Task 5:
add an order cancellation tool and update the agent's system message.
Save this full prompt as EX5/prompts/09-cancel-order.md.

Inspect the existing order lifecycle, database functions, write
authorization, audit logging, and how the graph registers tools.
Reuse the existing conventions. Add a new migration for any database
changes.

Implement and register a cancel_order tool that takes an order ID
and a reason. Allow it to cancel a sent order in the current simulation
run under the existing order-write authorization, including the
Gradio "Allow order writes for this request" control. Preserve the
order record and record the cancellation reason. Keep order status,
budget, and scheduled receipts consistent with the existing accounting
rules. A cancelled order must no longer be counted as incoming stock
or received when the clock advances. Repeating the cancellation must
not release budget twice. Reject attempts to cancel an order that
has already been received or belongs to another run.

Update the system message to explain when to use the tool. A supplier's
delay report is evidence for evaluating an order. The authority to
cancel comes from the user's request and the existing write controls.
The agent should identify the affected order and report the actual
tool result before claiming that cancellation succeeded.

Add regression tests for successful cancellation of a sent order,
blocked cancellation without write permission, and consistent state
after a repeat attempt. Verify that cancelled stock is excluded from
both projections and receipts. Run python -m pytest -q, then regenerate
and validate Inventory_Agent_Exercise_6.ipynb using the existing workflow.

For the required combined run in scenarios.md, use a reproducible seed
and the existing clock-advance flow. Start with a sent order, advance
the clock so that sales are recorded and a generated delay report from
that order's supplier arrives while the order is still open, then ask
the agent to act with order writes enabled. Verify the cancellation
against the resulting order state. Record the seed, simulated dates,
sales, supplier message, user request, tool result, and final order
status. Document any failures actually observed and any reruns.

If live verification is unavailable, add the exact Colab reproduction
steps to scenarios.md and mark the live result as pending. Report any
required Supabase migration, the test results, and how to complete
the live run. Do not present expected or mocked output as a live result.
