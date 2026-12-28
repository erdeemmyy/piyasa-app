"""Sınama 56 ek denetim: canlı hacimli kırılımlarda iki bayrağın aynı gün karşılaştırması (portföy şansından arındırılmış).
Her gün: bayraklıların ortalama getirisi − bayraksızların ortalaması; gün ağırlığı n1·n2/(n1+n2) (tek hisselik kıyas 30 hisseyle çarpılmasın). Getiri ertesi açılıştan 10/60 gün.
İlk sürüm bayraklı hisse sayısıyla ağırlıyordu: tek bir kötü kıyas hissesi sonucu şişiriyordu (sektör +%4,3); düzeltildi. Uçlar %1-99'a kırpılmış hali de yazılır. t ay kümeli, 60 günde 3 ay gecikmeli."""
import ortak_ema as oe, ortak as o, numpy as np, pandas as pd, sys
from sektor_sinama import sic_etf
from ema9_donus import donus
EK = pd.read_pickle(o.VER + '/ek.pkl'); SIC = pd.read_pickle(o.VER + '/sic.pkl'); G = EK['SPY'].index; GI = pd.Series(np.arange(len(G)), G)
alt = {e: EK[e].Close < oe.ema(EK[e].Close, 50) for e in ('XLB', 'XLE', 'XLF', 'XLI', 'XLK', 'XLP', 'XLU', 'XLV', 'XLY')}
for u in ('u0', 'u2', 'u3b'):
    D = o.yukle(u); K = pd.read_pickle(f'{o.VER}/k_{u}_ema.pkl'); K = K[(K.dv20 >= 2e7) & ~K.kaynak.str.contains('formasyon') & (K.dur != 'kapali') & (K.gun >= '2010-01-01')]; K = (K[K.uye] if u == 'u2' else K).drop_duplicates(['t', 'gun']).copy(); L = []
    for t, q in K.groupby('t'):
        d = D[t]; J, _, _ = donus(d); f = np.zeros(len(d)); f[J] = 1; f = pd.Series(f, d.index).rolling(6, min_periods=1).max(); e = sic_etf(SIC.get(t)); q = q[['t', 'gun']].copy()
        q['don5'] = f.reindex(q.gun).to_numpy() > 0; q['sek_ust'] = ~alt[e].reindex(q.gun).fillna(False).to_numpy(bool) if e else True
        for h in (10, 60): q[f'r{h}'] = (d.Close.shift(-h) / d.Open.shift(-1) - 1).reindex(q.gun).to_numpy()
        L.append(q)
    X = pd.concat(L)
    for b in ('don5', 'sek_ust'):
        for h in (10, 60):
            for kirp in (0, 1):
                r = X[f'r{h}']; r = r.clip(r.quantile(.01), r.quantile(.99)) if kirp else r; z = pd.DataFrame(dict(g=X.gun, b=X[b], r=r)).dropna(); p = z.pivot_table(index='g', columns='b', values='r', aggfunc=['mean', 'size']).dropna(); w = p['size'][True] * p['size'][False] / (p['size'][True] + p['size'][False])
                f = p['mean'][True] - p['mean'][False]; m = (f * w).sum() / w.sum(); q = pd.DataFrame(dict(u=(f - m) * w, a=p.index.to_period('M'))).groupby('a').u.sum().to_numpy(); L_ = 1 if h == 10 else 3; v = q @ q + sum(2 * (1 - k / (L_ + 1)) * (q[k:] @ q[:-k]) for k in range(1, L_ + 1))
                print(u, b, f'{h} gün', 'kırpılmış' if kirp else 'ham', f'{100 * m:+.2f}% t {m * w.sum() / np.sqrt(v):+.1f} gün {len(p)}')
    # sektör bayrağının dağılımı: dönem ve sektöre göre (10 gün, kırpılmış)
    r = X.r10.clip(X.r10.quantile(.01), X.r10.quantile(.99)); X = X.assign(r=r, e=X.t.map(lambda t: sic_etf(SIC.get(t)))).dropna(subset=['r']); fark = X.r - X.gun.map(X[X.sek_ust].groupby('gun').r.mean()); A = X[~X.sek_ust].assign(f=fark).dropna(subset=['f'])
    print('  sektörü zayıf olanların aynı gün farkı, yıl aralığı:', {k: (round(100 * v.f.mean(), 2), len(v)) for k, v in A.groupby(pd.cut(A.gun.dt.year, [2009, 2014, 2018, 2022, 2026]).astype(str))}, 'sektör:', {k: (round(100 * v.f.mean(), 2), len(v)) for k, v in A.groupby('e')})
