with cash as (
 select report_date,station_id,count(*) as sessions, sum(net_bill) as net_billed_vnd,
 sum(paid_net) as paid_vnd,sum(fee_vnd) as fees_vnd, sum(bank_vnd) as bank_vnd,
 count(*) filter (where financial_status<>'OK') as exceptions,
 bool_or(financial_status='INCOMPLETE') as incomplete
 from {{ ref('payment_reconciliation') }} group by 1,2
)
select c.*,e.station_name, e.input_kwh*k.unit_cost as power_cost_vnd,k.daily_overhead,
 case when not incomplete and e.measurable then
    c.net_billed_vnd-c.fees_vnd-e.input_kwh*k.unit_cost-k.daily_overhead end as estimated_margin_vnd
from cash c join {{ ref('stg_energy') }} e using(report_date,station_id)
join {{ source('business','station_cost') }} k using(station_id)
where e.scenario='clean'
