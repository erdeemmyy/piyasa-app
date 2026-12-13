"""TradingView'in en populer topluluk gostergelerinin Python karsiliklari (Pine kaynaklarindaki varsayilan parametrelerle).

- Williams Vix Fix (CM_Williams_Vix_Fix, ChrisMoody): fiyattan sentetik VIX; dip bolgesi uyarisi.
- Squeeze Momentum (LazyBear): Bollinger bandi Keltner kanalinin icinde mi (sikisma) + dogrusal regresyon momentumu.
- SuperTrend (KivancOzbilgic): hl2 -/+ 3 x ATR(10) iz suren stop, trend yonu.
- UT Bot (QuantNomad / Yo_adriiiiaan): kapanis -/+ 1 x ATR(10) iz suren stop.

Tum fonksiyonlar nedenseldir (t gunu yalnizca t ve oncesi veriyi kullanir). Girdi Series (tek varlik) ya da
DataFrame (tarih x varlik) olabilir; ciktilar ayni bicimdedir.
"""
import numpy as np
import pandas as pd


def _tr(h, l, c):
    pc = c.shift(1)
    if isinstance(c, pd.DataFrame):
        return np.maximum(np.maximum(h - l, (h - pc).abs()), (l - pc).abs())
    return pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)


def rma(x, n):
    return x.ewm(alpha=1 / n, adjust=False, min_periods=n).mean()


# ------------------------------------------------------------------ Williams Vix Fix
def williams_vix_fix(h, l, c, pd_=22, bbl=20, mult=2.0, lb=50, ph=0.85):
    """CM_Williams_Vix_Fix varsayilanlari. Dondurur: wvf, ust bant, yuzdelik esik, sinyal (wvf >= ust bant veya >= esik)."""
    hc = c.rolling(pd_).max()
    wvf = (hc - l) / hc * 100
    ust = wvf.rolling(bbl).mean() + mult * wvf.rolling(bbl).std()
    esik = wvf.rolling(lb).max() * ph
    sinyal = ((wvf >= ust) | (wvf >= esik)).astype(float).where(ust.notna() & esik.notna())
    return dict(wvf=wvf, ust=ust, esik=esik, sinyal=sinyal)


# ------------------------------------------------------------------ Squeeze Momentum
def _linreg_son(x: pd.DataFrame | pd.Series, n):
    """Pine linreg(x, n, 0): son n degere dogru uydurup son noktadaki degeri."""
    t = np.arange(n, dtype=float); tm = t.mean(); den = ((t - tm) ** 2).sum()
    w_slope = (t - tm) / den                                                # egim = sum(w*x)
    s = x.rolling(n).mean()
    slope = x.rolling(n).apply(lambda a: np.dot(w_slope, a), raw=True)
    return s + slope * (n - 1 - tm)


def squeeze(h, l, c, length=20, mult=2.0, length_kc=20, mult_kc=1.5):
    """LazyBear Squeeze Momentum varsayilanlari (useTrueRange=true). Dondurur: sikisma (bool), salindi (bool),
    bb_kc_oran (<1 = sikisma), momentum (val)."""
    basis = c.rolling(length).mean(); dev = mult * c.rolling(length).std()
    ma = c.rolling(length_kc).mean(); rng = _tr(h, l, c).rolling(length_kc).mean()
    on = ((basis - dev) > (ma - rng * mult_kc)) & ((basis + dev) < (ma + rng * mult_kc))
    off = ((basis - dev) < (ma - rng * mult_kc)) & ((basis + dev) > (ma + rng * mult_kc))
    oran = (2 * dev) / (2 * rng * mult_kc)
    orta = ((h.rolling(length_kc).max() + l.rolling(length_kc).min()) / 2 + c.rolling(length_kc).mean()) / 2
    if isinstance(c, pd.DataFrame):
        val = (c - orta).apply(lambda s: _linreg_son(s, length_kc))
    else:
        val = _linreg_son(c - orta, length_kc)
    salindi = off & on.shift(1, fill_value=False)
    return dict(sikisma=on, salindi=salindi, bb_kc_oran=oran, momentum=val)


def ardisik(b):
    """Ust uste True gun sayisi."""
    b = b.astype(bool); g = (~b).cumsum()
    return b.astype(int).groupby(g).cumsum() if isinstance(b, pd.Series) else b.astype(int).apply(lambda s: s.groupby((~s.astype(bool)).cumsum()).cumsum())


