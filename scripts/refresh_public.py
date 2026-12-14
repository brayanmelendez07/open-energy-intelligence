"""OEI data refresh: public annual WDI indicators and Dominican catalog metadata.
No credentials, no private data, no third-party Python dependencies.
"""
import datetime as dt
import json
import math
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "public-energy.json"
COUNTRIES = {"DOM":"República Dominicana","PAN":"Panamá","CRI":"Costa Rica","COL":"Colombia","CHL":"Chile"}
INDICATORS = {
    "EG.ELC.ACCS.ZS": {"label":"Acceso a electricidad (% población)", "provider":"World Bank / ESMAP"},
    "EG.ELC.RNEW.ZS": {"label":"Generación eléctrica renovable (%)", "provider":"IEA Energy Statistics Data Browser"},
    "EG.ELC.LOSS.ZS": {"label":"Pérdidas de transmisión y distribución (% producción)", "provider":"IEA Energy Statistics Data Browser"},
}
CATALOG = {
    "EDEEste":"estadisticas-de-energia-entregadas-y-perdidas",
    "EDESur":"edesur-energia-entregada-perdida-gwh",
    "EDENorte":"relacion-entre-energia-comprada-vs-energia-facturada-en-kwh",
    "MEM despacho":"despacho-generadoras-energia",
}

def get_json(url):
    for attempt in range(3):
        try:
            req = Request(url, headers={"User-Agent":"OpenEnergyIntelligence/0.2 (public statistics)", "Accept":"application/json"})
            with urlopen(req, timeout=25) as response:
                raw = response.read(8_000_001)
                if len(raw) > 8_000_000:
                    raise ValueError("response too large")
                return json.loads(raw)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)

def parse_wdi(payload, code):
    if not isinstance(payload, list) or len(payload) != 2 or not isinstance(payload[1], list):
        raise ValueError("unexpected WDI format")
    if int(payload[0].get("pages", 1)) != 1:
        raise ValueError("unexpected pagination")
    rows = {}
    for row in payload[1]:
        country, year, value = row.get("countryiso3code"), row.get("date"), row.get("value")
        if country not in COUNTRIES or value is None:
            continue
        if row.get("indicator", {}).get("id") != code or not isinstance(year, str) or not year.isdigit():
            raise ValueError("invalid indicator or period")
        if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError("invalid percentage")
        if not 2000 <= int(year) <= dt.date.today().year:
            raise ValueError("invalid year")
        key = (country, int(year))
        if key in rows and rows[key]["value"] != value:
            raise ValueError("conflicting duplicate")
        rows[key] = {"country":country,"year":int(year),"value":value}
    if not any(k[0] == "DOM" for k in rows):
        raise ValueError("missing Dominican Republic observations")
    return sorted(rows.values(), key=lambda r:(r["country"],r["year"]))

def refresh():
    previous = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    result = {"schema":1,"checked_at":now,"countries":COUNTRIES,"indicators":{},"catalog":{}}
    for code, info in INDICATORS.items():
        url = "https://api.worldbank.org/v2/country/" + ";".join(COUNTRIES) + "/indicator/" + code + "?" + urlencode({"format":"json","date":"2000:"+str(dt.date.today().year),"per_page":1000,"source":2})
        old = previous.get("indicators", {}).get(code, {})
        item = {**info,"url":"https://data.worldbank.org/indicator/"+code,"api":url,"license":"CC BY 4.0; World Bank dataset terms","rows":old.get("rows",[]),"last_success":old.get("last_success")}
        try:
            rows = parse_wdi(get_json(url), code)
            old_max = max((r["year"] for r in item["rows"] if r["country"]=="DOM"), default=0)
            new_max = max(r["year"] for r in rows if r["country"]=="DOM")
            if new_max < old_max:
                raise ValueError("source period regressed")
            item.update(rows=rows,last_success=now,status="ok")
        except Exception as exc:
            item.update(status="stale" if item["rows"] else "unavailable",error=type(exc).__name__)
            print(code, "retained previous data:", type(exc).__name__)
        result["indicators"][code] = item
    for name, slug in CATALOG.items():
        old = previous.get("catalog",{}).get(name,{})
        item = {**old,"url":"https://www.datos.gov.do/dataset/"+slug}
        try:
            payload = get_json("https://www.datos.gov.do/api/3/action/package_show?"+urlencode({"id":slug}))
            if payload.get("success") is not True or not isinstance(payload.get("result"),dict):
                raise ValueError("catalog unavailable")
            pkg = payload["result"]
            if pkg.get("name") != slug:
                raise ValueError("dataset mismatch")
            resources = [{"name":str(r.get("name") or ""), "format":str(r.get("format") or ""), "modified":r.get("last_modified") or r.get("metadata_modified")} for r in pkg.get("resources",[]) if isinstance(r,dict)]
            item.update(status="ok",title=pkg.get("title"),modified=pkg.get("metadata_modified"),license=pkg.get("license_title"),resources=resources,last_success=now)
            item.pop("error",None)
        except Exception as exc:
            item.update(status="stale" if item.get("last_success") else "unavailable",error=type(exc).__name__)
            print(name,"catalog:",type(exc).__name__)
        result["catalog"][name]=item
    OUT.parent.mkdir(parents=True,exist_ok=True)
    tmp=OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    tmp.replace(OUT)
    print("Saved validated snapshot",OUT)
    return any(x["status"]=="ok" for x in result["indicators"].values())

if __name__ == "__main__":
    if not refresh():
        print("WARNING: no WDI source returned a validated snapshot; previous values preserved.")
