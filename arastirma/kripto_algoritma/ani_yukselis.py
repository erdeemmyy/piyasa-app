"""Ani yükselişler: önceden ne oluyor? Hayatta kalma yanlılığını azaltmak için yalnız yükselenlere değil, TÜM likit coin-günlere bakılır:
her gün, o güne kadarki veriyle özellikler hesaplanır; "sonraki 7 günde %30+ yükseliş" olasılığı ve sonraki 7/30 günün getirisi özellik gruplarına göre ölçülür."""
import os, numpy as np, pandas as pd
K = os.path.dirname(os.path.abspath(__file__))
D = pd.read_pickle(os.path.join(K, 'veri', 'genis.pkl'))
B = D['BTC'].Close; BR = B.pct_change(); B50 = B > B.rolling(50).mean()
rows = []
for c, d in D.items():
    if c == 'BTC' or len(d) < 260: continue
    d = d[~d.index.duplicated()].copy(); C, H, L, V, O = d.Close, d.High, d.Low, d.Volume, d.Open
    r = C.pct_change(); tr = pd.concat([H - L, (H - C.shift()).abs(), (L - C.shift()).abs()], axis=1).max(axis=1)
    f = pd.DataFrame(index=d.index)
    f['hac20'] = V.rolling(20).mean()
    f['vkat'] = V / V.shift(1).rolling(20).median()
    f['sik'] = tr.rolling(10).mean() / tr.rolling(60).mean()
    f['kir20'] = C > H.shift(1).rolling(20).max()
    f['kir60'] = C > H.shift(1).rolling(60).max()
    f['r1'] = r; f['r7'] = C / C.shift(7) - 1; f['r28'] = C / C.shift(28) - 1
    br = BR.reindex(d.index); bc = B.reindex(d.index)
    f['rs28'] = (C / C.shift(28)) / (bc / bc.shift(28)) - 1
    f['kor'] = r.rolling(60, min_periods=40).corr(br)
    f['btc50'] = B50.reindex(d.index).fillna(False)
    f['c200'] = C > C.rolling(200).mean()
    f['yas'] = np.arange(len(d))
    # ileri: giriş ertesi açılış
    o1 = O.shift(-1)
    f['ileri7'] = C.shift(-7) / o1 - 1; f['ileri30'] = C.shift(-30) / o1 - 1
    f['tepe7'] = H[::-1].rolling(7, min_periods=7).max()[::-1].shift(-1) / o1 - 1
    f['atr'] = tr.rolling(14).mean() / C
    f['coin'] = c
    rows.append(f[(f.yas >= 200) & (f.hac20 >= 1e6)].loc['2018':])
F = pd.concat(rows).reset_index(names='t'); F = F.replace([np.inf, -np.inf], np.nan).dropna(subset=['ileri7', 'vkat', 'sik', 'kor', 'rs28'])
F['ileri7'] = F.ileri7.clip(-0.95, 5); F['ileri30'] = F.ileri30.clip(-0.95, 10); F['tepe7'] = F.tepe7.clip(-0.95, 10)
F['pompa'] = F.tepe7 >= 0.30; F['donem'] = np.where(F.t.dt.year <= 2021, '2018-21', '2022-26')
F.to_pickle(os.path.join(K, 'veri', 'ozellik.pkl'))
print('coin-gün:', len(F), ' coin:', F.coin.nunique(), ' taban pompa oranı %:', round(100 * F.pompa.mean(), 2))

def tablo(ad, m):
    o = []
    for p in ('2018-21', '2022-26'):
        mm = np.asarray(m); X = F[(F.donem == p).values]; Y = F[(F.donem == p).values & mm]
        o.append(dict(grup=ad, donem=p, n=len(Y), pompa=100 * Y.pompa.mean(), taban=100 * X.pompa.mean(), ileri7=100 * Y.ileri7.median(), ileri7_ort=100 * Y.ileri7.mean(),
                      taban7_ort=100 * X.ileri7.mean(), ileri30_ort=100 * Y.ileri30.mean(), taban30_ort=100 * X.ileri30.mean()))
    return o
G = []
G += tablo('hacim ≥3x medyan', F.vkat >= 3)
G += tablo('hacim ≥5x', F.vkat >= 5)
G += tablo('sıkışma (ATR10/ATR60 ≤0,6)', F.sik <= 0.6)
G += tablo('20 gün zirve kırılımı', F.kir20)
G += tablo('60 gün zirve kırılımı', F.kir60)
G += tablo('kırılım20 + hacim ≥3x', F.kir20 & (F.vkat >= 3))
G += tablo('kırılım60 + hacim ≥3x', F.kir60 & (F.vkat >= 3))
G += tablo('sıkışma + kırılım20 + hacim ≥2x', (F.sik <= 0.7) & F.kir20 & (F.vkat >= 2))
G += tablo('BTC korelasyonu < 0,3', F.kor < 0.3)
G += tablo('BTC korelasyonu ≥ 0,7', F.kor >= 0.7)
G += tablo('göreli güç (28g, BTC\'ye göre) ≥ +%30', F.rs28 >= 0.3)
G += tablo('son 1 gün ≥ +%15', F.r1 >= 0.15)
G += tablo('son 7 gün ≥ +%40', F.r7 >= 0.4)
G += tablo('kırılım20+hacim≥3x, BTC<SMA50', F.kir20 & (F.vkat >= 3) & ~F.btc50)
G += tablo('kırılım20+hacim≥3x, BTC>SMA50', F.kir20 & (F.vkat >= 3) & F.btc50)
G += tablo('kırılım20+hacim≥3x+kor<0,5', F.kir20 & (F.vkat >= 3) & (F.kor < 0.5))
G += tablo('BTC<SMA50 + kor<0,3 + c200', ~F.btc50 & (F.kor < 0.3) & F.c200)
G += tablo('BTC<SMA50 + rs28≥+%30', ~F.btc50 & (F.rs28 >= 0.3))
T = pd.DataFrame(G).round(2); pd.set_option('display.width', 250); print(T.to_string(index=False)); T.to_csv(os.path.join(K, 'sonuclar', 'ani_yukselis.csv'), index=False)
