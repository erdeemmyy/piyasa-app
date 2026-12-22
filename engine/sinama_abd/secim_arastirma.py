"""Motor-ABD sınaması 46, 1. tur: HİSSE SEÇİMİ araştırması (erdem 22 Ara "Artık iyileştir hisse seçimini düzgün yap"; Genel Müdür talimatı). Yalnız rapor; kurala bağlanmaz.
ÖN KAYIT (sonuçtan önce yazıldı; değişiklik olursa ayrı yazılır):
Soru: tarafsız hisse gruplarında hangi seçim/sıralama "aynı hisseleri eşit tut" (EŞİT) ve SPY'yi geçiyor? Denetimin tespiti: bizim havuzdaki getiri kuraldan değil havuzdan
(bugünün kazananları) geliyor. Bu yüzden bizim havuz (U0) yalnız bilgi için; karar U2 ve U3b'den.
Gruplar: U2 = o günkü S&P 500 üyeleri (sp500_fiyat_durum.csv.gz fiyatlı aralıklar; batan şirketler dahil). U3b = ayarda ve denetimde HİÇ bakılmamış hisseler: cik_all.json'daki
  ≤4 harfli semboller, bizim liste (WL+SCAN) ve S&P kümesi dışı, 20261222 tohumuyla karıştırılmış listenin 2400-4799. sırası (denetimin u3'ü ilk 2400'den), ≥700 mum ve
  20 g ort. işlem tutarı en az bir kez ≥ 20 milyon $, ilk 550. (Bugün SEC'e dosyalayan şirketler: hayatta kalma yanlılığı U2'den fazla; sınırı raporda.)
Uygun hisse (her gün, her grupta aynı): o gün grupta, ≥260 mum, GERÇEK kapanış ≥ 5 $ ve 20 g ort. işlem tutarı ≥ 20 milyon $ (canlı run_an süzgeci; bölünme geri kurulur, canli_esle.gercek).
Adaylar (fiyat düzeyi hiçbir adayda seçim ölçüsü değildir; deneme sayısı = aşağıdaki 12 tanım × 2 liste):
  MOM12_1  12-1 ay momentum (C[d-21]/C[d-252]−1; Jegadeesh-Titman 1993, Asness-Moskowitz-Pedersen 2013)
  MOM6_1   6-1 ay momentum (C[d-21]/C[d-126]−1)
  Y52      52 hafta zirvesine yakınlık (C / 252 g en yüksek kapanış; George-Hwang 2004)
  COMBO    MOM12_1 ve Y52 günlük yüzdelik sıralarının ortalaması
  LOWVOL   düşük oynaklık (−60 g günlük getiri std; Ang vd. 2006, Blitz-van Vliet 2007)
  REV1M    1 ay geri dönüş (−son 21 g getiri; Jegadeesh 1990, Lehmann 1990)
  EAR      bilanço tepkisi: SEC 8-K madde 2.02 dosyalama günü i için C[i+1]/C[i−1]−1; i+2 … i+21. günler arasında seçilebilir, en yüksek tepki önde (Brandt vd. 2008; PEAD Bernard-Thomas 1989)
  EBRK     bilanço sonrası kırılım: EAR > 0 ve kapanış önceki 60 günün en yüksek kapanışının üstünde (aynı pencere), en yüksek EAR önde
  LIQ      en yüksek 20 g işlem tutarı (kontrol; üstünlük beklenmiyor)
  CANLI    canlı kurulumlar (sp500_yarim.kurulumlar; 2 aylıkta formasyon yok), hacim katı sırası (yalnız U2; U3b kurulumları ayrı koşuda)
  CANLI_MOM / CANLI_Y52  aynı canlı kurulumlar, sıra anahtarı MOM12_1 / Y52 (kurulumlar arasında seçim)
Ölçüm, aday TEK BAŞINA, kendi çıkışıyla (sabit tutma; canlı kural ayrıca kendi stop/hedefiyle Sınama 45'te):
  Tarama günleri: SPY günlerinin faz, faz+3, ... günü; faz 0, 1, 2 ayrı. 2 haftalık: her taramada ilk 3, ertesi açılışta al, 10. gün kapanışta sat. 2 aylık: her taramada 1. hisse, 60 gün.
  (a) Olay: her tarama günü adayın üst %10'u (canlı adaylarda kurulumların tamamı) − aynı gün uygun hisselerin ortalaması; ileri getiri açılış(d+1) → kapanış(d+h), h = 10 / 60;
      aylık ortalama farkın Newey-West t'si (gecikme 3 / 6). (b) Portföy: kollar (2h 4, 2a 20); her kol kendi tarama gününde eşit tutarla alır, süre bitince satar; işlem başı
      %0,2 maliyet; boş kol nakit (getiri 0). Karşılaştırma: EŞİT (uygun hisselerin günlük eşit ağırlıklı getirisi), SPY al-tut, RASTGELE (uygun hisselerden rastgele N, 20 tekrar).
  Pencereler: ANA 2010-2026 (karar), YAKIN 2017-2026, ESKİ 1996-2009 (kontrol). Fiyatlar düzeltilmiş (temettü dahil); SPY de öyle.
Karar (aday × liste): YARIYOR = U2 ve U3b'nin ikisinde de: olay farkı > 0 ve t ≥ 2; portföy ANA üç fazın ortalaması EŞİT'ten ve SPY'den yüksek, fazların en az 2'sinde EŞİT'ten
  yüksek; üç faz ortalaması 20 rastgelenin en az 18'inden iyi; ESKİ'de olay farkı t ≤ −1 değil. YARAMIYOR = iki grupta da olay t < 1 ya da fark ≤ 0, ve portföy fazların en az
  2'sinde EŞİT'in altında. Arası = BU VERİYLE ANLAŞILAMIYOR. Olay t'leri için Holm düzeltmesi (24 test) ayrıca yazılır.
Sonraki tur (ön kayıtlı, veri gerektiği için ayrı): kalite (brüt kârlılık / varlık, Novy-Marx 2013) ve satışa göre ucuzluk (satış / piyasa değeri), SEC companyfacts ilk açıklanan değerlerle.
Çıktı: sonuc_secim_<grup>.json (betik: secim_u2.py / secim_u3.py / secim_u0.py)."""
import os, sys, time, json, random, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import canli_esle as CE
from tarihsel_sinama import veri

