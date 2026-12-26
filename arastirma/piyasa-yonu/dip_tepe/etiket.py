"""Dip/tepe etiketleri: zigzag donum noktalari (esik kadar ters hareketle teyit edilen dip ve tepeler).
Etiket gelecegi kullanir (egitim hedefi); her gun icin 'bilinme tarihi' de dondurulur ki walk-forward egitimde
yalnizca o tarihte kesinlesmis etiketler kullanilsin."""
import numpy as np, pandas as pd

def zigzag(c: np.ndarray, thr: float):
    """Donus: [(idx, tip, teyit_idx)], tip=+1 tepe, -1 dip. Nedensel: teyit edilmis donum sonradan degismez."""
    piv = []; n = len(c); cand = np.zeros(n, dtype=int)
    if n < 3: return piv, cand
    hi = lo = 0; d = 0
    for i in range(1, n):
        if d == 0:
            if c[i] > c[hi]: hi = i
            if c[i] < c[lo]: lo = i
            if c[i] <= c[hi]*(1-thr): piv.append((hi, 1, i)); d = -1; lo = i
            elif c[i] >= c[lo]*(1+thr): piv.append((lo, -1, i)); d = 1; hi = i
        elif d == 1:
            if c[i] > c[hi]: hi = i
            elif c[i] <= c[hi]*(1-thr): piv.append((hi, 1, i)); d = -1; lo = i
        else:
            if c[i] < c[lo]: lo = i
            elif c[i] >= c[lo]*(1+thr): piv.append((lo, -1, i)); d = 1; hi = i
        cand[i] = min(hi, lo) if d == 0 else (hi if d == 1 else lo)
    return piv, cand

def etiketle(close: pd.Series, thr=0.10, W=10, tol=0.03) -> pd.DataFrame:
    """dip/tepe bolgesi: bir donum noktasina +-W islem gunu ve fiyat olarak tol yakinlikta olan gunler.
    bilinme: etiketin kesinlestigi gunun sirasi (t+W'den sonraki ilk donumun teyidi); kesinlesmediyse etiket NaN."""
    c = close.values.astype(float); n = len(c); piv, cand = zigzag(c, thr)
    dip = np.zeros(n); tepe = np.zeros(n); known = np.full(n, np.nan)
    for idx, tip, conf in piv:
        a, b = max(0, idx-W), min(n, idx+W+1); seg = np.arange(a, b)
        if tip == -1: dip[seg[c[seg] <= c[idx]*(1+tol)]] = 1
        else: tepe[seg[c[seg] >= c[idx]*(1-tol)]] = 1
    # t gununun etiketi, aday donum noktasi (henuz teyitsiz uc) t+W'yi gectigi gun kesinlesir: sonraki donum adaydan once olamaz
    cm = np.maximum.accumulate(cand); j = np.searchsorted(cm, np.arange(n)+W, side="right"); ok = j < n; known[ok] = j[ok]
    dip[np.isnan(known)] = np.nan; tepe[np.isnan(known)] = np.nan
    out = pd.DataFrame({"dip": dip, "tepe": tepe, "bilinme": known}, index=close.index)
    out.attrs["donumler"] = [(close.index[i], t, close.index[k], c[i]) for i, t, k in piv]
    return out
