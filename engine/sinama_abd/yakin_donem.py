"""Motor-ABD sınaması 43 (erdem 22 Ara: "30 yıl öncesi aynı değil, makul bir aralıkta test"): elenen ve sınırda kalan adaylar, YAKIN DÖNEM ana ölçüyle.
Yalnız rapor; kurala hiçbir şey bağlanmaz.

Pencereler sonuçtan ÖNCE seçildi (erdem "aralığı mantıklı seç"): ANA 2010-01-01 → son. Gerekçe piyasa yapısı: 2008 krizi sonrası düzen (sıfıra yakın faiz
ve QE dönemleri, endeks fonu/ETF payının büyümesi, yüksek frekanslı işlem ve 2007 Reg NMS sonrası piyasa yapısı, opsiyon hacminin patlaması) 2010'dan beri sürüyor;
2009'un kriz dibinden sıçraması dışarıda kalsın diye 2010 başı. İçinde sert düşüşler (2011, 2018 sonu, 2020 Mart −%34, 2022 ayı) ve yatay dönem (2015-16) var;
2 aylıkta ~17 yılda yüzlerce işlem (anlamlılık için yeter). YAKIN 2017-01-01 → son: komisyonsuz işlem (2019), bireysel/opsiyon akışı, 2020 sonrası faiz döngüsü;
ana ölçü değil, duyarlılık (işlem sayısı az). ESKİ 1996-2009 yalnız "çöküyor mu" kontrolü. Rakamlar aynı portföy eğrisinin pencereye kesilmiş hali (portfoy_mtm.ist: pencere başında 1'e eşitlenir).
Evrenler: U0 = bizim canlı havuz (canli_havuz.csv.gz, sabit fiyat kopyası, bugünkü 574 hisse; canli_havuz 23 Eyl 2026'da biter);
          U2 = o günkü S&P 500 üyeleri, fiyatlı aralıklar (Sınama 42: sp500_fiyat_durum.csv.gz; kurulum ve ek sinyal günü üye olmalı) = batan şirketli yarı evren.
Canlı kurallar (portfoy_mtm, açılış girişi, %0,2 maliyet, boşta bono): 2 haftalık her taramada ilk 3, 10 g, H1'de yarı satış, %1 risk; 2 aylık 3 günde bir 1.,
60 g, hedef x1,5, %2 risk (SPY 200 altı & 50 üstü %1), SPY 200 ve 50 altı AL yok.

Adaylar (tanımlar o sınamanın kodundan):
 2 aylık:
  A1 VIX > 30 iken dipten kurulum, ek (Sınama 40, kacan2_sinama.hisse/kurulum)
  A2 yükselişin başladığı seviyeyi geri alma (200 g altı), ek ("Video ve grafiklerden gösterge çıkar" kolu, issue #26, gosterge_foto/kurulum.py roundtrip, 40199778)
  A3 akran SIC sektörü üst yarı, yalnız (Sınama 41) · A4 akran üst üçte bir, yalnız (Sınama 41)
  A5 negatif RSI uyumsuzluğu varsa AL yok (Sınama 36) · A6 pozitif RSI uyumsuzluğu öne (Sınama 36; rsi_uyum_sinama.tespit, sağ 2 mum)
  A7 VAH kırılımı öne (Sınama 38, hacim_profil_sinama.ozellik)
  A8 trende karşı (G↓ H↓ A↓) AL yok (Sınama 31, mtf_ek tanımı, yalnız tamamlanmış hafta/ay mumu)
  A9 K1 zirveye yakınlık sırası (kapanış / 252 g en yüksek kapanış; literatür) · A10 K2 göreli hacim sırası (hacim / önceki 50 g ort.; literatür)
  A11 52 h zirvesinden −%50+ öne (Sınama 40 göstergesi) · A12 son 20 g −%10+ öne (Sınama 39 adayı) · A13 son 20 g rekor hacim öne (issue #26 L1)
  A14 K4b SPY 20 g oynaklığı 1 yıllık ortalamasının üstündeyken yarım risk (literatür adayı)
 2 haftalık:
  B1 çıkış 20 g × hedef 2 (Sınama 32-35) · B2 pozitif RSI uyumsuzluğu öne · B3 K2 göreli hacim sırası · B4 K1 zirveye yakınlık sırası
  B5 son 20 g −%10+ öne · B6 akran sektör üst yarı, yalnız · B7 son 20 g rekor hacim öne
 Kendi adaylarım (sonuç görmeden, ayrı raporlanır):
  L1/L2 (2a), L3/L4 (2h) likidite alt sınırı (erdem 22 Ara "hacimsiz hisseler"): kurulum günü 20 g ortalama işlem tutarı (kapanış × hacim, düzeltilmiş fiyat) ≥ 10 / 25 milyon $
  (eşikler sonuçtan önce; nominal dolar, eski yıllarda daha çok eler).
  O1 2a göreli güç: hisse 126 g getirisi SPY'den yüksekse yalnız · O2 2a her taramada ilk 2 hisse, yarım risk (çeşitlendirme)
  O3 2a ATR% kendi taramasının üst yarısındaysa öne (yakın dönemde oynak hisse ödülü var mı) · O4 2h ilk 3 yerine ilk 5, risk 3/5 (aynı toplam risk)
Plasebo (10 tekrar): süzgeç/öne → aynı ayda aynı sayıda rastgele kurulum bayraklanır; sıra anahtarı → rastgele anahtar; ek → aynı ay, aynı sayıda bayraksız koşullu
gün; K4b → aynı sayıda gün 20 günlük bloklarla. B1/O2/O4 yapı değişikliği, plasebo yok (yalnız t).
Anlamlılık: aylık getiri farkı (aday − taban) Newey-West t, gecikme 3, pencere içinde.
Önerilen ölçüt (raporlanır, karar değil): ANA'da tabandan iyi, t ≥ 1,64, 10 plasebodan en az 9'undan iyi, düşüş ≤ taban + 5 puan; YAKIN'da da tabandan iyi;
ESKİ'de tabanın 3 puandan fazla altında değil. Hepsi → "geçti"; ANA'da taban ve ≥ 8 plasebodan iyi ama gerisi eksik → "sınırda"; değilse "geçmedi".
Çıktı: sonuc_yakin_donem.json."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import hacim_profil_sinama as HP
import sp500_yarim as SY
import kacan2_sinama as K2
import trade_engine as TE
import ts_formasyon as F0
from sp500_vix import uye_maskesi
from tarihsel_sinama import veri

PEN = {'ANA_2010_2026': ('2010-01-01', '2026-12-31'), 'YAKIN_2017_2026': ('2017-01-01', '2026-12-31'), 'ESKI_1996_2009': ('1996-01-01', '2009-12-31')}
ONY = ((1996, 1999), (2000, 2009), (2010, 2019), (2020, 2026))
NPL = 10
CKS3 = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True), '20_2.0_1_1': (20, 2.0, True, True)}
SUT = ['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']


def roundtrip(C, s200):
    """issue #26 (gosterge_foto/kurulum.py, 40199778) ile aynı: 2,5 katına çıkmış yükselişin başladığı B seviyesinin (yalnız geçmiş veriyle) yeniden ilk kez aşılması."""
    n = len(C); out = np.zeros(n, bool)
    for j in np.flatnonzero((C < s200) & (np.r_[False, C[1:] > C[:-1]])):
        a = max(0, j - 504); p = a + int(np.argmax(C[a:j + 1]))
        if j - p < 40 or C[p] < C[j] * 1.2: continue
        q = np.flatnonzero(C[max(0, p - 504):p] <= C[p] / 2.5)
        if not len(q): continue
        s = max(0, p - 504) + int(q[-1]); B = C[max(0, s - 60):s + 1].max()
        out[j] = C[j] > B and C[j - 1] <= B and C[max(p, j - 40):j].min() < B
    return out


