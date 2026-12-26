"""Regression checks against the included real-data export, not the live APIs."""
import csv, json, math, re, unittest
from tradepulse.config import ROOT, EXPORTS, REPORTERS, PRODUCTS, YEARS

def read_csv(name):
    with (EXPORTS/name).open(encoding="utf-8",newline="") as f: return list(csv.DictReader(f))

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.metrics=read_csv("exposure_metrics.csv")
        self.summary=json.loads((EXPORTS/"build_summary.json").read_text())
    def test_expected_grain_and_source_counts(self):
        keys={(int(x["reporter_code"]),x["hs_code"],int(x["year"])) for x in self.metrics}
        self.assertEqual(keys,{(r,p,y) for r in REPORTERS for p in PRODUCTS for y in YEARS})
        self.assertEqual(len(keys),len(self.metrics))
        self.assertEqual(sum(int(x["source_rows"]) for x in self.metrics),self.summary["source_rows"])
        self.assertEqual(len(read_csv("source_manifest.csv")),self.summary["expected_snapshot_count"])
    def test_quality_and_scoring_invariants(self):
        for x in self.metrics:
            if x["quality_status"]=="PASS":
                self.assertLessEqual(abs(float(x["coverage_ratio"])-1),0.02)
                self.assertTrue(0<=float(x["hhi"])<=1.00000001)
                self.assertTrue(0<=float(x["top1_share"])<=float(x["top3_share"])<=1.00000001)
                self.assertTrue(math.isclose(float(x["stress_loss_share"]),float(x["stress_loss_usd"])/float(x["world_import_usd"]),rel_tol=1e-10))
            if not x["exposure_score"]: continue
            self.assertEqual(x["quality_status"],"PASS")
            s=100*(.45*float(x["concentration_component"])+.35*float(x["dependency_component"])+.20*float(x["decline_component"]))
            self.assertAlmostEqual(float(x["exposure_score"]),s,places=8)
        self.assertEqual(sum(bool(x["exposure_score"]) for x in self.metrics),self.summary["scored_slices"])
    def test_first_year_scores_withheld(self):
        for r in self.metrics:
            if int(r["year"])==min(YEARS): self.assertEqual(r["exposure_score"],"")
    def test_dashboard_matches_export(self):
        html=(ROOT/"dashboard.html").read_text(encoding="utf-8")
        dataset=json.loads(re.search(r'<script type="application/json" id="dataset">(.*?)</script>',html,re.S).group(1))
        self.assertEqual(dataset["summary"],self.summary)
        self.assertEqual(len(dataset["metrics"]),len(self.metrics))
        for a,b in zip(dataset["metrics"],self.metrics):
            self.assertEqual(str(a["iso3"]),b["iso3"])
            self.assertEqual(str(a["year"]),b["year"])
            self.assertEqual(a["quality_status"],b["quality_status"])
            if a["exposure_score"] is not None:self.assertAlmostEqual(a["exposure_score"],float(b["exposure_score"]))
    def test_sensitivity_ranks(self):
        latest=[r for r in self.metrics if int(r["year"])==max(YEARS) and r["exposure_score"]]
        rows=read_csv("score_sensitivity.csv")
        self.assertEqual(len(rows),len(latest))
        for r in rows:
            ranks=[int(r[k]) for k in ("baseline_rank","concentration_heavy_rank","recent_decline_heavy_rank")]
            self.assertEqual(int(r["rank_range"]),max(ranks)-min(ranks))
if __name__=="__main__":unittest.main()
