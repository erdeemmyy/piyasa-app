"""Motor-ABD sınaması 51: "yalnız S&P içinde 6 ay momentum, 2 ay tut" adayı (Genel Müdür 23 Ara 09:57 Z; yalnız sınama, kural/kod/yayın değişmez).
ÖN KAYIT (sonuçtan önce yazıldı):
Köken ve uyarı: aday Sınama 46'da (secim_arastirma.py) U2'de 21,9 / U3b'de −22,6 çıkınca önerildi; ANA dönem U2 sayısı aday seçilirken GÖRÜLDÜ, yani bu sınama
  onun bağımsız teyidi değildir. Bağımsıza en yakın kanıt: 1996-2009 (ESKİ) ve maliyet/rastgele/bootstrap sağlamlığı. Bunlar ayrıca yazılır.
Ana aday M0 (tanım Sınama 46 ile aynı, değiştirilmedi): o günkü S&P 500 üyeleri (U2, batanlar dahil); uygun hisse = ≥260 mum, gerçek kapanış ≥ 5 $, 20 g ort. tutar ≥ 20 milyon $;
  skor = 6-1 ay momentum C[d−21]/C[d−126]−1; her 3 günde bir (faz 0/1/2 ayrı) en yüksek skorlu 1 hisse, ertesi açılışta alınır, 60. gün kapanışta satılır; 20 kol eşit
  tutar; işlem başı %0,2 maliyet; boş kol nakit (getiri 0).
Karar ölçütü (M0, U2): "S&P İÇİNDE İYİ" = hepsi birden:
  (1) ANA 2010-2026 üç faz ortalaması EŞİT'ten (uygun hisselerin günlük eşit ağırlığı) ve SPY'den yüksek, fazların en az 2'sinde EŞİT'ten yüksek;
  (2) ANA aylık fark (M0 − EŞİT, faz ortalaması eğrisi) Newey-West t ≥ 1,64 ve 12 aylık blok bootstrap %90 aralığının alt ucu > 0;
  (3) ESKİ 1996-2009 üç faz ortalaması EŞİT'ten ve SPY'den yüksek;
  (4) 100 rastgele seçimin (aynı uygun hisselerden 1 hisse, aynı düzen) en az 95'inden iyi (ANA);
  (5) %0,5 maliyetle de ANA ortalaması EŞİT'ten yüksek.
  Biri tutmazsa: (1)-(2) tutup diğeri tutmazsa "SINIRDA", (1) tutmazsa "YARAMIYOR".
U3b (S&P dışı, denetimin görmediği 550 hisse; secim_arastirma.u3b_liste): aynı M0 kontrol olarak ölçülür. Aday S&P için tanımlı; U3b kötü çıkarsa karar değişmez ama
  "yalnız büyük hisselerde" diye yazılır.
Duyarlılık (karar için değil, yalnız rapor): hisse sayısı N 1/3/5 (aynı 20 kol), tutma 20/60/120 gün, yıl yıl getiri, olay farkı (aynı gün seçilen − uygun ortalaması; üst 1 ve üst %10).
Kendi adaylarım (her biri M0'a karşı, aynı ölçüt (1)-(5); Holm düzeltmesi 4 test, M0 − aday aylık fark t'si):
  A1 M0 + piyasa süzgeci: SPY önceki gün SMA200 altındaysa yeni alım yok (momentum çöküşleri 2009 gibi ayı dönüşlerinde; Daniel-Moskowitz 2016).
  A2 sektöre göre momentum: skor − aynı gün aynı SIC-2 grubunun medyan skoru (grup ≥ 3 hisse); tek sektör yoğunlaşmasını azaltır.
  A3 artık momentum: 6-1 ay getiri − beta × SPY 6-1 ay getirisi (beta önceki 252 g); piyasa betasından arınmış (Blitz vd. 2011).
  A4 momentum + düşük oynaklık: MOM6_1 ve −60 g oynaklık günlük yüzdelik sıralarının ortalaması.
Çıktı: sonuc_momentum_sp.json (betik: momentum_sp.py)."""
import os, sys, time, json, gzip, urllib.request, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import secim_arastirma as SA
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import canli_esle as CE
from baz_hat import fark
from tarihsel_sinama import veri

