# Exercise 8 — Stage 5.2: Official Test Preparation and T12 Evidence Plan

Continue on branch `exercise-8` in repository `amitbe6120/chatbot`.



Published baseline:\
669c303ee7f5be49089d2ac35317e85108a0a3de



Stage 5.1 is complete, including successful live LangSmith EU tracing and documentation.

## Objective

Prepare the official instructor test suite T1–T15 for controlled live execution.



Do not execute the tests yet. Do not modify the support agent or notebooks at this stage.

## 1. Inspect the exact assignment

Use the original instructor assignment PDF, not earlier summaries, as the authoritative source.



Review:

- Section 3: Requirements
- Section 4: Done when, including the complete T1–T15 table
- Section 7: What to submit
- Section 8: Self-check before submitting

Also inspect:

- EX8/Ferncastle_Home_Policy.pdf
- EX8/data/ferncastle_seed.sql
- EX8/data/\*.csv
- EX8/Ferncastle_Support.ipynb
- EX8/tests.md
- Existing Stage 4 and Stage 5.1 validation documentation

Report any discrepancy between the assignment and the existing implementation.

## 2. Prepare the complete official test register

Update EX8/tests.md with all 15 instructor scenarios.



For each test, include:

- Test ID
- Application-bound customer ID
- Exact instructor message, verbatim
- Expected policy and order facts
- Relevant policy sections
- Expected dates, amounts and calculations
- Pass/fail criteria
- Actual answer placeholder
- Actual tool evidence placeholder
- Actual trace ID or evidence reference placeholder
- Status: Not Run

Keep actual answers blank until live execution.



Do not mark tests as passed based on earlier smoke tests or automated unit tests.



All official tests must be run in fresh conversations using the instructor's exact messages.

## 3. Prepare the live execution procedure

Create a concise guide:\
EX8/stage_5_2_test_plan.md



Explain how to:

- Select the correct customer fixture.
- Reset the conversation before each test.
- Submit the exact test message.
- Save the full answer and Last turn diagnostics.
- Collect trace IDs.
- Evaluate every required fact.
- Record partial failures honestly.
- Distinguish retrieval, database access, calculation, grounding and response-quality failures.
- Preserve earlier failed runs when a correction requires retesting.

Use the fixed exercise date February 15, 2027.

## 4. T12 evidence gap — mandatory analysis

The instructor explicitly requires, for T12:\
"A LangSmith trace link or screenshots showing the retrieved chunks and the database rows the bot read."



The existing privacy-controlled LangSmith traces display execution metadata but omit retrieved policy text and database rows.



Review the existing tools and notebook to determine the safest way to satisfy the instructor's evidence requirement.



Propose a concrete, minimally invasive method that:

- Uses only the fictional exercise data.
- Shows the actual policy chunks retrieved during the T12 run.
- Shows the actual database rows read for that same run.
- Associates both with the specific live T12 execution.
- Does not fabricate, reconstruct or substitute expected records for actual retrieved evidence.
- Does not expose API keys, connection strings, SQL credentials or unnecessary customer information.
- Does not grant write access or bypass application-bound customer isolation.
- Does not alter the model's reasoning or the returned support answer.
- Clearly distinguishes a LangSmith trace from a separate local evidence log or screenshots.

Compare at least two options:\
A. A narrowly scoped, explicit opt-in local evidence panel in Colab.\
B. A restricted LangSmith trace strategy for the fictional exercise data.



Recommend one option based on evidence reliability, privacy, complexity and instructor compliance.



Do not implement the evidence mechanism yet.

## 5. Validation

Verify that:

- All 15 exact instructor messages and customer IDs are preserved.
- Every expected result is represented in the test register.
- Monetary calculations match the supplied policy and data.
- The test preparation is executable with the existing interface.
- T12 evidence limitations are described accurately.
- No official live tests are marked Pass or Fail before execution.
- No credentials appear in documentation.
- Original instructor files remain unchanged.

Save this complete prompt:\
EX8/prompts/16_official_test_preparation.md

## 6. Restrictions

Documentation and test planning only.



Do not:

- Modify Python source modules or notebooks.
- Change any customer or policy data.
- Run official T1–T15.
- Claim successful T12 evidence collection.
- Stage, commit or push changes before approval.

## Final report

Provide:

- Files created and modified.
- Coverage of all 15 scenarios.
- T12 evidence options and recommendation.
- Any implementation or assignment gaps found.
- Validation results.
- Final Git status.

Stop for review and approval.
