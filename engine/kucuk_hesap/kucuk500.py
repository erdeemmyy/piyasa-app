"""500 $ küçük hesap · az işlemli yöntemlerin karşılaştırması (Algoritma sınama kolu, 20 Ara 2026).
ChatGPT'nin deney/chatgpt-spy-500 (82b6772, engine/chatgpt_spy500.py) ölçüsüyle aynı ölçü + kesintisiz 1994-2026 ölçüsü.

Varsayımlar (hepsi açık):
- Fiyat: engine/piyasa_yonu/data/yahoo.csv SPY ve IEF düzeltilmiş kapanış (temettü yeniden yatırılmış, toplam getiri).
- Emir ücreti: her emirde 1,50 $ + işlem tutarının %0,10'u (ChatGPT varsayımı). Yıl sonu satışı da emirdir.
- Kesirli pay: adet 6 ondalığa AŞAĞI yuvarlanır (nakit asla eksiye düşmez). 500 $ ile tam adet SPY 2020'den sonra alınamaz
  (SPY ~300-700 $), tam adet seçeneği ADET='tam' ile denenebilir ama anlamlı değildir.
- Para hesabı Decimal; nakit ve ücret 0,01 $'a ROUND_HALF_EVEN (banker's) yuvarlanır. float yalnız sinyal (ortalama) hesabında.
- Sinyal: karar günü t'nin verisi t-1 kapanışına kadardır; emir t kapanışından. Aylık kurallar ayın ilk işlem gününde karar verir.
- Boşta nakit: varsayılan getirisiz (ChatGPT ile aynı); NAKIT_FAIZ=True ise FRED DTB3 (3 aylık bono) günlük basit faiz (gün/360).
- Değerleme günlük kapanışla; en büyük düşüş günlük özsermayeden.

  python engine/kucuk_hesap/kucuk500.py   → engine/kucuk_hesap/sonuc_500.json + ekrana tablo
"""
import os, json, math
from decimal import Decimal as D, ROUND_HALF_EVEN, ROUND_DOWN, getcontext
import numpy as np, pandas as pd

getcontext().prec = 28
BURA = os.path.dirname(os.path.abspath(__file__))
VERI = os.path.join(os.path.dirname(BURA), 'piyasa_yonu', 'data')
KURUS, ADET6 = D('0.01'), D('0.000001')
UCRET_SABIT, UCRET_ORAN = D('1.50'), D('0.001')
SERMAYE = D('500.00')


def para(x):
    return D(x).quantize(KURUS, rounding=ROUND_HALF_EVEN)


def dm(x):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        raise ValueError('geçersiz fiyat')
    return D(repr(float(x)))


def veri_oku():
    y = pd.read_csv(os.path.join(VERI, 'yahoo.csv'), index_col=0, parse_dates=True).sort_index()
    f = pd.read_csv(os.path.join(VERI, 'fred.csv'), index_col=0, parse_dates=True).sort_index()
    spy = y.SPY.dropna(); spy = spy[spy > 0]
    ief = y.IEF.dropna(); ief = ief[ief > 0]
    gun = spy.index
    dtb3 = f.DTB3.dropna().reindex(gun.union(f.DTB3.dropna().index)).ffill().reindex(gun).fillna(0.0)
    u = f.UNRATE.dropna().copy(); u.index = u.index + pd.Timedelta(days=45)            # yayın gecikmesi (buyume_trend.py ile aynı)
    u = u.reindex(u.index.union(gun)).ffill().reindex(gun)
    return dict(spy=spy, ief=ief.reindex(gun), dtb3=dtb3, u=u)


# ---------- sinyaller: her gün için hedef ağırlık (t günü karar, t-1 verisiyle) ----------
def ay_ilk_gun(idx):
    m = pd.Series(idx.to_period('M'), index=idx)
    return (m != m.shift()).values


def sinyal_trend10(spy, alt_agirlik):
    """ChatGPT: önceki 10 ay sonu kapanış ortalaması; son ay sonu altındaysa alt_agirlik, değilse 1. Ayın ilk günü."""
    ay = spy.groupby(spy.index.to_period('M')).last()
    ort = ay.rolling(10).mean()
    w = pd.Series(np.nan, index=spy.index)
    ilk = ay_ilk_gun(spy.index)
    for i, t in enumerate(spy.index):
        if not ilk[i]:
            continue
        p = t.to_period('M') - 1
        if p in ort.index and np.isfinite(ort[p]):
            w.iloc[i] = alt_agirlik if ay[p] < ort[p] else 1.0
    return w.ffill()


