with paid as (
  select invoice_id, count(*) filter (where event_type='CHARGE') as attempts,
    sum(case when status<>'SUCCESS' then 0 when event_type='REFUND' then -amount_vnd else amount_vnd end) as paid_net
  from {{ source('business','payment_events') }} group by 1
), base as (
  select (s.start_time at time zone 'Asia/Ho_Chi_Minh')::date as report_date,
    c.station_id, s.session_id, s.energy_kwh, i.invoice_id,
    round(s.energy_kwh*i.unit_price*(100-i.discount_pct)/100) as expected_bill,
    i.billed_vnd, i.credit_vnd, i.billed_vnd-i.credit_vnd as net_bill,
    p.attempts, p.paid_net, b.fee_vnd, b.bank_vnd
  from {{ source('csms','charging_sessions') }} s
  join {{ source('csms','charging_ports') }} t using(port_id)
  join {{ source('csms','chargers') }} c using(charger_id)
  left join {{ source('business','invoices') }} i using(session_id)
  left join paid p using(invoice_id)
  left join {{ source('business','settlements') }} b using(invoice_id)
  where s.status='COMPLETED'
)
select *, billed_vnd-expected_bill as pricing_gap, net_bill-paid_net as collection_gap,
       paid_net-fee_vnd-bank_vnd as settlement_gap,
       case when invoice_id is null or paid_net is null or bank_vnd is null then 'INCOMPLETE'
            when expected_bill<>billed_vnd then 'INVOICE'
            when net_bill<>paid_net then 'PAYMENT'
            when paid_net-fee_vnd<>bank_vnd then 'BANK'
            else 'OK' end as financial_status
from base
