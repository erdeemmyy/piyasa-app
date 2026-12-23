"""Boşluk doldurma sınaması (on-kayit.md). Kullanım: python3 sinama.py PX_KLASORU BILANCO_8K.json
Yalnız istatistik; para tutarı hesaplanmaz, sonuçlar yüzde getiridir."""
import json, os, sys, concurrent.futures as cf
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PX, B8 = sys.argv[1:3]
MAL = 0.002; NH = 60
BANT = [.005, .01, .02, .04, .07, .10, 9]; BAD = ['0,5-1', '1-2', '2-4', '4-7', '7-10', '10+']
ATRB = [.25, .5, 1, 2, 99]; ATRAD = ['0,25-0,5', '0,5-1', '1-2', '2+']


def oku(t):
    r = json.load(open(f'{PX}/{t}.json'))['chart']['result'][0]; q = r['indicators']['quote'][0]
    d = pd.DataFrame({k: q[k] for k in ('open', 'high', 'low', 'close', 'volume')}, dtype=float)
    d['adj'] = np.array(r['indicators']['adjclose'][0]['adjclose'], float)
    d.index = pd.to_datetime(r['timestamp'], unit='s', utc=True).tz_convert(r['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
    ev = r.get('events', {}); g = lambda x: pd.to_datetime(x['date'], unit='s', utc=True).tz_convert(r['meta']['exchangeTimezoneName']).tz_localize(None).normalize()
    boz = {g(x) for k in ('splits', 'dividends') for x in ev.get(k, {}).values()}
    d['carpan'] = 1.0                                   # gerçek fiyat = bölünme düzeltmeli × sonraki bölünmeler
    for x in ev.get('splits', {}).values():
        if x['denominator']: d.loc[d.index < g(x), 'carpan'] *= x['numerator'] / x['denominator']
    d = d.dropna(); d = d[~d.index.duplicated(keep='last')]
    d = d[(d[['open', 'high', 'low', 'close', 'adj']] > 0).all(axis=1) & (d.open <= d.high * 1.0001) & (d.open >= d.low * .9999)]
    d['olay_yok'] = d.index.isin(boz)
    return d


def pencere(a, bas):                                    # satır: olay, sütun: bas.. günleri (seri sonunda NaN)
    p = np.concatenate([a, np.full(NH + 1, np.nan)]); return p[bas[:, None] + np.arange(NH)]


def ilk(L, H, hedef, asagi):                            # hedefe ilk değme günü; değmezse 999
    m = (L <= hedef[:, None]) if asagi is True else (H >= hedef[:, None]) if asagi is False else np.where(asagi[:, None], L <= hedef[:, None], H >= hedef[:, None])
    return np.where(m.any(1), m.argmax(1), 999)


def hisse(a):
    t, uy, bil = a; d = oku(t); spy = oku('SPY'); son = spy.index[-1]; n = len(d)
    if n < 100: return None
    O, H, L, C, V, A = (d[k].to_numpy() for k in ('open', 'high', 'low', 'close', 'volume', 'adj')); F = A / C
    S = spy.reindex(d.index).ffill(); so = (S.open * S.adj / S.close).to_numpy(); sc = S.adj.to_numpy()
    sg = (spy.open / spy.close.shift(1) - 1).reindex(d.index).to_numpy()
    pc = np.r_[np.nan, C[:-1]]; g = O / pc - 1
    tr = np.maximum(H, pc) - np.minimum(L, pc); atr = pd.Series(tr).rolling(14).mean().shift(1).to_numpy()
    v20 = pd.Series(V).rolling(20).mean().shift(1).to_numpy(); tut = pd.Series(C * V).rolling(20).mean().shift(1).to_numpy()
    ger = pc * d.carpan.shift(1).to_numpy()
    uye = np.zeros(n, bool)
    for b, e in uy: uye |= (d.index >= b) & ((d.index < e) if e == e else True)
    kirik = np.r_[True, np.diff(d.index.values).astype('timedelta64[D]').astype(int) > 6]
    uygun = uye & (ger >= 5) & (tut >= 20e6) & ~d.olay_yok.to_numpy() & ~kirik & (d.index >= '2000-01-03') & np.isfinite(atr) & np.isfinite(so)
    kont = np.flatnonzero(uygun & (np.abs(g) < .0025)); i = np.flatnonzero(uygun & (np.abs(g) >= .0025) & (np.abs(g) < .6))
    bitti = d.index[-1] < son - pd.Timedelta(days=10)
    if not bitti: i = i[i + 20 <= n]; kont = kont[kont + 20 <= n]
    if not len(i) or not len(kont): return None
    rng = np.random.default_rng(abs(hash_(t))); a1 = np.searchsorted(kont, i - 60); a2 = np.searchsorted(kont, i + 60, 'right'); ok = a2 > a1
    i, a1, a2 = i[ok], a1[ok], a2[ok]
    if not len(i): return None
    k = kont[a1 + (rng.random(len(i)) * (a2 - a1)).astype(int)]
    yuk = g[i] > 0; r = pc[i] / O[i]; W = lambda x, b: pencere(x, b)
    Li, Hi, Oi = W(L, i), W(H, i), W(O, i)
    x = pd.DataFrame(dict(t=t, gun=d.index[i], yuk=yuk, g=np.abs(g[i]), ga=np.abs(O[i] - pc[i]) / atr[i], hk=V[i] / v20[i]))
    x['tam60'] = bitti | (i + 60 <= n)
    x['f'] = ilk(Li, Hi, pc[i], yuk); x['k1'] = ilk(W(L, k), W(H, k), O[k] * r, yuk); x['k2'] = ilk(Li, Hi, O[i] / r, ~yuk)
    x['spyg'] = sg[i]; x['tambos'] = np.where(yuk, O[i] > H[i - 1], O[i] < L[i - 1])
    yon = np.where(yuk, -1, 1)
    sat = np.arange(len(i))
    def islem(gir, sgir, i0, fx, hedef, h):             # i0'daki girişten hedefe ya da h. gün kapanışına
        s = np.minimum(i0 + h - 1, n - 1); dol = fx < h; e = np.where(dol, np.minimum(i0 + np.where(dol, fx, 0), n - 1), s)
        cik = np.where(dol, hedef, C[e]); aciliste = dol & (fx > 0) & np.where(yuk, O[e] < hedef, O[e] > hedef); cik = np.where(aciliste, O[e], cik)
        return yon * (cik * F[e] / gir - 1), yon * (sc[e] / sgir - 1)
    for h in (1, 5, 20):
        a_, b_ = islem(O[i] * F[i], so[i], i, x.f.to_numpy(), pc[i], h); x[f'n{h}'] = a_ - MAL; x[f'x{h}'] = a_ - MAL - b_
    s = np.minimum(i + 19, n - 1); x['ac20'] = A[s] / (O[i] * F[i]) - 1 - MAL; x['ac20x'] = x.ac20 - (sc[s] / so[i] - 1)
    f = x.f.to_numpy(); dol = f < 20; e = np.minimum(i + np.where(dol, f, 0), n - 1); gir = np.where(f == 0, pc[i], np.minimum(pc[i], O[e]))
    w = A[s] / (gir * F[e]) - 1 - MAL; x['bk20'] = np.where(dol, w, 0.0); x['bk20x'] = np.where(dol, w - (sc[s] / so[e] - 1), 0.0)
    # kapanıştan sonra (hacim artık biliniyor): j = ertesi gün
    j = i + 1; L1, H1 = W(L, np.minimum(j, n)), W(H, np.minimum(j, n)); x['acik'] = (f > 0) & (j < n)
    fs = ilk(L1, H1, pc[i], yuk); x['sf'] = fs; x['sk2'] = ilk(L1, H1, C[i] ** 2 / pc[i], ~yuk)
    j = np.minimum(j, n - 1); a_, b_ = islem(A[i], sc[i], j, fs, pc[i], 5); x['s5'] = a_ - MAL; x['s5x'] = a_ - MAL - b_
    q = np.minimum(i + 19, n - 1); x['yon20x'] = np.where(yuk, 1, -1) * ((A[q] / A[i] - 1) - (sc[q] / sc[i] - 1))
    if bil:
        bs = pd.DatetimeIndex(bil); on = pd.Series(d.index).shift(1).to_numpy()
        x['bil'] = np.where((d.index[i] >= bs.min()) & (d.index[i] <= bs.max() + pd.Timedelta(days=95)), (d.index[i].isin(bs) | pd.DatetimeIndex(on[i]).isin(bs)).astype(float), np.nan)
    else: x['bil'] = np.nan
    return x


def hash_(t): return sum(ord(c) * 131 ** p for p, c in enumerate(t)) % 2 ** 31


def kt(v, ay):                                          # ortalama ve aya göre kümelenmiş t
    v = np.asarray(v, float); m = v.mean(); se = np.sqrt((pd.Series(v - m).groupby(np.asarray(ay)).sum() ** 2).sum()) / len(v)
    return m, m / se if se > 0 else np.nan


def ikift(v, a, ay):                                    # a grubu − diğer
    v = np.asarray(v, float); a = np.asarray(a, bool)
    if a.sum() < 30 or (~a).sum() < 30: return np.nan, np.nan
    inf = np.where(a, (v - v[a].mean()) / a.sum(), -(v - v[~a].mean()) / (~a).sum()); m = v[a].mean() - v[~a].mean()
    return m, m / np.sqrt((pd.Series(inf).groupby(np.asarray(ay)).sum() ** 2).sum())


def tablo(X, kol, adlar):
    o = []
    for y in (True, False):
        for b in adlar:
            z = X[(X.yuk == y) & (X[kol] == b)]
            if len(z) < 30: continue
            r = dict(yon='yukarı' if y else 'aşağı', bant=b, n=len(z))
            for h in (1, 5, 20): r |= {f'f{h}': (z.f < h).mean() * 100, f'bos{h}': (z.k1 < h).mean() * 100, f'ayna{h}': (z.k2 < h).mean() * 100}
            z6 = z[z.tam60]; r |= dict(f60=(z6.f < 60).mean() * 100, bos60=(z6.k1 < 60).mean() * 100, ayna60=(z6.k2 < 60).mean() * 100)
            f5 = (z.f < 5).astype(float); r['t_bos'] = kt(f5 - (z.k1 < 5), z.ay)[1]; r['t_ayna'] = kt(f5 - (z.k2 < 5), z.ay)[1]
            for c in ('n1', 'x1', 'n5', 'x5', 'n20', 'x20', 'ac20', 'ac20x', 'bk20', 'bk20x'): r[c], r['t_' + c] = kt(z[c] * 100, z.ay)
            r['fark_bk_ac'], r['t_fark'] = kt((z.bk20 - z.ac20) * 100, z.ay); o.append(r)
    return pd.DataFrame(o)


def balina(X):
    o = []
    for y in (True, False):
        for b in BAD:
            z = X[(X.yuk == y) & (X.bant == b) & X.acik]; z = z[(z.hk >= 2) | (z.hk < 1.5)]; a = (z.hk >= 2).to_numpy()
            if a.sum() < 30 or (~a).sum() < 30: continue
            s5 = (z.sf < 5) * 100.; e5 = s5 - (z.sk2 < 5) * 100.; r = dict(yon='yukarı' if y else 'aşağı', bant=b, n_yuksek=a.sum(), n_olagan=(~a).sum(), f5_yuksek=s5[a].mean(), f5_olagan=s5[~a].mean())
            r['fark'], r['t'] = ikift(s5, a, z.ay); r['aynali_fark'], r['t_aynali'] = ikift(e5, a, z.ay)
            for c in ('s5', 's5x', 'yon20x'): r[c + '_yuksek'], r['t_' + c + '_y'] = kt(z[c][a] * 100, z.ay[a]); r[c + '_olagan'] = z[c][~a].mean() * 100
            o.append(r)
    return pd.DataFrame(o)


def fikir(X):
    o = []; yon = np.where(X.yuk, 1, -1)
    ayir = {'piyasa boşluğu': X.spyg * yon >= .005, 'tam boşluk': X.tambos.astype(bool), 'bilanço': X.bil == 1}
    for ad, m in ayir.items():
        for y in (True, False):
            for b in BAD:
                s = (X.yuk == y) & (X.bant == b) & (X.bil.notna() if ad == 'bilanço' else True); z = X[s]; a = m[s].to_numpy()
                if a.sum() < 100 or (~a).sum() < 100: continue
                f5 = (z.f < 5) * 100.; r = dict(fikir=ad, yon='yukarı' if y else 'aşağı', bant=b, n_var=a.sum(), n_yok=(~a).sum(), f5_var=f5[a].mean(), f5_yok=f5[~a].mean(), ayna_var=(z.k2 < 5)[a].mean() * 100, ayna_yok=(z.k2 < 5)[~a].mean() * 100)
                for c in ('n5', 'x5'): r[c + '_var'], r['t_' + c + '_var'] = kt(z[c][a] * 100, z.ay[a]); r[c + '_yok'], r['t_' + c + '_yok'] = kt(z[c][~a] * 100, z.ay[~a])
                o.append(r)
    return pd.DataFrame(o)


def btc():
    d = oku('BTC=F'); O, H, L, C = (d[k].to_numpy() for k in ('open', 'high', 'low', 'close')); ara = np.r_[0, np.diff(d.index.values).astype('timedelta64[D]').astype(int)]
    pc = np.r_[np.nan, C[:-1]]; g = O / pc - 1; i = np.flatnonzero((ara >= 3) & (np.abs(g) >= .005)); i = i[(i + 20 <= len(d)) & (d.index[i] < '2026-05-29')]; yuk = g[i] > 0; r = pc[i] / O[i]
    Li, Hi = pencere(L, i), pencere(H, i); x = pd.DataFrame(dict(gun=d.index[i], yon=np.where(yuk, 'yukarı', 'aşağı'), g=np.abs(g[i]), f=ilk(Li, Hi, pc[i], yuk), k=ilk(Li, Hi, O[i] / r, ~yuk)))
    x['b'] = pd.cut(x.g, [.005, .01, .03, .05, 9], labels=['0,5-1', '1-3', '3-5', '5+'], right=False); print('BTC=F', d.index[0].date(), d.index[-1].date(), 'hafta sonu boşluğu', len(x), 'son olay', x.gun.max().date())
    return x.groupby(['yon', 'b'], observed=True).apply(lambda z: pd.Series({'n': len(z)} | {f'{a}{h}': round((z[k] < h).mean() * 100) for h in (1, 5, 20) for a, k in (('dolma', 'f'), ('ayna', 'k'))}))


if __name__ == '__main__':
    pd.set_option('display.width', 250, 'display.max_columns', 60, 'display.max_rows', 200, 'display.float_format', '{:.2f}'.format)
    D = pd.read_csv(f'{HERE}/sp500_fiyat_durum.csv.gz', parse_dates=['bas', 'bit']); D = D[D.fiyatli]; B = json.load(open(B8))
    is_ = [(t, list(zip(z.bas, z.bit)), B.get(t)) for t, z in D.groupby('t')]
    with cf.ProcessPoolExecutor() as ex: X = pd.concat([x for x in ex.map(hisse, is_, chunksize=8) if x is not None], ignore_index=True)
    X['ay'] = X.gun.dt.year * 12 + X.gun.dt.month; X['bant'] = pd.cut(X.g, BANT, labels=BAD, right=False).astype(object); X['abant'] = pd.cut(X.ga, ATRB, labels=ATRAD, right=False).astype(object)
    X.to_pickle('/tmp/bosluk_olay.pkl')
    DON = {'ana 2010-2026': (2010, 2026), '2010-2017': (2010, 2017), '2018-2026': (2018, 2026), '2000-2009': (2000, 2009)}
    son = []
    for ad, (a, z) in DON.items():
        Y = X[X.gun.dt.year.between(a, z)]
        for tad, T in (('yuzde', tablo(Y, 'bant', BAD)), ('atr', tablo(Y, 'abant', ATRAD)), ('balina', balina(Y)), ('fikir', fikir(Y))):
            T.insert(0, 'donem', ad); T.insert(0, 'tablo', tad); T.round(3).to_csv(f'{HERE}/sonuc_{tad}.csv', mode='w' if ad.startswith('ana') else 'a', header=ad.startswith('ana'), index=False)
            if ad.startswith('ana') : print('\n##', ad, tad, '\n', T.drop(columns=['tablo', 'donem']).to_string())
            elif tad in ('yuzde',): print('\n##', ad, tad, '\n', T[['yon', 'bant', 'n', 'f5', 'bos5', 'ayna5', 'n5', 't_n5', 'x5', 't_x5']].to_string())
            elif tad == 'balina': print('\n##', ad, tad, '\n', T[['yon', 'bant', 'n_yuksek', 'fark', 't', 'aynali_fark', 't_aynali', 's5x_yuksek', 'yon20x_yuksek']].to_string())
    b = btc(); b.to_csv(f'{HERE}/sonuc_btc.csv'); print(b)