PEN = {'ANA_2010_2026': ('2010-01-01', '2026-12-31'), 'YAKIN_2017_2026': ('2017-01-01', '2026-12-31'), 'ESKI_1996_2009': ('1996-01-01', '2009-12-31')}
LIS = {'2h': dict(N=3, h=10, lag=3), '2a': dict(N=1, h=60, lag=6)}
MALIYET = 0.002
NRAST = 20
ADAY = ['MOM12_1', 'MOM6_1', 'Y52', 'COMBO', 'LOWVOL', 'REV1M', 'EAR', 'EBRK', 'LIQ', 'CANLI', 'CANLI_MOM', 'CANLI_Y52']
UA = {'User-Agent': 'Mozilla/5.0 (WatchlistResearch; research-bot)', 'Accept-Encoding': 'gzip, deflate'}


def u3b_liste():
    from wl_list import WL, SCAN
    c = [v['ticker'] for v in json.load(open(os.path.join(ENG, 'cik_all.json'))).values()]
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'))
    c = sorted({t for t in c if t.isalpha() and len(t) <= 4} - set(WL) - set(SCAN) - set(DU.t)); random.Random(20261222).shuffle(c)
    return c[2400:4800]


def bilanco(T):
    """SEC 8-K madde 2.02 dosyalama günleri (recent + eski sayfalar)."""
    import requests
    cik = {v['ticker'].upper(): int(v['cik_str']) for v in json.load(open(os.path.join(ENG, 'cik_all.json'))).values()}
    out = {}
    def al(url):
        for k in range(3):
            try:
                r = requests.get(url, headers=UA, timeout=30); time.sleep(0.12)
                if r.status_code == 200: return r.json()
                if r.status_code == 404: return None
            except Exception: pass
            time.sleep(2 * (k + 1))
        return None
    def topla(f): return {d for fo, d, it in zip(f.get('form', []), f.get('filingDate', []), f.get('items', [''] * len(f.get('form', [])))) if fo == '8-K' and '2.02' in (it or '')}
    for i, t in enumerate(T):
        c = cik.get(t.upper()) or cik.get(t.upper().replace('-', '.'))
        if not c: continue
        j = al(f'https://data.sec.gov/submissions/CIK{c:010d}.json')
        if not j: continue
        s = topla(j['filings']['recent'])
        for fl in j['filings'].get('files', []):
            k = al(f"https://data.sec.gov/submissions/{fl['name']}")
            if k: s |= topla(k)
        out[t] = sorted(s)
        if i % 200 == 0: print('SEC', i, len(out), flush=True)
    return out


