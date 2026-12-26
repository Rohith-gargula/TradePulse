"""Small bounded queries; raw responses are private/cache and never committed."""
import argparse, concurrent.futures, hashlib, json, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path
from datetime import datetime, timezone
from .config import RAW, REPORTERS, PRODUCTS, YEARS, INDICATORS

def get_json(url):
    for attempt in range(3):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "TradePulse educational analytics/1.0", "Accept": "application/json"})
            with urllib.request.urlopen(request, timeout=35) as response:
                return json.load(response)
        except (urllib.error.URLError, TimeoutError, ValueError) as err:
            if isinstance(err, urllib.error.HTTPError) and err.code in (400, 401, 403, 404):
                raise
            if attempt == 2:
                raise
            retry_after = err.headers.get("Retry-After") if isinstance(err, urllib.error.HTTPError) else None
            if retry_after and retry_after.isdigit():
                delay = int(retry_after)
                if delay > 90: raise RuntimeError(f"Server requests waiting {delay}s; retry later.") from err
            else:
                delay = 15 * (attempt+1) if isinstance(err, urllib.error.HTTPError) and err.code==429 else 2 ** attempt * 3
            time.sleep(delay)

def trade_url(reporter, product, year):
    params = {"period": year, "reporterCode": reporter, "cmdCode": product, "flowCode": "M", "partner2Code": 0, "customsCode": "C00", "motCode": 0, "maxRecords": 500, "breakdownMode": "classic", "includeDesc": "true"}
    return "https://comtradeapi.un.org/public/v1/preview/C/A/HS?" + urllib.parse.urlencode(params)

def wb_url(indicator):
    countries=";".join(REPORTERS.values())
    return f"https://api.worldbank.org/v2/country/{countries}/indicator/{indicator}?date={min(YEARS)}:{max(YEARS)}&format=json&per_page=1000"

def fetch_one(task, refresh=False):
    name,url,kind = task
    out=RAW / name
    if out.exists() and not refresh:
        payload=json.loads(out.read_text())
        result=payload["response"]
        sha=hashlib.sha256(json.dumps(result,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        if sha != payload["sha256"]: raise ValueError(f"{name}: cached response checksum mismatch")
    else:
        result=get_json(url)
        time.sleep(1.5)
        if kind=="trade":
            if not isinstance(result,dict) or not isinstance(result.get("data"),list): raise ValueError(f"Unexpected Comtrade response: {name}")
            if len(result["data"]) >= 500: raise ValueError(f"{name}: preview limit reached, use a suitably scoped authorized query")
        else:
            if not isinstance(result,list) or len(result)!=2 or result[0].get("pages")!=1: raise ValueError(f"Unexpected World Bank response: {name}")
        sha=hashlib.sha256(json.dumps(result,sort_keys=True,separators=(",",":")).encode()).hexdigest()
        payload={"url":url,"retrieved_at_utc":datetime.now(timezone.utc).isoformat(),"sha256":sha,"response":result}
        temp=out.with_suffix(".tmp")
        temp.write_text(json.dumps(payload,ensure_ascii=False),encoding="utf-8")
        temp.replace(out)
    count=len(result["data"] if kind=="trade" else result[1])
    print(f"{name}: {count} records",flush=True)
    return name

def tasks():
    return [(f"trade_{r}_{p}_{y}.json",trade_url(r,p,y),"trade") for r in REPORTERS for p in PRODUCTS for y in YEARS] + [(f"wb_{i}.json",wb_url(i),"wb") for i in INDICATORS]

def acquire(refresh=False, workers=1):
    RAW.mkdir(parents=True,exist_ok=True)
    errors=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures={pool.submit(fetch_one,t,refresh):t for t in tasks()}
        for future in concurrent.futures.as_completed(futures):
            try: future.result()
            except Exception as e:
                errors.append(f"{futures[future][0]}: {e}")
                print(f"FAILED {errors[-1]}",flush=True)
    if errors: raise RuntimeError("Acquisition incomplete:\n"+"\n".join(errors))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--refresh",action="store_true")
    p.add_argument("--workers",type=int,default=1,choices=range(1,5))
    a=p.parse_args()
    acquire(a.refresh,a.workers)
