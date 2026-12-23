select report_date, scenario, station_id, count(*) from {{ ref('stg_energy') }}
group by 1,2,3 having count(*)<>1
