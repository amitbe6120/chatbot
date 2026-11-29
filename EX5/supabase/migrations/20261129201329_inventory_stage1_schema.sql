create schema inventory;
revoke all on schema inventory from public, anon, authenticated;
grant usage on schema inventory to service_role;
set search_path = inventory, pg_catalog;
create table suppliers (
 id text primary key, name text not null, lead_days integer not null check(lead_days>0),
 fee numeric(12,2) not null check(fee>=0), shipping numeric(12,2) not null check(shipping>=0),
 free_at numeric(12,2) not null check(free_at>=0), minimum numeric(12,2) not null check(minimum>=0)
);
create table products (
 sku text primary key, name text not null, daily integer not null check(daily>=0),
 initial_stock integer not null check(initial_stock>=0), safety integer not null check(safety>=0),
 cap integer not null check(cap>0)
);
create table supplier_products (
 supplier text references suppliers, sku text references products, price numeric(12,2) not null check(price>=0),
 pack integer not null check(pack>0), moq integer not null check(moq>0), primary key(supplier,sku)
);
create index on supplier_products(sku);
create table price_breaks (
 supplier text, sku text, minimum_units integer check(minimum_units>0), price numeric(12,2) not null check(price>=0),
 primary key(supplier,sku,minimum_units), foreign key(supplier,sku) references supplier_products
);
create table stock (sku text primary key references products, on_hand bigint not null check(on_hand>=0));
create table sales_history (
 sku text references products, day date, units integer not null check(units>=0), annotation text,
 primary key(sku,day)
);
create table supplier_messages (
 scenario text primary key check(scenario in ('disruption','anomaly','consolidation','budget','injection')),
 supplier text not null references suppliers, body text not null
);
create index on supplier_messages(supplier);
create table demo_state (
 singleton boolean primary key default true check(singleton), run_id uuid not null unique,
 scenario text not null references supplier_messages, clock date not null, deadline date not null,
 currency text not null default 'USD' check(currency='USD'),
 budget numeric(12,2) not null default 20000 check(budget=20000)
);
create index on demo_state(scenario);
create table purchase_orders (
 id uuid primary key default gen_random_uuid(), run_id uuid not null references demo_state(run_id),
 supplier text not null references suppliers, request_key text not null, payload jsonb not null,
 created_on date not null, sent_on date, due_on date, received_on date,
 merchandise numeric(12,2) not null check(merchandise>=0),
 fee numeric(12,2) not null check(fee>=0), shipping numeric(12,2) not null check(shipping>=0),
 total numeric(12,2) generated always as (merchandise+fee+shipping) stored,
 check((sent_on is null and due_on is null and received_on is null) or
       (sent_on is not null and due_on is not null and sent_on>=created_on and due_on>sent_on
        and (received_on is null or received_on>=due_on))),
 unique(run_id,request_key), unique(id,supplier)
);
create index on purchase_orders(supplier);
create index on purchase_orders(run_id,due_on) where received_on is null;
create table po_lines (
 order_id uuid, supplier text not null, sku text, quantity integer not null check(quantity>0),
 unit_price numeric(12,2) not null check(unit_price>=0), primary key(order_id,sku),
 foreign key(order_id,supplier) references purchase_orders(id,supplier) on delete cascade,
 foreign key(supplier,sku) references supplier_products
);
create index on po_lines(supplier,sku);
create index on po_lines(sku);
create table agent_decisions (
 id uuid primary key default gen_random_uuid(), run_id uuid not null references demo_state(run_id),
 recorded_on date not null, note text not null check(length(note) between 1 and 4000)
);
create index on agent_decisions(run_id);
do $$
declare t text;
begin
 for t in select tablename from pg_tables where schemaname='inventory' loop
  execute format('alter table inventory.%I enable row level security',t);
 end loop;
end $$;
revoke all on all tables in schema inventory from public, anon, authenticated;
grant select on all tables in schema inventory to service_role;
grant insert on purchase_orders,po_lines,agent_decisions to service_role;
grant update(sent_on,due_on) on purchase_orders to service_role;
grant update(clock) on demo_state to service_role;
reset search_path;