def sinyal_piyasa(spy, u, aylik):
    """Key piyasa kuralı v1 (engine/buyume_trend.py): ÇIK = kapanış < SMA200 VE işsizlik > 12 aylık ortalaması. Ağırlık 0/1."""
    sma = spy.rolling(200, min_periods=200).mean()
    um = u.rolling(252, min_periods=126).mean()
    tepe = ((spy < sma) & (u > um)).astype(float).where(sma.notna() & um.notna())
    durum = (1.0 - tepe).shift(1)                                                        # t-1 verisi
    if not aylik:
        return durum
    w = pd.Series(np.nan, index=spy.index)
    ilk = ay_ilk_gun(spy.index)
    w[ilk] = durum[ilk]
    return w.ffill()


def sinyal_sma200_aylik(spy):
    sma = spy.rolling(200, min_periods=200).mean()
    d = (spy > sma).astype(float).where(sma.notna()).shift(1)
    w = pd.Series(np.nan, index=spy.index); ilk = ay_ilk_gun(spy.index); w[ilk] = d[ilk]
    return w.ffill()


# ---------- hesap ----------
class Hesap:
    def __init__(self, nakit, adet_tipi='kesirli'):
        self.nakit = para(nakit); self.adet = {}; self.emir = 0; self.ucret = D('0'); self.tip = adet_tipi
        self.gun = None; self.defter = []   # emir defteri: (gün, varlık, yön, adet, brüt, ücret)

    def _yuvarla_adet(self, a):
        a = D(a)
        return a.quantize(D('1'), rounding=ROUND_DOWN) if self.tip == 'tam' else a.quantize(ADET6, rounding=ROUND_DOWN)

    def deger(self, fiyat):
        return self.nakit + sum((a * fiyat[k] for k, a in self.adet.items()), D('0'))

    def al(self, k, tutar, f):
        """tutar $ kadar al (ücret ayrıca nakitten). Nakit yetmezse küçültülür."""
        azami = (self.nakit - UCRET_SABIT) / (1 + UCRET_ORAN)
        tutar = min(D(tutar), azami)
        if tutar <= UCRET_SABIT:
            return False
        a = self._yuvarla_adet(tutar / f)
        if a <= 0:
            return False
        brut = para(a * f); uc = para(UCRET_SABIT + UCRET_ORAN * brut)
        if brut + uc > self.nakit:
            raise RuntimeError('nakit eksiye düşerdi')
        self.nakit -= brut + uc; self.adet[k] = self.adet.get(k, D('0')) + a
        self.defter.append((self.gun, k, 'al', a, brut, uc))
        self.emir += 1; self.ucret += uc
        return True

    def sat(self, k, a, f):
        a = min(self._yuvarla_adet(a) if a != self.adet.get(k) else a, self.adet.get(k, D('0')))
        if a <= 0:
            return False
        brut = para(a * f); uc = para(UCRET_SABIT + UCRET_ORAN * brut)
        self.nakit += brut - uc; self.adet[k] -= a
        self.defter.append((self.gun, k, 'sat', a, brut, uc))
        if self.adet[k] <= 0:
            del self.adet[k]
        self.emir += 1; self.ucret += uc
        if self.nakit < 0:
            raise RuntimeError('satış ücreti nakdi eksiye düşürdü')
        return True

    def dengele(self, hedef, fiyat):
        """hedef: {varlık: ağırlık}. Önce satışlar, sonra alımlar. Fark ücretten küçükse emir yok (ChatGPT ile aynı eşik)."""
        E = self.deger(fiyat)
        for k in list(self.adet):
            fark = D(repr(hedef.get(k, 0.0))) * E - self.adet[k] * fiyat[k]
            if fark < 0 and -fark > UCRET_SABIT:
                self.sat(k, self.adet[k] if hedef.get(k, 0.0) == 0 else -fark / fiyat[k], fiyat[k])
        E = self.deger(fiyat)
        for k, w in hedef.items():
            if w <= 0:
                continue
            fark = D(repr(w)) * (E - UCRET_SABIT * len([1 for v in hedef.values() if v > 0])) - self.adet.get(k, D('0')) * fiyat[k]
            if fark > UCRET_SABIT:
                self.al(k, fark, fiyat[k])

    def kapat(self, fiyat):
        for k in list(self.adet):
            self.sat(k, self.adet[k], fiyat[k])