def panel(D, T, gunler, R, uye=None):
    C = pd.DataFrame({t: D[t].Close for t in T}).reindex(gunler); O = pd.DataFrame({t: D[t].Open for t in T}).reindex(gunler)
    RP = pd.DataFrame({t: R[t].rp for t in T if t in R}).reindex(index=gunler, columns=T)
    DV = pd.DataFrame({t: R[t].dv20 for t in T if t in R}).reindex(index=gunler, columns=T)
    bar = C.notna().cumsum()
    E = (bar >= 260) & (RP >= 5) & (DV >= 2e7) & C.notna()
    if uye is not None: E &= uye.reindex(index=gunler, columns=T).fillna(False)
    return C, O, DV, E


def skorlar(C, DV, BG):
    r = C.pct_change(fill_method=None)
    S = {'MOM12_1': C.shift(21) / C.shift(252) - 1, 'MOM6_1': C.shift(21) / C.shift(126) - 1, 'Y52': C / C.rolling(252, min_periods=200).max(),
         'LOWVOL': -r.rolling(60, min_periods=50).std(), 'REV1M': -(C / C.shift(21) - 1), 'LIQ': DV}
    S['COMBO'] = (S['MOM12_1'].rank(axis=1, pct=True) + S['Y52'].rank(axis=1, pct=True)) / 2
    ea = np.full(C.shape, np.nan); hi60 = C.shift(1).rolling(60, min_periods=40).max(); ix = C.index; cols = {t: j for j, t in enumerate(C.columns)}
    for t, gl in BG.items():
        if t not in cols: continue
        c = C[t].to_numpy(); j = cols[t]
        for g in gl:
            i = ix.searchsorted(pd.Timestamp(g))
            if i < 1 or i + 2 >= len(ix) or not (c[i - 1] > 0) or not np.isfinite(c[i + 1]): continue
            ea[i + 2:i + 22, j] = c[i + 1] / c[i - 1] - 1
    ear = pd.DataFrame(ea, index=C.index, columns=C.columns)
    S['EAR'] = ear; S['EBRK'] = ear.where((ear > 0) & (C > hi60))
    return S


def ileri(C, O, h):
    return C.shift(-h) / O.shift(-1) - 1


def olay(sec, Fh, E, gunler_tar, lag):
    """sec: bool DataFrame (seçilenler); fark = seçilen ort − uygun ort (tarama günleri)."""
    g = list(gunler_tar); s = sec.loc[g] & E.loc[g]; f = Fh.loc[g]; e = E.loc[g] & f.notna()
    ms = f.where(s & f.notna()).mean(axis=1); me = f.where(e).mean(axis=1); d = (ms - me).dropna()
    out = {}
    for k, (a, z) in PEN.items():
        x = d[(d.index >= a) & (d.index <= z)]
        if len(x) < 24: out[k] = dict(n=int(len(x))); continue
        m = x.groupby(x.index.to_period('M')).mean()
        out[k] = dict(fark_puan=round(float(x.mean()) * 100, 3), t=PM.nwt(m, lag), gun=int(len(x)), secilen_ort=round(float(s.loc[x.index].sum(axis=1).mean()), 1))
    return out


