"""Değerlendirme: (1) pozisyon kuralı (motorun dt_poz.politika'sı aynen), (2) olay çalışması (sinyal sonrası getiri).

Pozisyon: sinyal t kapanışında bilinir, işlem t+1 kapanışında, getiri t+2'den sayılır (w.shift(2)); |Δw| başına 10 bp maliyet;
nakit getirisi 0 (motorun SINAMA'sıyla aynı varsayım, kıyas adil olsun diye).
Olay: aynı yönde K gün içindeki tekrar sinyaller tek olay sayılır; sonraki H günün getirisi t+1 kapanışından ölçülür
(hisselerde endekse göre fark da). Taban: tüm günlerin aynı ufuktaki ortalaması."""
import os, sys
import numpy as np, pandas as pd
ENG = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ENG)
import dt_poz                                                                    # yalnızca okunur, değiştirilmez

MALIYET = 0.001
POLITIKA = dict(motor_piyasa=dt_poz.PAR["piyasa"], motor_hisse=dt_poz.PAR["hisse"],
                yalniz_dip=dict(a=0.0, b=0.0, c=1.0, K=10), sert=dict(a=0.5, b=0.5, c=1.0, K=10),
                yumusak=dict(a=0.2, b=0.3, c=0.5, K=20))


def agirlik(c, dip, tepe, p):
    return dt_poz.politika(np.asarray(c, float), tepe, dip, p["a"], p["b"], p["c"], p.get("K", 10))


def getiri(c, w):
    c = pd.Series(np.asarray(c, float)) if not isinstance(c, pd.Series) else c
    r = c.pct_change().fillna(0).values; w = pd.Series(w, index=c.index if isinstance(c, pd.Series) else None)
    ws = w.shift(2).fillna(1.0).values; dw = np.abs(np.diff(np.r_[1.0, w.shift(1).fillna(1.0).values]))
    return pd.Series(ws * r - dw * MALIYET, index=c.index)


def metrik(r):
    r = r.dropna()
    if len(r) < 60: return dict(yillik=np.nan, mdd=np.nan, sharpe=np.nan)
    eq = (1 + r).cumprod(); yil = len(r) / 252
    return dict(yillik=100 * (eq.iloc[-1] ** (1 / yil) - 1), mdd=100 * (eq / eq.cummax() - 1).min(),
                sharpe=float(r.mean() / r.std() * np.sqrt(252)) if r.std() > 0 else np.nan)


def donemler(r, bolme):
    """Tam dönem ve iki yarı (bolme tarihi). Döner: düz dict."""
    o = {}
    for k, s in (("tam", r), ("y1", r[r.index < bolme]), ("y2", r[r.index >= bolme])):
        for m, v in metrik(s).items(): o[f"{k}_{m}"] = v
    return o


def olaylar(sig, K=20):
    idx = np.flatnonzero(sig); out = []; son = -10 ** 9
    for i in idx:
        if i - son > K: out.append(i)
        son = i
    return np.array(out, int)


def ileri(c, H):
    c = np.asarray(c, float); n = len(c); f = np.full(n, np.nan)
    if n > H + 1: f[:n - H - 1] = c[H + 1:] / c[1:n - H] - 1
    return f


def olay_ozet(c, sig, H=(20, 60, 120), ref=None, K=20):
    """sig günlerinden sonraki getiriler; ref verilirse (endeks kapanışı, aynı indeks) fark getirisi de."""
    e = olaylar(sig, K); o = dict(olay=len(e))
    for h in H:
        f = ileri(c, h)
        if ref is not None: f = f - ileri(ref, h)
        v = f[e]; v = v[~np.isnan(v)]; tum = f[~np.isnan(f)]
        o[f"s{h}"] = 100 * v.mean() if len(v) else np.nan; o[f"t{h}"] = 100 * tum.mean() if len(tum) else np.nan
        o[f"arti{h}"] = 100 * (v > 0).mean() if len(v) else np.nan
    return o
