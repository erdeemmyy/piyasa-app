"""Guncel veriyi indirir ve S&P 500 + 11 sektor icin bugunku durumu yazdirir (surum 4).
   python bugun.py            (veriyi yeniler)
   python bugun.py --cache    (data/ klasorundeki veriyi kullanir)"""
import sys, warnings
import pandas as pd
warnings.filterwarnings("ignore")
from phantom_direction import data, regime4 as R4, context as C
if "--cache" not in sys.argv:
    data.refresh("data")
d = data.load("data"); y = d["yahoo"]; fred = d["fred"]; op = d["options"]
ctx = C.context(y, fred, d["news_sffed"]); puan = C.firsat_puani(ctx)
last = ctx.dropna(subset=["enflasyon_yillik"]).iloc[-1]
print(f"Makro: enflasyon %{last.enflasyon_yillik:.1f} | 3 aylik faiz 1 yillik degisim {last.tbill_degisim_250g:+.2f} puan | "
      f"VIX 120g zirve {last.vix_zirve_120g:.1f} | kredi farki zirveden {last.kredi_zirveden_daralma:+.2f} | FIRSAT kalite puani {int(puan.dropna().iloc[-1])}/3")
rows = []
for t in [data.MARKET, *data.SECTORS]:
    p = y[t].dropna()
    o = R4.run(p, op["^VIX"].reindex(p.index, method="ffill"), fred.BAA10Y, fred.T10Y3M, ctx, puan, op["^VVIX"], op["^VIX9D"],
               gate=True, quality_exit=True, early_exit=False, min_puan=3)
    l = o.iloc[-1]; f = lambda c: (o.index[o[c]][-1].date() if o[c].any() else None)
    rows.append({"varlik": t, "ad": "S&P 500" if t == data.MARKET else data.SECTORS[t], "tarih": o.index[-1].date(), "durum": l.durum,
                 "durum_baslangici": o.index[o.durum != o.durum.shift(1)][-1].date(),
                 "son_erken_firsat": f("erken_firsat_bayrak"), "son_teyitli_firsat": f("firsat_bayrak"), "son_sok": f("sok_bayrak"),
                 "200g_ort_farki_%": round(100 * (l.fiyat / p.rolling(200).mean().iloc[-1] - 1), 1),
                 "zirveden_dusus_%": round(100 * (l.fiyat / p.rolling(252).max().iloc[-1] - 1), 1)})
T = pd.DataFrame(rows); T.to_csv("results/v4_bugun.csv", index=False)
print(T.to_string(index=False))
print("\nBu cikti yatirim tavsiyesi degildir.")
