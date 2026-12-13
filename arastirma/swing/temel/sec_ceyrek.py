"""SEC XBRL -> ceyreklik net kar (ilk raporlandigi haliyle, point-in-time) ve kazanc surprizi (SUE).
Q1-Q3: 10-Q'daki 3 aylik degerler. Q4 = yillik (10-K) - ayni mali yilin uc ceyregi; tarihi 10-K dosyalama tarihi.
SUE (Bernard-Thomas tipi, mevsimsel rastgele yuruyus): (NK_q - NK_{q-4}) / std(son 8 ceyregin ayni farki, q haric).
Not: tarih olarak SEC dosyalama tarihi kullanilir; sirketin kazanc aciklamasi genelde birkac gun-hafta once oldugu
icin bu temkinlidir (bilanco sonrasi kaymanin ilk kismi kacirilir).
Kullanim: python -m temel.sec_ceyrek --cikti data/sec_ceyrek.parquet"""
import argparse, os, sys, time
import numpy as np, pandas as pd, requests
from temel.sec_indir import UA, PY_DIR, cik_haritasi, _gun

KAVRAMLAR = ["NetIncomeLoss", "ProfitLoss", "NetIncomeLossAvailableToCommonStockholdersBasic"]


def ceyrekler(facts):
    gaap = facts.get("facts", {}).get("us-gaap", {})
    for k in KAVRAMLAR:
        if k in gaap and "USD" in gaap[k]["units"]:
            v = pd.DataFrame(gaap[k]["units"]["USD"])
            break
    else:
        return pd.DataFrame()
    v = v[v["form"].astype(str).str.match(r"10-[QK]")].dropna(subset=["start"])
    if v.empty:
        return pd.DataFrame()
    v["gun"] = [_gun(a, b) for a, b in zip(v["start"], v["end"])]
    v["filed"] = pd.to_datetime(v["filed"]); v["end"] = pd.to_datetime(v["end"]); v["start"] = pd.to_datetime(v["start"])
    # ilk raporlanan deger (sonraki duzeltmeler yok sayilir)
    v = v.sort_values("filed")
    q = v[v["gun"].between(80, 100)].drop_duplicates(["end"], keep="first")[["start", "end", "val", "filed"]]
    y = v[v["gun"].between(340, 380)].drop_duplicates(["end"], keep="first")[["start", "end", "val", "filed"]]
    q4 = []
    for _, r in y.iterrows():
        if (q["end"] == r["end"]).any():
            continue
        ic = q[(q["start"] >= r["start"] - pd.Timedelta(days=5)) & (q["end"] <= r["end"] - pd.Timedelta(days=60))]
        if len(ic) == 3:
            q4.append(dict(start=ic["end"].max() + pd.Timedelta(days=1), end=r["end"], val=r["val"] - ic["val"].sum(), filed=r["filed"]))
    q = pd.concat([q, pd.DataFrame(q4)], ignore_index=True).sort_values("end").reset_index(drop=True)
    # q-4 eslesmesi: ~1 yil once biten ceyrek
    onc = []
    for _, r in q.iterrows():
        m = q[(q["end"] - (r["end"] - pd.Timedelta(days=365))).abs() <= pd.Timedelta(days=20)]
        onc.append(m["val"].iloc[0] if len(m) else np.nan)
    q["fark"] = q["val"] - np.array(onc)
    sd = q["fark"].shift(1).rolling(8, min_periods=4).std()
    q["sue"] = (q["fark"] / sd).clip(-10, 10)
    return q


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cikti", default="data/sec_ceyrek.parquet"); a = ap.parse_args()
    sys.path.insert(0, os.path.join(PY_DIR, "hisse"))
    from evren import TICKERS; from evren2 import SEKTOR2
    tick = list(dict.fromkeys(list(TICKERS) + list(SEKTOR2)))
    cm = cik_haritasi(); parca = []
    for i, t in enumerate(tick):
        cik = cm.get(t.replace(".", "-")) or cm.get(t)
        if cik is None:
            continue
        for _ in range(3):
            try:
                rq = requests.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json", headers=UA, timeout=60)
                if rq.status_code == 200:
                    d = ceyrekler(rq.json())
                    if len(d):
                        parca.append(d.assign(hisse=t))
                    break
            except Exception:
                pass
            time.sleep(2)
        time.sleep(0.15)
        if i % 50 == 0:
            print(i, t, flush=True)
    df = pd.concat(parca, ignore_index=True)
    df.to_parquet(a.cikti); print("satir", len(df), "hisse", df.hisse.nunique())


if __name__ == "__main__":
    main()
