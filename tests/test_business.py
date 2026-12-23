import os
import tempfile
import unittest
from pathlib import Path

from generate import BASE
from pipeline.storage import SQL, connect
from run import process


@unittest.skipUnless(os.getenv("VOLTGO_TEST_PG") == "1", "Needs dedicated PostgreSQL")
class BusinessTests(unittest.TestCase):
    def test_cdc_and_repeating_source(self):
        with tempfile.TemporaryDirectory() as tmp, connect() as conn:
            process(Path(tmp), BASE, "clean", conn)
            with conn.transaction(), conn.cursor() as cur:
                cur.execute("select count(*) from csms.session_outbox")
                before = cur.fetchone()[0]
            process(Path(tmp), BASE, "clean", conn)
            with conn.transaction(), conn.cursor() as cur:
                cur.execute("select count(*) from csms.session_outbox")
                self.assertEqual(cur.fetchone()[0], before)
            with conn.transaction(force_rollback=True), conn.cursor() as cur:
                row_id = "SES-20261221-ST001-1"
                cur.execute(
                    "update csms.charging_sessions set energy_kwh=energy_kwh+1 where session_id=%s",
                    (row_id,),
                )
                cur.execute(
                    "delete from csms.charging_sessions where session_id=%s", (row_id,)
                )
                cur.execute(
                    "select operation from csms.session_outbox where session_id=%s order by change_id desc limit 2",
                    (row_id,),
                )
                self.assertEqual(cur.fetchall(), [("DELETE",), ("UPDATE",)])

    def test_settlement_and_refunds(self):
        with tempfile.TemporaryDirectory() as tmp, connect() as conn:
            process(Path(tmp), BASE, "clean", conn)
            with conn.transaction(), conn.cursor() as cur:
                for _ in range(2):
                    cur.execute((SQL / "business_demo.sql").read_text(encoding="utf8"))
                cur.execute("""select sum(case when status<>'SUCCESS' then 0
                         when event_type='REFUND' then -amount_vnd else amount_vnd end)
                       from demo.payment_events where invoice_id='INV-SES-20261221-ST001-5'""")
                self.assertEqual(cur.fetchone()[0], 424000)
                cur.execute("""select credit_vnd, bank_vnd+fee_vnd from demo.invoices
                      join demo.settlements using(invoice_id)
                      where session_id='SES-20261221-ST002-3'""")
                self.assertEqual(cur.fetchone(), (10000, 110000))
