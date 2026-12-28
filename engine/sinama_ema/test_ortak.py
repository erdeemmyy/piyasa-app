"""pf() uzun tarafta portfoy_mtm.portfoy ile, kısa tarafta elle hesapla; yol() kısa taraf uzun tarafın aynasıyla sınanır."""
import ortak_ema as o, numpy as np, pandas as pd, portfoy_mtm as PM
from decimal import Decimal as Dm


def _T(): 
    g = pd.bdate_range('2020-01-01', periods=300); r = np.random.default_rng(1); KP = {}; L = []
    for t in 'ABCDEF':
        c = 100 * np.exp(np.cumsum(r.normal(0, .02, 300))); KP[t] = dict(zip(g, c))
        for j in range(5, 270, 23):
            x = j + int(r.integers(2, 20)); h = r.random() < .5; L.append(dict(t=t, gun=g[j - 1], kaynak='x', giris_an='acilis', side=1, giris_t=g[j], giris_f=c[j] * .999, stop=c[j] * .93, h1_t=g[(j + x) // 2] if h else None, h1_f=c[j] * 1.04 if h else None, cikis_t=g[x], cikis_f=c[x], cikis_an=['acilis', 'gun', 'kapanis'][int(r.integers(3))]))
    T = pd.DataFrame(L).sort_values('giris_t', kind='stable'); T['h1_t'] = [None if pd.isna(x) else x for x in T.h1_t.astype(object)]; T['sira'] = range(len(T)); return g, KP, T


def test_uzun_esit():
    g, KP, T = _T(); ir = {d: 3.0 for d in g}
    a = PM.portfoy(T, lambda k: 0.02, KP, .002, True, ir, g)[0]; b = o.pf(T, KP, g, ir, '0.002', '0.02')[0]; assert abs(a / b - 1).max() < 1e-12


def test_float_decimal():
    g, KP, T = _T(); assert abs(o.pf(T, KP, g)[0] / o.pf(T, KP, g, N=float)[0] - 1).max() < 1e-12


def test_kisa_elle():
    g = pd.bdate_range('2021-01-04', periods=3); T = pd.DataFrame([dict(t='A', side=-1, giris_t=g[0], giris_f=100., stop=110., h1_t=None, h1_f=None, cikis_t=g[2], cikis_f=90., cikis_an='kapanis', odunc=.0)])
    c = o.pf(T, {'A': {g[0]: 101., g[1]: 95., g[2]: 90.}}, g, None, '0.002', '0.01')[0]
    # risk %1, stop %10 -> pozisyon 0,1; adet 0,001; masraf %0,1 her bacak
    assert abs(c.iloc[0] - (1 - .001 * 1 - .1 * .001)) < 1e-12 and abs(c.iloc[2] - (1 + .01 - .0001 - .09 * .001)) < 1e-12


def test_ayna():
    r = np.random.default_rng(3); p = np.cumsum(r.normal(0, 1, 60)) ; O = 100 + p; C = O + r.normal(0, .5, 60); H = np.maximum(O, C) + .3; L = np.minimum(O, C) - .3; E = pd.Series(C).ewm(span=9).mean().to_numpy()
    for i in range(5, 40):
        a = o.yol(O, H, L, C, E, i, O[i] - 1.5, 1, 20, 3.0); b = o.yol(200 - O, 200 - L, 200 - H, 200 - C, 200 - E, i, 200 - O[i] + 1.5, -1, 20, 3.0)
        assert a[0] == b[0] and a[2] == b[2] and a[4] == b[4] and abs(a[3] + b[3] - 200) < 1e-9


def _odunc(giris, cikis, an='kapanis'):
    """%10 pozisyon, sabit fiyat, sıfır komisyon, yıllık %3 ödünç: kesilen ücret kaç günlük?"""
    g = pd.bdate_range('2021-01-04', '2021-01-29').drop(pd.Timestamp('2021-01-18')); a, b = pd.Timestamp(giris), pd.Timestamp(cikis)   # 18 Ocak 2021 tatil
    bos = dict(t='B', side=1, giris_t=g[0], giris_f=100., stop=1., h1_t=None, h1_f=None, cikis_t=g[-1], cikis_f=100., cikis_an='kapanis', odunc=0.)   # takvimi ay başından başlatır
    T = pd.DataFrame([bos, dict(t='A', side=-1, giris_t=a, giris_f=100., stop=110., h1_t=None, h1_f=None, cikis_t=b, cikis_f=100., cikis_an=an, odunc=.03)])
    c = o.pf(T, {x: {d: 100. for d in g} for x in 'AB'}, g, None, '0', '0.01')[0]; r = o.R_ekle(T.copy(), 0., .03).net.iloc[1]
    return (1 - c.iloc[-1]) / (.1 * .03 / 365), -r / (.03 / 365)


def test_odunc_giris_gunu():
    # pazartesi, salı, tatil sonrası salı: aynı gün aç-kapa hep 1 gün
    for g in ('2021-01-11', '2021-01-12', '2021-01-19'): assert np.allclose(_odunc(g, g), (1, 1), atol=1e-6), g


def test_odunc_tasima():
    # cuma→pazartesi 4, cuma→tatil sonrası salı 5, salı→çarşamba 2; açılışta çıkışta da aynı; pf = R_ekle
    for a, b, n in (('2021-01-08', '2021-01-11', 4), ('2021-01-15', '2021-01-19', 5), ('2021-01-12', '2021-01-13', 2)):
        for an in ('kapanis', 'acilis'): assert np.allclose(_odunc(a, b, an), (n, n), atol=1e-6), (a, b, an)


def test_ertesi_acilis():
    # uzun: 3. gün kapanış EMA altında → aynı kapanış ya da 4. günün açılışı; süre dolması da kayar; ertesi gün yoksa açık sayılır
    O = np.array([100., 101, 102, 97, 96]); C = np.array([101., 102, 98, 96, 95]); H = np.maximum(O, C) + 1; L = np.minimum(O, C) - 1; E = np.full(5, 99.)
    assert o.yol(O, H, L, C, E, 0, 90., 1, 99, 0.)[2:] == (2, 98., 2, False) and o.yol(O, H, L, C, E, 0, 90., 1, 99, 0., True)[2:] == (3, 97., 0, False)
    assert o.yol(O, H, L, C, E, 0, 90., 1, 2, 0., True)[2:] == (2, 102., 0, False) and o.yol(O[:3], H[:3], L[:3], C[:3], E[:3], 0, 90., 1, 99, 0., True)[2:] == (2, 98., 2, True)
    g = pd.bdate_range('2021-01-04', periods=5); D = {'A': pd.DataFrame(dict(Open=O, Close=C), g)}; T = pd.DataFrame([dict(t='A', cikis_t=g[2], cikis_f=98., cikis_an='kapanis', acik=False), dict(t='A', cikis_t=g[4], cikis_f=95., cikis_an='kapanis', acik=True), dict(t='A', cikis_t=g[1], cikis_f=90., cikis_an='gun', acik=False)])
    r = o.ertesi_acilis(T, D); assert list(r.cikis_t) == [g[3], g[4], g[1]] and list(r.cikis_f) == [97., 95., 90.] and list(r.cikis_an) == ['acilis', 'kapanis', 'gun']
