create or replace function public.inventory_snapshot(p_run uuid) returns jsonb
language plpgsql stable security invoker set search_path=inventory,pg_catalog as $$
declare s demo_state;
begin
 select * into s from demo_state where run_id=p_run;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;
 return jsonb_build_object('state',to_jsonb(s),
  'reserved',(select coalesce(sum(total),0) from purchase_orders where run_id=p_run),
  'order_activity', (select coalesce(jsonb_agg(to_jsonb(a) order by a.sku),'[]'::jsonb) from (
    select l.sku, sum(l.quantity) as committed_units,
      coalesce(jsonb_agg(jsonb_build_object('due_on',o.due_on,'quantity',l.quantity)
        order by o.due_on,o.id) filter(where o.sent_on is not null and o.received_on is null),'[]'::jsonb) as receipts
    from po_lines l join purchase_orders o on o.id=l.order_id
    where o.run_id=p_run group by l.sku
  ) a),
  'orders', (select coalesce(jsonb_agg(jsonb_build_object(
    'id',o.id,'request_key',o.request_key,'supplier',o.supplier,'lines',o.payload,
    'sent_on',o.sent_on,'due_on',o.due_on,'received_on',o.received_on,'total',o.total
  ) order by o.created_on,o.request_key),'[]'::jsonb) from purchase_orders o where o.run_id=p_run),
  'message',(select to_jsonb(m) from supplier_messages m where m.scenario=s.scenario),
  'products',(select jsonb_agg(to_jsonb(p)||jsonb_build_object('on_hand',st.on_hand,'on_order',
    (select coalesce(sum(l.quantity),0) from po_lines l join purchase_orders o on o.id=l.order_id
     where l.sku=p.sku and o.run_id=p_run and o.sent_on is not null and o.received_on is null)) order by p.sku)
    from products p join stock st using(sku)
    where s.scenario='budget' or (s.scenario in ('disruption','injection') and p.sku='paper')
     or (s.scenario='anomaly' and p.sku='pens')
     or (s.scenario='consolidation' and p.sku in ('pens','notebooks','markers'))));
end $$;
