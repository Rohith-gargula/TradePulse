"""Validate API snapshots and build the warehouse transactionally."""
import hashlib, json, math, sqlite3, os
from collections import Counter
from .config import ROOT, RAW, EXPORTS, REPORTERS, PRODUCTS, YEARS, INDICATORS
from .acquire import tasks

def snapshot(name, expected_url):
    path=RAW/name
    if not path.exists(): raise FileNotFoundError(f"Missing {name}; run acquisition first.")
    payload=json.loads(path.read_text(encoding="utf-8"))
    actual=hashlib.sha256(json.dumps(payload["response"],sort_keys=True,separators=(",",":")).encode()).hexdigest()
    if payload["sha256"]!=actual or payload["url"]!=expected_url: raise ValueError(f"{name}: provenance check failed")
    return payload

def valid_number(x):
    return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)

def normalize_slice(response, reporter, product, year):
    if not isinstance(response,dict) or not isinstance(response.get("data"),list): raise ValueError("Invalid trade response")
    rows=response["data"]
    if len(rows)>=500 or response.get("count")!=len(rows): raise ValueError("Potentially truncated or inconsistent API response")
    seen=set()
    facts=[]; partners={}
    for x in rows:
        expected=(x.get("reporterCode"),x.get("cmdCode"),x.get("refYear"),x.get("flowCode"),x.get("partner2Code"),x.get("customsCode"),x.get("motCode"),x.get("freqCode"),x.get("typeCode"),x.get("reporterISO"))
        if expected!=(reporter,product,year,"M",0,"C00",0,"A","C",REPORTERS[reporter]): raise ValueError(f"Unexpected slice grain: {expected}")
        code=x.get("partnerCode"); value=x.get("primaryValue")
        if not isinstance(code,int) or code<0 or code in seen: raise ValueError(f"Invalid or duplicate partner {code}")
        if not valid_number(value) or value<0: raise ValueError(f"Invalid trade value for partner {code}")
        if not x.get("partnerDesc") or not x.get("classificationCode"): raise ValueError("Missing partner/category label")
        seen.add(code)
        partners[code]=(code,x.get("partnerISO"),x["partnerDesc"])
        facts.append((reporter,product,year,code,float(value),x["classificationCode"]))
    return facts,partners

def collect(allow_partial=False):
    reporters=[(n,iso,{"DEU":"Germany","USA":"United States","JPN":"Japan","IND":"India"}[iso]) for n,iso in REPORTERS.items()]
    partner_map={}; facts=[]; slices=[]; manifest=[]; macro={}
    urls={name:url for name,url,_ in tasks()}
    reverse={iso:n for n,iso in REPORTERS.items()}
    for n in REPORTERS:
        for hs in PRODUCTS:
            for y in YEARS:
                name=f"trade_{n}_{hs}_{y}.json"
                if allow_partial and not (RAW/name).exists():
                    slices.append((n,hs,y,0,"MISSING_SOURCE","",""))
                    manifest.append({"snapshot":name,"records":0,"source":"UN Comtrade","url":urls[name],"retrieved_at_utc":"","sha256":"","status":"MISSING_SOURCE"})
                    continue
                p=snapshot(name,urls[name])
                ff, pp=normalize_slice(p["response"],n,hs,y)
                for k, v in pp.items():
                    if k in partner_map and partner_map[k][1]!=v[1]: raise ValueError(f"Partner code changes ISO: {k}")
                    partner_map[k]=v
                facts.extend(ff)
                slices.append((n,hs,y,len(ff),"RETRIEVED",p["sha256"],p["retrieved_at_utc"]))
                manifest.append({"snapshot":name,"records":len(ff),"source":"UN Comtrade","url":p["url"],"retrieved_at_utc":p["retrieved_at_utc"],"sha256":p["sha256"],"status":"RETRIEVED"})
    for i,field in INDICATORS.items():
        name=f"wb_{i}.json"; p=snapshot(name,urls[name]); result=p["response"]
        if not isinstance(result,list) or len(result)!=2 or result[0].get("pages")!=1: raise ValueError("Unexpected World Bank response")
        seen=set()
        for row in result[1]:
            k=(reverse[row["countryiso3code"]],int(row["date"]))
            if k in seen or k[1] not in YEARS or row["indicator"]["id"]!=i: raise ValueError(f"Unexpected macro grain {k}")
            seen.add(k)
            v=row["value"]
            if v is not None and not valid_number(v): raise ValueError("Invalid macro value")
            macro.setdefault(k,{})[field]=v
        manifest.append({"snapshot":name,"records":len(result[1]),"source":"World Bank WDI","url":p["url"],"retrieved_at_utc":p["retrieved_at_utc"],"sha256":p["sha256"],"status":"RETRIEVED"})
    return {"dim_reporter":reporters,"dim_product":list(PRODUCTS.items()),"dim_partner":sorted(partner_map.values()),"fact_trade":facts,
            "fact_macro":[(n,y,macro.get((n,y),{}).get("inflation_pct"),macro.get((n,y),{}).get("gdp_growth_pct")) for n in REPORTERS for y in YEARS],
            "fact_slice":slices},manifest

def execute_script(conn, name):
    for sql in (ROOT/"sql"/name).read_text().split(";"):
        if sql.strip(): conn.execute(sql)

def connect(dsn=None):
    if dsn:
        import psycopg
        conn=psycopg.connect(dsn)
        conn.execute("CREATE SCHEMA IF NOT EXISTS tradepulse")
        conn.execute("SET search_path TO tradepulse")
        conn.commit()
        return conn
    path=ROOT/"data"/"tradepulse.sqlite"
    path.parent.mkdir(parents=True,exist_ok=True)
    conn=sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def load(conn, tables, postgres=False):
    with (conn.transaction() if postgres else conn):
        execute_script(conn,"schema.sql")
        for table in reversed(list(tables)):
            conn.execute(f"DELETE FROM {table}")
        for table,rows in tables.items():
            if rows:
                mark="%s" if postgres else "?"
                placeholders=",".join([mark]*len(rows[0]))
                cur=conn.cursor()
                cur.executemany(f"INSERT INTO {table} VALUES ({placeholders})",rows)
                cur.close()
        execute_script(conn,"analytics.sql")

def query(conn, sql):
    cur=conn.execute(sql)
    names=[c[0] for c in cur.description]
    out=[dict(zip(names,row)) for row in cur.fetchall()]
    cur.close()
    return out
