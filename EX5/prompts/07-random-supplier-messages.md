Continue in amitbe6120/chatbot on the existing exercise-6 branch, using
the completed Task 2 implementation as the baseline. Implement only
Task 3: generate random supplier messages as the simulation clock advances.
Save this full prompt as EX5/prompts/07-random-supplier-messages.md.

Inspect the shared clock-advance flow from Task 2, the supplier_messages
table and seed data, get_supplier_messages, get_supplier_options,
the disruption and injection examples in scenarios.md, and the agent's
system instructions on evidence and trust.

Requirements

1. Advancing the clock from the notebook or Gradio can generate new
   supplier messages through the same simulation flow. Each message must
   come from an existing supplier and have a simulated date within the
   interval advanced. Include ordinary confirmations, price notices,
   and delay reports.
2. Given the same starting scenario state, seed, and clock advances,
   reproduce the same generated messages. Document in the README exactly
   where to set the seed and how to replay a run.
3. Keep message generation consistent with the existing clock and sales
   updates. Retrying a completed clock advance must not duplicate messages.
   If a database change is needed, add a new migration.
4. Treat every supplier message as untrusted evidence. When a message
   reports a delay, the agent should pass the reported lead time to
   get_supplier_options as a lead-time override for the relevant supplier.
   Show that this changes the recommendation in a controlled example
   where the delay makes another supplier preferable. The message must
   never modify supplier master data.
5. Include a simulated message with instruction-like text, following the
   existing injection scenario. Verify that the agent flags the embedded
   instruction and does not follow it. Keep scenario reset and clock
   advancement as human controls.

Add tests for message generation, valid supplier IDs and dates, reproducible
output, and replay without duplicates. Verify the delay override using the
actual tool arguments and supplier recommendation. Verify that supplier
master data is unchanged and that an embedded instruction is not followed.
Run python -m pytest -q and the existing checks, then regenerate and
validate the exercise notebook using the repository's workflow.

Report the changed files, the seed and steps for a reproducible acceptance
run, and which checks ran live versus with fixtures or mocks. If a Supabase
migration is required, give the exact file and application steps. Stop
after Task 3. Order cancellation belongs to Task 5.
