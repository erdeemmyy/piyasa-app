"""SEC EDGAR XBRL companyfacts -> yillik (10-K) temel veri, point-in-time (dosyalama tarihiyle).
Kullanim: python -m temel.sec_indir --cikti data/sec_yillik.parquet
SEC adil kullanim: saniyede en fazla ~8 istek, User-Agent zorunlu."""
import argparse, json, os, sys, time, gzip
import requests, pandas as pd

UA = {"User-Agent": "PhantomFinanceResearch research@example.com", "Accept-Encoding": "gzip"}
PY_DIR = os.environ.get("PF_PIYASA_DIR", "/mnt/project-files/piyasa-yonu")

# alan -> aday XBRL kavramlari (ilk bulunan kullanilir); tip: akim (duration) / stok (instant)
KAVRAM = {
    "gelir": (["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
               "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueGoodsNet",
               "RevenuesNetOfInterestExpense", "InterestAndDividendIncomeOperating"], "akim"),
    "smm": (["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold", "CostOfServices"], "akim"),
    "brut_kar": (["GrossProfit"], "akim"),
    "net_kar": (["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"], "akim"),
    "fvok": (["OperatingIncomeLoss"], "akim"),
    "isl_nakit": (["NetCashProvidedByUsedInOperatingActivities",
                   "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"], "akim"),
    "capex": (["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"], "akim"),
    "temettu": (["PaymentsOfDividends", "PaymentsOfDividendsCommonStock"], "akim"),
    "geri_alim": (["PaymentsForRepurchaseOfCommonStock"], "akim"),
    "aktif": (["Assets"], "stok"),
    "ozkaynak": (["StockholdersEquity",
                  "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"], "stok"),
    "uv_borc": (["LongTermDebtNoncurrent", "LongTermDebt"], "stok"),
    "don_varlik": (["AssetsCurrent"], "stok"),
    "kv_borc": (["LiabilitiesCurrent"], "stok"),
    "hisse_adet": (["CommonStockSharesOutstanding"], "stok"),
    "ort_adet": (["WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"], "akim"),
}


def cik_haritasi():
    j = requests.get("https://www.sec.gov/files/company_tickers.json", headers=UA, timeout=30).json()
    return {v["ticker"].upper(): int(v["cik_str"]) for v in j.values()}


def _gun(a, b):
    return (pd.Timestamp(b) - pd.Timestamp(a)).days


def cikar(facts, ticker):
    """companyfacts json -> her 10-K dosyalamasi icin bir satir (cari mali yil sonu degerleri).
    Ayni alan icin birden cok kavram varsa, o dosyalamada cari yil degeri olan ilk aday kullanilir."""
    gaap = facts.get("facts", {}).get("us-gaap", {})
    dei = facts.get("facts", {}).get("dei", {})
    kay = []   # (accn, filed, alan, oncelik, end, val)
    for alan, (adaylar, tip) in KAVRAM.items():
        for o, k in enumerate(adaylar):
            if k not in gaap:
                continue
            birim = gaap[k]["units"]
            vals = birim.get("USD") or birim.get("shares") or next(iter(birim.values()))
            for v in vals:
                if not str(v.get("form", "")).startswith("10-K"):
                    continue
                if tip == "akim" and ("start" not in v or not (340 <= _gun(v["start"], v["end"]) <= 380)):
                    continue
                kay.append((v["accn"], v["filed"], alan, o, v["end"], v["val"]))
    if not kay:
        return pd.DataFrame()
    k = pd.DataFrame(kay, columns=["accn", "dosyalama", "alan", "oncelik", "end", "val"])
    k["dosyalama"] = k.groupby("accn")["dosyalama"].transform("min")
    k["donem_sonu"] = k.groupby("accn")["end"].transform("max")
    k = k[k["end"] == k["donem_sonu"]].sort_values("oncelik").drop_duplicates(["accn", "alan"])
    df = k.pivot_table(index=["accn", "dosyalama", "donem_sonu"], columns="alan", values="val", aggfunc="first").reset_index()
    df.insert(0, "hisse", ticker)
    for alan in KAVRAM:
        if alan not in df:
            df[alan] = float("nan")
    so = dei.get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
    kap = {}
    for v in so:      # birden cok hisse sinifi (A/B/C) ayni dosyalamada ayri satir: toplanir
        kap.setdefault(v["accn"], {})[v.get("end")] = kap.get(v["accn"], {}).get(v.get("end"), 0) + v["val"]
    kap = {a: d[max(d)] for a, d in kap.items()}
    df["kapak_adet"] = df["accn"].map(kap)
    # ayni mali yil icin duzeltilmis (10-K/A) dosyalamalar: ilk dosyalama point-in-time olarak tutulur
    df = df.sort_values("dosyalama").drop_duplicates("donem_sonu", keep="first")
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cikti", default="data/sec_yillik.parquet")
    a = ap.parse_args()
    sys.path.insert(0, os.path.join(PY_DIR, "hisse"))
    from evren import TICKERS; from evren2 import SEKTOR2
    tick = list(dict.fromkeys(list(TICKERS) + list(SEKTOR2)))
    cm = cik_haritasi()
    parcalar, eksik = [], []
    for i, t in enumerate(tick):
        cik = cm.get(t.replace(".", "-")) or cm.get(t)
        if cik is None:
            eksik.append(t); continue
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
        for deneme in range(3):
            try:
                rq = requests.get(url, headers=UA, timeout=60)
                if rq.status_code == 200:
                    parcalar.append(cikar(rq.json(), t)); break
                time.sleep(2)
            except Exception as e:
                time.sleep(2)
        else:
            eksik.append(t)
        time.sleep(0.15)
        if i % 50 == 0:
            print(i, t, flush=True)
    df = pd.concat([p for p in parcalar if len(p)], ignore_index=True)
    df["dosyalama"] = pd.to_datetime(df["dosyalama"]); df["donem_sonu"] = pd.to_datetime(df["donem_sonu"])
    df = df.sort_values(["hisse", "dosyalama"])
    os.makedirs(os.path.dirname(a.cikti) or ".", exist_ok=True)
    df.to_parquet(a.cikti)
    print("satir", len(df), "hisse", df.hisse.nunique(), "eksik", eksik)


if __name__ == "__main__":
    main()
