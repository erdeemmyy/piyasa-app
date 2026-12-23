"""Ortak parçalar: piyasa durumu, portföy (portfoy_mtm.portfoy'un aynı sırası + devre kesici, işlem ölçeği, boşta SPY), istatistik."""
import os, sys, pickle, warnings; warnings.filterwarnings('ignore')
from decimal import Decimal as Dm, getcontext, ROUND_HALF_EVEN
import numpy as np, pandas as pd
SA_DIR = os.environ['SINAMA_ABD']; WK = os.environ['CALISMA']; BU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(SA_DIR)); sys.path.insert(0, SA_DIR)
import portfoy_mtm as PM, secim_arastirma as SA
getcontext().prec = 28; getcontext().rounding = ROUND_HALF_EVEN
D0 = Dm(0); dm = PM.dm
ANA, ESKI = ('2010-01-01', '2026-12-31'), ('1996-01-02', '2009-12-31')

# FOMC karar günleri 2010-2026: bellekten, kaynaktan doğrulanamadı (yalnız G2 duyarlılığı)
FOMC = """20100127 20100316 20100428 20100623 20100810 20100921 20101103 20101214 20110126 20110315 20110427 20110622 20110809 20110921 20111102 20111213
20120125 20120313 20120425 20120620 20120801 20120913 20121024 20121212 20130130 20130320 20130501 20130619 20130731 20130918 20131030 20131218
20140129 20140319 20140430 20140618 20140730 20140917 20141029 20141217 20150128 20150318 20150429 20150617 20150729 20150917 20151028 20151216
20160127 20160316 20160427 20160615 20160727 20160921 20161102 20161214 20170201 20170315 20170503 20170614 20170726 20170920 20171101 20171213
20180131 20180321 20180502 20180613 20180801 20180926 20181108 20181219 20190130 20190320 20190501 20190619 20190731 20190918 20191030 20191211
20200129 20200429 20200610 20200729 20200916 20201105 20201216 20210127 20210317 20210428 20210616 20210728 20210922 20211103 20211215
20220126 20220316 20220504 20220615 20220727 20220921 20221102 20221214 20230201 20230322 20230503 20230614 20230726 20230920 20231101 20231213
20240131 20240320 20240501 20240612 20240731 20240918 20241107 20241218 20250129 20250319 20250507 20250618 20250730 20250917 20251029 20251210
20260128 20260318 20260429 20260617 20260729 20260916 20261028 20261209""".split()


def istihdam():
    """BLS kuralı: ayın 12'sini içeren haftadan (pazar-cumartesi) sonraki üçüncü cuma."""
    o = []
    for m in pd.period_range('1995-12', '2026-11', freq='M'):
        g = pd.Timestamp(m.year, m.month, 12); cmt = g + pd.Timedelta(days=(5 - g.weekday()) % 7)
        o.append(cmt + pd.Timedelta(days=20))
    return o


def durumlar(D1, er_esik=0.30):
    """Kapanışta bilinen veriyle günlük durum tablosu (SPY takvimi)."""
    spy = D1['SPY']; C = spy.Close; ix = spy.index; r = np.log(C).diff()
    rv = r.rolling(20).std() * np.sqrt(252); er = (C - C.shift(20)).abs() / C.diff().abs().rolling(20).sum()
    vx = D1['^VIX'].Close.reindex(ix).ffill(limit=3); v3 = D1['^VIX3M'].Close.reindex(ix).ffill(limit=3)
    ters = (vx > v3).fillna(False); sic = vx > vx.rolling(60).mean() + 1.5 * vx.rolling(60).std()
    ham = np.where(ters | sic, 'VOL', np.where((rv < rv.rolling(60).median()) & (er >= er_esik), 'QUIET', 'CHOP'))
    s = [ham[0]]
    for i in range(1, len(ham)): s.append(ham[i] if ham[i] == ham[i - 1] else s[-1])   # 2 gün teyit
    s = pd.Series(s, index=ix); blok = (s != s.shift()).cumsum(); yas = s.groupby(blok).cumcount()
    tp = (spy.High + spy.Low + spy.Close) / 3; vw = (tp * spy.Volume).rolling(5).sum() / spy.Volume.rolling(5).sum()
    kes = (np.sign(C - vw) != np.sign((C - vw).shift())).rolling(10).sum()
    olay = set(pd.to_datetime(FOMC)) | set(istihdam()); ert = pd.Series(ix, index=ix).shift(-1)
    return pd.DataFrame(dict(durum=s, G1=(s == 'QUIET') | ((s == 'VOL') & (yas < 5)), VOL=s == 'VOL', CHOP=s == 'CHOP', dar_chop=(er < .3) & (kes >= 3),
                             makro=ert.isin(olay), ters=ters, rvyuz=rv.rolling(60).apply(lambda x: (x <= x[-1]).mean() * 100, raw=True), sma200=C > C.rolling(200).mean()))


