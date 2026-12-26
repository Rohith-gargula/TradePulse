"""Deterministic policy-weight sensitivity analysis; not a predictive model."""
WEIGHTS={
    "baseline":(0.45,0.35,0.20),
    "concentration_heavy":(0.65,0.25,0.10),
    "recent_decline_heavy":(0.30,0.25,0.45),
}
def sensitivity(metrics):
    latest=max(m["year"] for m in metrics)
    rows=[m for m in metrics if m["year"]==latest and m["exposure_score"] is not None]
    out={}
    for m in rows:
        k=(m["iso3"],m["hs_code"])
        out[k]={"iso3":m["iso3"],"hs_code":m["hs_code"],"year":latest}
        vals=(m["concentration_component"],m["dependency_component"],m["decline_component"])
        for name,weights in WEIGHTS.items():
            out[k][name+"_score"]=100*sum(v*w for v,w in zip(vals,weights))
    for name in WEIGHTS:
        vals=sorted(set(round(r[name+"_score"],9) for r in out.values()),reverse=True)
        for r in out.values():
            r[name+"_rank"]=vals.index(round(r[name+"_score"],9))+1
    for r in out.values():
        ranks=[r[name+"_rank"] for name in WEIGHTS]
        r["rank_range"]=max(ranks)-min(ranks)
    return sorted(out.values(),key=lambda r:(r["baseline_rank"],r["iso3"],r["hs_code"]))
