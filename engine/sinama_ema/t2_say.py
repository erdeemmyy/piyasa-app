"""T2 olayı sayımı: canlı havuzda 2. hedefe değilen gün, kapanış EMA20 altında kalan (eski kuralın geleceği kullandığı) işlem kaç tane? Kullanım: t2_say.py"""
import ortak_ema as oe, ortak as o, os, pandas as pd, t2_karar as TK
PM = o.PM; CK = {'2h': (10, 1.0, True, True), '2a': (60, 1.5, False, True)}
for u in ('u0', 'u2', 'u3b'):
    D = o.yukle(u); K = pd.read_pickle(f'{o.VER}/k_{u}_ema.pkl'); K = K[(K.gun >= '2010-01-01') & (K.dv20 >= 2e7)]; K = K[K.uye] if u == 'u2' else K; K = K.drop_duplicates(['t', 'gun']); n = {L: [0, 0, 0, 0.] for L in CK}
    for t, q in K.groupby('t'):
        d = PM.TE.ind(D[t])
        for k in q.to_dict('records'):
            for L, a in CK.items():
                x = TK.yol(k, d, *a, karar='eski')
                if x is None: continue
                y = TK.yol(k, d, *a, karar='kapanis'); s = TK.yol(k, d, *a, karar='sat'); n[L][0] += 1; n[L][1] += s != x or y != x; n[L][2] += y != x; n[L][3] += (y[5] / x[5] - 1) if y != x else 0
    for L, (a, b, c, f) in n.items(): print(u, L, f"işlem {a}, 2. hedefe değen {b} (%{100 * b / a:.1f}), kapanışı EMA20 altında olan {c} (%{100 * c / a:.2f} işlem), bunlarda kapanış hedefin ortalama %{-100 * f / max(c, 1):.1f} altında")
