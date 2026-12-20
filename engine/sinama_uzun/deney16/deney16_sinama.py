"""PR #16 (ChatGPT, uzun vade deney sepeti) habersiz puanının geçmiş sınaması — 20 Ara 2026, kol/uzun-vade.
Haber bileşeni sınanamaz (tarihli başlık arşivi yok); burada yalnız base_without_news (kalite 30, büyüme 20, trend 15, piyasa 10, değer 10; /85).
Girdi (.cache): panel_birlesik.csv.gz (aylık SEC o gün bilinen temel veri + fiyat, derin sınamadan), px_daily.pkl, sec_pit.pkl (özsermaye, bildirim tarihli), qqq_daily.csv (Yahoo).
Türetmeler: roe = TTM net kâr / o gün bilinen son özsermaye; nm = ey*ps; pe = 100/ey (ey>0); pfcf = ps*100/fcfm (fcfm>0).
Giriş: ay sonu sinyali, ertesi seans kapanışında alım; bir sonraki ay sonunun ertesi seansına kadar tutulur. Maliyet: devir × %0,1 her yön.
Uyarı: evren bugünkü hisseler (hayatta kalma yanlılığı, ≈8 puan); asıl kıyas aynı evrenin eşit ağırlığı."""
import sys, pickle, numpy as np, pandas as pd
sys.path.insert(0, 'engine/sinama_uzun/derin')
from uzanaliz import nw_t, ozet, DONEM

C = sys.argv[1] if len(sys.argv) > 1 else '.cache/'
sc = lambda x, lo, hi: np.clip(100 * (x - lo) / (hi - lo), 0, 100)
X = pd.read_csv(C + 'panel_birlesik.csv.gz', parse_dates=['tarih'])
px = pickle.load(open(C + 'px_daily.pkl', 'rb')); sp = pickle.load(open(C + 'sec_pit.pkl', 'rb'))
q = pd.read_csv(C + 'qqq_daily.csv', index_col=0, parse_dates=True).iloc[:, 0]
ME = px.resample('ME').last().index
ay = lambda df: df.resample('ME').last().stack().rename_axis(['tarih', 't'])
T = pd.DataFrame({'c': ay(px), 's50d': ay(px.rolling(50).mean()), 's200d': ay(px.rolling(200, min_periods=200).mean()),
                  'c22': ay(px.shift(21)), 'c127': ay(px.shift(126))}).reset_index()
X = X.merge(T, on=['t', 'tarih'], how='left')
qm = pd.DataFrame({'q': q, 'f': q.rolling(50).mean(), 's': q.rolling(200).mean()}).resample('ME').last()
qm['market'] = (sc(qm.q / qm.s - 1, -.15, .15) + sc(qm.f / qm.s - 1, -.1, .1)) / 2
X = X.merge(qm[['market']], left_on='tarih', right_index=True, how='left')

def ozs(t, d):
    best = None
    for end, (v, filed) in (sp.get(t, {}).get('eq') or {}).items():
        if filed <= d and (best is None or end > best[0]): best = (end, v)
    return best[1] if best else np.nan

X['ozs'] = [ozs(t, str(d.date())) for t, d in zip(X.t, X.tarih)]
X['roe'] = np.where(X.ozs > 0, X.ey * X.mcap / 100 / X.ozs * 100, np.nan)
X['nm'] = X.ey * X.ps
X['pe'] = np.where(X.ey > 0, 100 / X.ey, np.nan)
X['pfcf'] = np.where(X.fcfm > 0, X.ps * 100 / X.fcfm, np.nan)
X['quality'] = (sc(X.roe, 0, 30) + sc(X.om, 0, 30) + sc(X.nm, 0, 25)) / 3
X['growth'] = (sc(X.yoy, -10, 40) + sc(X.ivme, -15, 15)) / 2
X['value'] = (sc(X.pe, 50, 10) + sc(X.pfcf, 50, 10)) / 2
X['trend'] = (sc(X.c / X.s200d - 1, -.2, .2) + sc(X.s50d / X.s200d - 1, -.12, .12) + sc(X.c22 / X.c127 - 1, -.25, .25)) / 3
W = dict(quality=30, growth=20, trend=15, market=10, value=10)
X['base'] = sum(W[k] * X[k] for k in W) / 85
X = X[X.tarih <= '2026-10-31']

idx = px.index
nxt = {d: idx[idx.searchsorted(d + pd.Timedelta(days=1))] for d in ME if idx.searchsorted(d + pd.Timedelta(days=1)) < len(idx)}
D_ = [d for d in ME if d in nxt]
P1 = px.reindex([nxt[d] for d in D_]); P1.index = D_
R1 = P1.shift(-1) / P1 - 1
ser = lambda s: s.reindex([nxt[d] for d in D_]).set_axis(D_)
spyR = ser(px['SPY']).shift(-1) / ser(px['SPY']) - 1; qqqR = ser(q).shift(-1) / ser(q) - 1
X['r'] = [R1.at[d, t] if (d in R1.index and t in R1.columns) else np.nan for d, t in zip(X.tarih, X.t)]

def sepet(X, esik=65, N=20, tam=False, haric=None, mal=0.002):
    out = {}; nak = {}; prev = set()
    for d, g in X.groupby('tarih'):
        g = g[g.r.notna()]
        if haric is not None: g = g[~haric(g)]
        el = g[g.base.notna() & (g.base >= esik)] if esik is not None else g[g.base.notna()]
        best = list(el.sort_values(['base', 't'], ascending=[False, True]).t[:N])
        w = (1 / len(best) if tam and best else 0.05)
        r = g.set_index('t').r.reindex(best).sum() * w if best else 0.0
        cur = set(best); tv = len(cur ^ prev) * (w if best else 0.05); prev = cur
        out[d] = r - tv * mal / 2; nak[d] = 1 - w * len(best)
    return pd.Series(out).sort_index(), pd.Series(nak).sort_index()

ew = X[X.r.notna()].groupby('tarih').r.mean(); ewb = X[X.r.notna() & X.base.notna()].groupby('tarih').r.mean()
A, An = sepet(X); B, _ = sepet(X, tam=True); Cs, _ = sepet(X, haric=lambda g: g.yazilim.astype(bool))
i = A.index[(A.index >= '2011-01-31') & (A.index <= '2026-09-30')]
out = []
for ad, s in [('PR kuralı', A), ('Tam yatırım', B), ('Yazılım hariç', Cs)]:
    s = s.reindex(i)
    for dn, a_, b_ in [('2011-2026', 2011, 2026)] + DONEM:
        m = (i.year >= a_) & (i.year <= b_); ss = s[m]
        o = ozet(ss)
        out.append(dict(sepet=ad, donem=dn, yillik=o['yillik'], dusus=o['en_buyuk_dusus'], evren=ozet(ew.reindex(i)[m])['yillik'],
                        puanli_evren=ozet(ewb.reindex(i)[m])['yillik'], SPY=ozet(spyR.reindex(i)[m])['yillik'], QQQ=ozet(qqqR.reindex(i)[m])['yillik'],
                        t_puanli=nw_t((ss - ewb.reindex(i)[m]).dropna(), 3), t_evren=nw_t((ss - ew.reindex(i)[m]).dropna(), 3)))
print(pd.DataFrame(out).round(2).to_string()); print('ortalama nakit (PR kuralı):', round(An.reindex(i).mean(), 3))
