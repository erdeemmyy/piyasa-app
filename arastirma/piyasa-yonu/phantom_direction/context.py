"""Kuresel baglam parametreleri ve FIRSAT kalite puani (hata analizinden turetildi).

FIRSAT kalite puani (0-3) = asagidaki uc kosuldan kac tanesi saglaniyor:
  1) yillik enflasyon (TUFE) <= %3            -> merkez bankasinin destek verebilecegi ortam
  2) VIX'in son 120 gundeki zirvesi >= 40     -> gercek bir teslimiyet (kapitulasyon) yasanmis
  3) kredi farki 60 gunluk zirvesinden >= 0.15 puan daralmis -> kredi piyasasi toparlaniyor
Puan >= 2 -> "A" (guclu), aksi halde "B" (zayif). Tum girdiler o gun bilinen verilerdir
(TUFE ve issizlik 45 takvim gunu, kredi farki 2 is gunu gecikmeli)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import features as F, features2 as F2

Q = dict(enflasyon_max=3.0, vix_zirve_min=40.0, kredi_daralma=-0.15)


def context(y: pd.DataFrame, fred: pd.DataFrame, news_sffed: pd.Series) -> pd.DataFrame:
    bidx = pd.bdate_range("1988-01-01", y.index[-1])
    d = {"news_sffed": news_sffed}

    g = pd.DataFrame(index=bidx)
    fr = lambda s, lag=1: fred[s].dropna().reindex(bidx, method="ffill").shift(lag)
    tb, t10, baa, c3 = fr("DTB3"), fr("DGS10"), fr("BAA10Y", 2), fr("T10Y3M")
    g["tbill_degisim_120g"] = tb.diff(120); g["tbill_degisim_250g"] = tb.diff(250)
    g["faiz10y_degisim_120g"] = t10.diff(120)
    g["egri_10y3a"] = c3; g["egri_ters_18ay"] = (c3.rolling(378, min_periods=60).min() < 0).astype(float)
    g["kredi_farki"] = baa; g["kredi_z"] = F.zscore(baa, 756, 252)
    g["kredi_degisim_20g"] = baa.diff(20); g["kredi_degisim_60g"] = baa.diff(60)
    g["kredi_zirveden_daralma"] = baa - baa.rolling(60).max()
    yy = y.reindex(bidx).ffill(limit=3)
    g["petrol_degisim_120g"] = F2.oil_logret(yy, fred, bidx).rolling(120).sum()
    g["dolar_degisim_120g"] = np.log(yy["DX-Y.NYB"]).diff(120)
    vix = yy["^VIX"]
    g["vix"] = vix; g["vix_zirve_30g"] = vix.rolling(30).max(); g["vix_zirve_120g"] = vix.rolling(120).max()
    def monthly(s, yoy):
        m = fred[s].dropna(); m = (m.pct_change(12) * 100) if yoy else m
        m.index = m.index + pd.Timedelta(days=45)                 # yayin gecikmesi
        return m.reindex(bidx, method="ffill")
    g["enflasyon_yillik"] = monthly("CPIAUCSL", True)
    g["enflasyon_degisim_6ay"] = g["enflasyon_yillik"].diff(126)
    un = monthly("UNRATE", False)
    g["issizlik_12ay_dipten_fark"] = un - un.rolling(252).min()
    g["reel_kisa_faiz"] = tb - g["enflasyon_yillik"]
    ns = d["news_sffed"].asfreq("D").interpolate(limit=3)
    g["haber_seviye_z"] = F.zscore(ns, 756, 252).shift(7).reindex(bidx, method="ffill")
    g["haber_bozucu"] = F.news_disturbance(d["news_sffed"], bidx, lag_days=7, halflife=None)
    g["bakir_altin_60g"] = np.log(yy["HG=F"] / yy["GC=F"]).diff(60)
    return g



def firsat_puani(ctx: pd.DataFrame) -> pd.Series:
    return ((ctx.enflasyon_yillik <= Q["enflasyon_max"]).astype(int) + (ctx.vix_zirve_120g >= Q["vix_zirve_min"]).astype(int)
            + (ctx.kredi_zirveden_daralma <= Q["kredi_daralma"]).astype(int)).rename("firsat_puani")
