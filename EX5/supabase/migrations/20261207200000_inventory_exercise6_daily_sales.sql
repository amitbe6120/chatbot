alter table inventory.sales_history
 add column unmet_units integer not null default 0 check (unmet_units >= 0);

-- Replace the relative offset with a target date so that replaying a request
-- after an uncertain commit cannot advance the same run twice.
drop function inventory.advance_clock(uuid, integer);

create function inventory.advance_clock(p_run uuid, p_target date) returns date
language plpgsql security invoker set search_path=inventory,pg_catalog as $$
declare
 v_clock date;
begin
 if p_target is null or not isfinite(p_target) then
  raise exception 'Supply a finite target date' using errcode='22023';
 end if;
 select clock into v_clock from demo_state where run_id=p_run for update;
 if not found then raise exception 'Stale run' using errcode='22023'; end if;

 while v_clock < p_target loop
  -- The clock still points at the day being processed. receive_due also
  -- reconciles outstanding arrivals left overdue by the earlier clock flow.
  perform inventory.receive_due(p_run);

  with demand as (
   select p.sku, s.on_hand,
          round(p.daily * (array[1.0,1.1,1.0,1.0,1.1,1.2,0.6])
                [extract(dow from v_clock)::integer + 1])::integer as units
   from products p join stock s using (sku)
  ), sales as (
   insert into sales_history(sku,day,units,unmet_units)
   select sku,v_clock,least(on_hand,units),greatest(units-on_hand,0)
   from demand
   returning sku,units
  )
  update stock s set on_hand=s.on_hand-sales.units
  from sales where s.sku=sales.sku;

  v_clock := v_clock + 1;
  update demo_state set clock=v_clock where run_id=p_run;
 end loop;
 return v_clock;
end $$;

revoke all on function inventory.advance_clock(uuid,date)
 from public,anon,authenticated,service_role;
