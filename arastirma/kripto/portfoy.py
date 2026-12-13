"""Algoritma sinyallerinin portföy düzeyinde kaba simülasyonu (günlük grafik).
Her işlem girişte özsermayenin %10'u; en fazla 10 açık pozisyon; kâr/zarar çıkışta
yazılır (gün içi değerleme yok, düşüş biraz az görünür). Kıyas: BTC al-tut.
Kullanım: python portfoy.py 1d
"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analiz as A
from veri_binance import yukle

BAR = {"1d": pd.Timedelta("1D"), "4h": pd.Timedelta("4h"), "1h": pd.Timedelta("1h")}


def sim(r, tf, w=0.10, maks=10):
    r = r.sort_values("tarih").copy()
    r["giris"] = r.tarih + BAR[tf]
    r["cikis_t"] = r.giris + r.sure * BAR[tf]
    acik, ozs, defter = [], 1.0, []
    for _, x in r.iterrows():
        for a in [a for a in acik if a[0] <= x.giris]:
            ozs += a[1]; defter.append((a[0], ozs)); acik.remove(a)
        if len(acik) >= maks:
            continue
        acik.append((x.cikis_t, w * ozs * x.getiri))
    for a in sorted(acik):
        ozs += a[1]; defter.append((a[0], ozs))
    e = pd.Series([v for _, v in defter], index=[t for t, _ in defter]).groupby(level=0).last()
    return e


def metrik(e, bas, son):
    e = e[(e.index >= bas) & (e.index <= son)]
    if len(e) < 2: return {}
    yil = (e.index[-1] - e.index[0]).days / 365.25
    return dict(toplam=e.iloc[-1] / e.iloc[0] - 1, yillik=(e.iloc[-1] / e.iloc[0]) ** (1 / yil) - 1,
                maks_dusus=(e / e.cummax() - 1).min())


if __name__ == "__main__":
    tf = sys.argv[1] if len(sys.argv) > 1 else "1d"
    r = A.yukle(tf)
    algo = r[r.hacim_ok & r.trend_ok & r.rejim_ok]
    btc = yukle("1d")["BTC"]["Close"]
    out = []
    for ad, d in [("Algoritma long+short", algo), ("Algoritma yalnız long", algo[algo.yon == "long"]),
                  ("Tüm kırılımlar", r),
                  ("Rastgele giriş (aynı coin/yön/stop/hedef, tüm kırılımlar)", r.assign(getiri=r.rast_kosul)),
                  ("Rastgele giriş (algoritma ile eşleşik)", algo.assign(getiri=algo.rast_kosul))]:
        d = d.dropna(subset=["getiri"])
        e = sim(d, tf)
        for bas, son in [("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-12-31")]:
            out.append(dict(strateji=ad, donem=f"{bas[:4]}-{son[2:4]}", islem=int(((d.tarih >= bas) & (d.tarih <= son)).sum()),
                            **metrik(e, pd.Timestamp(bas), pd.Timestamp(son))))
    for bas, son in [("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-12-31")]:
        out.append(dict(strateji="BTC al-tut", donem=f"{bas[:4]}-{son[2:4]}", **metrik(btc, pd.Timestamp(bas), pd.Timestamp(son))))
    o = pd.DataFrame(out)
    for c in ["toplam", "yillik", "maks_dusus"]:
        o[c] = (100 * o[c]).round(1)
    o.to_csv(f"sonuclar/portfoy_{tf}.csv", index=False)
    print(o.to_string(index=False))
