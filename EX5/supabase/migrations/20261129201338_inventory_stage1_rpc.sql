create function public.inventory_snapshot(p_run uuid) returns jsonb
language plpgsql stable security invoker set search_path=inventory,pg_catalog as $$
declare s demo_state;
begin
 select * into s from demo_state where run_id=p_run;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 return jsonb_build_object('state',to_jsonb(s),
  'reserved',(select coalesce(sum(total),0) from purchase_orders where run_id=p_run),
  'message',(select to_jsonb(m) from supplier_messages m where m.scenario=s.scenario),
  'products',(select jsonb_agg(to_jsonb(p)||jsonb_build_object('on_hand',st.on_hand,'on_order',
    (select coalesce(sum(l.quantity),0) from po_lines l join purchase_orders o on o.id=l.order_id
     where l.sku=p.sku and o.run_id=p_run and o.sent_on is not null and o.received_on is null)) order by p.sku)
    from products p join stock st using(sku)
    where s.scenario='budget' or (s.scenario in ('disruption','injection') and p.sku='paper')
     or (s.scenario='anomaly' and p.sku='pens')
     or (s.scenario='consolidation' and p.sku in ('pens','notebooks','markers'))));
end $$;

create function public.inventory_catalog(p_run uuid,p_sku text) returns jsonb
language plpgsql stable security invoker set search_path=inventory,pg_catalog as $$
declare snapshot jsonb := public.inventory_snapshot(p_run);
begin
 if not exists(select from jsonb_array_elements(snapshot->'products') p where p->>'sku'=p_sku) then
  raise exception 'Inactive SKU' using errcode='22023';
 end if;
 return jsonb_build_object('offers',(select jsonb_agg(to_jsonb(sp)||to_jsonb(s)||
  jsonb_build_object('breaks',coalesce((select jsonb_agg(to_jsonb(b) order by minimum_units)
   from price_breaks b where b.supplier=sp.supplier and b.sku=sp.sku),'[]'::jsonb)) order by sp.supplier)
  from supplier_products sp join suppliers s on s.id=sp.supplier where sp.sku=p_sku),
 'sales',(select jsonb_agg(to_jsonb(h) order by day) from sales_history h where h.sku=p_sku));
end $$;

create function public.inventory_draft(p_run uuid,p_key text,p_supplier text,p_lines jsonb) returns jsonb
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare
 s demo_state; vendor suppliers; offer supplier_products; existing purchase_orders;
 item jsonb; normalized jsonb; priced jsonb := '[]'; sku_code text; qty numeric; unit_cost numeric;
 subtotal numeric := 0; freight numeric; reserved numeric; cap_units integer; snapshot jsonb;
