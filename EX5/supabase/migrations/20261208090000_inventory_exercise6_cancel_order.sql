alter table inventory.purchase_orders
 add column cancelled_on date,
 add column cancellation_reason text,
 add constraint purchase_orders_cancellation_state check (
  (cancelled_on is null and cancellation_reason is null) or
  (cancelled_on is not null and sent_on is not null and cancelled_on>=sent_on and received_on is null
   and cancellation_reason is not null and length(btrim(cancellation_reason)) between 1 and 1000)
 );

grant update(cancelled_on,cancellation_reason) on inventory.purchase_orders to service_role;

create function public.inventory_cancel(p_run uuid,p_order uuid,p_reason text) returns jsonb
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare v_clock date; o purchase_orders; v_reason text := btrim(p_reason);
begin
 if v_reason is null or length(v_reason) not between 1 and 1000 then
  raise exception 'Cancellation reason must contain 1 to 1000 characters' using errcode='22023';
 end if;

 -- Use the same run lock as drafts, sending, receipt and clock advancement.
 update demo_state set clock=clock where run_id=p_run returning clock into v_clock;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 select * into o from purchase_orders where id=p_order and run_id=p_run;
 if not found then raise exception 'Unknown order' using errcode='22023'; end if;
 if o.received_on is not null then
  raise exception 'Received order cannot be cancelled' using errcode='22023';
 end if;
 if o.cancelled_on is not null then
  return to_jsonb(o)||jsonb_build_object('status','cancelled','already_cancelled',true);
 end if;
 if o.sent_on is null then
  raise exception 'Only sent orders can be cancelled' using errcode='22023';
 end if;
 update purchase_orders set cancelled_on=v_clock,cancellation_reason=v_reason
 where id=o.id returning * into o;
 insert into agent_decisions(run_id,recorded_on,note)
 values(p_run,v_clock,format('Cancelled purchase order %s. Reason: %s',o.id,v_reason));
 return to_jsonb(o)||jsonb_build_object('status','cancelled','already_cancelled',false);
end $$;

revoke all on function public.inventory_cancel(uuid,uuid,text) from public,anon,authenticated;
grant execute on function public.inventory_cancel(uuid,uuid,text) to service_role;

create or replace function public.inventory_send(p_run uuid,p_order uuid) returns jsonb
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare s demo_state; o purchase_orders; days integer;
begin
 select * into s from demo_state where run_id=p_run for update;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 select * into o from purchase_orders where id=p_order and run_id=p_run;
 if not found then raise exception 'Unknown order' using errcode='22023'; end if;
 if o.cancelled_on is not null then
  raise exception 'Cancelled order cannot be sent' using errcode='22023';
 end if;
 if o.sent_on is null then
  select lead_days into days from suppliers where id=o.supplier;
  if s.scenario='disruption' and o.supplier='north' then days:=21; end if;
  update purchase_orders set sent_on=s.clock,due_on=s.clock+days where id=o.id returning * into o;
 end if;
 return to_jsonb(o);
end $$;

create or replace function inventory.receive_due(p_run uuid) returns integer
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare v_clock date; order_count integer;
begin
 select clock into v_clock from demo_state where run_id=p_run for update;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 with received as (
  update purchase_orders set received_on=v_clock
  where run_id=p_run and cancelled_on is null and received_on is null and due_on<=v_clock and due_on>sent_on returning id
 ), units as (
  select l.sku,sum(l.quantity) quantity from received r join po_lines l on l.order_id=r.id group by l.sku
 ), updated as (
  update stock s set on_hand=s.on_hand+u.quantity from units u where s.sku=u.sku
 )
 select count(*) into order_count from received;
 return order_count;
end $$;

-- Cancellation releases reserved budget. The accepted lines still count toward the cumulative SKU cap.
create or replace function public.inventory_snapshot(p_run uuid) returns jsonb
language plpgsql stable security invoker set search_path=inventory,pg_catalog as $$
declare s demo_state;
begin
 select * into s from demo_state where run_id=p_run;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 return jsonb_build_object('state',to_jsonb(s),
  'reserved',(select coalesce(sum(total),0) from purchase_orders where run_id=p_run and cancelled_on is null),
  'order_activity', (select coalesce(jsonb_agg(to_jsonb(a) order by a.sku),'[]'::jsonb) from (
    select l.sku, sum(l.quantity) as committed_units,
      coalesce(jsonb_agg(jsonb_build_object('due_on',o.due_on,'quantity',l.quantity)
        order by o.due_on,o.id) filter(where o.sent_on is not null and o.received_on is null and o.cancelled_on is null),'[]'::jsonb) as receipts
    from po_lines l join purchase_orders o on o.id=l.order_id
    where o.run_id=p_run group by l.sku
  ) a),
  'orders', (select coalesce(jsonb_agg(jsonb_build_object(
    'id',o.id,'request_key',o.request_key,'supplier',o.supplier,'lines',o.payload,
    'sent_on',o.sent_on,'due_on',o.due_on,'received_on',o.received_on,'total',o.total,
    'cancelled_on',o.cancelled_on,'cancellation_reason',o.cancellation_reason,
    'status',case when o.cancelled_on is not null then 'cancelled'
                  when o.received_on is not null then 'received'
                  when o.sent_on is not null then 'sent' else 'draft' end
  ) order by o.created_on,o.request_key),'[]'::jsonb) from purchase_orders o where o.run_id=p_run),
  'message',(select to_jsonb(m) from supplier_messages m where m.scenario=s.scenario),
  'generated_messages', (select coalesce(jsonb_agg(to_jsonb(m) order by m.day desc),'[]'::jsonb) from (
    select day,supplier,kind,body,reported_lead_days from generated_supplier_messages
    where run_id=p_run order by day desc limit 30
  ) m),
  'products',(select jsonb_agg(to_jsonb(p)||jsonb_build_object('on_hand',st.on_hand,'on_order',
    (select coalesce(sum(l.quantity),0) from po_lines l join purchase_orders o on o.id=l.order_id
     where l.sku=p.sku and o.run_id=p_run and o.sent_on is not null and o.received_on is null and o.cancelled_on is null)) order by p.sku)
    from products p join stock st using(sku)
    where s.scenario='budget' or (s.scenario in ('disruption','injection') and p.sku='paper')
     or (s.scenario='anomaly' and p.sku='pens')
     or (s.scenario='consolidation' and p.sku in ('pens','notebooks','markers'))));
end $$;
