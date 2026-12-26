"""Motor-ABD sınaması 42b (issue #23 ek işi): Sınama 40'ın 2 aylık "VIX > 30 iken dipten kurulum, canlı kurallara ek" adayı batan şirketli evrende.
Kurulum ve ölçüt Sınama 40 ile aynı (kacan2_sinama.hisse / kurulum): koşul (kapanış < SMA200 ya da 20 g zirvesinin > 2 ATR altı), canlı evren, 3 günde bir tarama,
VIX > 30; stop son 10 g dibi − 0,1 ATR, hedefler canlı formasyon, 60 g × 1,5, ertesi açılış; portföy portfoy_mtm (bono, %0,2), 2 ayda 3 günde bir 1., %2 / %1 risk.
Evrenler (sp500_yarim.py ile aynı): U2 o günkü S&P 500 üyeleri (fiyatlı aralıklar; kurulum ve yeni sinyal günü üye olmalı), U1 bugünkü üyeler (tüm günler).
Taban = o evrendeki canlı kurulumlar (sp500_yarim.kurulumlar). Plasebo: aynı ay ve sayıda rastgele koşullu satır (aynı evren), 3 tekrar.
Ön kayıtlı ölçüt (Sınama 40): ek biçimi 1996-2009 ve 2010-2026'da tabandan iyi, 2010-2026'da üç plasebonun en iyisinden iyi, en büyük düşüş ≤ taban + 5 puan.
Bugünkü evrendeki değer (Sınama 40, 1993+): 27,0 / −39,4, taban 23,8 / −41,7, 41 yeni işlem.
Girdi: sp500_fiyat_durum.csv.gz (Sınama 42). Çıktı: sonuc_sp500_vix.json."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import kacan2_sinama as K2
from tarihsel_sinama import veri


def uye_maskesi(df, DU):
    m = np.zeros(len(df), bool); t_, g_ = df.t.to_numpy(), df.gun.to_numpy()
    for r in DU[DU.fiyatli].itertuples():
        mm = (t_ == r.t) & (g_ >= np.datetime64(r.bas))
        if r.bit == r.bit: mm &= g_ < np.datetime64(r.bit)
        m |= mm
    return m


if __name__ == '__main__':
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; faz0 = set(gunler[0::3])
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); Tp = [t for t in Tp if t in D]
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], fiyatli_hisse=len(Tp))
    print('Yahoo', len(Tp), 'sn', round(time.time() - t0), flush=True)
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')
    vix = hv['^VIX'].dropna(); irx = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    with cf.ProcessPoolExecutor() as ex:
        H = pd.DataFrame([k for L_ in ex.map(SY.kurulumlar, [(t, D[t], spy, faz0) for t in Tp], chunksize=2) for k in L_])
        P = pd.concat([p for p, _ in ex.map(K2.hisse, [(t, D[t], spy, vix, faz0, pd.DataFrame()) for t in Tp], chunksize=2)], ignore_index=True)
    sp_ = spy.Close; dur = pd.Series(np.where(sp_ > sp_.rolling(200).mean(), 'normal', np.where(sp_ > sp_.rolling(50).mean(), 'acik', 'kapali')), index=sp_.index)
    tpi = pd.Series(np.arange(len(gunler)), index=gunler)
    H['gun'] = pd.to_datetime(H.gun); H['dur'] = H.gun.map(dur); H['tp'] = H.gun.map(tpi); H['hk'] = H.hk.fillna(0.0); H['rid'] = np.arange(len(H))
    P = P[P.gun >= SY.BAS].reset_index(drop=True); P['rid'] = np.arange(len(P)) + 10 ** 7
    P['dur'] = P.gun.map(dur); P['tp'] = P.gun.map(tpi); P['hk'] = P.hkat.fillna(0.0); P['kaynak'] = 'yeni'
    H['uye'] = uye_maskesi(H, DU); P['uye'] = uye_maskesi(P, DU); bugunku = set(DU[DU.bit.isna()].t)
    H['bugun'] = H.t.isin(bugunku); P['bugun'] = P.t.isin(bugunku)
    P['vix30'] = (P.vix > 30).fillna(False)
    print('kurulum', len(H), 'koşullu satır', len(P), 'sn', round(time.time() - t0), flush=True)
    EVR = {'U2 o günkü üyeler': 'uye', 'U1 bugünkü üyeler': 'bugun'}
    rng = np.random.default_rng(40); setler = {}
    for ad, c in EVR.items():
        Pe = P[P[c]]; m = Pe.vix30.to_numpy(); setler[(ad, 'aday')] = Pe.rid[m].to_numpy()
        ay = Pe.gun.dt.to_period('M'); say = pd.Series(ay[m]).value_counts()
        for r in range(3):
            sec = []
            for mm, k in say.items():
                ix_ = np.flatnonzero(((ay == mm) & ~m).to_numpy())
                if len(ix_): sec += list(rng.choice(ix_, size=min(k, len(ix_)), replace=False))
            setler[(ad, f'plasebo {r}')] = Pe.rid.to_numpy()[sec]
    gerek = np.unique(np.concatenate(list(setler.values()))); Pg = P[P.rid.isin(gerek)]
    CKS = {'60_1.5_0_1': (60, 1.5, False, True)}; K2.CKS = CKS
    with cf.ProcessPoolExecutor() as ex:
        oy = [r for L_ in ex.map(K2.kurulum, [(t, D[t], g[['rid', 'gun', 'j']].to_dict('records')) for t, g in Pg.groupby('t')], chunksize=2) for r in L_]
        oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), CKS) for t, g in H.groupby('t')], chunksize=2) for r in L_]
    OLc = pd.DataFrame(oc); OLc = OLc[OLc.neden.isna()].drop(columns=['neden']) if 'neden' in OLc else OLc
    OLc = OLc.merge(H[['rid', 'stop']], on='rid'); OLy = pd.DataFrame(oy).drop(columns=['entry', 't1', 't2'])
    OK = pd.concat([OLc, OLy], ignore_index=True); OK = OK[OK.sec == '60_1.5_0_1'].drop(columns=['sec'])
    for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)   # 2 ayda H1 yok: NaN değil None olmalı
    kapan = {t: D[t].Close.to_dict() for t in Tp}; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01
    sut = ['t', 'gun', 'kaynak', 'hk', 'dur', 'tp', 'rid']; Pi = P.set_index('rid'); out['portfoy'] = {}

    def kos(ad, Y):
        S = PM.sec_ay(Y); T_ = S.merge(OK, on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
        try:
            cv, df_, atl = PM.portfoy(T_, r2a, kapan, 0.002, True, irx, gunler)
            yeni = [p for p in df_ if str(p.get('kaynak', '')).startswith('yeni')]
            o = dict(islem=int(len(df_)), yeni_islem=len(yeni), yeni_zararda=int(sum(float(p['kar']) < 0 for p in yeni)), nakitten_atlanan=int(atl),
                     tum_1996=PM.ist(cv, '1996-01-01', '2026-12-31'), A_1996_2009=PM.ist(cv, '1996-01-01', '2009-12-31'), B_2010_2026=PM.ist(cv, '2010-01-01', '2026-12-31'),
                     on_yil={f'{a}-{b}': PM.ist(cv, f'{a}-01-01', f'{b}-12-31')[0] for a, b in ((1996, 1999), (2000, 2009), (2010, 2019), (2020, 2026))})
        except Exception as ex_:
            o = dict(hata=f'{type(ex_).__name__}: {ex_}')
        out['portfoy'][ad] = o; print(ad, {k: v for k, v in o.items() if k != 'on_yil'}, o.get('on_yil'), flush=True)
    karar = {}
    for ad, c in EVR.items():
        base = H[H[c]][sut]; kos(f'2a · {ad} · taban', base)
        for nm in ['aday'] + [f'plasebo {r}' for r in range(3)]:
            Yn = Pi.loc[setler[(ad, nm)]].reset_index()[sut]; kos(f'2a · {ad} · VIX>30 {nm} · ek', pd.concat([base, Yn], ignore_index=True))
        b, e = out['portfoy'][f'2a · {ad} · taban'], out['portfoy'][f'2a · {ad} · VIX>30 aday · ek']
        pl = [out['portfoy'][f'2a · {ad} · VIX>30 plasebo {r} · ek'] for r in range(3)]
        if all('tum_1996' in x for x in [b, e] + pl):
            iyi = (e['A_1996_2009'][0] > b['A_1996_2009'][0] and e['B_2010_2026'][0] > b['B_2010_2026'][0]
                   and e['B_2010_2026'][0] > max(p['B_2010_2026'][0] for p in pl) and e['tum_1996'][1] >= b['tum_1996'][1] - 5)
            karar[ad] = 'açıkça iyi' if iyi else 'geçmedi'
        else: karar[ad] = 'hesaplanamadı'
    out['karar'] = karar; out['bugunku_evren_sinama40'] = dict(aday='27,0 / −39,4', taban='23,8 / −41,7', yeni_islem=41, donem='1993-2026')
    print('karar', karar)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_sp500_vix.json')); print('süre sn', round(time.time() - t0))
