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


def _t2(karar, c, h1sat=True, ertesi=103.):
    import t2_karar as K
    g = pd.bdate_range('2021-01-04', periods=4); d = pd.DataFrame(dict(Open=[100., 100, ertesi, 103], High=[100., 111, 104, 104], Low=[100., 98, 102, 102], Close=[100., c, 103, 103], EMA20=100., ATR=2.), g)
    k = dict(ref=100., stop=95., t1=105., t2=110., gun=g[0]); return K, k, d, K.yol(k, d, 10, 1.0, h1sat, True, karar)


def test_t2_kapanisi_bilmez():
    # 100/111/98, stop 95, hedefler 105/110: gün içinde olan biten kapanışa (99 / 101) bağlı olamaz
    ici = lambda r, g: (r[2:4], r[4:7] if r[6] == 'gun' else None)   # yarı satış ve o günkü gün içi çıkış
    for h in (True, False):
        for karar in ('sat', 'kapanis'):
            a, b = (_t2(karar, c, h) for c in (99., 101.)); assert ici(a[3], 0) == ici(b[3], 0), (karar, h)
        assert _t2('sat', 99., h)[3] == _t2('sat', 101., h)[3] and _t2('sat', 99., h)[3][5:7] == (110., 'gun')
        r = _t2('kapanis', 99., h)[3]; assert r[5:7] == (99., 'kapanis')   # EMA20 altı: kapanışta; CIKIS=ertesi bunu ertesi açılışa taşır
        a, b = (_t2('eski', c, h)[3] for c in (99., 101.)); assert ici(a, 0) != ici(b, 0)   # eski kural kapanışı biliyordu
    K, k, d, r = _t2('kapanis', 99.); T = pd.DataFrame([dict(t='A', cikis_t=r[4], cikis_f=r[5], cikis_an=r[6], acik=r[7])]); x = o.ertesi_acilis(T, {'A': d}).iloc[0]; assert (x.cikis_f, x.cikis_an, x.cikis_t) == (103., 'acilis', d.index[2])


def test_t2_kopya_ayni():
    # 'eski' ayarındaki kopya Motor ABD'nin yol()'u ile birebir aynı
    import t2_karar as K
    r = np.random.default_rng(5); say = 0
    for _ in range(400):
        c = 100 * np.exp(np.cumsum(r.normal(0, .02, 90))); op = c * (1 + r.normal(0, .005, 90)); d = pd.DataFrame(dict(Open=op, High=np.maximum(op, c) * (1 + abs(r.normal(0, .01, 90))), Low=np.minimum(op, c) * (1 - abs(r.normal(0, .01, 90))), Close=c), pd.bdate_range('2021-01-04', periods=90)); d['EMA20'] = o.ema(d.Close, 20); d['ATR'] = o.atr(d)
        k = dict(ref=c[30], stop=c[30] * .95, t1=c[30] * 1.04, t2=c[30] * 1.08, gun=d.index[30])
        for a in ((10, 1.0, True, True), (60, 1.5, False, True), (10, 1.0, True, False)): x = K.ESKI(k, d, *a); assert K.yol(k, d, *a, karar='eski') == x; say += x is not None
    assert say > 800
