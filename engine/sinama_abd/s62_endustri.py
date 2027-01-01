"""Sınama 62: endüstri kümesi (erdem 1 Oca 14:38 "Evet"; aynı endüstriden birkaç hisse aynı günlerde güçlenirken gelen kırılım daha mı iyi). Yalnız ölçüm.
ÖN KAYIT: ONKAYIT_s62_endustri.md (sonuçtan önce). Kısaca:
- Endüstri SIC 3 hane (K3: 4 hane), akran = aynı endüstrinin öbür hisseleri (U2'de o gün S&P üyesi olanlar), güçlenme = 20 g kapanış zirvesi,
  pencere sinyal günü dahil son 5 seans.
- K1 ≥2 akran · öne / · yalnız; K2 ≥3 akran ve ≥%30 · öne; K3 SIC 4 hane ≥2 · öne; kendi: O1 252 g zirvesi kümesi · öne, O2 taze küme · öne.
- Karşılaştırma: R41 akran sektörü üst yarı · yalnız, R56 sektör ETF'i EMA50 altındaysa AL yok.
- Düzenek saglam_kapanis.py / esle_aday.py (canlıyla eşlenmiş 2 aylık taban, 3 başlangıç günü, 10 plasebo, kural 23 üç şartı). Kararlar ham değerle.
- Girdi sabit: fiyat kopyaları + gercek_fiyat.pkl (gerçek fiyat, ilk koşuda indirilir) + sic_genis.csv.gz + sektor_etf.csv.gz.
Kullanım: python s62_endustri.py U0|U2 [fazlar, örn. 0,1,2]. Çıktı sonuc_s62_endustri_<evren>[_f..].json."""
import os, sys, json, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import saglam_kapanis as SK          # yan etki: EA/YD kancalarını (kos, calis, olc, üç şart) kurar; aşağıda aday, hazırlık ve yazım değiştirilir
import esle_aday as EA
import yakin_donem as YD
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import canli_esle as CE
from sektor_sinama import sic_etf

ADAY = {
    'K1 küme: ≥2 akran 5 seansta 20 g zirvesi · öne': ('2a', 'one', 'k1'),
    'K1 küme · yalnız': ('2a', 'suzgec_tut', 'k1'),
    'K2 sıkı küme: ≥3 akran ve ≥%30 · öne': ('2a', 'one', 'k2'),
    'K3 dar endüstri (SIC 4 hane) ≥2 akran · öne': ('2a', 'one', 'k3'),
    'O1 252 g zirvesi kümesi ≥2 akran · öne [kendi]': ('2a', 'one', 'o1'),
    'O2 taze küme (t−20 akranların <%10) · öne [kendi]': ('2a', 'one', 'o2'),
    'R41 akran sektörü üst yarı · yalnız [karşılaştırma]': ('2a', 'suzgec_tut', 's1_yari'),
    'R56 sektör ETF EMA50 altında AL yok [karşılaştırma]': ('2a', 'suzgec_at', 'etf_alti'),
}
BAYRAK = ['k1', 'k2', 'k3', 'o1', 'o2', 's1_yari', 'etf_alti']
S2_ESIK = 0.60
U2_KOPYA = os.path.join(HERE, 'u2_fiyat_1989.pkl')
GERCEK_KOPYA = os.path.join(HERE, 'gercek_fiyat.pkl')
_V = {}


def aday_tanim(): return ADAY


# ---------- sabit girdi ----------
def _d0():
    if 'D0' not in _V:
        from tarihsel_sinama import veri
        _V['D0'] = veri()
    return _V['D0']


