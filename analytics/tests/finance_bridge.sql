select * from {{ ref('payment_reconciliation') }}
where financial_status <> 'INCOMPLETE'
and (net_bill is distinct from billed_vnd-credit_vnd
  or net_bill is distinct from bank_vnd+fee_vnd+settlement_gap+collection_gap
  or (financial_status='OK' and (pricing_gap<>0 or collection_gap<>0 or settlement_gap<>0)))
