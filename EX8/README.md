# Ferncastle Support Bot – RAG Meets the Orders Database

The bot will answer customer questions by retrieving Ferncastle Home policy passages and applying them to the signed-in customer's Supabase orders. The seed defines **2027-02-15** as the exercise date.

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
- Implement in Google Colab-compatible notebooks with dependency setup in cells.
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

## Remaining work

In a later stage, implement customer-scoped order access and the support agent. The official T1–T15 scenarios remain **Not Run**.
