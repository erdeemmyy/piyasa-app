"""Motor-ABD sınaması 50: KADEMELİ RİSK ve EKSİK ÇIKIŞLAR (plan 2. bölüm, "rejim geçişinde kademeli risk" ve "çıkış varyantları"). Yalnız rapor.
Tek değişken: baz hattan (baz_hat.py) her seferinde bir şey değişir. Sınama 44'te ölçülen 8 çıkış (erken çık, uzat, trendde uzat, EMA10) tekrarlanmaz.
Kademeli risk (canlı: 2a %2, SPY 200 altı & 50 üstü %1, ikisinin altı AL yok; 2h %1, ikisinin altı AL yok). Çarpan m ∈ [0, 1] önceki günün verisiyle; m = 0 ise AL yok:
  R1  SPY'nin 200 g ortalamasına uzaklığı: m = kırp(1 + 10 × (SPY/SMA200 − 1), 0, 1) (ortalamada 1, %5 altında 0,5, %10 altında 0); ikili eşik kalkar
  R2  SMA50 eğimi ve VIX: m = (SMA50 son 20 günde yükseliyorsa 1, değilse 0,5) × (VIX > 25 ise 0,5); her zaman AL var
  R3  oynaklık hedefi: m = kırp(%15 / SPY 20 g yıllık oynaklığı, 0,25, 1); her zaman AL var
  Taban risk 2a %2, 2h %1 (m ile çarpılır).
Çıkışlar (risk ve seçim canlı):
  X1  sabit süre: hedef yok, yarı satış yok, uzatma yok; stop ya da süre sonu (2h 10 g, 2a 60 g)
  X2  kırılım seviyesinin altına kalıcı dönüş: girişten sonra 2 kapanış üst üste kırılım seviyesinin (kurulum 'entry') altındaysa kapanışta çık (diğer kurallar canlı)
  X3  ATR ile başa baş kilidi: fiyat giriş + 1 ATR'ye değince stop girişe çekilir (diğer kurallar canlı)
Gruplar U0, U2; üç başlangıç günü ayrı + ortalama; ANA 2010-2026 karar. Bağımlı: canli_esle (süzgeç), baz_hat (eğri ortalaması, fark).
Çıktı: sonuc_risk_cikis_<grup>.json."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import sp500_yarim as SY
import canli_esle as CE
import baz_hat as BH
import trade_engine as TE
from tarihsel_sinama import veri

RISK = ['R1', 'R2', 'R3']
CIK = {'X1': dict(sabit=True), 'X2': dict(kirilim=2), 'X3': dict(be=1.0)}
G = {}


def yol3(k, dd, n, tk, h1sat, ay):
    """portfoy_mtm.yol (açılış girişi) + X1/X2/X3 seçenekleri. Dönüş biçimi yol ile aynı."""
    g = k['ref']; st = k['stop']; t1 = g + tk * (k['t1'] - g); t2 = g + tk * (k['t2'] - g); lvl = k['entry']
    i0 = dd.index.searchsorted(pd.Timestamp(k['gun']), side='right'); O, H, L, C = dd.Open.values, dd.High.values, dd.Low.values, dd.Close.values
    E20 = dd.EMA20.values; A = dd.ATR.values; ix = dd.index
    if i0 >= len(C): return None
    e = O[i0]
    if not (e > st) or e >= t1: return None
    gt = ix[i0]; h1 = None; son = i0 + n; iz = False; uz = False; i = i0; alt = 0
    sabit = ay.get('sabit'); kir = ay.get('kirilim'); be = ay.get('be'); be_s = e + be * A[i0 - 1] if be else None
    def f(x, j, an, acik=False): return (gt, e, h1[0] if h1 else None, h1[1] if h1 else None, ix[min(j, len(C) - 1)], x, an, acik)
    while i < min(son, len(C)):
        o, hh, l, c = O[i], H[i], L[i], C[i]
        if o <= st and i != i0: return f(o, i, 'acilis')
        if l <= st: return f(st, i, 'gun')
        if not sabit:
            if not iz and hh >= t2:
                if h1 is None and h1sat: h1 = (ix[i], t1)
                if c > E20[i]: iz = True; st = max(st, t1); son = max(son, i + 1 + n)
                else: return f(t2, i, 'gun')
            elif h1 is None and h1sat and hh >= t1: h1 = (ix[i], t1)
            if iz: st = max(st, c - 2 * A[i])
        if be and hh >= be_s: st = max(st, e)
        if kir and not iz:
            alt = alt + 1 if c < lvl else 0
            if alt >= kir: return f(c, i, 'kapanis')
        i += 1
        if i == son and i < len(C):
            cb = C[i - 1]
            if iz or sabit: return f(cb, i - 1, 'kapanis')
            if cb > g and not uz: uz = True; st = max(st, g); son = i + n; continue
            return f(cb, i - 1, 'kapanis')
    return f(C[-1], len(C) - 1, 'kapanis', True)


def olay3(a):
    t, d, R = a; out = []
    try:
        dd = TE.ind(d)
        for k in R:
            for ad, ay in CIK.items():
                for sec, (n, tk, h, _) in CE.CKS.items():
                    r = yol3(k, dd, n, tk, h, ay)
                    if r: out.append(dict(rid=k['rid'], sec=f'{sec}|{ad}', giris_t=r[0], giris_f=r[1], h1_t=r[2], h1_f=r[3], cikis_t=r[4], cikis_f=r[5], cikis_an=r[6], acik=r[7], giris_an='acilis'))
    except Exception as ex: print('olay3 hata', t, type(ex).__name__, ex, flush=True)
    return out


def calis(a):
    f, L_, var, rep = a; g = G[f]; Y = g['H']
    Y = Y[Y.lik_ok]; Y = Y[~Y.form] if L_ == '2a' else Y
    Y = Y[CE.SUT]; taban = 0.01 if L_ == '2h' else 0.02; sec = CE.LKEY[L_]
    if var in RISK:
        m = G['M'][var]; Y = Y.assign(m=Y.gun.map(m).fillna(0.0).to_numpy()); Y = Y[Y.m > 0].assign(dur='normal')
        rf = lambda k: taban * float(m.get(k['gun'], 0.0))
    else:
        rf = (lambda k: 0.01) if L_ == '2h' else (lambda k: 0.02 if k['dur'] == 'normal' else 0.01)
        if var in CIK: sec = f'{sec}|{var}'
    S = PM.sec_hafta(Y, N=3) if L_ == '2h' else PM.sec_ay(Y, N=1)
    T_ = S.merge(g['OK'][g['OK'].sec == sec].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    try:
        cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], 0.002, True, G['irx'], G['gunler']); return a, cv
    except Exception as ex:
        print('portföy hata', a, type(ex).__name__, ex, flush=True); return a, None


def main(u):
    t0 = time.time(); D0 = veri(); spy = D0['SPY']; gunler = spy.index; G['gunler'] = gunler
    hv = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); G['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    s = spy.Close; vix = hv['^VIX'].reindex(gunler).ffill()
    m1 = (1 + 10 * (s / s.rolling(200).mean() - 1)).clip(0, 1)
    s50 = s.rolling(50).mean(); m2 = np.where(s50 > s50.shift(20), 1.0, 0.5) * np.where(vix > 25, 0.5, 1.0); m2 = pd.Series(m2, index=gunler)
    m3 = (0.15 / (s.pct_change().rolling(20).std() * np.sqrt(252))).clip(0.25, 1)
    G['M'] = {k: v.shift(1).fillna(0.0).to_dict() for k, v in (('R1', m1), ('R2', m2), ('R3', m3))}      # önceki günün bilgisi
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    if u == 'U2':
        Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]; dosya = {f: os.path.join(HERE, f'kurulum_u2_f{f}.csv.gz') for f in BH.FAZ}
    else:
        D = D0; T = [t for t in D0 if t != 'SPY']; dosya = {f: os.path.join(HERE, CE.FAZ[f]) for f in BH.FAZ}
    R, _ = CE.gercek(T); print(u, 'hisse', len(T), 'gerçek', len(R), 'sn', round(time.time() - t0), flush=True)
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], grup=u, pencere=CE.PEN,
               carpan_ort={k: round(float(pd.Series(v)[pd.Series(v).index >= pd.Timestamp('2010-01-01')].mean()), 3) for k, v in G['M'].items()}, ortalama={})
    for f in BH.FAZ:
        H = pd.read_csv(dosya[f], parse_dates=['gun']); H = H[H.t.isin(D.keys()) & (H.gun >= CE.BAS)].reset_index(drop=True); H['rid'] = np.arange(len(H)); H['hk'] = H.hk.fillna(0.0)
        H = CE.bayrak(H, R, CE.MUAF)
        with cf.ProcessPoolExecutor() as ex:
            oc = [r for L_ in ex.map(PM.olay, [(t, D[t], g_.to_dict('records'), CE.CKS) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
            o3 = [r for L_ in ex.map(olay3, [(t, D[t], g_.to_dict('records')) for t, g_ in H.groupby('t')], chunksize=2) for r in L_]
        OK = pd.DataFrame(oc); OK = OK[OK.neden.isna()].drop(columns=['neden']) if 'neden' in OK else OK
        OK = pd.concat([OK, pd.DataFrame(o3)], ignore_index=True).merge(H[['rid', 'stop']], on='rid')
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        G[f] = dict(H=H, OK=OK, kapan={t: D[t].Close.to_dict() for t in T}); print(u, 'faz', f, len(H), 'sn', round(time.time() - t0), flush=True)
    is_ = [(f, L_, v, -1) for f in BH.FAZ for L_ in ('2h', '2a') for v in ['baz'] + RISK + list(CIK)]
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(calis, is_, chunksize=1))
    for L_ in ('2h', '2a'):
        base = [RR[(f, L_, 'baz', -1)] for f in BH.FAZ]; ob = BH.ort_egri(base)
        for v in RISK + list(CIK):
            cv = [RR[(f, L_, v, -1)] for f in BH.FAZ]
            if any(c is None for c in cv): out['ortalama'][f'{L_} · {v}'] = dict(hata='portföy hesaplanamadı'); continue
            oc = BH.ort_egri(cv); o = {}
            for p, (a, z) in CE.PEN.items():
                o[p] = dict(uc_gun_ort=PM.ist(oc, a, z), baz=PM.ist(ob, a, z), faz=[PM.ist(c, a, z) for c in cv], baz_faz=[PM.ist(c, a, z) for c in base],
                            baza_gore=BH.fark(oc, ob, a, z), bazdan_iyi_faz=int(sum(PM.ist(c, a, z)[0] > PM.ist(b, a, z)[0] for c, b in zip(cv, base))))
            out['ortalama'][f'{L_} · {v}'] = o; print(u, L_, v, json.dumps(o['ANA_2010_2026'], ensure_ascii=False), flush=True)
    RU.yaz_json(out, os.path.join(HERE, f'sonuc_risk_cikis_{u}.json')); print('süre sn', round(time.time() - t0), flush=True)
