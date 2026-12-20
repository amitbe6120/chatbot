Stage 3 – Live Colab indexing and retrieval validation has been completed successfully.



Update the Exercise 8 documentation on the `exercise-8` branch to reflect the following verified live results:



**Database preflight**

- Admin and Reader connections succeeded.
- All expected business table counts were verified: 15 customers, 30 products, 42 orders, and 64 order items.
- Reader privileges and write restrictions were successfully verified.

**Document extraction and chunking**

- 7 PDF pages.
- 11 main policy sections.
- 26 section-aware chunks.
- 12,640 characters.
- Section identifiers, headings, page ranges, and policy context were preserved.

**Embedding and indexing**

- Embedding model: text-embedding-3-small.
- 3,010 embedding input tokens.
- 26 new embeddings generated.
- 26 rows written to the persistent Supabase vector store.
- Index transaction committed successfully.

**Reader validation**

- All 26 policy chunks are accessible through the read-only connection.
- Policy write restrictions were verified.
- Section 5 lookup returned sections 5.1 through 5.5.
- Section 5.1 lookup returned only section 5.1.

**Retrieval diagnostics**

- 12 diagnostic queries executed.
- 11 supported queries returned HIT.
- 15 out of 15 expected section references were retrieved across the supported queries.
- Zero MISS results.
- Every supported query returned a required section as its first-ranked result.
- Highest-ranked similarity scores for supported queries ranged from 0.5214 to 0.7401.
- The unsupported pet insurance query returned REVIEW, with a maximum similarity score of 0.1756.
- The unsupported query demonstrates that nearest-neighbor retrieval can return results even when the policy does not contain an answer. It does not yet demonstrate agent-level refusal behavior.

Retain the existing chunking strategy, embedding model, cosine similarity retrieval, Top-K of 5, and direct section lookup. Do not introduce a hard similarity threshold at this stage.



Update the README and relevant Stage 3 documentation. Record the live validation results separately from the earlier local validation results.



Do not mark the instructor's 15 agent test scenarios as passed. Those tests have not yet been executed.



Do not modify the indexing implementation or begin Stage 4. Do not expose credentials or connection strings.



Save this prompt in the EX8 prompts directory, following the existing naming convention.



Review the changes, run git diff --check, and provide a summary of the modified files. Do not commit or push yet.
