select *, case when not measurable then 'DATA_QUALITY'
               when alert_status='ALERT' then 'OPERATIONS'
               when alert_status='NEGATIVE' then 'METER_BALANCE'
               else 'DUPLICATE' end as review_team
from {{ ref('stg_energy') }}
where alert_status <> 'OK' or duplicates>0
