"""GDELT DOC 2.0 API'den gunluk ortalama haber tonu (timelinetone) ve haber hacmi indirir.
Kullanim: python fetch_gdelt.py <cikti_klasoru>
Hiz limiti: 5 sn'de 1 istek; 429 gelirse bekleyip tekrar dener."""
import sys, time, json, random, urllib.parse, pathlib, requests

QUERIES = {
    "market":   '("stock market" OR "wall street" OR "S&P 500")',
    "XLK": '("tech stocks" OR "technology stocks" OR "chipmakers" OR "semiconductor stocks")',
    "XLF": '("bank stocks" OR "banking sector" OR "financial stocks")',
    "XLE": '("oil prices" OR "energy stocks" OR "crude oil")',
    "XLV": '("healthcare stocks" OR "drugmakers" OR "pharmaceutical stocks")',
    "XLI": '("industrial stocks" OR "manufacturing sector" OR "factory orders")',
    "XLY": '("retail sales" OR "consumer spending" OR "retail stocks")',
    "XLP": '("consumer staples" OR "grocery prices" OR "packaged food")',
    "XLU": '("utility stocks" OR "utilities sector" OR "electricity prices")',
    "XLB": '("commodity prices" OR "mining stocks" OR "copper prices")',
    "XLRE": '("real estate market" OR "REITs" OR "commercial real estate")',
    "XLC": '("media stocks" OR "telecom stocks" OR "streaming services")',
}
BASE = "https://api.gdeltproject.org/api/v2/doc/doc"

def fetch(query, mode, start, end, tries=60):
    """Tek istek; 429/baglanti hatasinda rastgele bekleyip tekrar dener. Basarisizsa None."""
    params = {"query": query + " sourcelang:english sourcecountry:US", "mode": mode, "format": "json",
              "startdatetime": start, "enddatetime": end}
    url = BASE + "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        try:
            r = requests.get(url, timeout=150)
            if r.status_code == 200 and r.text.strip().startswith("{"):
                return r.json()
            print("  status", r.status_code, flush=True)
        except Exception as e:
            print("  err", type(e).__name__, flush=True)
        time.sleep(random.uniform(12, 35))
    return None


def main(out, modes=("timelinetone",)):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    this_year = int(time.strftime("%Y"))
    for name, q in QUERIES.items():
        for mode in modes:
            f = out / f"{name}_{mode}.json"
            if f.exists():
                continue
            rows = []
            for y0 in range(2017, this_year + 1, 2):       # 2 yillik parcalar
                print(name, mode, y0, flush=True)
                d = fetch(q, mode, f"{y0}0101000000", f"{min(y0 + 1, this_year)}1231235959")
                if d is None or not d.get("timeline"):
                    rows = None; break
                rows += d["timeline"][0]["data"]
                time.sleep(random.uniform(6, 10))
            if rows:
                f.write_text(json.dumps({"timeline": [{"data": rows}]}))


if __name__ == "__main__":
    main(sys.argv[1])
