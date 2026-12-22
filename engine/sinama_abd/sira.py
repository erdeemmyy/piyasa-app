"""Motor-ABD sınaması 48: SIRALAMA (plan 4. bölüm 2. adım: "hacim_kat vs hacim_kat × RS vs rastgele"). Yalnız rapor. Tek değişken: yalnız sıra anahtarı değişir;
kurulumlar, süzgeçler, çıkışlar, risk ve maliyet baz hatla (baz_hat.py, Sınama 47) aynı. Gruplar U0 ve U2 ayrı, üç başlangıç günü ayrı + ortalama.
Anahtarlar (sonuçtan önce):
  HK      hacim katı = kırılım günü hacmi / önceki 20 g ort. (canlı; baz)
  HK_RS   hacim katı × göreli güç yüzdeliği; RS = hissenin 120 g getirisi − SPY 120 g getirisi, o günün tüm kurulumları içinde yüzdelik (0-1)
  HK_RS60 aynı, 60 g (planın aralığının alt ucu; ayrı deneme sayılır)
  RS      yalnız göreli güç (120 g) sırası
  HZ      normalize hacim: kırılım günü log hacminin hissenin kendi son 60 gününe göre z-skoru (ham hacim / VMA20 yerine)
  HZ_PI   HZ'nin o gün piyasa içi (tüm kurulumlar) z-skoru = HZ'nin günlük standartlaştırılmış hali; sıra HZ ile aynı olur, bu yüzden ayrı koşulmaz (raporda yazılır)
  SHZ     sektör içi: HK'nin aynı SIC 2 hane grubundaki o günkü kurulumlara göre z-skoru (grupta tek kurulum varsa 0)
  RASTGELE 100 tekrar (baz hattaki gibi)
Ölçü: her anahtar için ANA/YAKIN/ESKİ yıllık getiri ve düşüş; HK'ya göre aylık fark NW t ve 12 ay blok bootstrap %90; 100 rastgele sıraya göre p. Deneme sayısı 6 anahtar × 2 liste.
Karar (öneri): üç başlangıç gününün ortalamasında HK'dan iyi, t ≥ 1,64, rastgele p ≤ 0,05, U0 ve U2'nin ikisinde de; günlerin en az 2'sinde HK'dan iyi → "yarıyor".
Çıktı: sonuc_sira_<grup>.json."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import canli_esle as CE
import baz_hat as BH
from tarihsel_sinama import veri

ANAH = ['HK', 'HK_RS', 'HK_RS60', 'RS', 'HZ', 'SHZ']
NR = 100
G = {}


def ozellik(a):
    t, d, spy_c, gs = a
    try:
        C = d.Close; V = d.Volume.where(d.Volume > 0); lv = np.log(V)
        hz = (lv - lv.shift(1).rolling(60, min_periods=40).mean()) / lv.shift(1).rolling(60, min_periods=40).std()
        sp = spy_c.reindex(C.index).ffill()
        r120 = C.pct_change(120) - sp.pct_change(120); r60 = C.pct_change(60) - sp.pct_change(60)
        g = sorted(gs); return pd.DataFrame(dict(t=t, gun=g, hz=hz.reindex(g).to_numpy(), rs120=r120.reindex(g).to_numpy(), rs60=r60.reindex(g).to_numpy()))
    except Exception as ex:
        print('özellik hata', t, type(ex).__name__, flush=True); return pd.DataFrame()


def calis(a):
    f, L_, key, rep = a; g = G[f]; Y = g['H']
    Y = Y[Y.lik_ok]; Y = Y[~Y.form] if L_ == '2a' else Y
    k = Y[key].fillna(-1e9) if rep < 0 else pd.Series(np.random.default_rng(1000 * rep + 11 + f).random(len(Y)), index=Y.index)
    Y = Y[CE.SUT].assign(k2=k.to_numpy())
    S = PM.sec_hafta(Y, N=3, key='k2') if L_ == '2h' else PM.sec_ay(Y, key='k2', N=1)
    T_ = S.merge(g['OK'][g['OK'].sec == CE.LKEY[L_]].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    rf = (lambda k: 0.01) if L_ == '2h' else (lambda k: 0.02 if k['dur'] == 'normal' else 0.01)
    try:
        cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], 0.002, True, G['irx'], G['gunler']); return a, cv
    except Exception:
        return a, None


def main(u):
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; G['gunler'] = gunler
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); G['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    if u == 'U2':
        Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]; dosya = {f: os.path.join(HERE, f'kurulum_u2_f{f}.csv.gz') for f in BH.FAZ}
    else:
        D = D0; T = [t for t in D0 if t != 'SPY']; dosya = {f: os.path.join(HERE, CE.FAZ[f]) for f in BH.FAZ}
    R, _ = CE.gercek(T); sic = PM.sic_al(T); print(u, 'hisse', len(T), 'gerçek', len(R), 'SIC', len(sic), 'sn', round(time.time() - t0), flush=True)
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], grup=u, anahtar=ANAH, pencere=CE.PEN, faz={}, ortalama={})
    for f in BH.FAZ:
        H = pd.read_csv(dosya[f], parse_dates=['gun']); H = H[H.t.isin(D.keys()) & (H.gun >= CE.BAS)].reset_index(drop=True); H['rid'] = np.arange(len(H)); H['hk'] = H.hk.fillna(0.0)
        H = CE.bayrak(H, R, CE.MUAF); gs = H.groupby('t').gun.apply(set).to_dict()
        with cf.ProcessPoolExecutor() as ex:
            F = pd.concat([x for x in ex.map(ozellik, [(t, D[t], spy.Close, gs[t]) for t in gs], chunksize=4) if len(x)], ignore_index=True)
            oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), CE.CKS) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        H = H.merge(F.drop_duplicates(['t', 'gun']), on=['t', 'gun'], how='left')
        H['HK'] = H.hk
        for c, src in (('HK_RS', 'rs120'), ('HK_RS60', 'rs60')): H[c] = H.hk * H.groupby('gun')[src].rank(pct=True).fillna(0.0)
        H['RS'] = H.rs120; H['HZ'] = H.hz
        H['sek'] = H.t.map(lambda t: f'{sic[t] // 100:02d}' if t in sic else 'yok')
        gm = H.groupby(['gun', 'sek']).hk; H['SHZ'] = ((H.hk - gm.transform('mean')) / gm.transform('std')).fillna(0.0)
        OK = pd.DataFrame(oc); OK = OK[OK.neden.isna()].drop(columns=['neden']) if 'neden' in OK else OK
        OK = OK.merge(H[['rid', 'stop']], on='rid')
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        G[f] = dict(H=H, OK=OK, kapan={t: D[t].Close.to_dict() for t in T}); print(u, 'faz', f, len(H), 'sn', round(time.time() - t0), flush=True)
    is_ = [(f, L_, k, -1) for f in BH.FAZ for L_ in ('2h', '2a') for k in ANAH] + [(f, L_, 'HK', r) for f in BH.FAZ for L_ in ('2h', '2a') for r in range(NR)]
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(calis, is_, chunksize=2))
    for L_ in ('2h', '2a'):
        rast = {f: [RR[(f, L_, 'HK', r)] for r in range(NR) if RR[(f, L_, 'HK', r)] is not None] for f in BH.FAZ}
        orr = [BH.ort_egri([rast[f][r] for f in BH.FAZ]) for r in range(min(len(v) for v in rast.values()))]
        base = {f: RR[(f, L_, 'HK', -1)] for f in BH.FAZ}; ob = BH.ort_egri(list(base.values()))
        for k in ANAH:
            cv = {f: RR[(f, L_, k, -1)] for f in BH.FAZ}
            if any(v is None for v in cv.values()): out['ortalama'][f'{L_} · {k}'] = dict(hata='portföy hesaplanamadı'); continue
            oc = BH.ort_egri(list(cv.values())); o = {}
            for p, (a, z) in CE.PEN.items():
                cl = PM.ist(oc, a, z); rs = [PM.ist(x, a, z)[0] for x in orr]
                o[p] = dict(uc_gun_ort=cl, faz=[PM.ist(cv[f], a, z) for f in BH.FAZ], hk_faz=[PM.ist(base[f], a, z)[0] for f in BH.FAZ],
                            hk_ye_gore=BH.fark(oc, ob, a, z) if k != 'HK' else None, hkdan_iyi_faz=int(sum(PM.ist(cv[f], a, z)[0] > PM.ist(base[f], a, z)[0] for f in BH.FAZ)),
                            rastgele=dict(medyan=float(np.median(rs)), p5=float(np.percentile(rs, 5)), p95=float(np.percentile(rs, 95)), p=round((sum(x >= cl[0] for x in rs) + 1) / (len(rs) + 1), 3)))
            out['ortalama'][f'{L_} · {k}'] = o; print(u, L_, k, json.dumps(o['ANA_2010_2026'], ensure_ascii=False), flush=True)
    RU.yaz_json(out, os.path.join(HERE, f'sonuc_sira_{u}.json')); print('süre sn', round(time.time() - t0), flush=True)
