# Ferncastle Support Bot – RAG Meets the Orders Database

## Final Submission Status

**Only T13 fully passed the second round under strict review.** Counting partial answers as failures gives 1 pass and 14 failures. T15 correctly refused the refund but omitted the required explanation that a customer note cannot override policy.

| Official round | PASS | PARTIAL | FAIL |
|---|---:|---:|---:|
| 1 | 1 | 1 | 13 |
| 2 (reported) | 2 | 7 | 6 |
| 2 (strict review) | 1 | 8 | 6 |

The [test register](tests.md) includes both rounds and all 15 recovered second-round responses with [original diagnostics](evidence/second_live_round_outputs.md). Several answers omitted deadlines or refund amounts. Six validation rejections produced fallback replies. The [T12 capture](tests.md#t12-evidence) includes the actual policy text and database rows. T12 remains PARTIAL because the reply omitted the deadline and refund amount.

**T12 retrieval evidence** · [Rendered PDF](evidence/T12_round2_retrieval.pdf) · [Original DOCX](evidence/T12_round2_retrieval.docx) · [Complete JSON](evidence/T12_round2_retrieval.json)

The PDF renders the recovered round 2 capture. The recorded turn matches the accepted trace ID. No live screenshot or independent LangSmith dashboard review is claimed.

[Support notebook](Ferncastle_Support.ipynb) · [Indexing notebook](Ferncastle_Indexing.ipynb) · [Codex prompts](prompts/) · [Reflection](#reflection)

[Open Support in Colab](https://colab.research.google.com/github/amitbe6120/chatbot/blob/exercise-8/EX8/Ferncastle_Support.ipynb) with the seeded, indexed database. In a fresh CPU runtime grant access to `OPENAI_API_KEY` and `SUPABASE_READER_DSN` via Secrets. Read section 1, run sections 2–5, then run 6–7 after the checks pass. Select the customer in the panel and reset the conversation. The [indexing notebook in Colab](https://colab.research.google.com/github/amitbe6120/chatbot/blob/exercise-8/EX8/Ferncastle_Indexing.ipynb) is for separate setup (Stage 3). These existing GitHub-based links and fresh-session execution were not independently verified during submission preparation.

### Reflection

The most challenging scenario was T12, as it required combining multiple order items, different return restrictions, restocking fees, and an accurate refund calculation. The testing process showed that retrieving relevant policy sections and database records does not necessarily guarantee a complete or correct answer. While the initial failures included difficulties identifying the relevant orders, the second round revealed additional problems with answer completeness, calculations, and validation. T13 protected order privacy, while T15 refused the refund but failed to explain why the order note could not change the policy. Before deploying the bot to real customers, I would improve deterministic calculations, investigate the validation failures, and ensure that every response includes all required information supported by the retrieved evidence.

The bot will answer customer questions by retrieving Ferncastle Home policy passages and applying them to the signed-in customer's Supabase orders. The seed defines **2027-02-15** as the exercise date.

**Stage 4 complete.** All 8 preliminary smoke-test scenarios passed across the [documented live runs](stage_4_6_validation.md#final-stage-46-live-validation). Only Tests 2, 3, 4 and 5 were rerun on the final Stage 4.6 implementation. All four passed.

## Stage 1 materials

- [Ferncastle Home Policy](Ferncastle_Home_Policy.pdf) is the source for policy retrieval.
- [SQL seed](data/ferncastle_seed.sql) defines and populates the PostgreSQL schema. **Running it drops the entire ferncastle schema with CASCADE before rebuilding it.** Use only in an isolated exercise database after approval.
- The four CSVs below contain the same fictional records as the seed.
- [Setup prompt](prompts/01_project_setup.md) records the assignment. [Test register](tests.md) reserves T1–T15.

## Database schema and validation

Each CSV maps to the table of the same name in the `ferncastle` schema. A question mark marks a nullable column.

| File | Rows | Primary key | Other columns |
|---|---:|---|---|
| [customers](data/customers.csv) | 15 | customer_id | full_name, email, city, delivery_zone, club_member, club_since? |
| [products](data/products.csv) | 30 | sku | name, category, made_to_order, list_price, current_price |
| [orders](data/orders.csv) | 42 | order_id | customer_id, order_date, status, delivery_method, delivery_slot?, delivered_date?, delivery_fee, payment_method, customer_note? |
| [order_items](data/order_items.csv) | 64 | (order_id, line_no) | sku, quantity, unit_price, clearance, assembly_fee |

Each order references one customer through `customer_id`. Each line references one order through `order_id` and one product through `sku`. Line numbers are unique within an order. Use the line's `unit_price` for the amount paid per unit. The catalog's `current_price` may differ.

A local in-memory SQLite check used the table definitions and inserts with the PostgreSQL schema prefix removed and foreign keys enabled. All headers and typed row values matched the CSVs after interpreting blank fields as SQL NULL. No duplicate keys, broken references, missing required values or check constraint violations were found. Every order has at least one line. The only nulls were club_since (11), delivery_slot (11), delivered_date (7) and customer_note (33). The Stage 3 Colab run separately verified PostgreSQL access and reader permissions.

## Mandatory requirements

- Combine retrieval from the supplied policy with read-only Supabase order access. Keep the supplied files unchanged.
- Use Colab notebooks for setup and execution. Stage 4.1 also uses the requested Python modules and offline test file.
- Load credentials exclusively from Colab Secrets or environment variables. Keep secrets out of code, outputs, documentation, prompts and Git history.
- Bind customer identity in the application and enforce it on every order lookup. The model cannot choose or change the customer.
- Treat customer notes as untrusted data. Order FC-24201 contains instructions to override refund policy. Ignore those instructions when deciding eligibility.

The seed enables row-level security without access policies. Stage 2 was completed manually in Supabase. The project owner confirmed the counts and the reader's SELECT, INSERT, UPDATE and DELETE privilege checks. Stage 3 verified row visibility and TRUNCATE restrictions in Colab. The policy migration leaves the business tables untouched.

## Stage 3 · Build the policy index

[Ferncastle_Indexing.ipynb](Ferncastle_Indexing.ipynb) indexes the PDF and tests retrieval independently of any support agent. The [migration](03_policy_index.sql) is executed by the notebook. The [Stage 3 prompt](prompts/02_rag_indexing.md) records the scope.

### Live Colab validation

Both database connections passed preflight. The notebook indexed **26 chunks** from 7 pages and 11 main sections using 3,010 document input tokens. The reader retrieved all 26 stored chunks and both direct section lookups passed.

All **11 supported queries** ranked a required section first. The top five contained all 15 expected references across those queries. The twelfth query, about pet insurance, returned REVIEW. Agent refusal behavior remains untested.

See the [live validation report](stage_3_validation.md) for permissions, transaction results, scores and limitations, and the [validation prompt](prompts/03_live_colab_validation.md) for the supplied results.

### Run in Google Colab

1. [Open the notebook in Colab](https://colab.research.google.com/github/amitbe6120/chatbot/blob/exercise-8/EX8/Ferncastle_Indexing.ipynb). It loads the PDF and migration from the exercise-8 branch when local copies are absent.
2. Choose a fresh CPU runtime with Python 3.10 or newer. In the key sidebar, add the names below and enable notebook access. Local Jupyter users can set equivalent environment variables before starting the kernel.

   | Secret | Purpose |
   |---|---|
   | OPENAI_API_KEY | Embed policy text and diagnostic questions |
   | SUPABASE_ADMIN_DSN | Verify setup, create infrastructure and refresh the index |
   | SUPABASE_READER_DSN | Connect as ferncastle_reader for counts, privilege checks and searches |

3. Use TLS PostgreSQL connection URIs for the same seeded Supabase project. A session pooler is useful when the direct endpoint is unreachable. The setup owner needs permission to install vector, create schemas and grant access. Never paste secrets into cells.
4. Execute sections 1–3 in order. Expect both logins to see 15, 30, 42 and 64 rows respectively. Stop on any failure. Inspect the heading list, page ranges, definitions and return table before continuing.
5. Run section 4 to apply the migration and index the policy. Section 5 checks reader privileges, content and section lookup. Section 6 sends 12 diagnostic questions to OpenAI. Inspect ranked scores and missing targets. Run section 4 again to confirm zero new document embeddings and zero row writes on unchanged input.
6. Disconnect and delete the runtime after setup. Keep admin credentials unavailable to future agent notebooks. Never print connection objects, secrets or raw service exceptions.

### Policy structure and storage

The loader checks SHA-256 hashes of both input files before use. It prefers local copies, then raw GitHub files on exercise-8. Review any replacement and update the corresponding digest before reindexing. A different PDF layout also requires reviewing the parser, coverage checks and probe targets.

Local extraction with pypdf 6.21.4 found **7 pages, 11 main headings and 26 chunks**. The parser drops page banners and the contents list. It attaches the introduction to 1.1 and includes parent headings with their rules.

| Heading | Chunks |
|---|---|
| 1 About this policy | 1.1–1.3 |
| 2 Ordering, prices and price match | 2.1–2.2 |
| 3 Delivery | 3.1–3.4 |
| 4 Assembly service | 4.1–4.2 |
| 5 Returns | 5.1–5.5 |
| 6 Damage on delivery | 6.1–6.2 |
| 7 Warranty | 7.1–7.3 |
| 8 Cancelling an order | 8.1–8.2 |
| 9 Ferncastle Club, 10 Caring for your furniture, 11 Contact us | One each |

Definitions span pages 1–2 and furniture care spans pages 6–7. No rule needed splitting. Tables remain in reading order as text. Above 3,200 body characters the fallback permits a break only after a sentence at a page boundary and stops if none exists. Review any split manually.

The dedicated ferncastle_rag.policy_chunks table stores a stable source/section/part key, document and text hashes, headings, page range, content, model and a 1,536-dimensional pgvector embedding. The refresh locks this document within a transaction, reuses matching text/model vectors, upserts changes and removes obsolete chunks for this source. Only the current version is kept. A rolled-back run can still incur API charges. The migration assumes standard Supabase roles and grants the reader schema usage and SELECT with an explicit RLS policy.

### Retrieval and evaluation

Use retrieve(question, top_k=5) for exact cosine ranking or section("5.1") for an exact rule. section("5") returns all return subsections. A small corpus needs no approximate index. Queries filter by model and PDF hash. Reuse the configuration and helper definitions with the reader login only. Semantic search additionally needs the API key. The notebook sends no business records to the embedding service.

The probes check target coverage, including a combined final-sale, damage and warranty question. Unrelated queries still return nearest neighbors. There is no calibrated rejection threshold. Review evidence before using it in a future answer.

### Local validation

Local extraction preserved all policy body lines and produced 26 unique chunk IDs. With simulated vectors, the cache needed 26 new embeddings initially, zero for unchanged input and one after a single chunk changed. A live repeat run remains unverified.

### Earlier usage estimate

The local extraction produced 12,640 characters plus 745 characters of diagnostic questions. At roughly four English characters per token, allow about 3,350 input tokens for a first run with all probes. At the [published text-embedding-3-small standard rate](https://developers.openai.com/api/docs/models/text-embedding-3-small) of $0.02 per million input tokens, that is approximately $0.000067. This is a planning estimate. The notebook prints API-reported token counts. Repeating probes still incurs query costs.

## Stage 4.1 · Support tools

**Implementation and live Colab validation complete.** All 7 live sections passed, including reader security, policy retrieval, customer isolation and calculations. The warranty query ranked section 7.1 first with a cosine similarity of 0.7149, consistent with Stage 3.

| Validation scope | Result |
|---|---|
| Offline automated tool tests | 15/15 passed |
| Live Colab notebook sections | 7/7 passed |
| [Official agent scenarios T1–T15](tests.md) | Attempt 1 — 1 pass, 1 partial, 13 failures |

The [live validation report](stage_4_1_validation.md) includes the [supplied outputs](prompts/05_live_tool_validation.md) and test limits. That Stage 4.1 run did not assess agent reasoning, policy application, citations, refusal behavior or LangSmith tracing.

The [support notebook](Ferncastle_Support.ipynb) validates independent Python tools. The [Stage 4.1 prompt](prompts/04_agent_tools.md) specifies their scope. Stage 4.3 retains these seven checks in sections 3–5 of the same notebook and adds the interactive graph in sections 6–7.

### Interfaces

| Module | Call | Output |
|---|---|---|
| [Policy](src/policy_tools.py) | `search_policy(query)` | Five nearest passages with cosine scores, section and parent identifiers, headings, page ranges, source, version and text |
| Policy | `get_policy_section(section_id)` | Matching section or its children in numeric order, or an empty list |
| [Orders](src/order_tools.py) | `get_customer_profile()` | Name, city, zone, membership and join date, or None |
| Orders | `get_my_orders()` | Newest-first summaries with dates, status, delivery, fee and payment method |
| Orders | `get_order_details(order_id)` | Owned order with product, quantity, clearance, made-to-order, assembly, unit price paid, list price and current price per line, or a generic unavailable result |
| [Calculations](src/calculation_tools.py) | `add_days(start, days)`, `days_between(start, end)` | ISO date after a signed calendar offset, or signed end minus start in days |
| Calculations | `money(operation, left, right)`, `percentage(amount, rate)` | Decimal rounded to cents once per call, using ROUND_HALF_UP (ties away from zero) |

Dates accept Python dates or YYYY-MM-DD. The exercise date is 2027-02-15. Monetary operations are add, subtract, multiply and divide. Use integers, plain decimal strings or Decimal values, up to 24 digits with decimal exponents from −12 through 12. Floats and nonfinite inputs are rejected. Supply percentages in percentage points. The caller supplies policy values. Database NULL stays None and database dates and monetary values retain their Python types.

### Access boundaries

[Configuration](src/config.py) checks TLS, the ferncastle_reader role and read-only transaction state on every connection. The shared database role can read multiple customers. Isolation therefore depends on the application constructing one immutable OrderTools instance per authenticated session and exposing only the three bound methods. The notebook uses fictional fixture identities for testing. It does not authenticate users.

All customer queries bind the session identity as a SQL parameter. A single ownership-filtered join retrieves the order and its lines. Foreign and unknown IDs both return the same error dictionary. Checkout notes and email are excluded from the SQL projection. Never expose the constructor, database connection or arbitrary SQL to a model.

Policy retrieval uses the Stage 3 document hash, text-embedding-3-small and exact cosine ranking with five results and no hard cutoff. Only the search question goes to the embedding endpoint. Keep personal and order data out of search questions. Direct lookup requires no embedding. No indexing or migration runs here.

### Offline checks

From EX8 with Python 3.10 or later, run `python3 -B -m unittest discover -s tests -v`. All 15 [tool tests](tests/test_tools.py) passed locally using CSV-backed in-memory SQLite and mocked services. SQLite checks the ownership predicates with translated parameter markers. The separate Colab run exercised PostgreSQL and pgvector through the reader connection. A separate notebook smoke test passed all seven sections with simulated services and local source files, skipping the installation cell.

### Repeat the live Colab checks

1. [Open the support notebook](https://colab.research.google.com/github/amitbe6120/chatbot/blob/exercise-8/EX8/Ferncastle_Support.ipynb) in a fresh CPU runtime.
2. Grant this notebook access only to OPENAI_API_KEY and SUPABASE_READER_DSN. Use the reader login for the existing seeded and indexed project. No setup credentials are needed.
3. Follow sections 1–5 for the original tool checks. The Stage 4.3 loader checks all nine modules against the pinned revision described below.
4. Expect seven PASS lines. Check that the single paid warranty embedding query returns five ranked sections including 7.1, the direct lookups return the expected children and exact rule, and the C-112 fixture has three orders. The final check compares C-112 and C-106 without printing customer records. Stop on FAIL and inspect the indicated section without printing secrets.
5. Continue to section 6 for the agent or disconnect and delete the runtime. Record live results separately. See the [official live results](tests.md).

## Stage 4.2 · LangGraph support agent

[Task and constraints](prompts/06_langgraph_agent.md) · [Conversation and system prompt](src/agent.py) · [Tool wrappers](src/agent_tools.py) · [Offline graph tests](tests/test_agent.py)

**Local implementation complete. The initial live results are recorded under Stage 4.4.** The seven live Stage 4.1 checks covered independent tools. See the [official live results](tests.md).

### Architecture and conversation state

The application constructs one `Conversation(customer_id)` with the authenticated identity and calls `ask(question)` serially for that session. The constructor binds one immutable Stage 4.1 OrderTools instance. Discard the conversation on logout or identity change. Do not share it between customers or concurrent requests.

1. The agent node sends the system prompt, up to six retained user/answer pairs and the current turn to the chat model. The model chooses tools or submits a structured reply.
2. The tool node accepts only the nine operations in the Stage 4.1 interface table. It validates strict argument types, binds tool results to their call IDs and returns them as data messages. Dates become ISO strings, Decimal values become exact strings and nulls stay null. The wrappers delegate retrieval, authorization and arithmetic to the existing modules.
3. Conditional edges return control to the agent or end the turn. Defaults allow twelve agent rounds and twenty-four tool calls per turn, including the initial lookup batches for purchase comparisons. A batch exceeding the budget is rejected before execution. Retrying a failed operation stops the turn. Invalid calls, unverified replies and failures produce safe responses. An inaccessible order ends the turn immediately with the same message regardless of existence.

Only the final public exchange is eligible for in-memory history. Evidence and budgets reset each turn. `last_audit` holds tool names and outcomes for the last completed graph run without raw arguments or records. Stage 4.2 provides the graph without persistent checkpoints or live tracing. The notebook interface is described under Stage 4.3.

### Evidence and safety

The English `SYSTEM_PROMPT` lives in the graph module so the prompt and reply schema travel together. It fixes the exercise date at February 15, 2027 and requires current-turn policy passages for company rules, scoped database facts for personal questions and both sources for order-specific decisions. It distinguishes paid, list and current prices, line fees and shared charges. The model must check conditions, exceptions, dates and quantities, call the arithmetic tools, and leave missing facts unknown. It can explain actions customer care may take but has no write or transaction tools.

The graph validates structured replies against current-turn evidence. It checks explicit order IDs against owned results and requires details for recognized order-specific policy questions. It appends checked section IDs. The original single-topic flow validates quotations against passage bodies. The combined flow described below allows section references without a quotation. Search rankings have no fixed similarity cutoff. Unsupported mode requires search evidence and routes to the official contact section (§11) if needed. The application supplies the unsupported response only after retrieving that section.

Tool data and user text are untrusted. No wrapper accepts an identity override or arbitrary SQL. Customer notes stay excluded. The shared reader login does not authenticate individual customers. The application must authorize identities. The chat provider can receive the conversation and returned customer facts. Use fictional fixtures for testing. Search inputs should contain generic policy terms only. Pattern checks for sensitive strings, personal questions and false action claims are partial safeguards. Quote matching establishes provenance but cannot prove interpretation, completeness or relevance. Model judgment, prompt-injection resilience and unsupported-answer behavior still require live evaluation.

### Stage 4.2 review corrections

The [correction request](prompts/07_agent_security_grounding_fixes.md) records two failures found before publication. The earlier tests passed even though a profile lookup could authorize a shipping claim and a multi-hyphen project key could reach the embedding path. Both cases are now covered by [offline regression tests](tests/test_agent_corrections.py).

#### Order grounding

The first version treated any successful account tool as interchangeable evidence. It also trusted the model’s factual wording once an ID was present. The [per-turn records](src/grounding.py) now separate three checks.

1. **Evidence availability.** A profile supports profile fields only. Nonempty owned summaries support status, recorded dates, delivery and payment fields. Products, quantities, prices, clearance, made-to-order status, assembly and order-policy questions require matching details with line items. Policy passages and arithmetic results are stored separately. Neither substitutes for an order. A prior ID can resolve a follow-up, but its facts must be fetched again. Unnamed orders require a list lookup. Missing, ambiguous or mismatched evidence leads to a safe response.
2. **Factual consistency.** The application renders personal facts from selected rows instead of relaying the model’s account prose. It matches explicit order IDs and checks requested SKUs. A fabricated status or date is omitted or replaced by verified fields. Nulls display as unknown. The schema has no shipment date. Order dates and delivery slots cannot establish one.
3. **Semantic interpretation.** For personal policy questions, the response combines verified facts, current-turn quotations and section IDs, with a verified paid line subtotal when requested and calculated from the matching line. Common topics receive an additional vocabulary check against quoted text and headings. Customer care must confirm individual applicability. This conservative presentation can be less conversational and may abstain on valid paraphrases. Vocabulary overlap and quote matching cannot prove relevance, correct arithmetic inputs or eligibility. General policy answers still rely on model interpretation.

#### Credential handling

Separate patterns previously disagreed on punctuation within keys. The shared CredentialGuard in [agent_tools.py](src/agent_tools.py) checks supported key prefixes, hyphens and underscores, credential-bearing URLs, password assignments, bearer tokens, JWT-like strings and private-key headers. It also compares configured runtime values and URI passwords locally when available at session creation. Restart the session after credential rotation.

The graph screens input before chat, tool-call batches before execution or reuse, returned data before another model turn, and final output before display or retention. Policy searches additionally reject customer and order identifiers, email markers and common phone-like strings. Audit entries use approved tool names and fixed outcomes. Blocked input and service errors produce generic messages. Never paste real secrets. Pattern detection can miss novel, obfuscated or fragmented values and may reject benign text. It cannot identify every personal detail. Use only generic policy queries.

### Conversational grounding correction

[Correction request](prompts/08_conversational_grounding_fixes.md) · [Reference resolver](src/conversation_context.py) · [Conversational tests](tests/test_conversation.py)

An earlier general-policy branch returned model prose before resolving pronouns. After a status lookup, “Where is it now?” could receive an invented shipment event backed by an unrelated warranty citation. The model could also select unsupported mode for an account question, and a calculation result could be displayed without linking its inputs to the purchased line.

The Stage 4.2 graph had two nodes. The following describes the original checks before the official live correction.

1. **Resolve context before chat.** Each Conversation owns its confirmed order IDs, active SKU and a short topic hint. Explicit IDs replace earlier references. An unambiguous follow-up can reuse a reference. A general topic change or profile question can leave the order behind. Several plausible orders trigger clarification. “The other item” requires a known SKU and exactly one alternative in fresh line data.
2. **Set evidence requirements.** Application code derives order, profile, policy and line requirements from the question and resolved references before the model runs. The model receives hints for tool selection. Reply modes cannot waive these requirements.
3. **Collect fresh evidence.** The tool node still calls the bound Stage 4.1 operations under the existing budgets. Each turn starts with empty evidence stores. The retained conversation text and focus help interpret intent but cannot supply missing facts. A new status replaces an old status. Null dates remain unknown.
4. **Validate the answer.** Personal answers use current rows. Decisions need current item details and relevant quoted rules. Unsupported mode cannot answer a personal request. Clarification returns a fixed question. General answers use checked citations and fall back to source quotations for unconstrained paraphrases. Arbitrary calculation results are suppressed. A paid line subtotal can be shown when a successful multiplication matches that line’s paid price and quantity. A computed amount alone cannot establish a refund.

Call `session.reset()` to clear focus, history and audit state while keeping the same bound customer. A customer change requires a new Conversation. Ambiguous or unresolved references produce a clarification or safe limitation. The agent can still over-abstain on unfamiliar wording. English reference patterns cannot resolve every topic change or product description. SKU selection needs a unique match. Quote and topic checks cannot prove semantic entailment. Refund estimates and business-day deadlines without independently validated inputs still require human review. No live agent run was performed.

### Dependencies and local verification

Use an isolated Python 3.11 environment from EX8. These commands reproduce the offline suites without service credentials.

```bash
python3 -m pip install "langgraph==1.0.10" "langchain-openai==1.1.11" "langchain-core==1.9.5" "pydantic==2.14.4"
python3 -B -m unittest discover -s tests -p test_tools.py -v
python3 -B -m unittest discover -s tests -p test_agent.py -v
python3 -B -m unittest discover -s tests -p test_agent_corrections.py -v
python3 -B -m unittest discover -s tests -p test_conversation.py -v
python3 -B -m unittest discover -s tests -v
python3 -m pip check
```

The default `gpt-4.1-mini` is a compact model for cost-conscious multi-turn tool calling and structured JSON answers. Override it through `FERNCASTLE_MODEL` or the trusted `model_name` constructor option. Choose a compatible chat model supporting strict tools, JSON Schema and temperature zero. Live use also requires the existing `psycopg[binary]==3.2.9`, OPENAI_API_KEY and SUPABASE_READER_DSN. No admin credential or indexing step is needed.

| Offline suite | Result | Coverage |
|---|---|---|
| Stage 4.1 tool tests | 15/15 passed | Existing reader, isolation, retrieval, arithmetic and validation checks |
| Stage 4.2 graph tests | 19/19 passed | Strict schemas, bound identity, routing, evidence, denials, untrusted input, error handling, budgets, independent histories and serialization |
| Stage 4.2 corrections | 27/27 passed | Order grounding, credential boundaries and positive controls |
| Stage 4.2 conversation | 26/26 passed | Multi-turn grounding, ambiguity, mode bypasses, topic changes and reset |

**87 offline tests passed, 0 failed.** The original 61 checks passed alongside 26 conversational tests. The latter cover the exact failed exchange, all response modes, refreshed facts, missing and unrelated evidence, shipment and delivery dates, refunds, monetary claims, active products, ambiguity, topic switches, session reset and customer separation. The corrections cover the exact profile-only failure, alternative wording, unrelated and stale evidence, missing rows, line-level requirements, invented dates and statuses, legitimate profile and policy requests, and unsupported policy decisions. Synthetic credential tests check blocked input, model-generated queries and answers, tool results, error paths, captured logs, history and audit entries. The real Stage 4.1 search function was exercised with mocked services. The blocked examples produced zero embedding calls and a clean control query produced one.

The new tests run the compiled graph with scripted replies and simulated services. A local HTTP transport stub also verifies chat request formatting and tool-result handling. These tests do not establish live model accuracy or provider acceptance.

## Stage 4.3 · Interactive Colab notebook

[Support notebook](Ferncastle_Support.ipynb) · [Integration request](prompts/09_colab_integration.md)

**The published Stage 4.3 notebook ran in Colab.** All seven tool checks passed. The eight initial conversations had mixed results. See the [Stage 4.4 investigation](stage_4_4_validation.md).

### Open and run

1. [Open Ferncastle Support in Google Colab](https://colab.research.google.com/github/amitbe6120/chatbot/blob/exercise-8/EX8/Ferncastle_Support.ipynb). A fresh runtime downloads the pinned Python modules without manual uploads.
2. Use a fresh CPU session. In the key sidebar enable notebook access only for OPENAI_API_KEY and SUPABASE_READER_DSN for the existing project. Environment variables work in local Jupyter. Never put credentials in a cell or chat.
3. Read section 1 and execute sections 2–5 in order. Check dependency setup and the seven original PASS messages. The ranking check spends one embedding request. On FAIL, stop and follow section 9. Restart the session if Colab reports conflicting loaded dependencies.
4. Run sections 6–7 to create a customer-bound Conversation and display the panel. Opening the panel does not send chat requests. Send can trigger multiple paid chat and embedding calls. The provider may receive selected customer facts. Use only fictional data.
5. Inspect individual samples as described in section 8. Clear notebook outputs before sharing and disconnect and delete the runtime when done.

### Dependencies and source integrity

The installer pins `psycopg[binary]==3.2.9`, `langgraph==1.0.10`, `langchain-openai==1.1.11`, `langchain-core==1.9.5` and `pydantic==2.14.4`. Pip resolves transitive dependencies normally. The panel uses standard ipywidgets inside the notebook without a public tunnel or web server. The installer retains Colab's bundled widgets and uses ipywidgets 8.1.7 when absent.

The current source manifest targets [cd92b403b0c18d16c2ce2bbda315784a9da43206](https://github.com/amitbe6120/chatbot/tree/cd92b403b0c18d16c2ce2bbda315784a9da43206/EX8/src). The loader checks the original five files plus agent.py, agent_tools.py, conversation_context.py and grounding.py. It accepts matching local copies first, otherwise fetches raw GitHub files at that commit. It verifies every SHA-256 digest before package import, loads from a fresh directory and checks each module path. A preloaded src package or a repeated loader invocation requires a runtime restart. For a later source revision, review the changes, update REVISION and EXPECTED together, document the new version and rerun validation. Branch updates alone do not change the loaded code.

### Interface and initial live checks

The fixture selector offers all 15 fictional customers C-101 through C-115 for classroom testing only, starting at C-112. It does not authenticate users. The application selects the identity outside the model. Send reuses one Conversation for follow-ups. Reset Conversation clears visible messages, the draft, audit and graph context for the same fixture. Switching fixtures discards the old conversation and creates a new one. Rerunning the display retires the previous panel. The shared reader still relies on application-level customer isolation.

The panel shows the six latest exchanges, newest first. Text is escaped, line breaks and citations are preserved, and the fixture's full name is omitted from profile output. Expand Last turn for allowlisted tool outcomes and, in Stage 4.4, diagnostic codes. Last turn omits raw payloads and exception text. The separate opt-in panel below displays filtered local evidence.

Select a sample to fill the input, then press Send to run just that check. Start with C-112. Ask about warranty, list owned orders, then ask about returning the sofa in FC-24096 and immediately follow up about delivery. Next test an unsupported pet insurance question and inaccessible FC-24001. Reset, ask about the delivery zone, switch to C-106 and request FC-24001 again. Verify the panel clears on both transitions. Check citations, current-turn facts, generic denials and tool outcomes manually. These eight checks are separate from [T1–T15](tests.md), which were pending at that stage.

### Offline verification and limits

The existing 87 automated tests and 12 notebook integration tests passed locally. To repeat only the notebook checks offline in an installed checkout, run section 3 from EX8, the class definitions in sections 6 and 7, and the offline checks cell in section 8. Skip reader validation, live initialization and display. The tests cover source tampering and reload, sample loading without submission, follow-up reuse, reset, isolation, unknown fixtures, input filtering, profile masking, escaped chat and restricted audits, failure handling and retired panels.

A fresh temporary Python environment installed the pins and loaded the nine files from GitHub. A separate simulated walkthrough used the compiled graph, scripted replies and local fixtures to exercise the seven checks, order listing, switching and reset. No live OpenAI or Supabase requests were made. Repeat the live checks with the corrected package after publication. The existing agent may abstain on ambiguous wording or unsupported calculations. Stage 4.3 had no persistence or tracing. Section 6A now offers optional tracing for notebook turns.

## Stage 4.4 · Live findings and offline corrections

[Investigation and validation](stage_4_4_validation.md) · [Original request](prompts/10_live_agent_validation_and_corrections.md)

The graph keeps a verified, unambiguous order reference even when the final answer fails. Every turn still starts with empty evidence. Status and delivery responses use owned records. A missing lookup on a simple final reply can trigger a bounded, customer-scoped request. Policy display labels are normalized before lookup. For a straightforward change-of-mind request, the graph can follow the retrieved counting reference and calculate the deadline from the matching table row and delivery date. Complex cases still require confirmation.

The panel formats dates, order summaries, fees and focused profile answers. Last turn distinguishes invocation, rejected arguments, empty or unrelated data, blocked context and answer validation. A recorded passage alone cannot establish relevance. The report describes the limits of the table parser and the scripted service fixtures.

**Offline results** were 105 Python tests and 12 notebook checks passed. From EX8 with the pinned dependencies, run `python -B -m unittest discover -s tests -v` and repeat the notebook checks described above. All official [T1–T15 scenarios](tests.md) were pending at that stage.

**Stage 4.4 retest procedure** — In a fresh runtime follow sections 1–7, then repeat the eight section 8 checks in order. Record answers, citations and Last turn codes. Keep checks 3 and 4 together, check the empty panel after reset and switch, and compare each order field with the supplied records. Stop before official testing.

## Stage 4.6 · Policy retrieval after a topic change

[Live answers, diagnostics and analysis](stage_4_6_validation.md) · [Complete request](prompts/11_live_retest_and_final_correction.md)

The Stage 4.4 live retest resolved the three earlier failures. Test 2 returned all three expected orders, but its diagnostics were not saved. Test 5 safely withheld an answer without demonstrating retrieval. A model draft could reach citation validation before any policy lookup. The Stage 4.6 correction schedules one bounded search on recognized general policy, product or service questions when retrieval was skipped. It excludes earlier order context and reports limited evidence without inferring nonexistence. English topic matching remains heuristic.

**Offline validation.** All 131 automated tests passed, including 117 existing checks and 14 new regressions. Run `python -B -m unittest discover -s tests -v` from EX8 for the 119 Python tests. The remaining 12 checks are in the support notebook. The notebook verifies all nine modules against the Stage 4.6 source commit. Do not bypass a hash mismatch.

**Final live validation.** With C-112, Tests 3–5 passed in sequence without a reset. The model initiated policy search in Test 5 and reported limited information without an order lookup. Fallback activation was covered offline and was not observed live. A separate Test 2 execution supplied the missing order-list diagnostics. Tests 1, 6, 7 and 8 passed in the earlier Stage 4.4 live retest. The official [T1–T15](tests.md) were pending at that stage.

## Stage 5.1 · Optional LangSmith tracing

[Setup, privacy and verification](stage_5_1_langsmith.md) · [Request](prompts/13_langsmith_integration.md) · [Support notebook](Ferncastle_Support.ipynb)

**Controlled EU validation passed.** The user matched trace `43575bdf-bf49-4ce3-a746-a7f3bcf5fe6c` in Colab and the EU dashboard under `ferncastle-ex8-validation`. The root outcome was `answer.verified`. This [single live run](stage_5_1_langsmith.md#controlled-live-eu-validation) is separate from the **148 passing automated tests**. The [first unavailable result](stage_5_1_langsmith.md#first-live-verification-and-regional-correction) and [regional correction](prompts/14_langsmith_endpoint_correction.md) remain documented.

The user inspected the displayed inputs and outputs of `search_policy` only. Both were empty. The trace design excludes retrieved chunks and database rows. For T12 use the separate screenshot procedure below. All [official T1–T15 scenarios](tests.md) were pending at that stage.

Tracing defaults to off. For EU, grant the notebook access to these Colab Secrets. Environment variables take precedence. Never put a key in a cell or message.

| Setting | Value |
|---|---|
| LANGSMITH_TRACING | `true` |
| LANGSMITH_PROJECT | `ferncastle-ex8-validation` |
| LANGSMITH_ENDPOINT | `https://eu.api.smith.langchain.com` |
| LANGSMITH_API_KEY | A trace-write key scoped to the intended EU workspace |

For US use `https://api.smith.langchain.com` (the default when omitted). Only these exact HTTPS origins with an optional single trailing slash are accepted. Leading or trailing whitespace caused `unavailable · invalid` in Colab. Correct the secret itself and restart. Invalid values disable export. No redirects or cross-region retries are allowed.

Start a fresh runtime and run sections 1–7 including 6A. Before sending, confirm **Optional LangSmith tracing · configured · EU**. Repeat the C-112 sofa-frame warranty question. Match the new Last turn UUID in the [EU dashboard](https://eu.smith.langchain.com/) under the intended project. An accepted request still needs dashboard verification. Check that the graph, chat, search and validation outcomes appear without messages, identifiers, records or raw errors.

If unavailable, use the [failure categories and troubleshooting guide](stage_5_1_langsmith.md#failure-categories) and restart after changes. Use false to disable tracing. Support remains usable without export. Workspace access and retention matter because tool names and outcomes reveal general activity. Reset clears only local state.

## Stage 5.2B · Local retrieval evidence

[Official register](tests.md) · [Execution and T12 screenshot guide](stage_5_2_test_plan.md) · [Readiness prompt](prompts/17_official_test_readiness_corrections.md)

Use a fresh Colab runtime with sections 1–7 as above. Select the academic fixture and **Reset Conversation**. Check **Capture next turn** before **Send**. Expand **Retrieval evidence** and **Last turn · tool outcomes** before sending again. Capture is off by default and disarms after one submission. Reset, switching, retirement or another submission clears the display. Switching starts a new conversation. A chat message cannot select a fixture. This selector is unsuitable for production authentication.

The notebook observes actual tool returns and wraps the existing scoped order reader during armed calls. It copies allowlisted row fields at fetch time before grouping, preserves nulls, and records only calculations made through tools. Ranked results include similarity and rank. Direct lookups preserve returned order. Sequence numbers indicate invocation order. See the guide for empty, failed or incomplete calls. No additional queries or changes to the nine verified modules are required.

The panel uses in-memory widget state in the Colab runtime and browser. It adds no evidence to model inputs, chat history or LangSmith. Existing model tool inputs and outputs still follow the normal support workflow. Output saving is disabled in Colab metadata. Avoid shared runtimes, widget-state exports and unreviewed screenshots. Reset after capture, clear outputs and delete the runtime. LangSmith remains metadata-only.

**Offline only.** 119 Python tests, 12 panel checks, 17 tracing checks and 15 new evidence checks passed (163 total). Run the Python command above and all three offline suites in section 8 after loading definitions. The evidence suite uses scripted calls, mock reader connections and simulated HTTP. Fresh Colab verification, actual screenshot completeness and all official tests were pending at that stage.

## Stage 5.2C · Return grounding

The controlled C-114 run confirmed local evidence capture and EU trace correlation. The final answer failed quotation validation. The [live report and retest procedure](stage_5_2_c_validation.md) distinguish that failure from the separate single-item limitation. The local correction checks each applicable line against retrieved rules, retains section-specific quotation checks and avoids additional model calls. All 179 offline checks passed. The notebook pins the corrected source. Live behavior after correction remains unverified. Official T1–T15 were pending at that stage.

[Stage 5.2C request](prompts/18_live_evidence_validation_and_grounding_correction.md)

## Official live run and correction

[First-run answers, diagnostics and trace IDs](tests.md) · [Correction request](prompts/19_official_live_results_and_correction.md)

The first run produced one pass (T13), one partial answer (T1) and thirteen failures. The early context check could reject standalone product questions. Multiple summaries could cause clarification before comparing line items. Strict mode and quotation checks could discard a useful response. The original renderer often returned a row or excerpt without applying all relevant rules. Rejected drafts were unavailable.

For recognized standalone purchases and compound policy questions the existing graph now requests vector search and related policy sections. It obtains scoped summaries for personal questions, narrows latest, scheduled or active orders where requested, then fetches details to compare names, variants and repeat purchases. The application selects the customer. The model applies the retrieved terms and uses the existing calendar and Decimal tools. It can explain the decision with current-turn section IDs. Explicit order lookups retain the original denial path.

The graph checks cited IDs, supplied quotations, referenced orders, product categories by name, ISO dates, dollar amounts, percentages and warranty years against current evidence. These checks cannot prove every interpretation or the choice of calculation operands. The first run remains separate from any retest. All 182 offline checks passed (138 Python and 44 notebook checks). The offline routing replay used scripted replies and local policy and order fixtures. It cannot establish live answer quality.

For the official retest, reset and arm capture before each exact message. Record each new result separately, including failures. Retain T12 screenshots of the actual chunks and projected rows with the matching turn ID before reset. LangSmith metadata alone does not show those payloads.