def calistir(V, hedefler, bas, bit, nakit_faiz=False, yillik_kapat=False, adet_tipi='kesirli', dengele_yillik=False):
    """hedefler: DataFrame (gün × varlık) hedef ağırlık, NaN = henüz sinyal yok (nakit). Dönüş: günlük özsermaye, emir sayısı."""
    gun = V['spy'].loc[bas:bit].index
    fiyatlar = {'SPY': V['spy'], 'IEF': V['ief']}
    h = Hesap(SERMAYE, adet_tipi); onceki = None; ozs = []
    yil0 = gun[0].year
    tepe = SERMAYE; mdd = D('0')
    for i, t in enumerate(gun):
        f = {k: dm(s.loc[t]) for k, s in fiyatlar.items() if k in hedefler.columns and pd.notna(s.loc[t])}
        h.gun = t
        if nakit_faiz and i > 0 and h.nakit > 0:
            gunler = (t - gun[i - 1]).days
            h.nakit = para(h.nakit * (1 + dm(V['dtb3'].loc[gun[i - 1]]) / 100 * gunler / 360))
        if yillik_kapat and t.year != yil0:
            raise RuntimeError('yıllık kapatma çağıranda yapılır')
        hw = hedefler.loc[t]
        hedef = {k: (0.0 if pd.isna(w) else float(w)) for k, w in hw.items() if k in f}
        degisti = onceki is None or any(abs(hedef.get(k, 0) - onceki.get(k, 0)) > 1e-12 for k in set(hedef) | set(onceki))
        yeni_yil = dengele_yillik and i > 0 and t.year != gun[i - 1].year
        if degisti or yeni_yil:
            h.dengele(hedef, f); onceki = hedef
        if i == len(gun) - 1 and yillik_kapat:
            h.kapat(f)
        E = h.deger(f); ozs.append(E)
        tepe = max(tepe, E); mdd = min(mdd, E / tepe - 1)
    s = pd.Series([float(x) for x in ozs], index=gun)
    return dict(ozs=s, ozs_d=pd.Series(ozs, index=gun, dtype=object), defter=h.defter, emir=h.emir, ucret=float(h.ucret), son=ozs[-1], mdd=float(mdd))


def yillik_olcu(V, hedefler, yillar, **kw):
    """ChatGPT ölçüsü: her yıl 500 $ ile başla, yıl sonunda sat."""
    r = []
    for y in yillar:
        o = calistir(V, hedefler, f'{y}-01-01', f'{y}-12-31', yillik_kapat=True, **kw)
        r.append(dict(yil=y, son=float(o['son']), dd=o['mdd'], emir=o['emir']))
    d = pd.DataFrame(r).set_index('yil')
    return dict(medyan=round(d.son.median(), 2), ortalama=round(d.son.mean(), 2), en_kotu_dd=round(100 * d.dd.min(), 1),
                zarar_yili=int((d.son < 500).sum()), emir_ort=round(d.emir.mean(), 1), en_kotu_yil=round(d.son.min(), 2),
                yillar=d.son.round(2).to_dict())


def surekli_olcu(o, bas=None, bit=None):
    """Kesintisiz ölçü. Başlangıç değeri MALİYET ÖNCESİ: tüm dönemde 500,00 $ nakit (ilk alımın ücreti dönemin ilk günü düşer,
    denetim #17); alt dönemde dönemden önceki son kapanış özsermayesi (yoksa 500,00 $). Oran Decimal ile; yıllık % ve düşüş %
    0,01 / 0,1 puana ROUND_HALF_EVEN yuvarlanır. Süre: başlangıç değerinin tarihi (tüm dönemde ilk günden bir gün önce) ile son gün arası.
    Düşüş tepe = başlangıç değeri dahil koşan en yüksek."""
    tum = o['ozs_d']
    s = tum if bas is None else tum.loc[bas:bit]
    if len(s) == 0:
        raise ValueError('dönemde gün yok')
    once = tum.loc[:s.index[0]].iloc[:-1]
    if len(once):
        b0, t0 = once.iloc[-1], once.index[-1]
    else:
        b0, t0 = SERMAYE, s.index[0] - pd.Timedelta(days=1)
    if b0 <= 0:
        raise ValueError('başlangıç değeri sıfır ya da eksi')
    yil = D((s.index[-1] - t0).days) / D('365.25')
    oran = s.iloc[-1] / b0
    cagr = (oran ** (D(1) / yil) - 1) if oran > 0 else D(-1)
    tepe = b0; dd = D(0)
    for v in s:
        tepe = max(tepe, v); dd = min(dd, v / tepe - 1)
    yuz = lambda x, q: float((x * 100).quantize(D(q), rounding=ROUND_HALF_EVEN))
    return dict(yillik=yuz(cagr, '0.01'), en_buyuk_dusus=yuz(dd, '0.1'), son=float(para(s.iloc[-1])), basla=float(para(b0)),
                yil=float(yil.quantize(D('0.1'), rounding=ROUND_HALF_EVEN)))


