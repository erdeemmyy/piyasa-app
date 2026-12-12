"""Kripto trend takibi: SuperTrend (TradingView, KivancOzbilgic; ATR 10 x 3, gunluk mum) yukariyken long, asagiyken nakit.

Neden: 39 coin (14 coken/eski coin dahil), 2017-2026 gunluk veride esit agirlikli portfoy, yon basina %0,15 maliyetle
  al-tut      Sharpe 0,59, azami dusus -%91   (2017-21: 1,14 / 2022-26: -0,08)
  SuperTrend  Sharpe 1,04, azami dusus -%64   (2017-21: 1,61 / 2022-26:  0,30)
Parametreye duyarli degil (10x2 ... 20x3 benzer). Ancak basit "kapanis > SMA50" kurali da ayni sonucu veriyor:
kenar SuperTrend'e ozgu degil, kriptodaki genel trend takibi etkisi. 4 saatlikte zayif, UT Bot (1 x ATR) islem
maliyeti yuzunden kotu. Ayrintilar: ../tv-gostergeler/README.md. Yatirim tavsiyesi degildir.

Kullanim:
  python trend_takip.py            # bugunku yonler (son kapanmis gunluk mum)
  python trend_takip.py --test     # gecmis test ozeti (sistem vs al-tut, iki donem)
"""
import os, sys, argparse
import numpy as np, pandas as pd
_K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_K, "..", "tv-gostergeler"))
import tv_gosterge as TV  # noqa: E402
from veri_binance import yukle  # noqa: E402

PERIYOT, CARPAN, MALIYET = 10, 3.0, 0.0015


def yonler(V):
    rows = []; son = max(d.index[-1] for d in V.values())
    for c, d in V.items():
        d = d[d.Volume > 0]
        if len(d) < 60 or d.index[-1] < son - pd.Timedelta(days=3): continue       # islem gormeyen / delist coinler
        s = TV.supertrend(d.High, d.Low, d.Close, PERIYOT, CARPAN); y = s["yon"]
        deg = y.ne(y.shift()).cumsum(); gun = int((deg == deg.iloc[-1]).sum())
        rows.append(dict(coin=c, tarih=d.index[-1].date(), kapanis=d.Close.iloc[-1], yon="YUKARI (long)" if y.iloc[-1] == 1 else "ASAGI (nakit)",
                         supertrend=round(s["cizgi"].iloc[-1], 6), uzaklik_yuzde=round(100 * (d.Close.iloc[-1] / s["cizgi"].iloc[-1] - 1), 2), yon_gun=gun))
    return pd.DataFrame(rows).sort_values(["yon", "uzaklik_yuzde"], ascending=[False, False])


def test(V):
    rows = []
    for c, d in V.items():
        d = d[d.Volume > 0]
        if len(d) < 300: continue
        r = d.Close.pct_change().fillna(0); pos = (TV.supertrend(d.High, d.Low, d.Close, PERIYOT, CARPAN)["yon"] == 1).astype(float).shift(1).fillna(0)
        rows.append(pd.DataFrame({"t": d.index, "sistem": pos * r - pos.diff().abs().fillna(0) * MALIYET, "al_tut": r}))
    S = pd.concat(rows); out = []
    for per, (a, b) in {"2017-2021": ("2017", "2021-12-31"), "2022-2026": ("2022", "2026-12-31"), "hepsi": ("2017", "2026-12-31")}.items():
        for k in ("sistem", "al_tut"):
            p = S[(S.t >= a) & (S.t <= b)].groupby("t")[k].mean(); eq = (1 + p).cumprod()
            out.append(dict(donem=per, seri=k, yillik=100 * (eq.iloc[-1] ** (365 / len(p)) - 1), sharpe=p.mean() / p.std() * np.sqrt(365), azami_dusus=100 * (eq / eq.cummax() - 1).min()))
    return pd.DataFrame(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--test", action="store_true"); ap.add_argument("--csv"); a = ap.parse_args()
    V = yukle("1d")
    T = test(V) if a.test else yonler(V)
    print(T.round(2).to_string(index=False))
    if a.csv: T.to_csv(a.csv, index=False)
