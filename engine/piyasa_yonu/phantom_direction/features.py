"""Gosterge (feature) katmani.

Kural: t gunune ait her deger yalnizca t gunu kapanisina kadar BILINEN veriyi kullanir.
- Tum z-skorlar geriye donuk kayan pencereyle hesaplanir (gelecek ortalamasi/std'si yok).
- FRED serileri 1 is gunu, Fear & Greed 1 is gunu, haber tonu 1 takvim gunu geciktirilir.
- Sonradan revize edilen seriler (NFCI gibi) bilerek kullanilmaz.
Her gosterge [-1, 1] araligina sikistirilir; isaret "ham" yondedir, on-yargi (prior) isareti model.py'dedir.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
from .data import SECTORS, MARKET

LEGACY = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB"]


def zscore(s: pd.Series, win=252, minp=126) -> pd.Series:
    return (s - s.rolling(win, min_periods=minp).mean()) / s.rolling(win, min_periods=minp).std()


def squash(z):
    return np.tanh(z / 2.0)


def trend(p: pd.Series, n: int, scale: float) -> pd.Series:
    return np.tanh((p / p.rolling(n).mean() - 1.0) / scale)


def market_features(y: pd.DataFrame, fred: pd.DataFrame, fg: pd.Series) -> pd.DataFrame:
    """Genel piyasa gostergeleri. y: Yahoo kapanislari (SPY islem gunleri uzerinde)."""
    idx = y[MARKET].dropna().index
    y = y.reindex(idx).ffill(limit=3)
    spy = y[MARKET]
    f = pd.DataFrame(index=idx)
    # 1) Trend / momentum
    f["trend_50"] = trend(spy, 50, 0.03)
    f["trend_200"] = trend(spy, 200, 0.06)
    f["ret_5"] = squash(zscore(np.log(spy).diff(5)))
    # 2) Oynaklik (VIX) : seviye, degisim, vade yapisi
    lv = np.log(y["^VIX"])
    f["vix_lvl"] = squash(zscore(lv))
    f["vix_chg"] = squash(zscore(lv.diff(10)))
    f["vix_term"] = np.tanh((y["^VIX"] / y["^VIX3M"] - 0.92) / 0.08)
    # 3) Kredi risk istahi: yuksek getirili tahvil / 7-10y Hazine
    f["credit"] = squash(zscore(np.log(y["HYG"] / y["IEF"]).diff(20)))
    # 4) Dolar endeksi (DXY)
    f["dollar"] = squash(zscore(np.log(y["DX-Y.NYB"]).diff(20)))
    # 5) Faiz: 10y getirisi degisimi + getiri egrisi (10y-2y)
    f["rate_chg"] = squash(zscore(y["^TNX"].diff(20)))
    curve = fred["T10Y2Y"].reindex(idx, method="ffill").shift(1)  # yayin gecikmesi
    f["curve"] = np.tanh(curve / 1.0)
    # 6) Petrol (Brent; WTI Nisan 2020'de negatife dustugu icin log alinamiyor)
    f["oil"] = squash(zscore(np.log(y["BZ=F"]).diff(20)))
    # 7) Piyasa genisligi: esit agirlikli/kap. agirlikli + SMA50 ustu sektor orani
    f["breadth_rs"] = squash(zscore(np.log(y["RSP"] / spy).diff(20)))
    above = pd.concat([(y[s] > y[s].rolling(50).mean()).astype(float).where(y[s].rolling(50).mean().notna())
                       for s in LEGACY], axis=1)
    f["breadth_sec"] = above.mean(axis=1) * 2 - 1
    # 8) CNN Fear & Greed (1 gun gecikmeli): seviye + uclarda ters (contrarian) sinyal
    fgd = fg.reindex(idx, method="ffill").shift(1)
    f["fg_lvl"] = (fgd - 50) / 50
    f["fg_contra"] = -(((fgd - 50) / 50) ** 3)
    # 9) Bakir/Altin: buyume beklentisi
    f["cu_au"] = squash(zscore(np.log(y["HG=F"] / y["GC=F"]).diff(60)))
    return f


def sector_features(y: pd.DataFrame, sector: str) -> pd.DataFrame:
    idx = y[MARKET].dropna().index
    y = y.reindex(idx).ffill(limit=3)
    p = y[sector]
    f = pd.DataFrame(index=idx)
    f["own_trend_50"] = trend(p, 50, 0.04)
    f["own_trend_200"] = trend(p, 200, 0.08)
    f["own_ret_5"] = squash(zscore(np.log(p).diff(5)))
    f["rel_str"] = squash(zscore(np.log(p / y[MARKET]).diff(60)))
    return f


def news_disturbance(tone: pd.Series | None, idx: pd.DatetimeIndex, lag_days: int = 1,
                     halflife: float | None = 3.0) -> pd.Series:
    """Haber bozucu terimi D_t  (-1..+1; + = haber akisi normalden olumlu).

    sok_t = (ton_t - EMA60_{t-1}) / std252_{t-1}     -> "beklenenden sapma"; seviye degil surpriz olculur
    D_t   = tanh( sokun ustel agirlikli ortalamasi, yari omur = halflife gun )   -> etki zamanla soner
    Gecikme (look-ahead onlemi):
      - GDELT gunluk tonu UTC gunu ABD kapanisindan sonra bittigi icin lag_days=1 (t kapanisinda en fazla t-1 haberi).
      - SF Fed endeksi haftalik yayimlandigi icin lag_days=7 ve zaten yumusatilmis oldugu icin halflife=None.
    Hafta sonu haberleri takvim gunu bazinda hesaplanip ilk islem gunune tasinir.
    """
    if tone is None or tone.dropna().empty:
        return pd.Series(np.nan, index=idx)
    tone = tone.asfreq("D").interpolate(limit=3)
    base = tone.ewm(span=60, min_periods=30).mean().shift(1)
    sd = tone.rolling(252, min_periods=120).std().shift(1)
    shock = ((tone - base) / sd).clip(-4, 4)
    if halflife:
        shock = shock.ewm(halflife=halflife, min_periods=5).mean()
    d = np.tanh(shock)
    return d.shift(lag_days).reindex(idx, method="ffill", limit=4)


def forward_returns(p: pd.Series, h: int, lag: int = 1) -> pd.Series:
    """t gunu sinyali icin hedef: (t+lag) kapanisindan (t+lag+h) kapanisina getiri."""
    return p.shift(-(lag + h)) / p.shift(-lag) - 1.0