def portfoy(secim, C, O, gunler, h, faz, N):
    """secim: {tarama günü: [hisse,...]}; K kol, her kol kendi tarama gününde eşit tutarla alır (açılış d+1), h. gün kapanışında satar. Günlük özsermaye eğrisi."""
    tar = list(gunler[faz::3]); K = int(np.ceil(h / 3)); ix = {g: i for i, g in enumerate(gunler)}
    Cn, On = C.to_numpy(), O.to_numpy(); col = {t: j for j, t in enumerate(C.columns)}; n = len(gunler)
    kol = np.empty((K, n))
    for k in range(K):
        eq = 1.0; son = -1                                      # son: kolun pozisyonda olduğu son gün
        for g in tar[k::K]:
            i = ix[g]
            if i < son or i + h >= n: continue
            kol[k, son + 1:i + 1] = eq
            hs = secim.get(g, [])[:N]; pay = eq / N; yol = np.full(h, eq - pay * len(hs))
            for t in hs:
                j = col[t]; cs = pd.Series(Cn[i + 1:i + h + 1, j]).ffill().to_numpy(); o1 = On[i + 1, j]
                if not (o1 > 0): o1 = cs[0]
                if not (o1 > 0) or not np.isfinite(cs).all(): yol += pay; continue      # veri yoksa o pay nakit
                v = pay * (1 - MALIYET / 2) * cs / o1; v[-1] *= (1 - MALIYET / 2); yol += v
            kol[k, i + 1:i + h + 1] = yol; eq = float(yol[-1]); son = i + h
        kol[k, son + 1:] = eq
    return pd.Series(kol.mean(axis=0), index=gunler)


def esit(C, E):
    r = C.pct_change(fill_method=None); w = E.shift(1).fillna(False) & r.notna()
    return (1 + r.where(w).mean(axis=1).fillna(0)).cumprod()


def ist(cv):
    return {k: PM.ist(cv, a, z) for k, (a, z) in PEN.items() if (cv.index >= a).any()}


def secimler(S, E, gunler, faz, N, kur=None, key=None):
    """Tarama günü başına en yüksek skorlu N uygun hisse. kur: canlı kurulum tablosu (t, gun, hk) varsa yalnız onlar arasından."""
    out = {}
    for g in gunler[faz::3]:
        if kur is not None:
            k = kur.get(g)
            if k is None or not len(k): continue
            k = k[k.t.map(lambda t: bool(E.at[g, t]) if t in E.columns else False)]
            if not len(k): continue
            v = k.hk.to_numpy() if key is None else np.array([S[key].at[g, t] if t in S[key].columns else np.nan for t in k.t])
            o = np.argsort(-np.nan_to_num(v, nan=-1e18), kind='stable'); out[g] = list(k.t.to_numpy()[o][:N])
        else:
            s = S.loc[g].where(E.loc[g]).dropna()
            if len(s): out[g] = list(s.nlargest(N).index)
    return out


