-- Synthetic auxiliary systems in the local lab, isolated from CSMS.
CREATE SCHEMA IF NOT EXISTS demo;
CREATE TABLE IF NOT EXISTS demo.invoices (
 invoice_id text primary key, session_id text unique not null, unit_price int,
 discount_pct int, billed_vnd numeric(16,0), credit_vnd numeric(16,0)
);
CREATE TABLE IF NOT EXISTS demo.payment_events(
 event_id text primary key,invoice_id text references demo.invoices,
 event_type text, status text,amount_vnd numeric(16,0)
);
CREATE TABLE IF NOT EXISTS demo.settlements(
 invoice_id text primary key references demo.invoices,
 fee_vnd numeric(16,0),bank_vnd numeric(16,0)
);
CREATE TABLE IF NOT EXISTS demo.station_cost(
 station_id text primary key, unit_cost int, daily_overhead int
);
CREATE OR REPLACE VIEW demo.terms AS
SELECT session_id, 4000 AS unit_price, CASE WHEN right(session_id,1)='1' THEN 10 ELSE 0 END AS discount_pct,
  CASE WHEN session_id LIKE '%-ST002-3' THEN 10000 ELSE 0 END AS credit_vnd,
  CASE WHEN session_id LIKE '%-ST001-5' THEN 16000 ELSE 0 END AS underpayment,
  CASE WHEN session_id LIKE '%-ST003-2' THEN 5000 ELSE 0 END AS misbill
FROM csms.charging_sessions WHERE status='COMPLETED';

INSERT INTO demo.invoices
SELECT 'INV-'||t.session_id,t.session_id,unit_price,discount_pct,
 round(s.energy_kwh*unit_price*(100-discount_pct)/100)+misbill,credit_vnd
FROM demo.terms t JOIN csms.charging_sessions s USING(session_id)
ON CONFLICT (invoice_id) DO UPDATE SET billed_vnd=excluded.billed_vnd,credit_vnd=excluded.credit_vnd;
INSERT INTO demo.payment_events
SELECT i.invoice_id||'-paid', i.invoice_id,'CHARGE','SUCCESS', i.billed_vnd-t.underpayment
FROM demo.invoices i JOIN demo.terms t USING(session_id)
UNION ALL SELECT invoice_id||'-retry',invoice_id,'CHARGE','FAILED',billed_vnd FROM demo.invoices
  WHERE right(session_id,1)='5'
UNION ALL SELECT invoice_id||'-refund',invoice_id,'REFUND','SUCCESS',credit_vnd FROM demo.invoices WHERE credit_vnd>0
ON CONFLICT(event_id) DO UPDATE SET amount_vnd=excluded.amount_vnd;
INSERT INTO demo.settlements
SELECT i.invoice_id,round(p.net*0.01),p.net-round(p.net*0.01)
 -CASE WHEN i.session_id LIKE '%-ST002-4' THEN 3000 ELSE 0 END
FROM demo.invoices i JOIN
 (SELECT invoice_id,sum(CASE WHEN event_type='REFUND' THEN -amount_vnd ELSE amount_vnd END) AS net
  FROM demo.payment_events WHERE status='SUCCESS' GROUP BY invoice_id) p USING(invoice_id)
ON CONFLICT(invoice_id) DO UPDATE SET fee_vnd=excluded.fee_vnd,bank_vnd=excluded.bank_vnd;
INSERT INTO demo.station_cost SELECT station_id,2500,200000 FROM csms.stations ON CONFLICT DO NOTHING;