# ------------------------------------------------------------------ SuperTrend / UT Bot (iz suren stoplar)
def supertrend(h, l, c, period=10, mult=3.0):
    """KivancOzbilgic SuperTrend (ATR RMA, kaynak hl2). Dondurur: cizgi, yon (+1 yukari / -1 asagi)."""
    df = isinstance(c, pd.DataFrame)
    H, L, C = (x.to_frame('x') if not df else x for x in (h, l, c))
    atr = rma(_tr(H, L, C), period).values; src = ((H + L) / 2).values; cv = C.values
    T, M = cv.shape; up = np.full((T, M), np.nan); dn = np.full((T, M), np.nan); yon = np.full((T, M), np.nan); line = np.full((T, M), np.nan)
    tr_ = np.ones(M)
    for t in range(T):
        u = src[t] - mult * atr[t]; d = src[t] + mult * atr[t]
        if t > 0:
            pu, pdn, pc = up[t - 1], dn[t - 1], cv[t - 1]
            u = np.where(np.isfinite(pu) & (pc > pu), np.fmax(u, pu), u)
            d = np.where(np.isfinite(pdn) & (pc < pdn), np.fmin(d, pdn), d)
            tr_ = np.where((tr_ == -1) & np.isfinite(pdn) & (cv[t] > pdn), 1, np.where((tr_ == 1) & np.isfinite(pu) & (cv[t] < pu), -1, tr_))
        up[t], dn[t] = u, d
        ok = np.isfinite(atr[t]) & np.isfinite(cv[t])
        yon[t] = np.where(ok, tr_, np.nan); line[t] = np.where(ok, np.where(tr_ == 1, u, d), np.nan)
    out = dict(cizgi=pd.DataFrame(line, C.index, C.columns), yon=pd.DataFrame(yon, C.index, C.columns))
    return out if df else {k: v.iloc[:, 0] for k, v in out.items()}


def ut_bot(h, l, c, key=1.0, period=10):
    """UT Bot Alerts (QuantNomad) varsayilanlari: kaynak kapanis, nLoss = key x ATR(10). Dondurur: cizgi, yon."""
    df = isinstance(c, pd.DataFrame)
    H, L, C = (x.to_frame('x') if not df else x for x in (h, l, c))
    nl = key * rma(_tr(H, L, C), period).values; s = C.values; T, M = s.shape
    st = np.full((T, M), np.nan); yon = np.full((T, M), np.nan); prev = np.zeros(M); pos = np.zeros(M)
    for t in range(T):
        x = s[t]; x1 = s[t - 1] if t > 0 else x
        a = np.where((x > prev) & (x1 > prev), np.fmax(prev, x - nl[t]),
                     np.where((x < prev) & (x1 < prev), np.fmin(prev, x + nl[t]), np.where(x > prev, x - nl[t], x + nl[t])))
        a = np.where(np.isfinite(nl[t]) & np.isfinite(x), a, np.nan)
        pos = np.where((x1 < prev) & (x > a), 1, np.where((x1 > prev) & (x < a), -1, pos))
        st[t] = a; yon[t] = np.where(np.isfinite(a), np.where(pos == 0, np.where(x > a, 1, -1), pos), np.nan)
        prev = np.where(np.isfinite(a), a, 0.0)
    out = dict(cizgi=pd.DataFrame(st, C.index, C.columns), yon=pd.DataFrame(yon, C.index, C.columns))
    return out if df else {k: v.iloc[:, 0] for k, v in out.items()}


# ------------------------------------------------------------------ model ozellikleri
def ozellikler(df: pd.DataFrame, pre="") -> pd.DataFrame:
    """Dip/tepe modeline eklenecek ozellikler (tek varlik OHLC)."""
    h, l, c = df.High, df.Low, df.Close; f = pd.DataFrame(index=c.index)
    w = williams_vix_fix(h, l, c)
    f["tv_wvf"] = w["wvf"]; f["tv_wvf_bant"] = w["wvf"] / w["ust"]; f["tv_wvf_esik"] = w["wvf"] / w["esik"]
    f["tv_wvf_sinyal"] = w["sinyal"]; f["tv_wvf_sinyal10"] = w["sinyal"].rolling(10).sum()
    f["tv_wvf_yuzdelik252"] = w["wvf"].rolling(252).rank(pct=True)
    s = squeeze(h, l, c); atr = rma(_tr(h, l, c), 14)
    f["tv_bb_kc"] = s["bb_kc_oran"]; f["tv_sikisma_gun"] = ardisik(s["sikisma"]).astype(float)
    f["tv_salindi5"] = s["salindi"].astype(float).rolling(5).max(); f["tv_sqz_mom"] = s["momentum"] / atr
    f["tv_sqz_mom_deg"] = s["momentum"].diff() / atr
    stt = supertrend(h, l, c); f["tv_st_yon"] = stt["yon"]; f["tv_st_uzak"] = c / stt["cizgi"] - 1
    f.columns = [pre + k for k in f.columns]
    return f