def main(u):
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit']); uye = None
    if u == 'U2':
        Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]
        uye = pd.DataFrame(False, index=gunler, columns=T)
        for r in DU[DU.fiyatli & DU.t.isin(T)].itertuples(): uye.loc[(gunler >= r.bas) & ((gunler < r.bit) if r.bit == r.bit else True), r.t] = True
    elif u == 'U3':
        L = u3b_liste(); D = SY.indir(L)
        T = [t for t in L if t in D and len(D[t]) >= 700 and (D[t].Close * D[t].Volume).rolling(20).mean().max() >= 2e7][:550]; D = {t: D[t] for t in T}
    else:
        D = D0; T = [t for t in D0 if t != 'SPY']
    R, _ = CE.gercek(T); print(u, 'hisse', len(T), 'gerçek fiyat', len(R), 'sn', round(time.time() - t0), flush=True)
    BG = bilanco(T); print('SEC 8-K 2.02', len(BG), 'hisse,', sum(len(v) for v in BG.values()), 'açıklama, sn', round(time.time() - t0), flush=True)
    C, O, DV, E = panel(D, T, gunler, R, uye); S = skorlar(C, DV, BG)
    EW = esit(C, E); SPYc = spy.Close / spy.Close.iloc[0]
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], grup=u, hisse=len(T), pencere=PEN, aday=ADAY,
               uygun_ortanca={k: int(E[(E.index >= a) & (E.index <= z)].sum(axis=1).median()) for k, (a, z) in PEN.items()},
               bilanco=dict(hisse=len(BG), aciklama=sum(len(v) for v in BG.values()), ilk=min((v[0] for v in BG.values() if v), default=None)),
               esit=ist(EW), spy=ist(SPYc), olay={}, portfoy={}, rastgele={}, karar_girdisi={})
    KUR = {}
    if u in ('U2', 'U0'):
        for faz in (0, 1, 2):
            fn = os.path.join(HERE, f'kurulum_u2_f{faz}.csv.gz') if u == 'U2' else os.path.join(HERE, CE.FAZ[faz])
            if os.path.exists(fn):
                k = pd.read_csv(fn, parse_dates=['gun']); k['hk'] = k.hk.fillna(0.0); KUR[faz] = k
    for L_, p in LIS.items():
        Fh = ileri(C, O, p['h'])
        for faz in (0, 1, 2):
            tar = gunler[faz::3]; tar = tar[tar >= '1996-01-02']
            for ad in ADAY:
                if ad.startswith('CANLI'):
                    if faz not in KUR: continue
                    k = KUR[faz]; k = k[k.kaynak != 'canlı:formasyon'] if L_ == '2a' else k
                    kg = {g: x for g, x in k.groupby('gun')}
                    sec = secimler(S, E, gunler, faz, p['N'], kur=kg, key={'CANLI': None, 'CANLI_MOM': 'MOM12_1', 'CANLI_Y52': 'Y52'}[ad])
                    ci = {t: j for j, t in enumerate(T)}; gi = {g: i for i, g in enumerate(gunler)}; sa = np.zeros((len(gunler), len(T)), bool)
                    kk = k[k.t.isin(ci) & k.gun.isin(gi)]; sa[kk.gun.map(gi).to_numpy(), kk.t.map(ci).to_numpy()] = True
                    sb = pd.DataFrame(sa, index=gunler, columns=T)
                else:
                    sk = S[ad]; sec = secimler(sk, E, gunler, faz, p['N'])
                    q = sk.where(E).rank(axis=1, pct=True); sb = q >= 0.9
                ol = olay(sb, Fh, E, tar, p['lag']); out['olay'][f'{L_} · {ad} · faz{faz}'] = ol
                cv = portfoy(sec, C, O, gunler, p['h'], faz, p['N']); out['portfoy'][f'{L_} · {ad} · faz{faz}'] = ist(cv)
                a, z = PEN['ANA_2010_2026']
                print(u, L_, ad, faz, 'olay ANA', ol.get('ANA_2010_2026'), 'portföy ANA', out['portfoy'][f'{L_} · {ad} · faz{faz}'].get('ANA_2010_2026'), flush=True)
            # rastgele
            rs = []
            for r_ in range(NRAST):
                rng = np.random.default_rng(1000 * r_ + 7 + faz); sec = {}
                for g in tar:
                    c = np.flatnonzero(E.loc[g].to_numpy())
                    if len(c): sec[g] = list(np.array(T)[rng.choice(c, size=min(p['N'], len(c)), replace=False)])
                rs.append(PM.ist(portfoy(sec, C, O, gunler, p['h'], faz, p['N']), *PEN['ANA_2010_2026'])[0])
            out['rastgele'][f'{L_} · faz{faz}'] = rs; print(u, L_, faz, 'rastgele ANA', sorted(rs), flush=True)
        RU.yaz_json(out, os.path.join(HERE, f'sonuc_secim_{u}.json'))
    # karar girdisi (iki grubun birleşimi raporda yapılır)
    for L_ in LIS:
        for ad in ADAY:
            ks = [f'{L_} · {ad} · faz{f}' for f in (0, 1, 2) if f'{L_} · {ad} · faz{f}' in out['portfoy']]
            if not ks: continue
            pc = [out['portfoy'][k]['ANA_2010_2026'][0] for k in ks]; ew = out['esit']['ANA_2010_2026'][0]; sp = out['spy']['ANA_2010_2026'][0]
            rr = [np.mean([out['rastgele'][f'{L_} · faz{f}'][i] for f in (0, 1, 2)]) for i in range(NRAST)]
            oa = [out['olay'][k]['ANA_2010_2026'] for k in ks]; oe = [out['olay'][k]['ESKI_1996_2009'] for k in ks]
            out['karar_girdisi'][f'{L_} · {ad}'] = dict(portfoy_faz=pc, portfoy_ort=round(float(np.mean(pc)), 1), esit=ew, spy=sp, esitten_iyi_faz=int(sum(x > ew for x in pc)),
                                                       rastgeleden_iyi=int(sum(np.mean(pc) > x for x in rr)), olay_fark=[o.get('fark_puan') for o in oa], olay_t=[o.get('t') for o in oa],
                                                       eski_olay_t=[o.get('t') for o in oe])
    RU.yaz_json(out, os.path.join(HERE, f'sonuc_secim_{u}.json')); print('süre sn', round(time.time() - t0), flush=True)
