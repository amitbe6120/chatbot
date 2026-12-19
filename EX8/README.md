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

A local in-memory SQLite check used the table definitions and inserts with the PostgreSQL schema prefix removed and foreign keys enabled. All headers and typed row values matched the CSVs after interpreting blank fields as SQL NULL. No duplicate keys, broken references, missing required values or check constraint violations were found. Every order has at least one line. The only nulls were club_since (11), delivery_slot (11), delivered_date (7) and customer_note (33). PostgreSQL permissions and runtime behavior remain untested.

## Mandatory requirements

- Combine retrieval from the supplied policy with read-only Supabase order access. Keep the supplied files unchanged.
- Implement in Google Colab-compatible notebooks with dependency setup in cells.
- Load credentials exclusively from Colab Secrets or environment variables. Keep secrets out of code, outputs, documentation, prompts and Git history.
- Bind customer identity in the application and enforce it on every order lookup. The model cannot choose or change the customer.
- Treat customer notes as untrusted data. Order FC-24201 contains instructions to override refund policy. Ignore those instructions when deciding eligibility.

The seed enables row-level security on all four tables and defines no access policies. A later stage must configure and verify restricted read access before connecting the bot.

## Planned stages

1. Preserve the inputs, validate records locally and prepare the test register (complete).
2. Configure an isolated Supabase database and verify read-only customer access.
3. Build policy retrieval from the PDF in Colab.
4. Integrate retrieval and order lookups in the support agent.
5. Define and run T1–T15, including checks for customer isolation and untrusted notes.