_indir = SY.indir
def indir_sabit(T):
    """U2 fiyatları: D0'da olanlar D0'dan, öbürleri u2_fiyat_1989.pkl'den (s61 ile aynı kopya). Kopyada olmayan indirilir ve sayısı yazılır."""
    D0 = _d0(); K = pd.read_pickle(U2_KOPYA) if os.path.exists(U2_KOPYA) else {}
    D = {t: (D0[t] if t in D0 else K[t]) for t in T if t in D0 or t in K}
    eks = [t for t in T if t not in D]
    print('U2 fiyat: D0', sum(t in D0 for t in T), 'kopya', sum(t in K and t not in D0 for t in T), 'kopyada yok (indirilecek)', len(eks), flush=True)
    if eks: D.update(_indir(eks))
    return D


_gercek = CE.gercek
def gercek_sabit(T, bas='1992-01-01'):
    """Gerçek (bölünmesiz) fiyat + 20 g tutar. gercek_fiyat.pkl varsa ondan; yoksa U0 ∪ U2 hisselerinin hepsi bir kez indirilip yazılır."""
    if os.path.exists(GERCEK_KOPYA):
        K = pd.read_pickle(GERCEK_KOPYA); R, B = K['R'], K['B']
        eks = [t for t in T if t not in R]
        print('gerçek fiyat kopyası:', len(R), 'hisse; bu evrende kopyada yok', len(eks), flush=True)
        if eks:
            r2, b2 = _gercek(eks, bas); R = {**R, **r2}; B = B + b2
        return {t: R[t] for t in T if t in R}, [b for b in B if b['t'] in set(T)]
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'))
    hep = sorted(set(T) | set(DU[DU.fiyatli].t) | {t for t in _d0() if t != 'SPY'})
    R, B = _gercek(hep, bas); pd.to_pickle(dict(R=R, B=B, bas=bas), GERCEK_KOPYA)
    print('gerçek fiyat indirildi ve kopyalandı:', len(R), 'hisse', flush=True)
    return {t: R[t] for t in T if t in R}, [b for b in B if b['t'] in set(T)]


_sic = PM.sic_al
def sic_sabit(tk):
    """SIC: sic_genis.csv.gz (dalda); eksikler SEC'ten (yalnız eksikler, sayısı yazılır)."""
    s = pd.read_csv(os.path.join(HERE, 'sic_genis.csv.gz')).dropna().astype({'sic': int}).set_index('t').sic.to_dict()
    eks = [t for t in tk if t not in s]
    print('SIC: dalda', sum(t in s for t in tk), 'eksik', len(eks), eks[:10], flush=True)
    if eks:
        try: s.update({t: v for t, v in _sic(eks).items()})
        except Exception as ex: print('SIC indirme hatası', type(ex).__name__, flush=True)
    return s


# ---------- küme ölçüleri ----------
def kume_bayrak(C, grp, uye=None, pencere=5, z=20, z52=252, esik_pay=0.30, taze_geri=20, taze_pay=0.10):
    """C: gün × hisse kapanış; grp: hisse -> grup (None = grupsuz); uye: gün × hisse bool (o gün evrende mi; None = verisi olan her hisse).
    Dönüş: sözlük ad -> gün × hisse tablo (akran sayıları ve payları). Hisse kendini saymaz. Yalnız o güne kadarki veri."""
    C = C.astype(float); onc = C.shift(1)
    tam20 = onc.rolling(z, min_periods=z).count() >= z; tam52 = onc.rolling(z52, min_periods=z52).count() >= z52
    g20 = (C > onc.rolling(z, min_periods=z).max()) & tam20
    g52 = (C > onc.rolling(z52, min_periods=z52).max()) & tam52
    gec = C.notna() & tam20
    if uye is not None: gec &= uye.reindex(index=C.index, columns=C.columns).fillna(False).astype(bool)
    e5 = g20.astype(float).rolling(pencere, min_periods=1).max().fillna(0).astype(bool) & gec
    e52 = g52.astype(float).rolling(pencere, min_periods=1).max().fillna(0).astype(bool) & gec
    out = {k: pd.DataFrame(np.nan, index=C.index, columns=C.columns) for k in ('ak', 'n', 'ak52', 'pay_geri')}
    gruplar = {}
    for t, g in grp.items():
        if g is not None and t in C.columns: gruplar.setdefault(g, []).append(t)
    for g, cols in gruplar.items():
        s_e = e5[cols].sum(axis=1); s_n = gec[cols].sum(axis=1); s_52 = e52[cols].sum(axis=1)
        for t in cols:
            out['ak'][t] = s_e - e5[t].astype(int); out['n'][t] = s_n - gec[t].astype(int); out['ak52'][t] = s_52 - e52[t].astype(int)
        nn = (out['n'][cols]).where(out['n'][cols] > 0)
        out['pay_geri'][cols] = (out['ak'][cols] / nn).shift(taze_geri)
    return out


