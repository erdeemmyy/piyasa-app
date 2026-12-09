"""v2 gosterge seti: 1994'ten bugune uzun gecmis (2000-02, 2007-09, 2020, 2022 ayi piyasalarini kapsar).
Tum degerler t gunu kapanisinda bilinen veriden uretilir (kayan pencere + yayin gecikmeleri)."""
from __future__ import annotations
import numpy as np
import pandas as pd
from .data import MARKET
from .features import zscore, squash, trend, news_disturbance, LEGACY


def oil_logret(y: pd.DataFrame, fred: pd.DataFrame, idx) -> pd.Series:
    """Petrol gunluk log getirisi: Brent vadeli (2007+), yoksa WTI vadeli (2000+), yoksa FRED Brent spot (5 gun gecikmeli)."""
    def lr(s):
        s = s.where(s > 1)
        return np.log(s).diff().clip(-0.3, 0.3)
    a = lr(y["BZ=F"].reindex(idx))
    b = lr(y["CL=F"].reindex(idx))
    c = lr(fred["DCOILBRENTEU"].reindex(idx, method="ffill")).shift(5)
    return a.fillna(b).fillna(c).fillna(0.0)


def market_features(y, fred, fg, news_sffed) -> pd.DataFrame:
    idx = y[MARKET].dropna().index
    y = y.reindex(idx).ffill(limit=3)
    spy = y[MARKET]; lp = np.log(spy)
    f = pd.DataFrame(index=idx)
    # Trend / momentum / dusus derinligi
    f["trend_50"] = trend(spy, 50, 0.03)
    f["trend_200"] = trend(spy, 200, 0.06)
    f["mom_252"] = np.tanh(lp.diff(252) / 0.20)
    f["dd_252"] = np.tanh((spy / spy.rolling(252, min_periods=120).max() - 1) / 0.10)   # 0 = zirvede, -1 = derin dusus
    f["ret_5"] = squash(zscore(lp.diff(5)))
    f["ret_20"] = squash(zscore(lp.diff(20)))
    # Oynaklik
    rv = np.log(lp.diff().rolling(20).std() * np.sqrt(252))
    f["rvol"] = squash(zscore(rv, 504, 252))
    lv = np.log(y["^VIX"])
    f["vix_lvl"] = squash(zscore(lv))
    f["vix_abs"] = np.tanh((y["^VIX"] - 20) / 10)
    f["vix_chg"] = squash(zscore(lv.diff(10)))
    f["vix_term"] = np.tanh((y["^VIX"] / y["^VIX3M"] - 0.92) / 0.08)
    # Kredi: Moody's Baa - 10y Hazine farki (FRED, 2 is gunu gecikmeli) + HYG/IEF
    baa = fred["BAA10Y"].reindex(idx, method="ffill").shift(2)
    f["credit_lvl"] = squash(zscore(baa, 756, 252))
    f["credit_chg"] = squash(zscore(baa.diff(20)))
    f["credit_hy"] = squash(zscore(np.log(y["HYG"] / y["IEF"]).diff(20)))
    # Dolar, faiz, getiri egrisi
    f["dollar"] = squash(zscore(np.log(y["DX-Y.NYB"]).diff(20)))
    f["dollar_60"] = squash(zscore(np.log(y["DX-Y.NYB"]).diff(60)))
    f["rate_chg"] = squash(zscore(y["^TNX"].diff(20)))
    f["rate_chg_120"] = squash(zscore(y["^TNX"].diff(120), 756, 252))
    c2 = fred["T10Y2Y"].reindex(idx, method="ffill").shift(1)
    c3 = fred["T10Y3M"].reindex(idx, method="ffill").shift(1)
    f["curve"] = np.tanh(c2 / 1.0)
    f["curve_inv"] = np.tanh(c3.rolling(252, min_periods=60).min() / 0.5)       # son 1 yildaki en ters egri (durgunluk onculu)
    # Petrol
    o = oil_logret(y, fred, idx)
    f["oil"] = squash(zscore(o.rolling(20).sum()))
    f["oil_120"] = squash(zscore(o.rolling(120).sum(), 756, 252))
    # Genislik
    f["breadth_rs"] = squash(zscore(np.log(y["RSP"] / spy).diff(20)))
    above = pd.concat([(y[s] > y[s].rolling(50).mean()).astype(float).where(y[s].rolling(50).mean().notna())
                       for s in LEGACY], axis=1)
    f["breadth_sec"] = above.mean(axis=1) * 2 - 1
    above200 = pd.concat([(y[s] > y[s].rolling(200).mean()).astype(float).where(y[s].rolling(200).mean().notna())
                          for s in LEGACY], axis=1)
    f["breadth_200"] = above200.mean(axis=1) * 2 - 1
    # Fear & Greed (2011+, 1 gun gecikmeli)
    fgd = fg.reindex(idx, method="ffill").shift(1)
    f["fg_lvl"] = (fgd - 50) / 50
    # Bakir/Altin
    f["cu_au"] = squash(zscore(np.log(y["HG=F"] / y["GC=F"]).diff(60)))
    # Haber: SF Fed endeksi seviyesi (7 takvim gunu gecikmeli) + bozucu terim (surpriz)
    ns = news_sffed.asfreq("D").interpolate(limit=3)
    f["news_lvl"] = squash(zscore(ns, 756, 252)).shift(7).reindex(idx, method="ffill", limit=4)
    f["news_d"] = news_disturbance(news_sffed, idx, lag_days=7, halflife=None)
    return f


