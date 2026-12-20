# Stage 3 · Live Colab validation

The [reported Colab run](prompts/03_live_colab_validation.md) verified persistent indexing and reader retrieval using [Ferncastle_Indexing.ipynb](Ferncastle_Indexing.ipynb). The [earlier local checks](README.md#local-validation) used simulated vectors for cache testing.

## Database and policy index

| Check | Live result |
|---|---|
| Database preflight | Both admin and reader connected. Each saw 15 customers, 30 products, 42 orders and 64 order items. |
| Business-table permissions | The reader could select rows and lacked INSERT, UPDATE, DELETE and TRUNCATE privileges. |
| Extraction | 7 PDF pages and 11 main sections produced 26 section-aware chunks totaling 12,640 characters. The chunks retained section identifiers, headings, page ranges and policy context. |
| Embeddings | `text-embedding-3-small` used 3,010 input tokens to generate 26 new document embeddings. |
| Persistence | The index transaction committed 26 rows to `ferncastle_rag.policy_chunks` in Supabase. |
| Policy access | The read-only connection retrieved all 26 chunks. Policy write restrictions passed verification. |
| Direct lookup | `section("5")` returned 5.1, 5.2, 5.3, 5.4 and 5.5. `section("5.1")` returned only 5.1. |

The token count covers document indexing. The run report did not include query token totals or an unchanged second indexing run.

## Retrieval diagnostics

The notebook ranked chunks by cosine similarity and returned the top five for each of 12 queries. A supported query earned HIT when all its expected references appeared in those five results.

| Query group | Outcome | First-ranked cosine similarity |
|---|---|---|
| 11 supported queries | 11 HIT, 0 MISS. All 15 of 15 expected section references appeared. Every query ranked a required section first. | 0.5214–0.7401 |
| 1 unsupported pet insurance query | REVIEW | 0.1756 |

The policy does not cover pet insurance, yet nearest-neighbor search still returned passages. REVIEW flags the query for manual inspection. It provides no evidence that an agent would refuse to answer. One unsupported example is insufficient to choose a reliable cutoff, so retrieval keeps the existing top five without a hard similarity threshold.

The 15 expected references measure retrieval coverage. The separate [T1–T15 agent scenarios](tests.md) remain **Not Run**.