def bayrak_al(H, K3, K4, T=None):
    """H satırlarına (t, gun) küme bayraklarını ekler."""
    ix = K3['ak'].index; cols = K3['ak'].columns
    gi = ix.get_indexer(pd.DatetimeIndex(H.gun)); ti = cols.get_indexer(H.t)
    ok = (gi >= 0) & (ti >= 0)
    def al(X):
        v = np.full(len(H), np.nan); v[ok] = X.to_numpy()[gi[ok], ti[ok]]; return v
    ak, n, ak52, pg = al(K3['ak']), al(K3['n']), al(K3['ak52']), al(K3['pay_geri']); ak4 = al(K4['ak'])
    H = H.copy()
    H['akran3'] = ak; H['akran3_n'] = n; H['akran4'] = ak4; H['akran52'] = ak52; H['pay_geri'] = pg
    with np.errstate(invalid='ignore', divide='ignore'): pay = np.where(n > 0, ak / n, np.nan)
    H['akran3_pay'] = pay
    H['k1'] = ak >= 2; H['k2'] = (ak >= 3) & (pay >= 0.30); H['k3'] = ak4 >= 2; H['o1'] = ak52 >= 2
    H['o2'] = (ak >= 2) & (pg < 0.10)
    for c in ('k1', 'k2', 'k3', 'o1', 'o2'): H[c] = pd.Series(H[c]).fillna(False).astype(bool).to_numpy()
    return H


def etf_bayrak(H, sic, gunler):
    """R56: hissenin SPDR sektör ETF'i EMA50 altında (bilinmiyorsa False = serbest)."""
    E = pd.read_csv(os.path.join(HERE, 'sektor_etf.csv.gz'), parse_dates=['Date']).set_index('Date').reindex(gunler).ffill()
    alt = E < E.ewm(span=50, adjust=False, min_periods=50).mean()
    alt = alt & E.notna()
    et = [sic_etf(sic.get(t)) for t in H.t]
    gi = gunler.get_indexer(pd.DatetimeIndex(H.gun)); v = np.zeros(len(H), bool)
    for k, (e, g) in enumerate(zip(et, gi)):
        if e is not None and g >= 0 and e in alt.columns: v[k] = bool(alt[e].iloc[g])
    return v


def ileri60(a):
    t, d, gs = a; o = []
    ix = d.index; O = d.Open.to_numpy(); C = d.Close.to_numpy()
    for g in gs:
        i = ix.searchsorted(pd.Timestamp(g))
        if i < len(ix) and ix[i] == pd.Timestamp(g) and i + 60 < len(ix) and O[i + 1] > 0: o.append((t, g, C[i + 60] / O[i + 1] - 1))
    return o


def _ay_t(df, f, r='r60'):
    """Aynı ay içinde bayraklı − bayraksız ortalama farkı; aylar arası ortalama, t ve ay sayısı."""
    m = df.groupby([df.gun.dt.to_period('M'), f])[r].mean().unstack()
    if True not in m.columns or False not in m.columns: return dict(fark=None, t=None, ay=0)
    d = (m[True] - m[False]).dropna()
    if len(d) < 3: return dict(fark=None, t=None, ay=int(len(d)))
    return dict(fark=round(100 * float(d.mean()), 3), t=round(float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), 3), ay=int(len(d)))


