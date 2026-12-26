$efficient-development

Work in chatbot/ex9. Reuse the existing starter.py and recipes.json.

Before coding, report in one line whether the global AGENTS.md was loaded
as an instruction source. If you cannot verify this, say so. Then save
the approved text below verbatim as ex9/memory-design.md.

Implement the approved design in a Google Colab notebook with a LangGraph
diagram. Use the starter's Supabase setup, Colab Secrets, and test helpers.
Make the notebook runnable from a fresh Colab session and keep the
low-cost model name in one place.

Prepare T1–T8 from the assignment in order, with show_store after each
test and a clear restart point after T5. Run available local checks.
Report what passed and what still requires a live Colab run. Save this
implementation prompt, including the approved design, as ex9/prompt.md.
Keep changes within ex9.

Approved memory-design.md:

# What's for Dinner? — Memory Design

The dinner agent remembers household restrictions and meals that were
actually eaten. Long-term memory lives in Supabase through PostgresStore.
PostgresSaver keeps conversation history separately.

## Household restrictions

**What it stores.** Explicit household allergies and dislikes. For
example, Adam is allergic to nuts and Tom dislikes mushrooms.

**Structure.** The namespace is `(family_id, "restrictions")`. The key
combines the normalized person, restriction type, and ingredient, such as
`adam:allergy:nuts`. The value contains `person`, `type`, and `ingredient`.

**Write.** The model calls a memory tool when the user explicitly reports
a household allergy or dislike. The tool validates the fields and writes
the record under the family supplied by the runtime context.

**Read.** The recipe tool reads the household restrictions whenever it
filters recipes. A memory read tool also retrieves restrictions when the
user asks directly what the agent knows about the household.

**Change.** Repeating the same restriction updates its existing record.
An explicit report that the restriction no longer applies deletes the
matching record. In T6, the report that Adam's doctor cleared the nut
allergy deletes `adam:allergy:nuts`. Uncertain wording leaves the record
in place and prompts a clarification.

## Dinner history

**What it stores.** Meals the family reports eating, including meals
outside the recipe catalog. For example, Tomato Pasta eaten on March 1
and ordered pizza eaten on March 2 both belong in the history.

**Structure.** The namespace is `(family_id, "dinners")`. The key
combines the meal date and normalized dish name, such as
`2027-03-01:tomato-pasta`. The value contains `date` and `dish`.

**Write.** The model calls a memory tool after an explicit report that
a meal was eaten. The code resolves relative dates such as “yesterday”
from `today` in the runtime context. If the meal date is unclear, the
agent asks before saving.

**Read.** The recipe tool uses dinner history to exclude any dish eaten
today or in the preceding six days. A dish eaten exactly seven days ago
is eligible again. A separate history lookup answers questions about
past meals. “Last week” means the previous Monday-through-Sunday period.

**Change.** Repeating the same dish and date updates the same record.
Eating the same dish on a different date creates a new record.

## Turn processing and family isolation

The runtime supplies `family_id` and `today` on every call. Tools obtain
the family from that context. The checkpoint identity combines the
family ID and thread ID so conversation history is isolated by household.

When a message includes both a memory update and a question, the graph
completes the write or deletion before the relevant read. This lets the
recommendation in T6 use Adam's updated allergy status immediately.

The recipe tool filters `recipes.json` in Python using the time limit,
household restrictions, temporary restrictions for the current request,
and recent dinner history. For the supplied catalog, the vegan filter
excludes recipes tagged with meat, fish, dairy, or eggs. Recommendations
are limited to dishes returned by the tool. If the tool returns no
matches, the agent says so. Memory writes happen during the turn, with
no post-conversation reflection step.

## What stays out of long-term memory

- A suggested omelette stays out of dinner history because nobody
&#x20; reported eating it.
- The guest's vegan diet applies to one dinner and stays in the current
&#x20; conversation rather than becoming a household restriction.
- “I'm exhausted” describes a temporary state and adds no household fact.
- “I only have ten minutes” is a time limit for the current recommendation.

## Rejected alternative

We considered storing one free-text summary per family. A summary could
mention both a suggested omelette and an eaten pizza, forcing the model
to reinterpret that distinction whenever it checks dinner history.
Structured records let the code filter meals by date and let the agent
delete a specific allergy without rewriting unrelated household facts.