def pf(T_, riskf, kapan, maliyet, irx, gunler, acfiyat=None, kesici=None, vkis=None, spyr=None, spyizin=None, olc=None, gecis=0.0005):
    """portfoy_mtm.portfoy (açılış girişi, bono) ile aynı gün içi sıra. Ekler:
    T_['olcek']: işlem riski çarpanı. vkis: ertesi gün yarım boy günleri {tarih: bool}. kesici=(kilit seansı): hesap kaybı kuralları.
    spyr: {tarih: SPY günlük getirisi}: boştaki nakit açılış alımlarından SONRA kalan tutarla SPY'de; geçişte tek yön `gecis`. spyizin False ise bono."""
    mh = dm(maliyet) / 2; cash = Dm(1); acik = []; curve = {}; eq_dun = Dm(1); eqh = []; kilit = 0; carp = Dm(1); GM = dm(gecis); say = dict(kilit=0, sari=0, turuncu=0)
    T_ = T_.sort_values(['giris_t', 'sira']); recs = T_.to_dict('records'); j = 0; n = len(recs); spyde = False
    def sat(p, f, q):
        nonlocal cash
        tut = q * dm(f); cash += tut - tut * mh - (tut * GM if spyde else D0); p['adet'] -= q
    for d in gunler[gunler >= T_.giris_t.min()]:
        r = irx.get(d); spyde = spyr is not None and (spyizin is None or bool(spyizin.get(d, False)))
        if not spyde and r is not None and r == r: cash += cash * dm(r) / Dm(100) / Dm(252)
        while j < n and recs[j]['giris_t'] < d: j += 1
        bugun = []
        while j < n and recs[j]['giris_t'] == d: bugun.append(recs[j]); j += 1
        if kilit == -1:                                     # dün kapanışta kırmızı: açılışta hepsini kapat
            for p in list(acik): sat(p, acfiyat(p['t'], d) or float(p['son']), p['adet'])
            acik = []; kilit = kesici
        for k in bugun:
            if kilit > 0 or carp == 0: break
            e = dm(k['giris_f']); rp = (e - dm(k['stop'])) / e
            if rp <= 0: continue
            pos = min(dm(riskf(k)) * dm(k.get('olcek', 1.0)) * carp * eq_dun / rp, Dm('0.5') * eq_dun)
            if pos <= 0: continue
            m = pos * mh + (pos * GM if spyde else D0)
            if pos + m > cash: continue
            cash -= pos + m; acik.append(dict(k, adet=pos / e, h1ok=False, son=e))
        if spyde: cash += cash * dm(spyr.get(d, 0.0))
        for p in list(acik):
            if p['cikis_t'] < d or (p['cikis_t'] == d and p['cikis_an'] == 'acilis'): sat(p, p['cikis_f'], p['adet']); acik.remove(p)
        for p in list(acik):
            if p['h1_t'] is not None and p['h1_t'] <= d and not p['h1ok']: sat(p, p['h1_f'], p['adet'] / 2); p['h1ok'] = True
            if p['cikis_t'] == d: sat(p, p['cikis_f'], p['adet']); acik.remove(p)
        for p in acik:
            c = kapan[p['t']].get(d)
            if c is not None and c == c: p['son'] = dm(c)
        poz = sum((p['adet'] * p['son'] for p in acik), D0); eq = cash + poz; curve[d] = float(eq)
        if olc is not None: olc.append(float(poz / eq))
        carp = Dm('0.5') if vkis is not None and vkis.get(d, False) else Dm(1)
        if kesici:
            if kilit > 0:
                kilit -= 1
                if kilit == 0: eqh = []
            g = eq / eq_dun - 1; eqh.append(eq)
            if g <= Dm('-0.04'): carp = D0; say['turuncu'] += 1
            elif g <= Dm('-0.02'): carp = min(carp, Dm('0.5')); say['sari'] += 1
            if kilit == 0 and len(eqh) > 1 and eq / eqh[-min(len(eqh), 6)] - 1 <= Dm('-0.06'): kilit = -1; say['kilit'] += 1
        eq_dun = eq
    return pd.Series(curve), say


def ist(cv, p): return PM.ist(cv, *p)
def ort(cvs): return pd.concat([c / c.iloc[0] for c in cvs], axis=1).ffill().mean(axis=1)
def kaydir(s, k): return pd.Series(np.roll(s.to_numpy(), k), index=s.index)
def ayt(a, b, p):
    f = lambda c: PM.aylik(c[(c.index >= p[0]) & (c.index <= p[1])]); m = pd.concat([f(a), f(b)], axis=1).dropna(); return PM.nwt(m.iloc[:, 0] - m.iloc[:, 1])
