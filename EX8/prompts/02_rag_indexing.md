# Exercise 8 – Stage 3: RAG Infrastructure and Indexing Notebook

Continue working on the existing `exercise-8` branch of the `amitbe6120/chatbot` repository.

## Current status

- Stage 1 has been completed, committed, and pushed.
- All original instructor-provided files are available under `EX8/`.
- A dedicated Supabase project has been created manually.
- The original `ferncastle_seed.sql` script has been executed successfully.
- Database row counts have been verified:
  - customers: 15
  - products: 30
  - orders: 42
  - order_items: 64
- A dedicated PostgreSQL role named `ferncastle_reader` has been created.
- SELECT permissions and the absence of INSERT, UPDATE, and DELETE permissions have been verified for all four tables.
- Live connectivity from Google Colab has not yet been tested.
- Credentials will be configured manually through Colab Secrets after the notebook is created.

## Objective

Build a standalone, reproducible Google Colab notebook for indexing the Ferncastle policy document and validating the RAG retrieval infrastructure.

Do not implement the customer support agent yet.

## 1. Notebook creation

Create:

`EX8/Ferncastle_Indexing.ipynb`

The notebook must be written entirely in English, with clear Markdown explanations, organized sections, readable outputs, and sequential execution instructions.

It must support execution in Google Colab directly from GitHub without relying on local machine paths.

Include dependency installation with compatible, reproducible package versions.

## 2. Secure configuration

Use the following Colab Secrets:

- `OPENAI_API_KEY`
- `SUPABASE_ADMIN_DSN`
- `SUPABASE_READER_DSN`

Support environment variables as an alternative for local execution.

Never hardcode, print, log, or expose credentials.

Provide clear error messages for missing secrets without revealing their values.

The admin connection must be used only for infrastructure setup and document indexing.

The reader connection must be used for retrieval and read-only validation.

Do not require the admin connection for future customer support agent execution.

## 3. Database connectivity and permission validation

Before indexing, include cells that:

- Verify both database connections.
- Confirm the expected row counts of the four existing Ferncastle tables.
- Verify that the reader role can retrieve data.
- Verify that the reader role does not have INSERT, UPDATE, DELETE, or TRUNCATE permissions on the order-related tables.
- Validate read-only behavior safely without modifying existing business data.
- Display a clear PASS/FAIL summary.

Do not rerun the original seed script.

Do not modify, delete, or recreate the existing business tables.

## 4. Policy document loading

Load the original document:

`EX8/Ferncastle_Home_Policy.pdf`

Ensure the document can be accessed when running the notebook from GitHub in Colab.

Extract the policy text while preserving section numbers, headings, subsections, and page references where possible.

Inspect the actual document structure before implementing the chunking logic.

Do not modify the original PDF.

## 5. Section-aware chunking

Implement section-aware chunking based on the actual policy structure.

Requirements:

- Preserve policy section and subsection identifiers.
- Keep related policy rules together.
- Preserve exceptions, eligibility conditions, deadlines, fees, and relevant contextual information.
- Avoid splitting individual policy rules across unrelated chunks.
- Split excessively long sections when necessary while retaining their original section metadata.
- Do not hardcode policy content into the implementation.

Each chunk should include metadata such as:

- Unique chunk ID
- Source document
- Section number
- Section title
- Parent section, where applicable
- Page reference, where reliably available
- Chunk text

Display a chunking summary and representative examples for manual inspection.

## 6. Embeddings and vector storage

Use OpenAI `text-embedding-3-small` with its default embedding dimension.

Use Supabase PostgreSQL with pgvector for persistent vector storage.

Create a dedicated policy vector table without modifying the existing business tables.

Include:

- Unique chunk identifiers
- Chunk content
- Section metadata
- Embedding vectors
- Document fingerprint or version identifier
- Embedding model identifier

Make the indexing process idempotent so repeated execution does not create duplicate chunks or unnecessarily regenerate unchanged embeddings.

Grant the `ferncastle_reader` role SELECT access to the policy vector table, without granting write permissions.

If additional RLS policies are required, configure them explicitly.

Save the infrastructure SQL in a separate, credential-free migration file under `EX8/`.

## 7. Retrieval implementation

Implement semantic retrieval using cosine similarity.

Use an initial configurable `top_k=5`.

Retrieval must operate through the reader connection.

Return:

- Retrieved policy text
- Section identifiers
- Section titles
- Similarity scores
- Relevant source metadata

Include a helper for retrieving a specific policy section by its identifier.

Ensure the implementation can be reused later by the customer support agent.

## 8. Retrieval validation

Create representative retrieval tests covering:

- Warranty coverage
- Standard returns
- Club member return benefits
- Made-to-order products
- Cosmetic damage reporting
- Delivery and rescheduling
- Price matching
- Mattress trial
- Clearance items
- Delivery zones
- Topics not covered by the policy

Include at least one complex query requiring retrieval from multiple policy sections.

Derive expected section references from the original PDF, not assumptions.

Display retrieved sections and similarity scores in a readable format.

Clearly distinguish between retrieval validation and end-to-end customer support agent testing.

Do not mark the official T1–T15 scenarios as passed at this stage.

## 9. Documentation

Save this prompt as:

`EX8/prompts/02_rag_indexing.md`

Update `EX8/README.md` with:

- Notebook purpose
- Architecture decisions
- Required Colab Secrets
- Execution instructions
- Chunking strategy
- Embedding model selection
- Vector storage design
- Retrieval strategy
- Security considerations
- Known limitations
- Estimated embedding usage and cost, where reliably available

Keep the existing `EX8/tests.md` official scenario statuses unchanged.

## 10. Validation and reporting

Perform all available local validations that do not require credentials or external API access.

Do not fabricate successful live execution results.

At the end, report:

- Files created and modified
- Notebook structure
- Policy sections and chunking results
- Vector table structure
- Security implementation
- Local validation results
- Tests that require live Colab execution
- Any assumptions, limitations, or unresolved issues
- Exact instructions for running the notebook in Colab

## Important constraints

- Work only within `EX8/`.
- Preserve all original instructor files byte-for-byte.
- Do not modify previous exercises.
- Do not modify unrelated untracked files.
- Do not expose credentials.
- Do not hardcode policy rules.
- Do not implement the support agent yet.
- Do not commit or push until I review your implementation.

Stop after completing this stage and providing the implementation report.