def stratejiler(V):
    spy = V['spy']
    one = pd.Series(1.0, index=spy.index)
    S = {
        'SPY al-tut': pd.DataFrame({'SPY': one}),
        'ChatGPT 10 ay trend (%50)': pd.DataFrame({'SPY': sinyal_trend10(spy, 0.5)}),
        '10 ay trend tam çıkış': pd.DataFrame({'SPY': sinyal_trend10(spy, 0.0)}),
        'Piyasa kuralı aylık': pd.DataFrame({'SPY': sinyal_piyasa(spy, V['u'], True)}),
        'Piyasa kuralı günlük': pd.DataFrame({'SPY': sinyal_piyasa(spy, V['u'], False)}),
        'SMA200 aylık': pd.DataFrame({'SPY': sinyal_sma200_aylik(spy)}),
    }
    ief_var = V['ief'].notna()
    S['60/40 SPY/IEF yıllık'] = pd.DataFrame({'SPY': np.where(ief_var, 0.6, np.nan), 'IEF': np.where(ief_var, 0.4, np.nan)}, index=spy.index)
    return S


# ---------- 2 aylık odaklı kuralın tek pozisyonlu hâli ----------
def gostergeler(df):
    """trade_engine.ind ile aynı EMA20 ve ATR(14, Wilder)."""
    df = df.dropna(subset=['Close']).copy(); c = df.Close
    df['EMA20'] = c.ewm(span=20, adjust=False).mean()
    tr = pd.concat([df.High - df.Low, (df.High - c.shift()).abs(), (df.Low - c.shift()).abs()], axis=1).max(axis=1)
    df['ATR'] = tr.ewm(alpha=1 / 14, adjust=False).mean()
    return df


def yol(k, dd, n=60, tk=1.5):
    """Motor ABD portfoy_mtm.yol (sürüm 3) ile aynı çıkış, h1sat=False, acilis=True:
    sinyalin ertesi günü açılıştan giriş; stop; 2. hedefte EMA20 üstündeyse izleyen stop (max(stop, t1, kapanış−2ATR)) ve +n gün;
    süre sonunda kârdaysa stop girişe çekilip bir kez +n gün; veri biterse son kapanışla açık. Dönüş (giris_t, giris_f, cikis_t, cikis_f, acik) ya da None."""
    g = k['ref']; st = k['stop']; t1 = g + tk * (k['t1'] - g); t2 = g + tk * (k['t2'] - g)
    i0 = dd.index.searchsorted(pd.Timestamp(k['gun']), side='right')
    O, Hh, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values
    E20 = dd.EMA20.values; A = dd.ATR.values; ix = dd.index
    if i0 >= len(C):
        return None
    e = O[i0]
    if not (e > st) or e >= t1 or not np.isfinite(e):
        return None
    gt = ix[i0]; son = i0 + n; iz = False; uz = False; i = i0
    while i < min(son, len(C)):
        o, hh, lo, c = O[i], Hh[i], L[i], C[i]
        if o <= st and i != i0:
            return (gt, e, ix[i], o, False)
        if lo <= st:
            return (gt, e, ix[i], st, False)
        if not iz and hh >= t2:
            if c > E20[i]:
                iz = True; st = max(st, t1); son = max(son, i + 1 + n)
            else:
                return (gt, e, ix[i], t2, False)
        if iz:
            st = max(st, c - 2 * A[i])
        i += 1
        if i == son and i < len(C):
            cb = C[i - 1]
            if iz:
                return (gt, e, ix[i - 1], cb, False)
            if cb > g and not uz:
                uz = True; st = max(st, g); son = i + n; continue
            return (gt, e, ix[i - 1], cb, False)
    return (gt, e, ix[len(C) - 1], C[-1], True)


