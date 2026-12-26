"""test_et.py çıktılarının özeti: gün bazında kümelenmiş t, dönem ayrımı, filtre ablasyonu.

Geliştirme dönemi: 2022 öncesi (kural seçimi burada yapılır)
Dönem dışı (holdout): 2022-01-01 ve sonrası
"""
import sys
import numpy as np, pandas as pd

AYRIM = pd.Timestamp("2022-01-01")


def yukle(tf):
    r = pd.read_csv(f"sonuclar/islemler_{tf}.csv", parse_dates=["tarih", "kirilim_tarih"])
    r["fark"] = r.getiri - r.rast_kosul
    r["fark_tum"] = r.getiri - r.rast_tum
    r["donem"] = np.where(r.tarih < AYRIM, "2017-21", "2022-26")
    r["gun"] = r.tarih.dt.normalize()
    r["hacim_ok"] = r.kirilim_hacmi >= 1.5
    r["trend_ok"] = np.where(r.yon == "long", r.trend_ust, ~r.trend_ust.astype(bool))
    r["rejim_ok"] = np.where(r.yon == "long", r.btc_boga == 1, r.btc_boga == 0)
    return r


def ozet(d):
    if len(d) == 0:
        return dict(n=0)
    g = d.groupby("gun")["fark"].mean()
    t = g.mean() / (g.std(ddof=1) / np.sqrt(len(g))) if len(g) > 2 else np.nan
    kazanc = d.getiri[d.getiri > 0].sum(); kayip = -d.getiri[d.getiri < 0].sum()
    return dict(n=len(d), gun=len(g), getiri=d.getiri.mean(), medyan=d.getiri.median(),
                isabet=(d.getiri > 0).mean(), kar_faktoru=kazanc / kayip if kayip else np.nan,
                rastgele=d.rast_kosul.mean(), fark=d.fark.mean(), t_kume=t,
                hedef=(d.cikis == "hedef").mean(), stop=(d.cikis == "stop").mean())


def tablo(r, by):
    rows = []
    for k, d in r.groupby(by):
        rows.append({**dict(zip(by if isinstance(by, list) else [by], k if isinstance(k, tuple) else [k])), **ozet(d)})
    return pd.DataFrame(rows)


def fmt(df):
    df = df.copy()
    for c in ["getiri", "medyan", "rastgele", "fark"]:
        if c in df: df[c] = (100 * df[c]).round(2)
    for c in ["isabet", "hedef", "stop"]:
        if c in df: df[c] = (100 * df[c]).round(0)
    for c in ["kar_faktoru", "t_kume"]:
        if c in df: df[c] = df[c].round(2)
    return df


if __name__ == "__main__":
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    for tf in sys.argv[1:] or ["1d"]:
        r = yukle(tf)
        print(f"\n===== {tf}  ({len(r)} sinyal) =====")
        print(fmt(tablo(r, ["yon", "donem"])).to_string(index=False))
        print("-- hacim teyidi")
        print(fmt(tablo(r, ["yon", "donem", "hacim_ok"])).to_string(index=False))
        print("-- formasyon tipi")
        print(fmt(tablo(r, ["yon", "tip"])).to_string(index=False))


def ablasyon(r):
    """Önceden belirlenmiş filtrelerin tek tek ve birlikte etkisi, iki dönemde."""
    kur = {"tüm kırılımlar": r.yon.notna(),
           "+hacim>=1,5x": r.hacim_ok,
           "+trend (EMA200 yönünde)": r.trend_ok,
           "+BTC rejimi yönünde": r.rejim_ok,
           "hacim+trend": r.hacim_ok & r.trend_ok,
           "hacim+trend+rejim (ALGORİTMA)": r.hacim_ok & r.trend_ok & r.rejim_ok}
    rows = []
    for ad, m in kur.items():
        for (yon, donem), d in r[m].groupby(["yon", "donem"]):
            rows.append(dict(kural=ad, yon=yon, donem=donem, **ozet(d)))
    return pd.DataFrame(rows)