def sector_features(y, sector) -> pd.DataFrame:
    idx = y[MARKET].dropna().index
    y = y.reindex(idx).ffill(limit=3)
    p = y[sector]; lp = np.log(p)
    f = pd.DataFrame(index=idx)
    f["own_trend_50"] = trend(p, 50, 0.04)
    f["own_trend_200"] = trend(p, 200, 0.08)
    f["own_mom_252"] = np.tanh(lp.diff(252) / 0.25)
    f["own_dd_252"] = np.tanh((p / p.rolling(252, min_periods=120).max() - 1) / 0.12)
    f["own_ret_20"] = squash(zscore(lp.diff(20)))
    f["own_rvol"] = squash(zscore(np.log(lp.diff().rolling(20).std()), 504, 252))
    f["rel_str"] = squash(zscore(np.log(p / y[MARKET]).diff(60)))
    return f


# ---- Hedefler (etiketler) ---------------------------------------------------------------------
def fwd_return(p, h, lag=1):
    return p.shift(-(lag + h)) / p.shift(-lag) - 1.0


def fwd_max_drawdown(p, h, lag=1):
    """(t+lag) kapanisindan sonraki h gun icinde gorulen en dusuk kapanisin getirisi (<= 0)."""
    base = p.shift(-lag)
    fmin = p[::-1].rolling(h, min_periods=h).min()[::-1].shift(-(lag + 1))
    return (fmin / base - 1.0).clip(upper=0)


def labels(p, h=60, lag=1, dd_thr=-0.10, up_thr=0.10):
    r, d = fwd_return(p, h, lag), fwd_max_drawdown(p, h, lag)
    bear = (d <= dd_thr).astype(float).where(d.notna())
    opp = (r >= up_thr).astype(float).where(r.notna())
    return pd.DataFrame({"fwd_ret": r, "fwd_mdd": d, "bear": bear, "opp": opp})


def interaction_features(f: pd.DataFrame, y: pd.DataFrame) -> pd.DataFrame:
    """Donus noktasi (etkilesim) gostergeleri: 'stres yuksek AMA duzeliyor' = firsat ; 'trend kirildi VE stres artiyor' = ayi."""
    idx = f.index
    y = y.reindex(idx).ffill(limit=3)
    spy, vix = y[MARKET], y["^VIX"]
    g = pd.DataFrame(index=idx)
    pos = lambda s: s.clip(lower=0)
    vix_rev = -np.tanh((vix / vix.rolling(20).max() - 1) / 0.15)            # 0..1 : VIX son 20 gun zirvesinden ne kadar geriledi
    g["stress_rev"] = pos(f["vix_abs"]) * vix_rev                           # yuksek VIX + gerileme
    g["credit_turn"] = pos(f["credit_lvl"]) * (-f["credit_chg"])            # genis kredi farki + daralma
    t20 = np.tanh((spy / spy.rolling(20).mean() - 1) / 0.02)
    g["dd_recover"] = (-f["dd_252"]) * t20                                  # derin dusus + fiyat 20g ort. ustunde
    g["bounce"] = (-f["dd_252"]) * np.tanh((spy / spy.rolling(60).min() - 1) / 0.05)   # dipten tepki
    g["breadth_thrust"] = f["breadth_sec"].diff(10) / 2                     # genislik hamlesi
    g["trend_break"] = np.minimum(f["trend_50"], f["trend_200"])            # iki trend de kirik -> negatif
    g["stress_up"] = pos(f["vix_chg"]) * pos(-f["trend_200"])               # trend alti + artan oynaklik
    g["top_div"] = pos(f["credit_chg"]) * (1 + f["dd_252"])                 # zirveye yakinken kredi farki aciliyor
    g["late_cycle"] = pos(-f["curve_inv"]) * pos(-f["trend_200"])           # egri terslesmis + trend kirildi
    return g