def ileri_birlestir(X, F):
    """X'e (t, gün) başına tek ileri getiri ekler; F'de aynı (t, gün) iki kez varsa hata (çoktan-çoğa eşleşme yok)."""
    F = F.drop_duplicates(['t', 'gun'])
    return X.merge(F, on=['t', 'gun'], how='left', validate='many_to_one')


def ortusme(H, D):
    """2 aylık havuzda (formasyon yok, AL yok günleri hariç) bayrak oranları, benzerlik ve 60 seans ileri getiri farkları."""
    X = H[(H.kaynak != 'canlı:formasyon') & (H.dur != 'kapali')].copy()
    import concurrent.futures as cf
    gs = X.groupby('t').gun.apply(lambda g: sorted(set(g))).to_dict()     # (hisse, gün) başına bir kez
    with cf.ProcessPoolExecutor() as ex: R = [r for L_ in ex.map(ileri60, [(t, D[t], g) for t, g in gs.items() if t in D], chunksize=4) for r in L_]
    F = pd.DataFrame(R, columns=['t', 'gun', 'r60']); F['gun'] = pd.to_datetime(F.gun)
    X = ileri_birlestir(X, F); Y = X[X.r60.notna()]
    def phi(a, b):
        a = a.astype(float); b = b.astype(float)
        return round(float(np.corrcoef(a, b)[0, 1]), 3) if a.std() > 0 and b.std() > 0 else None
    def jac(a, b):
        u = int((a | b).sum()); return round(float((a & b).sum() / u), 3) if u else None
    o = dict(kurulum=int(len(X)), ileri60_olan=int(len(Y)), oran={f: round(float(X[f].mean()), 3) for f in BAYRAK},
             benzerlik={f'{a}~{b}': dict(phi=phi(X[a], X[b]), jaccard=jac(X[a], X[b])) for a in ('k1', 'k2', 'k3', 'o1', 'o2') for b in ('s1_yari', 'etf_alti')},
             ileri60={}, katman={})
    for ad, Z in (('tum', Y), ('ANA_2010_2026', Y[Y.gun >= '2010-01-01']), ('ESKI_1996_2009', Y[Y.gun < '2010-01-01'])):
        o['ileri60'][ad] = {f: _ay_t(Z, f) for f in BAYRAK}
    Z = Y[Y.gun >= '2010-01-01']
    for ref in ('s1_yari', 'etf_alti'):
        for v in (True, False):
            W = Z[Z[ref] == v]; o['katman'][f'ANA · {ref}={v}'] = {f: _ay_t(W, f) for f in ('k1', 'k2', 'o1', 'o2')} | dict(kurulum=int(len(W)))
    return o


