"""Motor kurulumları (233 coin): BTC<SMA50 (kapı kapalı) iken açılanlar, BTC'den ayrışma ölçülerine göre. Soru: ayrışan coinler kapıdan muaf tutulmalı mı?"""
import os, numpy as np, pandas as pd
K = os.path.dirname(os.path.abspath(__file__))
T = pd.read_csv(os.path.join(K, 'sonuclar', 'islemler_genis.csv'), parse_dates=['t']); T['ay'] = T.t.dt.to_period('M'); T['fark'] = T.ret - T.rast
def sat(ad, X):
    o = []
    for p, Y in (('2018-21', X[X.yil <= 2021]), ('2022-26', X[X.yil >= 2022]), ('2025-26', X[X.yil >= 2025])):
        m = Y.groupby('ay').fark.mean()
        o.append(dict(grup=ad, donem=p, islem=len(Y), getiri=100 * Y.ret.mean(), medyan=100 * Y.ret.median(), rastgele=100 * Y.rast.mean(),
                      t_ay=m.mean() / m.std() * np.sqrt(len(m)) if len(m) > 2 else np.nan, kazanan=100 * (Y.ret > 0).mean()))
    return o
A = T[~T.btc50]; B = T[T.btc50]; R = []
R += sat('Kapı açık (BTC>SMA50), tümü', B)
R += sat('Kapı kapalı, tümü', A)
R += sat('Kapı kapalı, BTC korelasyonu < 0,3', A[A.kor < 0.3])
R += sat('Kapı kapalı, BTC korelasyonu < 0,5', A[A.kor < 0.5])
R += sat('Kapı kapalı, korelasyon ≥ 0,5', A[A.kor >= 0.5])
R += sat('Kapı kapalı, göreli güç 28g ≥ +%20', A[A.rs28 >= 0.2])
R += sat('Kapı kapalı, göreli güç ≥ +%20 ve kor < 0,5', A[(A.rs28 >= 0.2) & (A.kor < 0.5)])
R += sat('Kapı kapalı, coin > SMA200', A[A.coin200])
O = pd.DataFrame(R).round(2); pd.set_option('display.width', 250); print(O.to_string(index=False)); O.to_csv(os.path.join(K, 'sonuclar', 'ayrisan.csv'), index=False)
