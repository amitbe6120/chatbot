# Exercise 8 – Stage 1: Repository and Project Setup

We are starting a new homework assignment for the AI Agents course: **Ferncastle Support Bot – RAG Meets the Orders Database**.



The project will combine RAG-based policy retrieval with a Supabase orders database to build a customer support agent.



Work within the existing repository `amitbe6120/chatbot`.

## Tasks

### 1. Git setup

- Inspect the current Git status and existing branches.
- Do not delete, overwrite, stash, or commit unrelated existing files or changes.
- Fetch the latest remote changes.
- Create a new branch named `exercise-8` based on the latest `origin/main`.
- If the branch already exists or there are conflicting changes, stop and report the issue.

### 2. Project structure

Create the following directory structure:
```
EX8/
├── Ferncastle_Home_Policy.pdf
├── data/
│   ├── ferncastle_seed.sql
│   ├── customers.csv
│   ├── products.csv
│   ├── orders.csv
│   └── order_items.csv
├── prompts/
│   └── 01_project_setup.md
├── README.md
└── tests.md
```

The instructor's original files are available in the `rag-ferncastle` folder.



Copy the supplied files into the appropriate directories without modifying their original contents.

### 3. Validate the supplied data

Inspect the SQL schema and CSV files.



Verify:

- 15 customers.
- 30 products.
- 42 orders.
- 64 order items.
- Primary keys and foreign keys.
- Consistency between the SQL seed data and CSV files.
- Any schema discrepancies, missing values, duplicate keys, or unexpected data issues.

Do not modify the instructor's data, even if an issue is found. Report it instead.

### 4. Initial documentation

Create an initial English README.md containing:

- Project overview and objective.
- Description of the supplied files.
- Database schema overview.
- Mandatory homework requirements.
- Planned implementation stages.

Create a preliminary tests.md with placeholders for T1–T15. Mark all tests as **Not Run**.



Save this complete prompt in `prompts/01_project_setup.md`.

### 5. Security requirements

- Never hardcode API keys, passwords, or database connection strings.
- Do not expose secrets in notebook outputs, documentation, prompts, or Git history.
- All credentials will be loaded from Colab Secrets or environment variables.
- The future agent must have read-only access to order data.
- Customer identity must be controlled by the application, not by the model.

### 6. Scope restrictions

This stage is for repository setup and data validation only.



Do not:

- Implement RAG yet.
- Create embeddings.
- Implement the agent or its tools.
- Create or modify a remote Supabase database.
- Modify previous exercises.
- Commit or push changes before my approval.

### 7. Completion report

When finished, report:

- Current branch and base commit.
- Created directory structure.
- Data validation results.
- Actual database schema and relationships.
- Any discrepancies or issues found.
- Git status.
- Remaining manual setup steps.

Stop after completing Stage 1 and wait for my approval.
