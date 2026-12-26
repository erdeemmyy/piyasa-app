"""ONCEDEN tahmin: onumuzdeki H islem gunu icinde bir tepe / dip donum noktasi olusacak mi?
Etiket: (t, t+H] araliginda zigzag tepe (dip) donumu var mi. Mevcut 'bolge' modelinden farki: donum henuz olusmadan sorulur."""
import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import numpy as np, pandas as pd
from etiket import zigzag

def onceden_etiket(close: pd.Series, thr, H):
    c = close.values.astype(float); n = len(c); piv, cand = zigzag(c, thr); out = {}
    cm = np.maximum.accumulate(cand); j = np.searchsorted(cm, np.arange(n)+H, side="right"); known = np.where(j < n, j, np.nan).astype(float)
    for nm, tip in (("tepe", 1), ("dip", -1)):
        idx = np.array([p[0] for p in piv if p[1] == tip]); k = np.searchsorted(idx, np.arange(n), side="right")            # t'den sonraki ilk donum
        nxt = np.where(k < len(idx), idx[np.minimum(k, len(idx)-1)], 10**9); y = ((nxt - np.arange(n)) <= H).astype(float); y[np.isnan(known)] = np.nan
        out[f"{nm}{H}"] = y; out[f"{nm}_kalan"] = np.where(nxt < 10**9, nxt - np.arange(n), np.nan)
    out[f"bilinme{H}"] = known
    return pd.DataFrame(out, index=close.index), piv

def dongu(close: pd.Series, thr, pre="d_") -> pd.DataFrame:
    """Dongu durumu (tamamen nedensel): son TEYITLI donumun turu, ustunden gecen sure, o fiyattan uzaklik; teyitsiz aday uca uzaklik."""
    c = close.values.astype(float); n = len(c); piv, cand = zigzag(c, thr)
    tip = np.zeros(n); pidx = np.full(n, np.nan); cidx = np.full(n, np.nan); say = np.zeros(n)
    for k, (i, t, cf) in enumerate(piv):
        tip[cf:] = t; pidx[cf:] = i; cidx[cf:] = cf; say[cf:] = k+1
    ar = np.arange(n); f = pd.DataFrame(index=close.index); ok = ~np.isnan(pidx); pi = np.where(ok, pidx, 0).astype(int)
    f["son_teyit_tepe"] = np.where(ok, (tip == 1).astype(float), np.nan)                    # 1: teyitli dusus icindeyiz, 0: teyitli yukselis
    f["teyitten_beri"] = np.where(ok, ar - np.where(ok, cidx, 0), np.nan); f["donumden_beri"] = np.where(ok, ar - pi, np.nan)
    f["donumden_fiyat"] = np.where(ok, c/c[pi]-1, np.nan); f["adaydan_fiyat"] = c/c[cand]-1; f["adaydan_beri"] = ar - cand
    w = 756; cs = pd.Series(say, close.index); f["donum_sayisi_3y"] = cs - cs.shift(w)
    f.columns = [pre+k for k in f.columns]; return f

def balon(close: pd.Series, pre="b_") -> pd.DataFrame:
    """Balon / asiri isinma gostergeleri (LPPLS ve patlayici kok testlerinin ucuz vekilleri)."""
    lp = np.log(close); f = pd.DataFrame(index=close.index); f["r500"] = close.pct_change(500); f["r750"] = close.pct_change(750)
    def konv(x):                                                                            # log fiyatin 250 gunluk ikinci derece katsayisi (hizlanma)
        t = np.linspace(-1, 1, len(x)); return np.polyfit(t, x, 2)[0]
    f["hizlanma250"] = lp.rolling(250).apply(konv, raw=True)
    d = lp.diff(); l1 = lp.shift(1)
    def adf(win):                                                                           # saga kuyruklu DF istatistigi (patlayici davranis)
        y = d.iloc[win].values; x = l1.iloc[win].values; x = x - x.mean(); b = (x*y).sum()/(x*x).sum(); e = y - y.mean() - b*x; se = np.sqrt((e*e).sum()/(len(y)-2)/(x*x).sum()); return b/se
    st = np.full(len(lp), np.nan)
    for i in range(260, len(lp), 5): st[i] = adf(slice(i-250, i+1))
    f["patlayici_df250"] = pd.Series(st, close.index).ffill(limit=4)
    r = close.pct_change(); v = r.rolling(20).std(); f["oynaklik_yuzdelik"] = v.rolling(500).rank(pct=True); f["ma200_yuzdelik"] = (close/close.rolling(200).mean()-1).rolling(1250).rank(pct=True)
    f["zirvede_gun60"] = (close >= close.rolling(252).max()*0.99).rolling(60).sum()
    f.columns = [pre+k for k in f.columns]; return f