def ozel(a):
    """Bir hisse: (1) kurulum günlerinde aday bayrakları, (2) A2 için 200 g altı + evren günleri (rt bayraklı)."""
    t, d, spy, gun_set = a
    try:
        dd = TE.ind(d); A = F0.diziler(d); H, L, C, V, at, R = A['H'], A['L'], A['C'], A['V'], A['ATR'], A['RSI']; n = len(C); ix = d.index
        Cs, Vs = pd.Series(C, index=ix), pd.Series(V, index=ix)
        mx252 = Cs.rolling(252, min_periods=120).max().to_numpy(); vma50 = Vs.rolling(50).mean().shift(1).to_numpy()
        rek = ((Vs > Vs.shift(1).rolling(252, min_periods=200).max()) & (Vs > 0)).rolling(20, min_periods=1).max().to_numpy() > 0
        s50 = Cs.rolling(50).mean(); gd = ((Cs < s50) & (s50 < s50.shift(10))).to_numpy()
        w = d.Close.resample('W-FRI').last().dropna(); wm = w.rolling(40).mean(); wd = ((w < wm) & (wm < wm.shift(4))).reindex(ix, method='ffill').fillna(False).to_numpy()
        m = d.Close.resample('ME').last().dropna(); md = (m < m.rolling(10).mean()).reindex(ix, method='ffill').fillna(False).to_numpy()
        dv20 = (Cs * Vs).rolling(20).mean().to_numpy(); r126 = Cs.pct_change(126).to_numpy(); PL2 = RU.piv(L, 2, 2, False); PH2 = RU.piv(H, 2, 2, True)
        F = []
        for j in np.flatnonzero(ix.isin(list(gun_set))):
            if j < 260: continue
            hp = HP.ozellik(H, L, C, V, at, j)
            F.append(dict(t=t, gun=ix[j], z52=float(C[j] / mx252[j]) if mx252[j] > 0 else np.nan, gh50=float(V[j] / vma50[j]) if vma50[j] and vma50[j] > 0 else np.nan,
                          atrp=float(at[j] / C[j] * 100) if C[j] > 0 else np.nan, son20=float(C[j] / C[j - 20] - 1), rek20=bool(rek[j]), trend_karsi=bool(gd[j] and wd[j] and md[j]),
                          rsi_poz=bool(RU.tespit(j, PL2, L, R, C, RU.GERI_G, 2, 'poz')), rsi_neg=bool(RU.tespit(j, PH2, H, R, C, RU.GERI_G, 2, 'neg')),
                          vah=bool(hp['vah_kir']) if hp else False, r126=float(r126[j]), dv20=float(dv20[j])))
        s200 = Cs.rolling(200).mean().to_numpy(); rt = roundtrip(C, s200)
        x = pd.concat([d.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
        beta = (x.h.rolling(252, min_periods=120).cov(x.m) / x.m.rolling(252, min_periods=120).var()).reindex(ix).to_numpy(); atrp = dd.ATR.reindex(ix).to_numpy() / C * 100
        hk = (Vs / Vs.rolling(20).mean().shift(1)).to_numpy(); ev = (atrp >= 2) & ((beta >= 1) | (atrp >= 3.5))
        jj = np.flatnonzero((C < s200) & ev & (np.arange(n) >= 300) & (np.arange(n) < n - 1) & (ix >= SY.BAS))
        Z = pd.DataFrame(dict(t=t, gun=ix[jj], j=jj, hk=np.nan_to_num(hk[jj]), rt=rt[jj]))
        return pd.DataFrame(F), Z
    except Exception as ex:
        print('ozel hata', t, type(ex).__name__, ex, flush=True); return pd.DataFrame(), pd.DataFrame()


def sektor(T, P126, uye=None):
    """Sınama 41 tanımı: SIC 2 hane grubu (≥5 hisse, yoksa 1 hane), grup 126 g ortalama getirisi, günlük gruplar arası yüzdelik sıra. uye: o gün üye maskesi."""
    sic = G0['sic']; grp = {t: (f'{sic[t] // 100:02d}' if t in sic else None) for t in T}
    say = pd.Series([g for g in grp.values() if g]).value_counts(); grp = {t: (g if g and say.get(g, 0) >= 5 else (g[0] if g else None)) for t, g in grp.items()}
    X = P126[T] if uye is None else P126[T].where(uye[T])
    gl = sorted(set(v for v in grp.values() if v)); GM = pd.DataFrame({g: X[[t for t in T if grp.get(t) == g]].mean(axis=1) for g in gl}); GR = GM.rank(axis=1, pct=True)
    return grp, GR, GM


G0 = {}; U = {}


def secim(L_, Y, key='hk', N=None):
    if L_ == '2h': return PM.sec_hafta(Y, N=N or 3, key=key)
    return PM.sec_ay(Y, key=key, N=N or 1)


def risk_f(L_, yarim=False, carp=1.0):
    def f(k):
        r = 0.01 if L_ == '2h' else (0.02 if k['dur'] == 'normal' else 0.01)
        if yarim and k.get('yv', False): r *= 0.5
        return r * carp
    return f


def plasebo_bayrak(Y, f, seed):
    rng = np.random.default_rng(seed); ay = Y.gun.dt.to_period('M'); yeni = np.zeros(len(Y), bool)
    for m_, k in Y[Y[f]].groupby(ay[Y[f]]).size().items():
        ix = np.flatnonzero((ay == m_).to_numpy()); yeni[rng.choice(ix, size=min(k, len(ix)), replace=False)] = True
    return yeni


def ek_plasebo(E, f, seed):
    """E: ek havuzu; f bayrağıyla aynı ayda aynı sayıda bayraksız satır."""
    rng = np.random.default_rng(seed); ay = E.gun.dt.to_period('M'); m = E[f].to_numpy(); sec = []
    for mm, k in pd.Series(ay[m]).value_counts().items():
        ix = np.flatnonzero(((ay == mm) & ~m).to_numpy())
        if len(ix): sec += list(rng.choice(ix, size=min(k, len(ix)), replace=False))
    return E.iloc[sec]


def aday_tanim():
    """ad -> (liste, tür, parametre)."""
    return {
        'A1 VIX>30 dipten kurulum · ek': ('2a', 'ek', 'vix30'), 'A2 başlangıç seviyesini geri alma · ek': ('2a', 'ek', 'rt'),
        'A3 akran sektör üst yarı · yalnız': ('2a', 'suzgec_tut', 's1_yari'), 'A4 akran sektör üst üçte bir · yalnız': ('2a', 'suzgec_tut', 's1_ucte'),
        'A5 negatif RSI uyumsuzluğu · AL yok': ('2a', 'suzgec_at', 'rsi_neg'), 'A6 pozitif RSI uyumsuzluğu · öne': ('2a', 'one', 'rsi_poz'),
        'A7 VAH kırılımı · öne': ('2a', 'one', 'vah'), 'A8 trende karşı (G↓H↓A↓) · AL yok': ('2a', 'suzgec_at', 'trend_karsi'),
        'A9 K1 zirveye yakınlık · sıra': ('2a', 'anahtar', 'z52'), 'A10 K2 göreli hacim · sıra': ('2a', 'anahtar', 'gh50'),
        'A11 52h zirveden −%50+ · öne': ('2a', 'one', 'd52'), 'A12 son 20 g −%10+ · öne': ('2a', 'one', 'dus20'), 'A13 rekor hacim (20 g) · öne': ('2a', 'one', 'rek20'),
        'A14 K4b SPY oynaklığı yüksekken yarım risk': ('2a', 'risk', 'yv'),
        'B1 çıkış 20 g × hedef 2': ('2h', 'cikis', '20_2.0_1_1'), 'B2 pozitif RSI uyumsuzluğu · öne': ('2h', 'one', 'rsi_poz'),
        'B3 K2 göreli hacim · sıra': ('2h', 'anahtar', 'gh50'), 'B4 K1 zirveye yakınlık · sıra': ('2h', 'anahtar', 'z52'),
        'B5 son 20 g −%10+ · öne': ('2h', 'one', 'dus20'), 'B6 akran sektör üst yarı · yalnız': ('2h', 'suzgec_tut', 's1_yari'), 'B7 rekor hacim (20 g) · öne': ('2h', 'one', 'rek20'),
        'L1 likidite: 20 g ort. işlem tutarı ≥ 10 milyon $ · yalnız': ('2a', 'suzgec_tut', 'dv10'), 'L2 likidite: ≥ 25 milyon $ · yalnız': ('2a', 'suzgec_tut', 'dv25'),
        'L3 likidite ≥ 10 milyon $ · yalnız': ('2h', 'suzgec_tut', 'dv10'), 'L4 likidite ≥ 25 milyon $ · yalnız': ('2h', 'suzgec_tut', 'dv25'),
        'O1 göreli güç (126 g, SPY üstü) · yalnız [kendi]': ('2a', 'suzgec_tut', 'rs_ust'), 'O2 ilk 2 hisse, yarım risk [kendi]': ('2a', 'n2', None),
        'O3 ATR% taramanın üst yarısı · öne [kendi]': ('2a', 'one', 'atr_ust'), 'O4 ilk 5 hisse, risk 3/5 [kendi]': ('2h', 'n5', None),
    }


def kos(a):
    u, ad, rep = a; g = U[u]; H = g['H']
    if ad == 'taban':
        out = {}
        for L_ in ('2h', '2a'): out[L_] = calis(g, L_, secim(L_, H[SUT + ['yv']]), K2.LKEY[L_], risk_f(L_))
        return u, ad, rep, out
    L_, tur, p = aday_tanim()[ad]; Y = H; key = 'hk'; N = None; ok = K2.LKEY[L_]; rf = risk_f(L_)
    if tur in ('suzgec_tut', 'suzgec_at', 'one'):
        f = Y[p].to_numpy() if rep < 0 else plasebo_bayrak(Y, p, 1000 * rep + 7)
        if tur == 'suzgec_tut': Y = Y[f]
        elif tur == 'suzgec_at': Y = Y[~f]
        else: Y = Y.assign(k2=Y.hk + 1e6 * f); key = 'k2'
    elif tur == 'anahtar':
        Y = Y.assign(k2=Y[p].fillna(-1e9) if rep < 0 else np.random.default_rng(1000 * rep + 11).random(len(Y))); key = 'k2'
    elif tur == 'ek':
        E = g['E'][p]; X = E[E[p]] if rep < 0 else ek_plasebo(E, p, 1000 * rep + 13)
        Y = pd.concat([Y[SUT + ['yv']], X[SUT].assign(yv=False)], ignore_index=True)
    elif tur == 'risk':
        if rep >= 0:
            rng = np.random.default_rng(1000 * rep + 17); gun = G0['gunler']; hedef = int(G0['yv'].sum()); pen = np.zeros(len(gun), bool)
            while pen.sum() < hedef: i = rng.integers(0, len(gun)); pen[i:i + 20] = True
            Y = Y.assign(yv=Y.gun.isin(set(gun[pen])))
        rf = risk_f(L_, yarim=True)
    elif tur == 'cikis': ok = p
    elif tur == 'n2': N = 2; rf = risk_f(L_, carp=0.5)
    elif tur == 'n5': N = 5; rf = risk_f(L_, carp=0.6)
    S = secim(L_, Y[[c for c in Y.columns if c in SUT + ['yv', 'k2']]], key=key, N=N)
    return u, ad, rep, {L_: calis(g, L_, S, ok, rf)}


def calis(g, L_, S, ok, rf):
    T_ = S.merge(g['OK'][g['OK'].sec == ok].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    try:
        cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], 0.002, True, G0['irx'], G0['gunler'])
        return dict(cv=cv, islem=[(p['t'], pd.Timestamp(p['giris_t'])) for p in df_], atl=int(atl))
    except Exception as ex:
        return dict(hata=f'{type(ex).__name__}: {ex}')


def olc(r, b, pl):
    if 'hata' in r: return dict(hata=r['hata'])
    o = {}; bs = set(b['islem'])
    for k, (a, z) in PEN.items():
        c, dd_ = PM.ist(r['cv'], a, z); cb, ddb = PM.ist(b['cv'], a, z)
        m = pd.concat([PM.aylik(r['cv'][(r['cv'].index >= a) & (r['cv'].index <= z)]), PM.aylik(b['cv'][(b['cv'].index >= a) & (b['cv'].index <= z)])], axis=1, sort=True).dropna()
        isl = [x for x in r['islem'] if a <= str(x[1].date()) <= z]
        pc = [x for x in (PM.ist(p['cv'], a, z)[0] for p in pl if 'cv' in p) if x is not None and np.isfinite(x)]   # yalnız sonlu getiriler (denetim #28 8285402170)
        o[k] = dict(cagr=c, dd=dd_, taban=[cb, ddb], fark=round(c - cb, 1), t=PM.nwt(m.iloc[:, 0] - m.iloc[:, 1]), islem=len(isl), degisen_islem=sum(x not in bs for x in isl),
                    plasebo=dict(n=len(pc), min=min(pc) if pc else None, medyan=float(np.median(pc)) if pc else None, max=max(pc) if pc else None,
                                 adaydan_iyi=int(sum(x >= c for x in pc)) if pc else None))
    o['on_yil'] = {f'{a}-{z}': [PM.ist(r['cv'], f'{a}-01-01', f'{z}-12-31')[0], PM.ist(b['cv'], f'{a}-01-01', f'{z}-12-31')[0]] for a, z in ONY}
    A, Y_, E_ = o['ANA_2010_2026'], o['YAKIN_2017_2026'], o['ESKI_1996_2009']; pa = A['plasebo']
    iyi_pl = pa['n'] == 0 or pa['adaydan_iyi'] <= (1 if pa['n'] >= 10 else 0); iyi_pl8 = pa['n'] == 0 or pa['adaydan_iyi'] <= 2
    tam = A['fark'] > 0 and (A['t'] or 0) >= 1.64 and iyi_pl and A['dd'] >= A['taban'][1] - 5 and Y_['fark'] > 0 and E_['fark'] >= -3
    o['karar'] = 'geçti' if tam else ('sınırda' if A['fark'] > 0 and iyi_pl8 else 'geçmedi')
    if len(pl) and pa['n'] < NPL: o['karar'] = 'eksik'      # plasebo istendi ama 10 sonlu sonuç yok; hiç istenmeyen türler (çıkış, n2, n5) eskisi gibi
    return o


if __name__ == '__main__':
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; G0['gunler'] = gunler; faz0 = set(gunler[0::3])
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); vix = hv['^VIX'].dropna()
    G0['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=gunler)
    v20 = sp_.pct_change().rolling(20).std(); yv = (v20 > v20.rolling(252).mean()).shift(1).fillna(False); G0['yv'] = yv.to_numpy()   # önceki günün bilgisi
    tpi = pd.Series(np.arange(len(gunler)), index=gunler); sp126 = sp_.pct_change(126)
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    Tp = sorted(DU[DU.fiyatli].t.unique()); D2 = SY.indir(Tp); Tp = [t for t in Tp if t in D2]
    T0 = [t for t in D0 if t != 'SPY']; print('Yahoo', len(Tp), 'sn', round(time.time() - t0), flush=True)
    G0['sic'] = PM.sic_al(sorted(set(T0) | set(Tp))); print('SIC', len(G0['sic']), flush=True)
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], pencere=PEN, plasebo=NPL, evren={}, sonuc={})
    with cf.ProcessPoolExecutor() as ex:
        H2 = pd.DataFrame([k for L_ in ex.map(SY.kurulumlar, [(t, D2[t], spy, faz0) for t in Tp], chunksize=2) for k in L_])
    print('U2 kurulum', len(H2), 'sn', round(time.time() - t0), flush=True)
    CH = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); CH = CH[CH.t.isin(D0.keys()) & (CH.gun >= SY.BAS)].reset_index(drop=True)
    H2['gun'] = pd.to_datetime(H2.gun); H2['dur'] = H2.gun.map(dur); H2['tp'] = H2.gun.map(tpi); H2['hk'] = H2.hk.fillna(0.0)
    H2 = H2[uye_maskesi(H2, DU)].reset_index(drop=True)
    # o gün üye maskesi (sektör sırası için)
    UY = pd.DataFrame(False, index=gunler, columns=Tp)
    for r in DU[DU.fiyatli & DU.t.isin(Tp)].itertuples(): UY.loc[(gunler >= r.bas) & ((gunler < r.bit) if r.bit == r.bit else True), r.t] = True
    for u, H, D, T in (('U0', CH, D0, T0), ('U2', H2, D2, Tp)):
        H = H.copy(); H['rid'] = np.arange(len(H)); H['yv'] = H.gun.map(yv).fillna(False).astype(bool)
        gs = H.groupby('t').gun.apply(set).to_dict()
        with cf.ProcessPoolExecutor() as ex:
            R_ = list(ex.map(ozel, [(t, D[t], spy, gs.get(t, set())) for t in T], chunksize=2))
            P = pd.concat([p for p, _ in ex.map(K2.hisse, [(t, D[t], spy, vix, faz0, pd.DataFrame()) for t in T], chunksize=2)], ignore_index=True)
        F = pd.concat([f for f, _ in R_ if len(f)], ignore_index=True); Zr = pd.concat([z for _, z in R_ if len(z)], ignore_index=True)
        H = H.merge(F, on=['t', 'gun'], how='left')
        P126 = pd.DataFrame({t: D[t].Close.pct_change(126) for t in T}).reindex(gunler)
        grp, GR, GM = sektor(T, P126, UY if u == 'U2' else None)
        s1 = np.array([GR[grp[t]].get(g, np.nan) if grp.get(t) else np.nan for t, g in zip(H.t, H.gun)])
        H['s1_yari'] = s1 >= 0.5; H['s1_ucte'] = s1 >= 2 / 3; H['d52'] = H.z52 <= 0.5; H['dus20'] = H.son20 <= -0.10
        H['dv10'] = H.dv20 >= 10e6; H['dv25'] = H.dv20 >= 25e6
        out['evren'][u + '_islem_tutari_milyon_dolar'] = {k: round(float(H[H.gun >= a].dv20.quantile(q)) / 1e6, 1) for k, a, q in (('2010+ %10', '2010-01-01', .1), ('2010+ %25', '2010-01-01', .25), ('2010+ ortanca', '2010-01-01', .5), ('2017+ %10', '2017-01-01', .1), ('2017+ ortanca', '2017-01-01', .5))}
        H['rs_ust'] = (H.r126 - H.gun.map(sp126)) > 0
        H['atr_ust'] = H.atrp >= H.groupby('gun').atrp.transform('median')
        for c in ('rsi_poz', 'rsi_neg', 'vah', 'trend_karsi', 'rek20', 's1_yari', 's1_ucte', 'd52', 'dus20', 'rs_ust', 'atr_ust', 'dv10', 'dv25'): H[c] = H[c].fillna(False).astype(bool)
        # ek havuzları
        P = P[P.gun >= SY.BAS].reset_index(drop=True); P['vix30'] = (P.vix > 30).fillna(False); P['hk'] = P.hkat.fillna(0.0)
        Zr = Zr.rename(columns={}).reset_index(drop=True)
        if u == 'U2': P = P[uye_maskesi(P, DU)].reset_index(drop=True); Zr = Zr[uye_maskesi(Zr, DU)].reset_index(drop=True)
        for E, kay, base in ((P, 'yeni:vix30', 10 ** 7), (Zr, 'yeni:rt', 2 * 10 ** 7)):
            E['rid'] = np.arange(len(E)) + base; E['dur'] = E.gun.map(dur); E['tp'] = E.gun.map(tpi); E['kaynak'] = kay
        Esec = {}
        for E, f in ((P, 'vix30'), (Zr, 'rt')):
            ids = [E[E[f]].rid.to_numpy()] + [ek_plasebo(E, f, 1000 * r + 13).rid.to_numpy() for r in range(NPL)]
            Esec[f] = E[E.rid.isin(np.concatenate(ids))].reset_index(drop=True)
        Pg = pd.concat([Esec['vix30'], Esec['rt']], ignore_index=True)
        with cf.ProcessPoolExecutor() as ex:
            oy = [r for L_ in ex.map(K2.kurulum, [(t, D[t], g_[['rid', 'gun', 'j']].to_dict('records')) for t, g_ in Pg.groupby('t')], chunksize=2) for r in L_]
            oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), CKS3) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        OLc = pd.DataFrame(oc); OLc = OLc[OLc.neden.isna()].drop(columns=['neden']) if 'neden' in OLc else OLc
        OLc = OLc.merge(H[['rid', 'stop']], on='rid'); OLy = pd.DataFrame(oy).drop(columns=['entry', 't1', 't2'], errors='ignore')
        OK = pd.concat([OLc, OLy], ignore_index=True)
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        # ek havuzu yeniden: plasebo seçimleri kos() içinde aynı tohumla tekrar üretilir → tam havuz gerekir
        U[u] = dict(H=H, E={'vix30': P, 'rt': Zr}, OK=OK, kapan={t: D[t].Close.to_dict() for t in T})
        bay = {c: int(H[c].sum()) for c in ('rsi_poz', 'rsi_neg', 'vah', 'trend_karsi', 'rek20', 's1_yari', 's1_ucte', 'd52', 'dus20', 'rs_ust', 'atr_ust', 'dv10', 'dv25')}
        out['evren'][u] = dict(kurulum=int(len(H)), hisse=int(H.t.nunique()), sic_dolu=round(float(np.isfinite(s1).mean()), 3), vix30=int(P.vix30.sum()), rt=int(Zr.rt.sum()), bayrak=bay)
        print(u, json.dumps(out['evren'][u], ensure_ascii=False), 'sn', round(time.time() - t0), flush=True)
    AD = aday_tanim(); is_ = []
    for u in U:
        is_.append((u, 'taban', -1))
        for ad, (L_, tur, p) in AD.items():
            is_.append((u, ad, -1))
            if tur not in ('cikis', 'n2', 'n5'): is_ += [(u, ad, r) for r in range(NPL)]
    print('portföy koşusu', len(is_), flush=True)
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: R = list(ex.map(kos, is_, chunksize=1))
    by = {(u, ad, rep): o for u, ad, rep, o in R}
    for u in U:
        b = by[(u, 'taban', -1)]; out['sonuc'][u] = {}
        for L_ in ('2h', '2a'):
            if 'cv' in b[L_]:
                out['sonuc'][u][f'{L_} · taban'] = {k: dict(zip(('cagr', 'dd'), PM.ist(b[L_]['cv'], a, z)), islem=sum(a <= str(x[1].date()) <= z for x in b[L_]['islem'])) for k, (a, z) in PEN.items()}
            else: out['sonuc'][u][f'{L_} · taban'] = b[L_]
        for ad, (L_, tur, p) in AD.items():
            r = by[(u, ad, -1)][L_]; pl = [by[(u, ad, k)][L_] for k in range(NPL) if (u, ad, k) in by]
            o = olc(r, b[L_], pl) if 'cv' in b[L_] else dict(hata='taban hesaplanamadı'); out['sonuc'][u][f'{L_} · {ad}'] = o
            if 'ANA_2010_2026' in o:
                A_, Y_, E_ = o['ANA_2010_2026'], o['YAKIN_2017_2026'], o['ESKI_1996_2009']
                print(u, L_, ad, '| ANA', A_['cagr'], A_['dd'], 'taban', A_['taban'], 't', A_['t'], 'pl', A_['plasebo']['min'], A_['plasebo']['max'], 'iyi', A_['plasebo']['adaydan_iyi'],
                      '| YAKIN', Y_['cagr'], Y_['taban'][0], 't', Y_['t'], '| ESKI', E_['cagr'], E_['taban'][0], '| işlem', A_['islem'], A_['degisen_islem'], '|', o['karar'], flush=True)
            else: print(u, L_, ad, o, flush=True)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_yakin_donem.json')); print('süre sn', round(time.time() - t0), flush=True)
