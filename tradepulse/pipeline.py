"""Orchestrate the validated extract/transform/load and produce portable BI artifacts."""
import argparse, csv, json, os, statistics
from collections import Counter
from datetime import datetime, timezone
from .config import ROOT, EXPORTS, YEARS
from .acquire import acquire
from .warehouse import collect, connect, load, query
from .sensitivity import sensitivity, WEIGHTS

def write_csv(name, rows):
    if not rows: raise ValueError(f"No records to export: {name}")
    path=EXPORTS/name
    temp=path.with_suffix(".tmp")
    with temp.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(path)

def build(postgres_dsn=None, allow_partial=False):
    tables, manifest=collect(allow_partial)
    conn=connect(postgres_dsn)
    try:
        load(conn,tables,bool(postgres_dsn))
        metrics=query(conn,"SELECT * FROM v_exposure ORDER BY reporter_name,hs_code,year")
        partners=query(conn,"""SELECT r.iso3, p.hs_code, p.year, q.partner_name, p.partner_rank, p.partner_share
            FROM v_partner_mix p JOIN dim_reporter r ON r.reporter_code=p.reporter_code
            JOIN dim_partner q ON q.partner_code=p.partner_code
            JOIN v_exposure e ON p.reporter_code=e.reporter_code AND p.hs_code=e.hs_code AND p.year=e.year
            WHERE e.quality_status='PASS' AND p.partner_rank<=5
            ORDER BY r.iso3,p.hs_code,p.year,p.partner_rank""")
    finally:
        conn.close()
    if len(metrics)!=len(tables["fact_slice"]): raise AssertionError("Unexpected analytics grain")
    if any((m["exposure_score"] is not None and not 0<=m["exposure_score"]<=100.0000001) for m in metrics):
        raise AssertionError("Invalid exposure score")
    EXPORTS.mkdir(parents=True,exist_ok=True)
    quality=Counter(m["quality_status"] for m in metrics)
    latest=max(m["year"] for m in metrics)
    top=sorted([m for m in metrics if m["year"]==latest and m["exposure_score"] is not None],key=lambda m:-m["exposure_score"])
    robustness=sensitivity(metrics)
    summary={"release":"1.0.0","generated_at_utc":datetime.now(timezone.utc).isoformat(),"source_rows":len(tables["fact_trade"]),
             "macro_rows":len(tables["fact_macro"]),"macro_observations_available":sum(v is not None for r in tables["fact_macro"] for v in r[2:]),
             "slices":len(metrics),"quality_counts":dict(quality),"scored_slices":sum(m["exposure_score"] is not None for m in metrics),
             "first_year":min(YEARS),"latest_year":latest,"top_latest":top[:5],
             "source_snapshot_count":sum(m["status"]=="RETRIEVED" for m in manifest), "expected_snapshot_count":len(manifest),"database_engine":"PostgreSQL" if postgres_dsn else "SQLite",
             "sensitivity_slices":len(robustness),"max_rank_range":max((r["rank_range"] for r in robustness),default=None)}
    write_csv("exposure_metrics.csv",metrics)
    write_csv("top_partner_shares.csv",partners)
    if robustness: write_csv("score_sensitivity.csv",robustness)
    write_csv("quality_audit.csv",[{k:m[k] for k in ("iso3","hs_code","year","source_rows","quality_status","coverage_ratio")} for m in metrics])
    write_csv("source_manifest.csv",manifest)
    (EXPORTS/"build_summary.json").write_text(json.dumps(summary,indent=2,allow_nan=False),encoding="utf-8")
    data=json.dumps({"metrics":metrics,"partners":partners,"summary":summary,"sensitivity":robustness},ensure_ascii=False,allow_nan=False,separators=(",",":")).replace("<","\\u003c")
    template=(ROOT/"docs"/"dashboard_template.html").read_text(encoding="utf-8")
    (ROOT/"dashboard.html").write_text(template.replace("__TRADEPULSE_DATA__",data),encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k!="top_latest"},indent=2))
    print("Dashboard:",ROOT/"dashboard.html")
    return summary

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch",action="store_true",help="Fetch missing API slices before building")
    p.add_argument("--refresh",action="store_true",help="Refresh all API slices (use only when needed)")
    p.add_argument("--allow-partial",action="store_true",help="Flag missing trade snapshots instead of inventing records")
    p.add_argument("--postgres",action="store_true",help="Use dedicated PostgreSQL tradepulse schema; set TRADEPULSE_DSN")
    args=p.parse_args()
    if args.fetch or args.refresh:
        try: acquire(refresh=args.refresh)
        except RuntimeError:
            if not args.allow_partial: raise
            print("Acquisition incomplete; missing trade snapshots will be explicitly flagged.")
    dsn=os.environ.get("TRADEPULSE_DSN") if args.postgres else None
    if args.postgres and not dsn: p.error("Set TRADEPULSE_DSN in the environment first")
    build(dsn,args.allow_partial)
