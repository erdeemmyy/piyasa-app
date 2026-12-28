"""EMA9 dönüş günü ve stop tanımı (ON_KAYIT.md, 1. madde); ema9.py ve canli.py ortak kullanır."""
import ortak_ema as oe, numpy as np


def donus(d, n=9, sma=False):
    """9 EMA dönüş günü (göreli güç hariç) ve stop."""
    C, H, L, O = d.Close, d.High, d.Low, d.Open; e9 = C.rolling(n).mean() if sma else oe.ema(C, n); n2 = 21 if n < 21 else 34; e21, e50 = oe.ema(C, n2), oe.ema(C, 50); A = oe.atr(d)
    ta = (9 - H.rolling(10).apply(np.argmax, raw=True)).to_numpy(); up = ((C > e50) & (e9 > e21) & (e21 > e50) & (e21 > e21.shift(5))).to_numpy()
    c, l, op, e, a = (x.to_numpy(float) for x in (C, L, O, e9, A)); J = []; S = []
    for j in np.flatnonzero(up & (ta >= 2) & (ta <= 7)):
        k = j - int(ta[j])
        if not (c[j] > e[j] and c[j] > op[j] and c[j] > c[j - 1] and (l[j] <= e[j] or c[j - 1] < e[j - 1]) and (l[k:j + 1] <= e[k:j + 1]).any()): continue
        s = l[k:j + 1].min() - .1 * a[j]; J.append(j); S.append(c[j] - min(max(c[j] - s, .5 * a[j]), 3 * a[j]))
    return np.array(J, int), np.array(S), e9.to_numpy()
