import sqlite3, unittest
from tradepulse.warehouse import normalize_slice, load, query
from tradepulse.acquire import trade_url, wb_url
from tradepulse.sensitivity import sensitivity

def fake(partner=0,value=100,year=2023):
    return {"reporterCode":276,"cmdCode":"8542","refYear":year,"flowCode":"M",
            "partner2Code":0,"customsCode":"C00","motCode":0,"freqCode":"A",
            "typeCode":"C","reporterISO":"DEU","partnerCode":partner,"primaryValue":value,
            "partnerISO":"W00" if partner==0 else "AAA","partnerDesc":"World" if partner==0 else f"Category {partner}","classificationCode":"H6"}
def response(*rows): return {"count":len(rows),"data":list(rows)}

class ValidationTests(unittest.TestCase):
    def test_scoped_urls(self):
        self.assertIn("partner2Code=0",trade_url(276,"8542",2024))
        self.assertIn("maxRecords=500",trade_url(276,"8542",2024))
        self.assertIn("format=json",wb_url("FP.CPI.TOTL.ZG"))
    def test_normalize_valid_grain(self):
        facts,partners=normalize_slice(response(fake(),fake(1,70),fake(2,30)),276,"8542",2023)
        self.assertEqual(len(facts),3)
        self.assertEqual(sum(f[-2] for f in facts if f[3]!=0),100)
        self.assertEqual(partners[0][2],"World")
    def test_duplicate_rejected(self):
        with self.assertRaises(ValueError): normalize_slice(response(fake(),fake()),276,"8542",2023)
    def test_wrong_year_rejected(self):
        with self.assertRaises(ValueError): normalize_slice(response(fake(year=2022)),276,"8542",2023)
    def test_negative_and_null_values_rejected(self):
        for v in [-1,None,float("inf"),True]:
            with self.subTest(v=v), self.assertRaises(ValueError): normalize_slice(response(fake(value=v)),276,"8542",2023)
    def test_preview_truncation_rejected(self):
        with self.assertRaises(ValueError): normalize_slice(response(*[fake(i) for i in range(500)]),276,"8542",2023)
    def test_bad_count_rejected(self):
        with self.assertRaises(ValueError): normalize_slice({"count":5,"data":[fake()]},276,"8542",2023)

class WarehouseTests(unittest.TestCase):
    def setUp(self):
        self.conn=sqlite3.connect(":memory:")
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.tables={"dim_reporter":[(276,"DEU","Germany")],"dim_product":[("8542","Chips")],
                     "dim_partner":[(0,"W00","World"),(1,"AAA","A"),(2,"BBB","B")],
                     "fact_trade":[(276,"8542",2022,0,100,"H6"),(276,"8542",2022,1,50,"H6"),(276,"8542",2022,2,50,"H6"),
                                   (276,"8542",2023,0,80,"H6"),(276,"8542",2023,1,60,"H6"),(276,"8542",2023,2,20,"H6"),
                                   (276,"8542",2024,0,100,"H6"),(276,"8542",2024,1,60,"H6")],
                     "fact_macro":[(276,2023,4,0.1)],
                     "fact_slice":[(276,"8542",y,n,"RETRIEVED","test","test") for y,n in [(2022,3),(2023,3),(2024,2)]]}
        load(self.conn,self.tables)
        self.rows=query(self.conn,"SELECT * FROM v_exposure ORDER BY year")
    def tearDown(self): self.conn.close()
    def test_world_total_excluded_from_share(self):
        self.assertAlmostEqual(self.rows[1]["top1_share"],.75)
        self.assertAlmostEqual(self.rows[1]["hhi"],.625)
        self.assertAlmostEqual(self.rows[1]["top3_share"],1.0)
    def test_score_and_scenario(self):
        m=self.rows[1]
        self.assertAlmostEqual(m["yoy_change"],-.2)
        self.assertAlmostEqual(m["exposure_score"],100*(.45+.35*.75+.2*(.2/.3)))
        self.assertAlmostEqual(m["stress_loss_usd"],18.0)
        self.assertAlmostEqual(m["stress_loss_share"],.225)
    def test_first_year_has_no_score(self): self.assertIsNone(self.rows[0]["exposure_score"])
    def test_quality_failure_suppresses_metrics(self):
        m=self.rows[2]
        self.assertEqual(m["quality_status"],"RECONCILIATION_FAIL")
        self.assertIsNone(m["exposure_score"]);self.assertIsNone(m["hhi"]);self.assertIsNone(m["stress_loss_usd"])
    def test_missing_source_preserved(self):
        self.tables["fact_slice"].append((276,"8542",2025,0,"MISSING_SOURCE","",""))
        load(self.conn,self.tables)
        r=query(self.conn,"SELECT * FROM v_exposure WHERE year=2025")[0]
        self.assertEqual(r["quality_status"],"MISSING_SOURCE")
        self.assertIsNone(r["world_import_usd"])
    def test_rebuild_idempotency(self):
        load(self.conn,self.tables)
        self.assertEqual(query(self.conn,"SELECT COUNT(*) AS n FROM fact_trade")[0]["n"],8)
    def test_latest_rank_stability(self):
        rows=[{**self.rows[1],"iso3":"DEU"}, {**self.rows[1],"iso3":"USA","dependency_component":.1}]
        result=sensitivity(rows)
        self.assertEqual(result[0]["baseline_rank"],1)
        self.assertEqual(result[0]["iso3"],"DEU")
        self.assertEqual(result[0]["rank_range"],0)
if __name__=="__main__": unittest.main()
