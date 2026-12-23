select * from {{ ref('stg_energy') }}
where (measurable and (input_kwh<=0 or input_kwh-charging_kwh-internal_kwh is distinct from difference_kwh))
   or (measurable is distinct from (alert_status in ('OK','ALERT','NEGATIVE')))
   or (measurable and ((difference_kwh * 100 > 5 * input_kwh) is distinct from (alert_status='ALERT')))