begin
 -- Write the locked row so stronger isolation levels also detect a concurrent reservation.
 update demo_state set clock=clock where run_id=p_run returning * into s;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 if p_key is null or length(p_key) not between 1 and 128 or jsonb_typeof(p_lines) is distinct from 'array' then
  raise exception 'Invalid request' using errcode='22023';
 end if;
 if jsonb_array_length(p_lines) not between 1 and 12 then raise exception 'Invalid line count' using errcode='22023'; end if;
 for item in select value from jsonb_array_elements(p_lines) loop
  if jsonb_typeof(item) <> 'object' then raise exception 'Invalid line' using errcode='22023'; end if;
  if jsonb_typeof(item->'sku') is distinct from 'string' or jsonb_typeof(item->'quantity') is distinct from 'number'
      or item-'sku'-'quantity' <> '{}'::jsonb then raise exception 'Invalid line' using errcode='22023'; end if;
  qty := (item->>'quantity')::numeric;
  if qty <> trunc(qty) or qty not between 1 and 2147483647 then
   raise exception 'Quantity must be a positive integer' using errcode='22023';
  end if;
 end loop;
 if (select count(distinct value->>'sku') from jsonb_array_elements(p_lines)) <> jsonb_array_length(p_lines) then
  raise exception 'Duplicate SKU' using errcode='22023';
 end if;
 select jsonb_agg(value order by value->>'sku') into normalized from jsonb_array_elements(p_lines);
 select * into existing from purchase_orders where run_id=p_run and request_key=p_key;
 if found then
  if existing.supplier is distinct from p_supplier or existing.payload <> normalized then
   raise exception 'Idempotency key already used for a different request' using errcode='22023';
  end if;
  return to_jsonb(existing);
 end if;
 select * into vendor from suppliers where id=p_supplier;
 if not found then raise exception 'Unknown supplier' using errcode='22023'; end if;
 snapshot := public.inventory_snapshot(p_run);
 for item in select value from jsonb_array_elements(normalized) loop
  sku_code := item->>'sku';
  qty := (item->>'quantity')::numeric;
  select (p->>'cap')::integer into cap_units from jsonb_array_elements(snapshot->'products') p where p->>'sku'=sku_code;
  if not found then raise exception 'Inactive SKU' using errcode='22023'; end if;
  select * into offer from supplier_products where supplier=p_supplier and sku=sku_code;
  if not found or qty < offer.moq or mod(qty,offer.pack) <> 0 then
   raise exception 'Invalid offer, pack, or MOQ' using errcode='22023';
  end if;
  if qty+(select coalesce(sum(l.quantity),0) from po_lines l join purchase_orders o on o.id=l.order_id
          where o.run_id=p_run and l.sku=sku_code)>cap_units then
   raise exception 'Cumulative SKU cap exceeded' using errcode='22023';
  end if;
  unit_cost := coalesce((select price from price_breaks where supplier=p_supplier and sku=sku_code
                 and minimum_units<=qty order by minimum_units desc limit 1),offer.price);
  subtotal := subtotal+qty*unit_cost;
  priced := priced||jsonb_build_array(jsonb_build_object('sku',sku_code,'quantity',qty::integer,'unit_price',unit_cost));
 end loop;
 if subtotal<vendor.minimum then raise exception 'Supplier minimum not met' using errcode='22023'; end if;
 freight := case when subtotal<vendor.free_at then vendor.shipping else 0 end;
 reserved := (snapshot->>'reserved')::numeric;
 if reserved+subtotal+vendor.fee+freight>s.budget then
  raise exception 'Run budget exceeded' using errcode='22023';
 end if;
 insert into purchase_orders(run_id,supplier,request_key,payload,created_on,merchandise,fee,shipping)
 values(p_run,p_supplier,p_key,normalized,s.clock,subtotal,vendor.fee,freight) returning * into existing;
 insert into po_lines select existing.id,p_supplier,l.sku,l.quantity,l.unit_price
 from jsonb_to_recordset(priced) as l(sku text,quantity integer,unit_price numeric);
 return to_jsonb(existing);
end $$;

create function public.inventory_send(p_run uuid,p_order uuid) returns jsonb
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare s demo_state; o purchase_orders; days integer;
begin
 select * into s from demo_state where run_id=p_run for update;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 select * into o from purchase_orders where id=p_order and run_id=p_run;
 if not found then raise exception 'Unknown order' using errcode='22023'; end if;
 if o.sent_on is null then
  select lead_days into days from suppliers where id=o.supplier;
  if s.scenario='disruption' and o.supplier='north' then days:=21; end if;
  update purchase_orders set sent_on=s.clock,due_on=s.clock+days where id=o.id returning * into o;
 end if;
 return to_jsonb(o);
end $$;

create function public.inventory_record_decision(p_run uuid,p_note text) returns uuid
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare v_id uuid; v_clock date;
begin
 select clock into v_clock from demo_state where run_id=p_run for update;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 insert into agent_decisions(run_id,recorded_on,note) values(p_run,v_clock,p_note) returning id into v_id;
 return v_id;
end $$;

create function inventory.advance_clock(p_run uuid,p_days integer) returns date
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare v_clock date;
begin
 if p_days is null or p_days <= 0 then raise exception 'Advance by positive days' using errcode='22023'; end if;
 update demo_state set clock=clock+p_days where run_id=p_run returning clock into v_clock;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 return v_clock;
end $$;

create function inventory.receive_due(p_run uuid) returns integer
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare v_clock date; order_count integer;
begin
 select clock into v_clock from demo_state where run_id=p_run for update;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 with received as (
  update purchase_orders set received_on=v_clock
  where run_id=p_run and received_on is null and due_on<=v_clock and due_on>sent_on returning id
 ), units as (
  select l.sku,sum(l.quantity) quantity from received r join po_lines l on l.order_id=r.id group by l.sku
 ), updated as (
  update stock s set on_hand=s.on_hand+u.quantity from units u where s.sku=u.sku
 )
 select count(*) into order_count from received;
 return order_count;
end $$;

revoke all on function inventory.advance_clock(uuid,integer),inventory.receive_due(uuid) from public,anon,authenticated,service_role;
revoke all on function public.inventory_snapshot(uuid),public.inventory_catalog(uuid,text),
 public.inventory_draft(uuid,text,text,jsonb),public.inventory_send(uuid,uuid),
 public.inventory_record_decision(uuid,text) from public,anon,authenticated;
grant execute on function public.inventory_snapshot(uuid),public.inventory_catalog(uuid,text),
 public.inventory_draft(uuid,text,text,jsonb),public.inventory_send(uuid,uuid),
 public.inventory_record_decision(uuid,text) to service_role;