def tek_pozisyon(secim, ohlc, gunler, nakit_faiz=False, dtb3=None, pay=D('1'), risk=None):
    """secim: sec_ay çıktısı (gün sırasıyla), ohlc: {t: DataFrame}. Boştayken sıradaki sinyal alınır (özsermayenin `pay` kadarı),
    doluyken sinyal atlanır. risk verilirse (ör. D('0.02')) pozisyon = min(pay, risk / stop uzaklığı) × özsermaye (canlı kuraldaki gibi).
    Değerleme günlük kapanış. Dönüş: özsermaye serisi, işlem listesi, emir sayısı."""
    ind = {}; olaylar = []
    for k in secim.sort_values('gun').to_dict('records'):
        t = k['t']
        if t not in ohlc:
            continue
        if t not in ind:
            ind[t] = gostergeler(ohlc[t])
        r = yol(k, ind[t])
        if r:
            olaylar.append(dict(t=t, gun=pd.Timestamp(k['gun']), giris_t=r[0], giris_f=r[1], cikis_t=r[2], cikis_f=r[3], acik=r[4], stop=k['stop']))
    olaylar.sort(key=lambda x: (x['giris_t'], x['gun']))
    h = Hesap(SERMAYE); poz = None; j = 0; ozs = []; islemler = []
    for i, t in enumerate(gunler):
        if nakit_faiz and i > 0 and h.nakit > 0:
            h.nakit = para(h.nakit * (1 + dm(dtb3.loc[gunler[i - 1]]) / 100 * (t - gunler[i - 1]).days / 360))
        # açılışta çıkış (boşluk) ve gün içi çıkışlar bu gün: önce mevcut pozisyonun çıkışı
        if poz is not None and poz['cikis_t'] == t and not poz['acik']:
            once = h.nakit
            h.sat(poz['t'], h.adet[poz['t']], dm(poz['cikis_f']))
            islemler.append(dict(t=poz['t'], giris=str(poz['giris_t'].date()), cikis=str(t.date()), getiri=float((h.nakit - poz['maliyet']) / poz['maliyet']) if poz['maliyet'] > 0 else 0.0,
                                 nakit_once=float(once))); poz = None
        while j < len(olaylar) and olaylar[j]['giris_t'] < t:
            j += 1   # boşta değilken geçen sinyaller atlanır
        while poz is None and j < len(olaylar) and olaylar[j]['giris_t'] == t:
            o = olaylar[j]; j += 1
            if o['cikis_t'] < t:
                continue
            once = h.nakit
            oran = pay
            if risk is not None:
                rp = (dm(o['giris_f']) - dm(o['stop'])) / dm(o['giris_f'])
                if rp <= 0:
                    continue
                oran = min(pay, risk / rp)
            tutar = (h.deger({}) * oran - UCRET_SABIT) / (1 + UCRET_ORAN)
            if h.al(o['t'], tutar, dm(o['giris_f'])):
                poz = dict(o, maliyet=once)
                if o['cikis_t'] == t and not o['acik']:       # aynı gün stop/hedef
                    h.sat(o['t'], h.adet[o['t']], dm(o['cikis_f']))
                    islemler.append(dict(t=o['t'], giris=str(t.date()), cikis=str(t.date()), getiri=float((h.nakit - once) / once), nakit_once=float(once))); poz = None
        while j < len(olaylar) and olaylar[j]['giris_t'] == t:
            j += 1
        f = {}
        if poz is not None:
            c = ohlc[poz['t']].Close
            f[poz['t']] = dm(c.loc[:t].iloc[-1])
        ozs.append(h.deger(f))
    return dict(ozs=pd.Series([float(x) for x in ozs], index=gunler), ozs_d=pd.Series(ozs, index=gunler, dtype=object), islemler=islemler, emir=h.emir, ucret=float(h.ucret), mdd=None)



def sec_ay(Y, ara=3, key='hk', N=1):
    """Motor ABD portfoy_mtm.sec_ay ile aynı: kapali günler hariç, her tarama gününde hacim katına göre 1. hisse, en az 3 işlem günü arayla."""
    Y = Y[Y.dur != 'kapali'].sort_values(['gun', key], ascending=[True, False]).drop_duplicates(['t', 'gun'])
    Y = Y[Y.groupby('gun').cumcount() < N]; sec = []; son = -99
    for g, gg in Y.groupby('tp'):
        if g - son >= ara:
            sec += list(gg.index); son = g
    return Y.loc[sec]