PEN = SA.PEN
NRAST = 100
ADAY = ['M0', 'A1', 'A2', 'A3', 'A4']
UA = SA.UA


def sic_kodlari(T):
    """SEC submissions SIC kodu; önce dalda olan sektor_sic.csv.gz, eksikler SEC'ten. Sonuç sic_genis.csv.gz (dala yazılır)."""
    fn = os.path.join(HERE, 'sic_genis.csv.gz'); out = {}
    for f in (fn, os.path.join(HERE, 'sektor_sic.csv.gz')):
        if os.path.exists(f): out.update(pd.read_csv(f).set_index('t').sic.to_dict())
    cik = {v['ticker']: v['cik_str'] for v in json.load(open(os.path.join(ENG, 'cik_all.json'))).values()}
    eks = [t for t in T if t not in out]
    for t in eks:
        c = cik.get(t) or cik.get(t.replace('-', '.'))
        if not c: continue
        for i in range(3):
            try:
                raw = urllib.request.urlopen(urllib.request.Request(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json', headers=UA), timeout=20).read()
                try: raw = gzip.decompress(raw)
                except OSError: pass
                s = json.loads(raw).get('sic')
                if s: out[t] = int(s)
                break
            except Exception as ex:
                if i == 2: print('sic', t, type(ex).__name__)
                time.sleep(3 * (i + 1))
        time.sleep(0.12)
    pd.DataFrame(dict(t=list(out), sic=list(out.values()))).to_csv(fn, index=False)
    print('SIC', len([t for t in T if t in out]), '/', len(T), 'eksikten çekilen', len(eks), flush=True)
    return out


def skorlar(C, spy, sic):
    r = C.pct_change(fill_method=None); m6 = C.shift(21) / C.shift(126) - 1
    S = {'M0': m6, 'A1': m6}
    g = pd.Series({t: (sic.get(t, 0) // 100) for t in C.columns})
    A2 = pd.DataFrame(np.nan, index=C.index, columns=C.columns)
    for k, cols in g.groupby(g).groups.items():
        cols = list(cols)
        if k == 0 or len(cols) < 3: continue
        sub = m6[cols]; A2[cols] = sub.sub(sub.median(axis=1), axis=0).where(sub.notna().sum(axis=1).ge(3), axis=0)
    S['A2'] = A2
    rs = spy.Close.reindex(C.index).pct_change(fill_method=None); s6 = spy.Close.reindex(C.index); s6 = s6.shift(21) / s6.shift(126) - 1
    beta = r.rolling(252, min_periods=200).cov(rs).div(rs.rolling(252, min_periods=200).var(), axis=0)
    S['A3'] = m6 - beta.mul(s6, axis=0)
    S['A4'] = (m6.rank(axis=1, pct=True) + (-r.rolling(60, min_periods=50).std()).rank(axis=1, pct=True)) / 2
    return S


def portfoy(secim, C, O, gunler, h, faz, N, mal):
    eski = SA.MALIYET; SA.MALIYET = mal
    try: return SA.portfoy(secim, C, O, gunler, h, faz, N)
    finally: SA.MALIYET = eski


def secimler(S, E, gunler, faz, N, izin=None):
    out = SA.secimler(S, E, gunler, faz, N)
    if izin is not None: out = {g: v for g, v in out.items() if bool(izin.get(g, False))}
    return out


def ort_egri(cvs):
    return pd.concat([c / c.iloc[0] for c in cvs], axis=1).mean(axis=1)


def yil_yil(cv):
    y = cv.resample('YE').last(); y = pd.concat([cv.iloc[:1], y]).pct_change().dropna()
    return {str(i.year): round(float(v) * 100, 1) for i, v in y.items()}


def grup(u, D0, spy, gunler, DU):
    if u == 'U2':
        Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]
        uye = pd.DataFrame(False, index=gunler, columns=T)
        for r in DU[DU.fiyatli & DU.t.isin(T)].itertuples(): uye.loc[(gunler >= r.bas) & ((gunler < r.bit) if r.bit == r.bit else True), r.t] = True
    else:
        L = SA.u3b_liste(); D = SY.indir(L)
        T = [t for t in L if t in D and len(D[t]) >= 700 and (D[t].Close * D[t].Volume).rolling(20).mean().max() >= 2e7][:550]; D = {t: D[t] for t in T}; uye = None
    R, _ = CE.gercek(T)
    C, O, DV, E = SA.panel(D, T, gunler, R, uye)
    return T, C, O, E


def olc(u, T, C, O, E, spy, gunler, sic, out):
    t0 = time.time(); S = skorlar(C, spy, sic); EW = SA.esit(C, E); SPYc = spy.Close / spy.Close.iloc[0]
    sma = spy.Close.rolling(200).mean(); izin = (spy.Close > sma).shift(1).fillna(False).to_dict()
    o = dict(hisse=len(T), uygun_ortanca={k: int(E[(E.index >= a) & (E.index <= z)].sum(axis=1).median()) for k, (a, z) in PEN.items()},
             esit=SA.ist(EW), spy=SA.ist(SPYc), aday={}, rastgele={}, duyarlilik={}, olay={})
    egri = {}
    for ad in (ADAY if u == 'U2' else ['M0']):
        cv02, cv05 = [], []
        for faz in (0, 1, 2):
            sec = secimler(S[ad], E, gunler, faz, 1, izin if ad == 'A1' else None)
            cv02.append(portfoy(sec, C, O, gunler, 60, faz, 1, 0.002)); cv05.append(portfoy(sec, C, O, gunler, 60, faz, 1, 0.005))
        e = ort_egri(cv02); egri[ad] = e
        d = dict(faz={k: [SA.ist(c)[k] for c in cv02] for k in PEN}, ort={k: PM.ist(e, a, z) for k, (a, z) in PEN.items()},
                 maliyet05={k: PM.ist(ort_egri(cv05), a, z) for k, (a, z) in PEN.items()},
                 esite_gore={k: fark(e, EW, a, z) for k, (a, z) in PEN.items()}, spye_gore={k: fark(e, SPYc, a, z) for k, (a, z) in PEN.items()}, yil=yil_yil(e))
        if ad != 'M0': d['m0a_gore'] = {k: fark(e, egri['M0'], a, z) for k, (a, z) in PEN.items()}
        o['aday'][ad] = d; print(u, ad, 'ANA', d['ort']['ANA_2010_2026'], 'ESKI', d['ort']['ESKI_1996_2009'], 'EW fark', d['esite_gore']['ANA_2010_2026'], 'sn', round(time.time() - t0), flush=True)
    # rastgele (M0 düzeni: 1 hisse, 60 g)
    rs = {k: [] for k in PEN}; Ta = np.array(T)
    for r_ in range(NRAST):
        cvs = []
        for faz in (0, 1, 2):
            rng = np.random.default_rng(10000 * r_ + 17 + faz); sec = {}
            for g in gunler[faz::3]:
                c = np.flatnonzero(E.loc[g].to_numpy())
                if len(c): sec[g] = [Ta[rng.choice(c)]]
            cvs.append(portfoy(sec, C, O, gunler, 60, faz, 1, 0.002))
        e = ort_egri(cvs)
        for k, (a, z) in PEN.items(): rs[k].append(PM.ist(e, a, z)[0])
    o['rastgele'] = {k: dict(medyan=float(np.median(v)), p5=float(np.percentile(v, 5)), p95=float(np.percentile(v, 95)),
                             adaydan_kotu={ad: int(sum(x < o['aday'][ad]['ort'][k][0] for x in v)) for ad in o['aday']}) for k, v in rs.items()}
    print(u, 'rastgele', o['rastgele']['ANA_2010_2026'], 'sn', round(time.time() - t0), flush=True)
    # duyarlılık (M0)
    for N in (1, 3, 5):
        for h in (20, 60, 120):
            if N == 1 and h == 60: continue
            cvs = [portfoy(secimler(S['M0'], E, gunler, faz, N), C, O, gunler, h, faz, N, 0.002) for faz in (0, 1, 2)]
            e = ort_egri(cvs); o['duyarlilik'][f'N{N}_h{h}'] = {k: PM.ist(e, a, z) for k, (a, z) in PEN.items()}
    # olay: üst 1 ve üst %10 (60 g ileri getiri, aynı gün uygun ortalamasına göre)
    Fh = SA.ileri(C, O, 60); q = S['M0'].where(E)
    ust1 = q.eq(q.max(axis=1), axis=0); ust10 = q.rank(axis=1, pct=True) >= 0.9
    for ad_, sb in (('ust1', ust1), ('ust10', ust10)):
        o['olay'][ad_] = {f'faz{f}': SA.olay(sb, Fh, E, gunler[f::3][gunler[f::3] >= '1996-01-02'], 6) for f in (0, 1, 2)}
    out[u] = o; return egri, EW, SPYc


def karar(o, ad='M0'):
    a = o['aday'][ad]; ew = o['esit']; sp = o['spy']
    fz = a['faz']['ANA_2010_2026']; ort = a['ort']['ANA_2010_2026'][0]
    k1 = ort > ew['ANA_2010_2026'][0] and ort > sp['ANA_2010_2026'][0] and sum(f[0] > ew['ANA_2010_2026'][0] for f in fz) >= 2
    f = a['esite_gore']['ANA_2010_2026']; k2 = (f['t'] or 0) >= 1.64 and f['boot90'] is not None and f['boot90'][0] > 0
    e_ort = a['ort']['ESKI_1996_2009'][0]; k3 = e_ort > ew['ESKI_1996_2009'][0] and e_ort > sp['ESKI_1996_2009'][0]
    k4 = o['rastgele']['ANA_2010_2026']['adaydan_kotu'][ad] >= 95
    k5 = a['maliyet05']['ANA_2010_2026'][0] > ew['ANA_2010_2026'][0]
    s = 'S&P İÇİNDE İYİ' if all([k1, k2, k3, k4, k5]) else ('SINIRDA' if k1 and k2 else ('YARAMIYOR' if not k1 else 'SINIRDA'))
    return dict(k1_ana_esit_spy=k1, k2_t_boot=k2, k3_eski=k3, k4_rastgele=k4, k5_maliyet05=k5, sonuc=s)


def holm(o):
    p = {}
    from math import erf, sqrt
    for ad in ADAY[1:]:
        t = o['aday'][ad]['m0a_gore']['ANA_2010_2026']['t'] or 0.0
        p[ad] = 1 - 0.5 * (1 + erf(t / sqrt(2)))      # tek yönlü, normal yaklaşımı
    s = sorted(p.items(), key=lambda kv: kv[1]); m = len(s); out = {}; mx = 0
    for i, (ad, pv) in enumerate(s):
        mx = max(mx, min(1.0, (m - i) * pv)); out[ad] = dict(p=round(pv, 4), holm=round(mx, 4))
    return out


def main():
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], pencere=PEN)
    for u in ('U2', 'U3'):
        T, C, O, E = grup(u, D0, spy, gunler, DU); print(u, 'hisse', len(T), 'sn', round(time.time() - t0), flush=True)
        sic = sic_kodlari(T) if u == 'U2' else {}
        olc(u, T, C, O, E, spy, gunler, sic, out)
        RU.yaz_json(out, os.path.join(HERE, 'sonuc_momentum_sp.json'))
    out['karar_U2'] = karar(out['U2']); out['karar_U3_kontrol'] = karar(out['U3']); out['holm_kendi_adaylar'] = holm(out['U2'])
    for ad in ADAY[1:]: out[f'karar_{ad}'] = karar(out['U2'], ad)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_momentum_sp.json')); print('karar', out['karar_U2'], 'süre sn', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main()
