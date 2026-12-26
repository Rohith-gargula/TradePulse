"""Integration check for an explicitly disposable PostgreSQL test database."""
import os, unittest
from tradepulse.warehouse import connect, load, query
import test_tradepulse

@unittest.skipUnless(os.environ.get("TRADEPULSE_TEST_DSN"), "Requires disposable PostgreSQL test database")
class PostgresIntegration(unittest.TestCase):
    def test_postgres_matches_sqlite(self):
        fixture=test_tradepulse.WarehouseTests("test_rebuild_idempotency")
        fixture.setUp()
        conn=connect(os.environ["TRADEPULSE_TEST_DSN"])
        try:
            load(conn,fixture.tables,True)
            rows=query(conn,"SELECT * FROM v_exposure ORDER BY year")
            self.assertEqual(len(rows),len(fixture.rows))
            for a,b in zip(rows,fixture.rows):
                for key in a:
                    if isinstance(a[key],float):
                        self.assertAlmostEqual(a[key],b[key],places=9)
                    else:
                        self.assertEqual(a[key],b[key])
            load(conn,fixture.tables,True)
            self.assertEqual(query(conn,"SELECT COUNT(*) AS n FROM fact_trade")[0]["n"],8)
        finally:
            conn.close();fixture.tearDown()
