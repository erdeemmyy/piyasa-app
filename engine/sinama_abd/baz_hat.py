"""Motor-ABD sınaması 47: BAZ HAT (erdem 22 Ara "Key Algoritma İyileştirme ve Test Planı", 4. bölüm 1. adım; Genel Müdür talimatı). Yalnız rapor.
Canlı kural = Sınama 45'te canlıyla eşlenmiş taban (run_an fiyat ≥ 5 $ gerçek fiyatla + 20 g ort. işlem tutarı ≥ 20 milyon $, WL/KEYPF muaf; 2 aylıkta formasyon yok;
portfoy_mtm açılış girişi, kendi stop/hedef/süresi, %0,2 maliyet, boşta bono; 2h her taramada ilk 3, %1 risk; 2a 3 günde bir 1. hisse, %2 risk, SPY 200 altı %1, 200 ve 50 altı AL yok).
Gruplar ayrı: U0 bizim havuz (bugünkü hisseler, hayatta kalma yanlılığı VAR); U2 o günkü S&P 500 üyeleri (batan şirketler fiyatı bulunduğu sürece dahil).
Delist cezası: planın önerdiği sabit ceza katsayısı yerine yanlılığı ölçen U2 grubu kullanılır (katsayı keyfi olurdu); U0 rakamları yalnız bilgi.
Karşılaştırmalar (her başlangıç günü ayrı + üç günün ortalaması = sermayenin üçe bölünüp üç günde ayrı işletilmesi):
  EŞİT: aynı gruptaki uygun hisselerin (aynı süzgeç) günlük eşit ağırlıklı tut-bekle getirisi. SPY al-tut (temettü dahil).
  RASTGELE SIRA (100): aynı canlı kurulumlar, sıra anahtarı rastgele (hacim sırasının katkısı). p = (rastgele ≥ canlı sayısı + 1) / 101.
  RASTGELE HİSSE (100): uygun hisselerden rastgele N, sabit süre (2h 10 g, 2a 60 g) tutma; aynı sabit süreyle canlı seçimler de ölçülür (çıkış etkisi ayrılır).
  Canlı − EŞİT: aylık getiri farkı, Newey-West t (gecikme 3) ve 12 aylık blok bootstrap %90 aralığı (2000 tekrar), yıllık puan.
Pencereler: ANA 2010-2026, YAKIN 2017-2026, ESKİ 1996-2009. Çıktı: sonuc_baz_hat_<grup>.json."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import canli_esle as CE
import secim_arastirma as SA
from tarihsel_sinama import veri

NR = 100
PEN = CE.PEN
FAZ = (0, 1, 2)
HOLD = {'2h': (10, 3), '2a': (60, 1)}


def blok_boot(x, blok=12, n=2000, seed=5):
    x = np.asarray(x.dropna()); m = len(x)
    if m < 2 * blok: return None
    rng = np.random.default_rng(seed); k = int(np.ceil(m / blok)); o = []
    for _ in range(n):
        s = rng.integers(0, m - blok + 1, size=k); o.append(np.concatenate([x[i:i + blok] for i in s])[:m].mean())
    return [round(float(np.percentile(o, 5)) * 1200, 1), round(float(np.percentile(o, 95)) * 1200, 1)]


def kes(cv, a, z):
    c = cv[(cv.index >= a) & (cv.index <= z)]; return c / c.iloc[0]


def fark(cv, ref, a, z):
    m = pd.concat([PM.aylik(kes(cv, a, z)), PM.aylik(kes(ref, a, z))], axis=1, sort=True).dropna(); d = m.iloc[:, 0] - m.iloc[:, 1]
    return dict(yillik_puan=round(float(d.mean()) * 1200, 1), t=PM.nwt(d), boot90=blok_boot(d))


def ort_egri(cvs):
    return pd.concat([c / c.iloc[0] for c in cvs], axis=1).ffill().mean(axis=1)


def main(u):
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; CE.G['gunler'] = gunler
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); CE.G['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit']); uye = None
    if u == 'U2':
        Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]
        uye = pd.DataFrame(False, index=gunler, columns=T)
        for r in DU[DU.fiyatli & DU.t.isin(T)].itertuples(): uye.loc[(gunler >= r.bas) & ((gunler < r.bit) if r.bit == r.bit else True), r.t] = True
        dosya = {f: os.path.join(HERE, f'kurulum_u2_f{f}.csv.gz') for f in FAZ}
    else:
        D = D0; T = [t for t in D0 if t != 'SPY']; dosya = {f: os.path.join(HERE, CE.FAZ[f]) for f in FAZ}
    R, _ = CE.gercek(T); print(u, 'hisse', len(T), 'gerçek fiyat', len(R), 'sn', round(time.time() - t0), flush=True)
    C, O, DV, E = SA.panel(D, T, gunler, R, uye)
    bar = C.notna().cumsum(); mu = [t for t in T if t in CE.MUAF]
    if mu: E[mu] = E[mu] | ((bar[mu] >= 260) & C[mu].notna() & (uye[mu] if uye is not None else True))      # canlı: WL/KEYPF muaf
    sp_ = spy.Close; kapali = (sp_ < sp_.rolling(200).mean()) & (sp_ < sp_.rolling(50).mean())
    EW = SA.esit(C, E); SPYc = spy.Close / spy.Close.iloc[0]
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], grup=u, hisse=len(T), pencere=PEN,
               esit={k: PM.ist(EW, a, z) for k, (a, z) in PEN.items()}, spy={k: PM.ist(SPYc, a, z) for k, (a, z) in PEN.items()}, faz={}, ortalama={})
    sec_canli = {}
    for f in FAZ:
        H = pd.read_csv(dosya[f], parse_dates=['gun']); H = H[H.t.isin(D.keys()) & (H.gun >= CE.BAS)].reset_index(drop=True); H['rid'] = np.arange(len(H)); H['hk'] = H.hk.fillna(0.0)
        H = CE.bayrak(H, R, CE.MUAF)
        with cf.ProcessPoolExecutor() as ex:
            oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), CE.CKS) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        OK = pd.DataFrame(oc); OK = OK[OK.neden.isna()].drop(columns=['neden']) if 'neden' in OK else OK
        OK = OK.merge(H[['rid', 'stop']], on='rid')
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        CE.G[f] = dict(H=H, OK=OK, kapan={t: D[t].Close.to_dict() for t in T})
        for L_ in ('2h', '2a'):
            Y = H[H.lik_ok]; Y = Y[~Y.form] if L_ == '2a' else Y
            S = PM.sec_hafta(Y[CE.SUT], N=3) if L_ == '2h' else PM.sec_ay(Y[CE.SUT], N=1)
            sec_canli[(f, L_)] = {g: list(x.t) for g, x in S.groupby('gun')}
        print(u, 'faz', f, 'kurulum', len(H), 'sn', round(time.time() - t0), flush=True)
    is_ = [(f, L_, 'canli', r) for f in FAZ for L_ in ('2h', '2a') for r in range(-1, NR)]
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(CE.calis, is_, chunksize=2))
    print('portföy', len(RR), 'sn', round(time.time() - t0), flush=True)
    for L_ in ('2h', '2a'):
        h, N = HOLD[L_]
        canli = [RR[(f, L_, 'canli', -1)]['cv'] for f in FAZ]
        rast = {f: [RR[(f, L_, 'canli', r)]['cv'] for r in range(NR) if 'cv' in RR[(f, L_, 'canli', r)]] for f in FAZ}
        # sabit süre: canlı seçimler ve rastgele hisse
        sabit = [SA.portfoy(sec_canli[(f, L_)], C, O, gunler, h, f, N) for f in FAZ]
        rh = {f: [] for f in FAZ}
        for f in FAZ:
            tar = gunler[f::3]; tar = tar[tar >= CE.BAS]
            tar = tar[~kapali.reindex(tar).fillna(False).to_numpy().astype(bool)]     # canlı gibi (sec_hafta/sec_ay): SPY 200 ve 50 altıyken alım yok
            Ev = E.to_numpy(); gi = {g: i for i, g in enumerate(gunler)}; Ta = np.array(T)
            for r in range(NR):
                rng = np.random.default_rng(1000 * r + 7 + f); sec = {}
                for g in tar:
                    c = np.flatnonzero(Ev[gi[g]])
                    if len(c): sec[g] = list(Ta[rng.choice(c, size=min(N, len(c)), replace=False)])
                rh[f].append(SA.portfoy(sec, C, O, gunler, h, f, N))
        for f in FAZ:
            o = {}
            for k, (a, z) in PEN.items():
                cl = PM.ist(canli[f], a, z)[0]; rs = [PM.ist(x, a, z)[0] for x in rast[f]]; sb = PM.ist(sabit[f], a, z)[0]; rhs = [PM.ist(x, a, z)[0] for x in rh[f]]
                o[k] = dict(canli=PM.ist(canli[f], a, z), rastgele_sira=dict(medyan=float(np.median(rs)), p5=float(np.percentile(rs, 5)), p95=float(np.percentile(rs, 95)),
                            p=round((sum(x >= cl for x in rs) + 1) / (len(rs) + 1), 3)), canli_sabit_sure=sb,
                            rastgele_hisse_sabit_sure=dict(medyan=float(np.median(rhs)), p5=float(np.percentile(rhs, 5)), p95=float(np.percentile(rhs, 95)),
                                                         p=round((sum(x >= sb for x in rhs) + 1) / (len(rhs) + 1), 3)),
                            canli_eksi_esit=fark(canli[f], EW, a, z), canli_eksi_spy=fark(canli[f], SPYc, a, z))
            out['faz'][f'{L_} · faz{f}'] = o; print(u, L_, f, json.dumps(o['ANA_2010_2026'], ensure_ascii=False), flush=True)
        oc = ort_egri(canli); orr = [ort_egri([rast[f][r] for f in FAZ]) for r in range(min(len(rast[f]) for f in FAZ))]
        osb = ort_egri(sabit); orh = [ort_egri([rh[f][r] for f in FAZ]) for r in range(NR)]
        o = {}
        for k, (a, z) in PEN.items():
            cl = PM.ist(oc, a, z); rs = [PM.ist(x, a, z)[0] for x in orr]; sb = PM.ist(osb, a, z)[0]; rhs = [PM.ist(x, a, z)[0] for x in orh]
            o[k] = dict(canli_uc_gun_ort=cl, faz_dagilim=[PM.ist(c, a, z)[0] for c in canli],
                        rastgele_sira=dict(medyan=float(np.median(rs)), p5=float(np.percentile(rs, 5)), p95=float(np.percentile(rs, 95)), p=round((sum(x >= cl[0] for x in rs) + 1) / (len(rs) + 1), 3)),
                        canli_sabit_sure=sb, rastgele_hisse_sabit_sure=dict(medyan=float(np.median(rhs)), p5=float(np.percentile(rhs, 5)), p95=float(np.percentile(rhs, 95)),
                                                                           p=round((sum(x >= sb for x in rhs) + 1) / (len(rhs) + 1), 3)),
                        esit=PM.ist(EW, a, z), spy=PM.ist(SPYc, a, z), canli_eksi_esit=fark(oc, EW, a, z), canli_eksi_spy=fark(oc, SPYc, a, z))
        out['ortalama'][L_] = o; print(u, L_, 'ORTALAMA', json.dumps(o['ANA_2010_2026'], ensure_ascii=False), flush=True)
        RU.yaz_json(out, os.path.join(HERE, f'sonuc_baz_hat_{u}.json'))
    RU.yaz_json(out, os.path.join(HERE, f'sonuc_baz_hat_{u}.json')); print('süre sn', round(time.time() - t0), flush=True)
