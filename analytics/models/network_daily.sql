select report_date, scenario, count(*) as stations,
       count(*) filter (where measurable) as valid_stations,
       count(*) filter (where alert_status='ALERT') as alerts,
       count(*) filter (where not measurable) as incomplete,
       sum(input_kwh) filter (where measurable) as input_kwh,
       sum(charging_kwh) filter (where measurable) as charging_kwh,
       sum(internal_kwh) filter (where measurable) as internal_kwh,
       sum(difference_kwh) as difference_kwh,
       round(100 * sum(difference_kwh) / nullif(sum(input_kwh) filter (where measurable),0),2) as difference_pct
from {{ ref('stg_energy') }}
group by 1,2
