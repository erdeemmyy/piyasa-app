"""Büyüme Radarı geriye dönük sınaması: SEC bildirim tarihli (ilk bildirilen değer; sonraki düzeltmeler geçmişe taşınmaz)."""
import numpy as np, pandas as pd
from datetime import date
from radar_veri import REV, OCF, CAP, SH
D = date.fromisoformat

def ceyrek(g, names, unit='USD', turet=True, kesim=None):
    """{bitiş: (değer, ilk_filed, accn)} — doğrudan 80-100 günlük kayıt; yoksa YTD farkı. Aynı dönem için en erken bildirim kullanılır."""
    best = {}
    for n in names:
        for f in (g.get(n) or {}).get(unit, []):
            if not f.get('start') or f.get('val') is None: continue
            if kesim and f['filed'] > kesim: continue
            k = (f['start'], f['end'])
            if k not in best or f['filed'] < best[k][1]: best[k] = (f['val'], f['filed'], f.get('accn'))
    Q = {}
    for (s, e), (v, fd, ac) in best.items():
        if 80 <= (D(e) - D(s)).days <= 100 and (e not in Q or fd < Q[e][1]): Q[e] = (v, fd, ac)
    if turet:
        bys = {}
        for (s, e), (v, fd, ac) in best.items(): bys.setdefault(s, []).append((e, v, fd, ac))
        for s, L in bys.items():
            L.sort()
            for (e1, v1, f1, _), (e2, v2, f2, a2) in ((x, y) for i, x in enumerate(L) for y in L[i + 1:]):   # tüm çiftler: sonradan gelen kayıt eşleşmeyi bozmasın
                fd2 = max(f1, f2)
                if 80 <= (D(e2) - D(e1)).days <= 100 and (e2 not in Q or fd2 < Q[e2][1]): Q[e2] = (v2 - v1, fd2, a2)   # en erken bilinen
    # mükerrer dönem: aynı çeyrek farklı bitiş günüyle (ör. 29 Haz / 30 Haz) iki kez gelirse en erken bildirileni tut
    out = {}
    for e in sorted(Q):
        k = next((x for x in out if abs((D(x) - D(e)).days) <= 7), None)
        if k is None: out[e] = Q[e]
        elif Q[e][1] < out[k][1]: del out[k]; out[e] = Q[e]
    return out

def _once(Q, e, lo=350, hi=380):
    for k in Q:
        if lo <= (D(e) - D(k)).days <= hi: return k
    return None

def sinif(g0, g1):
    """Radar grubu (issue #4 eşikleri). None = dışarıda. 'baz' = %100 üstü (baz etkisi incelemesi)."""
    if g0 is None or g1 is None or not np.isfinite(g0) or not np.isfinite(g1): return None
    if g0 > 100 and g0 - g1 >= 5: return 'baz'
    if not (20 <= g0 <= 100) or g0 - g1 < 5: return None
    if 0 <= g1 < 20: return 'yeni'
    if g1 >= 20: return 'guclu'
    return None

def olaylar(t, g, kesim=None):
    """Her çeyrek bildirimi için radar ölçümü; değerler yalnız o bildirim tarihinde bilinenler."""
    R = ceyrek(g, REV, kesim=kesim)
    if len(R) < 3: return []
    O = ceyrek(g, OCF, kesim=kesim); C = ceyrek(g, CAP, kesim=kesim); Sh = ceyrek(g, SH, 'shares', turet=False, kesim=kesim)
    ends = sorted(R); out = []
    for i, e in enumerate(ends):
        v0, f0, ac = R[e]
        py = _once(R, e); e1 = next((k for k in reversed(ends[:i]) if 80 <= (D(e) - D(k)).days <= 100), None)
        py1 = _once(R, e1) if e1 else None
        neden = None
        if not py or not e1 or not py1: neden = 'karşılaştırma çeyreği yok'
        else:
            b0 = R[py][0]; b1 = R[py1][0]
            if b0 is None or b1 is None or b0 <= 0 or b1 <= 0: neden = 'sıfır/eksi baz'
        g0 = g1 = np.nan
        if not neden:
            g0 = (v0 / R[py][0] - 1) * 100; g1 = (R[e1][0] / R[py1][0] - 1) * 100
        bil = max([f0] + [R[k][1] for k in (py, e1, py1) if k])   # bilinme günü: kullanılan dört çeyreğin en geç ilk bildirimi
        son4 = [k for k in ends[:i + 1] if R[k][1] <= bil][-4:]
        fcfm = np.nan
        if len(son4) == 4 and (D(son4[-1]) - D(son4[0])).days <= 300:
            rv = sum(R[k][0] for k in son4); ok_ = lambda x: x if x and x[1] <= bil else None
            oc = [ok_(O.get(k)) for k in son4]; cp = [ok_(C.get(k)) for k in son4]
            if all(x is not None for x in oc + cp) and rv > 0:   # capex eksikse marj hesaplanmaz (OCF'yi FCF sanma)
                fcfm = (sum(x[0] for x in oc) - sum(x[0] for x in cp)) / rv * 100
        Shb = {k: v for k, v in Sh.items() if v[1] <= bil}; sh0 = Shb.get(e); pys = _once(Shb, e) if Shb else None
        seyr = (sh0[0] / Shb[pys][0] - 1) * 100 if sh0 and pys and Shb[pys][0] else np.nan
        out.append(dict(t=t, son=e, bildirim=bil, accn=ac, gecikme=(D(bil) - D(e)).days, g0=g0, g1=g1, ivme=g0 - g1, neden=neden,
                        grup=sinif(g0, g1), fcfm=fcfm, seyrelme=seyr, sh_once=Shb[pys][0] if pys else np.nan, sh_son=sh0[0] if sh0 else np.nan,
                        sh_once_son=pys, rev_ttm=sum(R[k][0] for k in son4) if len(son4) == 4 else np.nan))
    return out