def hazirla(u, faz, H, D, T, spy, vix, gunler, dur, tpi, yv, sp126, R, UY, DU):
    g, ev = SK._hz(u, faz, H, D, T, spy, vix, gunler, dur, tpi, yv, sp126, R, UY, DU)
    sic = YD.G0['sic']
    C = pd.DataFrame({t: D[t].Close for t in T}).reindex(gunler)
    g3 = {t: (int(sic[t]) // 10 if t in sic else None) for t in T}; g4 = {t: (int(sic[t]) if t in sic else None) for t in T}
    uye = UY if u == 'U2' else None
    K3 = kume_bayrak(C, g3, uye); K4 = kume_bayrak(C, g4, uye)
    Hh = bayrak_al(g['H'], K3, K4)
    Hh['etf_alti'] = etf_bayrak(Hh, sic, gunler)
    for c in BAYRAK: Hh[c] = Hh[c].fillna(False).astype(bool)
    g['H'] = Hh
    ev['kume'] = dict(sic_yok=int(sum(v is None for v in g3.values())), akran_olcu_yok=int(np.isnan(Hh.akran3.to_numpy(float)).sum()),
                      ornek=Hh[Hh.t.isin(['SNDK', 'WDC', 'STX'])].sort_values('gun').tail(6)[['t', 'gun', 'akran3', 'akran3_n', 'k1', 'k2']].astype(str).to_dict('records'))
    try: ev['ortusme'] = ortusme(Hh, D)
    except Exception as ex: ev['ortusme'] = dict(hata=f'{type(ex).__name__}: {ex}')
    print(u, 'faz', faz, 'küme', json.dumps(ev['kume'], ensure_ascii=False), flush=True)
    print(u, 'faz', faz, 'örtüşme', json.dumps(ev['ortusme'], ensure_ascii=False, default=str), flush=True)
    return g, ev


# ---------- üç şart (Ş2 eşiği %60) ve ham kararlar ----------
_uc = SK.uc_sart
def uc_sart(u, L_, r, ad):
    """Ş1 ve Ş3 bu başlangıç günü için; Ş2 burada karar vermez (gecti None): ön kayda göre üç günün ham payları ortalanır (birlesik_s62)."""
    o = _uc(u, L_, r, ad)
    if 'cv' in r:
        d, pay = s2_pay_ham(SK._ana(r['cv']))
        if isinstance(o.get('s2_45gun'), dict): o['s2_45gun'].update(donem=d, artida_ham=pay)
    s2 = o.get('s2_45gun')
    if isinstance(s2, dict):
        s2['esik'] = S2_ESIK; s2['gecti'] = None; s2['not'] = 'Ş2 kararı üç başlangıç gününün ham ortalamasıyla (birlesik_s62)'
    s13 = [o.get('s1_maliyet2x'), o.get('s3_kopya')]
    o['s1_s3_gecti'] = all(isinstance(v, dict) and v.get('gecti') is True for v in s13)
    o['ucu_gecti'] = None
    return o


NPL_GEREK = 10


def temel_karar(A, Y_, E_, taban_dd):
    """Ön kayıtlı temel ölçüt, ham değerlerle. A/Y_/E_: fark_ham, t (ham), dd, plasebo{n, adaydan_iyi}. 10 geçerli plasebo yoksa 'eksik'."""
    pa = A['plasebo']
    if (pa.get('n') or 0) < NPL_GEREK or pa.get('adaydan_iyi') is None or A.get('t') is None: return 'eksik'
    iyi_pl = pa['adaydan_iyi'] <= 1; iyi_pl8 = pa['adaydan_iyi'] <= 2
    tam = A['fark_ham'] > 0 and A['t'] >= 1.64 and iyi_pl and A['dd'] >= taban_dd - 5 and Y_['fark_ham'] > 0 and E_['fark_ham'] >= -3
    return 'geçti' if tam else ('sınırda' if A['fark_ham'] > 0 and iyi_pl8 else 'geçmedi')


_olc = SK.olc
def olc(r, b, pl):
    o = _olc(r, b, pl)
    if 'ANA_2010_2026' not in o: return o
    for k, (a, z) in YD.PEN.items():          # plasebo: yalnız sonlu getiriler sayılır
        pc = [PM.ist(p['cv'], a, z)[0] for p in pl if 'cv' in p]
        o[k]['plasebo'] = plasebo_ozet(pc, o[k]['cagr'])
    for k in YD.PEN: o[k]['fark_ham'] = o[k]['cagr'] - o[k]['taban'][0]
    A, Y_, E_ = o['ANA_2010_2026'], o['YAKIN_2017_2026'], o['ESKI_1996_2009']
    o['karar'] = temel_karar(A, Y_, E_, A['taban'][1])
    uc = o.get('uc_sart') or {}
    o['karar_uc_sartla'] = None        # üç gün birleşince (birlesik_s62)
    o['karar_s1_s3'] = o['karar'] if o['karar'] != 'geçti' else ('geçti' if uc.get('s1_s3_gecti') is True else 'geçmedi (Ş1/Ş3)')
    return o


def plasebo_ozet(pc, c):
    """Sonlu plasebo getirileri: n, min, medyan, max, adaydan_iyi (≥ aday). NaN/None sayılmaz."""
    f = [float(x) for x in pc if x is not None and np.isfinite(x)]
    return dict(n=len(f), gecersiz=len(pc) - len(f), min=min(f) if f else None, medyan=float(np.median(f)) if f else None,
                max=max(f) if f else None, adaydan_iyi=int(sum(x >= c for x in f)) if f else None)


def s2_pay_ham(c):
    """45 işlem günlük örtüşmeyen dönemler (saglam_kapanis.uc_sart ile aynı tanım): dönem sayısı ve artıda olanların ham payı."""
    ret = c.iloc[::45].pct_change().dropna()
    return int(len(ret)), (float((ret > 0).mean()) if len(ret) else None)


def birlesik_s62(fazlar):
    """fazlar: [faz sonucu (olc çıktısı) ×3]. Karar: üç günde temel 'geçti' ve Ş1, Ş3 her gün True, Ş2 ham 45 g paylarının ortalaması ≥ %60.
    Eksik gün/plasebo ya da Ş2 payı yoksa 'eksik'."""
    if len(fazlar) != 3 or any(not isinstance(f, dict) or 'karar' not in f for f in fazlar): return dict(karar='eksik', neden='üç gün yok')
    kar = [f['karar'] for f in fazlar]
    paylar = [((f.get('uc_sart') or {}).get('s2_45gun') or {}).get('artida_ham') for f in fazlar]      # ham pay (yuvarlanmış 'artida' değil)
    s13 = [(f.get('uc_sart') or {}).get('s1_s3_gecti') is True for f in fazlar]
    o = dict(temel=kar, s1_s3=s13, s2_paylar=paylar)
    if 'eksik' in kar or any(p is None for p in paylar): o['karar'] = 'eksik'; return o
    o['s2_ortalama'] = sum(paylar) / 3; o['s2_gecti'] = o['s2_ortalama'] >= S2_ESIK
    o['karar'] = 'geçti' if all(k == 'geçti' for k in kar) and all(s13) and o['s2_gecti'] else 'geçmedi'
    return o


def nwt_ham(x, lag=3):
    """PM.nwt ile aynı, yuvarlamasız (karar ham t ile)."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    if n < 2: return None
    e = x - x.mean(); v = (e @ e) / n
    for k in range(1, lag + 1): v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return float(x.mean() / np.sqrt(v / n)) if v > 0 else None


def ist_ham(cv, a=None, b=None):
    """PM.ist ile aynı, yuvarlamasız (kararlar ham değerle)."""
    if a: cv = cv[(cv.index >= a) & (cv.index <= b)]; cv = cv / cv.iloc[0]
    y = (cv.index[-1] - cv.index[0]).days / 365.25
    return [100 * (float(cv.iloc[-1]) ** (1 / y) - 1), 100 * float((cv / cv.cummax() - 1).min())]


def yaz_json(out, yol):
    if 'sonuc_esle_aday_' in yol: out = dict(out, aciklama=__doc__.split('\n')[0], on_kayit='ONKAYIT_s62_endustri.md')
    return SK._yaz(out, yol.replace('sonuc_esle_aday_', 'sonuc_s62_endustri_'))


def kur():
    EA.aday_tanim = aday_tanim; YD.aday_tanim = aday_tanim; SK.aday_tanim = aday_tanim
    EA.hazirla = hazirla; SK.uc_sart = uc_sart; YD.olc = olc
    RU.yaz_json = yaz_json; EA.RU.yaz_json = yaz_json
    SY.indir = indir_sabit; CE.gercek = gercek_sabit; PM.sic_al = sic_sabit; PM.ist = ist_ham; PM.nwt = nwt_ham


if __name__ == '__main__':
    kur()
    u = sys.argv[1] if len(sys.argv) > 1 else 'U0'
    fz = tuple(int(x) for x in sys.argv[2].split(',')) if len(sys.argv) > 2 else EA.FAZLAR
    EA.main(u, fz)