def spy_adaylari(V):
    out = {}
    for k, h in stratejiler(V).items():
        dy = k.startswith('60/40'); bas = 2003 if dy else 1994
        y1 = yillik_olcu(V, h, range(2010, 2026), dengele_yillik=dy)
        y2 = yillik_olcu(V, h, range(bas, 2026), dengele_yillik=dy)
        r = dict(chatgpt_olcusu_2010_2025={x: y1[x] for x in ('medyan', 'ortalama', 'en_kotu_dd', 'zarar_yili', 'emir_ort', 'en_kotu_yil')},
                 chatgpt_olcusu_uzun=dict({x: y2[x] for x in ('medyan', 'ortalama', 'en_kotu_dd', 'zarar_yili', 'emir_ort', 'en_kotu_yil')}, baslangic=bas),
                 yillar_2010_2025=y1['yillar'])
        for nf in (False, True):
            o = calistir(V, h, f'{bas}-01-01', '2026-12-31', nakit_faiz=nf, dengele_yillik=dy)
            r['surekli_bono' if nf else 'surekli'] = dict(surekli_olcu(o), emir=o['emir'], ucret=round(o['ucret'], 2),
                                                          ilk_yari=surekli_olcu(o, f'{bas}-01-01', '2009-12-31'), ikinci_yari=surekli_olcu(o, '2010-01-01', '2026-12-31'))
            if nf:
                r['on_yillar_bono'] = {f'{a}-{a + 9}': surekli_olcu(o, f'{max(a, bas)}-01-01', f'{a + 9}-12-31')['yillik']
                                       for a in (1990, 2000, 2010, 2020) if a + 9 >= bas}
        out[k] = r
    return out


def odak_adaylari(V, havuz_klasor, ohlc):
    """2 aylık odaklı kuralın tek pozisyonlu hâli, 3 tarama fazı (canli_havuz.csv.gz, _f1, _f2; Motor ABD dalı engine/sinama_abd/)."""
    gun = V['spy'].loc['1994-01-01':].index; out = {}
    for fz, ad in enumerate(['canli_havuz.csv.gz', 'canli_havuz_f1.csv.gz', 'canli_havuz_f2.csv.gz']):
        fn = os.path.join(havuz_klasor, ad)
        if not os.path.exists(fn):
            continue
        sec = sec_ay(pd.read_csv(fn))
        for ad2, kw in (('tüm para', {}), ('risk %2', {'risk': D('0.02')}), ('risk %5', {'risk': D('0.05')})):
            o = tek_pozisyon(sec, ohlc, gun, nakit_faiz=True, dtb3=V['dtb3'], **kw)
            out[f'{ad2} · faz {fz}'] = dict(surekli_olcu(o), islem=len(o['islemler']), emir=o['emir'], ucret=round(o['ucret'], 2),
                                            ilk_yari=surekli_olcu(o, '1994', '2009'), ikinci_yari=surekli_olcu(o, '2010', '2026'))
    return out


if __name__ == '__main__':
    V = veri_oku()
    sonuc = dict(tarih=str(pd.Timestamp.today().date()), veri_son=str(V['spy'].index[-1].date()), varsayimlar=__doc__.split('Varsayımlar (hepsi açık):')[1].strip(),
                 spy=spy_adaylari(V))
    havuz = os.environ.get('ODAK_HAVUZ'); fiyat = os.environ.get('ODAK_FIYAT_PKL')   # isteğe bağlı: Motor ABD havuzları + indirilmiş OHLC
    if havuz and fiyat and os.path.exists(fiyat):
        import pickle
        with open(fiyat, 'rb') as fh:
            sonuc['odak_tek_pozisyon'] = odak_adaylari(V, havuz, pickle.load(fh))
        sonuc['odak_not'] = ('Havuz: Motor ABD dalı engine/sinama_abd/canli_havuz*.csv.gz; fiyatlar Yahoo auto_adjust. Bugünkü hisse evreni: '
                             'batan şirketler yok (hayatta kalma yanlılığı), sonuçlar iyimser.')
    with open(os.path.join(BURA, 'sonuc_500.json'), 'w', encoding='utf-8') as fh:
        json.dump(sonuc, fh, ensure_ascii=False, indent=1, default=float)
    for k, r in sonuc['spy'].items():
        a, b = r['chatgpt_olcusu_2010_2025'], r['surekli_bono']
        print(f"{k:28s} 2010-25 medyan {a['medyan']:7.2f} dd {a['en_kotu_dd']:6.1f} zarar {a['zarar_yili']:2d} | sürekli {b['yillik']:5.2f}%/yıl dd {b['en_buyuk_dusus']:6.1f} emir {b['emir']}")
