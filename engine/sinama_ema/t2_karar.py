"""Sınama 56 denetim (issue #28): 2. hedefte satış kararının geleceğe bakmayan halleri. portfoy_mtm.yol Motor ABD'nin dosyasıdır, değiştirilmez; burada kopyası sarmalanır.
Eski kural 2. hedefe değildiğinde, o günün henüz bilinmeyen kapanışı EMA20 altındaysa hedeften GÜN İÇİNDE satıyor, üstündeyse iz sürüyordu.
T2KARAR ortam değişkeni: 'eski' (değişiklik yok) · 'sat' (a: hedefe değince her zaman hedeften sat) · 'kapanis' (b: karar kapanışta; EMA20 üstündeyse iz sür, değilse kapanışta sat, CIKIS=ertesi ile ertesi açılışta)."""
import os, pandas as pd, portfoy_mtm as PM
T2 = os.environ.get('T2KARAR', 'eski'); EK = '' if T2 == 'eski' else '_t2' + T2; ESKI = PM.yol
if T2 not in ('eski', 'sat', 'kapanis'): raise ValueError(f'T2KARAR bilinmiyor: {T2}')


def yol(k, dd, n, tk, h1sat, acilis=False, karar=None):
    """portfoy_mtm.yol ile aynı girdi ve çıktı; yalnız 2. hedef satırı farklı."""
    karar = karar or T2; g = k['ref']; st = k['stop']; t1 = g + tk * (k['t1'] - g); t2 = g + tk * (k['t2'] - g)
    i0 = dd.index.searchsorted(pd.Timestamp(k['gun']), side='right'); O, H, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values; E20 = dd.EMA20.values; A = dd.ATR.values; ix = dd.index
    if i0 >= len(C): return None
    if acilis:
        e = O[i0]
        if not (e > st) or e >= t1: return None
        gt = ix[i0]
    else: e = g; gt = ix[i0 - 1]
    h1 = None; son = i0 + n; iz = False; uz = False; i = i0
    def f(x, j, an, acik=False): return gt, e, h1[0] if h1 else None, h1[1] if h1 else None, ix[min(j, len(C) - 1)], x, an, acik
    while i < min(son, len(C)):
        o, hh, l, c = O[i], H[i], L[i], C[i]
        if o <= st and not (acilis and i == i0): return f(o, i, 'acilis')
        if l <= st: return f(st, i, 'gun')
        if not iz and hh >= t2:
            if h1 is None and h1sat: h1 = (ix[i], t1)
            if karar == 'sat': return f(t2, i, 'gun')
            if c > E20[i]: iz = True; st = max(st, t1); son = max(son, i + 1 + n)
            elif karar == 'kapanis': return f(c, i, 'kapanis')
            else: return f(t2, i, 'gun')
        elif h1 is None and h1sat and hh >= t1: h1 = (ix[i], t1)
        if iz: st = max(st, c - 2 * A[i])
        i += 1
        if i == son and i < len(C):
            cb = C[i - 1]
            if iz: return f(cb, i - 1, 'kapanis')
            if cb > g and not uz: uz = True; st = max(st, g); son = i + n; continue
            return f(cb, i - 1, 'kapanis')
    return f(C[-1], len(C) - 1, 'kapanis', True)


if T2 != 'eski': PM.yol = yol   # PM.olay modülün yol adını çağırır
