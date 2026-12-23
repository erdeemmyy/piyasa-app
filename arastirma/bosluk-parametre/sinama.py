"""Boşluk bilgisi canlı kurala parametre (on-kayit.md). Kullanım: python sinama.py U0|U2 MOTOR_ABD_ENGINE_KLASORU
Motor ABD Sınama 49'un (filtre.py) düzenini kullanır; para hesabı portfoy_mtm içinde Decimal."""
import os, sys, time, json, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
ENG = os.path.abspath(sys.argv[2]); SA_ = os.path.join(ENG, 'sinama_abd'); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [SA_, ENG]
import portfoy_mtm as PM, sp500_yarim as SY, canli_esle as CE, baz_hat as BH, trade_engine as TE
from tarihsel_sinama import veri
from yakin_donem import plasebo_bayrak
ADAY = ['S1', 'S2', 'S3', 'S4', 'S5', 'K1']; NPL = 20; SON = '2026-12-18'; G = {}


def bosluk(O, H, L, C, A, j):
    """j. günün kapanışında bilinen boşluklar: (son 5 gün büyüklük/ATR, son 5 gün tabanı, 60 gün en yakın taban, 250 gün en yakın tavan)."""
    g5 = np.nan; t5 = np.nan; tab = np.nan; tav = np.nan; mn = np.inf; mx = -np.inf
    for i in range(j, max(j - 250, 1), -1):
        mn = min(mn, L[i]); mx = max(mx, H[i]); pc = C[i - 1]; a = A[i - 1]
        if not a > 0: continue
        b = (O[i] - pc) / a
        if b >= .5 and mn > pc and j - i < 60:
            if not tab == tab: tab = pc
            if j - i < 5 and not t5 == t5: t5 = pc; g5 = b
        if b <= -.5 and mx < pc and not tav == tav: tav = pc
        if tab == tab and tav == tav: break
    return g5, t5, tab, tav


def yolk(k, dd, n, tk, h1sat, sev):
    """portfoy_mtm.yol (açılış girişi) + kapanış sev altına inerse kapanışta çık."""
    r = PM.yol(k, dd, n, tk, h1sat, True)
    if r is None or not sev == sev: return r
    gt, e, h1t, h1f, ct, cf_, an, acik = r; C = dd.Close.to_numpy(); a = dd.index.get_loc(gt); z = dd.index.get_loc(ct)
    alt = np.flatnonzero(C[a:z] < sev)                       # canlı çıkıştan önceki kapanışlar
    if not len(alt): return r
    i = a + alt[0]; t = dd.index[i]; yari = h1t is not None and h1t <= t
    return gt, e, h1t if yari else None, h1f if yari else None, t, C[i], 'kapanis', False


def olay(a):
    t, d, R = a; out = []; oz = []
    try:
        dd = TE.ind(d); O, H, L, C = (dd[c].to_numpy(float) for c in ('Open', 'High', 'Low', 'Close')); A = dd.ATR.to_numpy(float); ix = dd.index; bel = {}
        for k in R:
            j = ix.searchsorted(k['gun'])
            if j >= len(ix) or ix[j] != k['gun'] or not A[j] > 0: continue
            o = C[j] / k['ref']                              # kurulum dosyası daha eski fiyat düzeltmesiyle yazılmış olabilir
            for c in ('entry', 'stop', 't1', 't2', 'ref'): k[c] *= o
            if j not in bel: bel[j] = bosluk(O, H, L, C, A, j)
            g5, t5, tab, tav = bel[j]; atr = A[j]; ref = k['ref']; oz.append(dict(rid=k['rid'], olcek=o, taze=g5 == g5, yakin=ref - tab <= 2 * atr))
            for sec, (n, tk, h, ac) in CE.CKS.items():
                def ekle(ad, kk, r):
                    if r: out.append(dict(rid=k['rid'], sec=f'{sec}|{ad}', stop=kk['stop'], giris_t=r[0], giris_f=r[1], h1_t=r[2], h1_f=r[3], cikis_t=r[4], cikis_f=r[5], cikis_an=r[6], acik=r[7], giris_an='acilis', degisti=ad != 'baz' and (kk is not k or r != rb)))
                rb = PM.yol(k, dd, n, tk, h, ac); ekle('baz', k, rb)
                k4 = dict(k, stop=tab - .1 * atr) if .5 * atr <= ref - tab <= 3 * atr else k
                ekle('S4', k4, PM.yol(k4, dd, n, tk, h, ac) if k4 is not k else rb)
                t2 = ref + tk * (k['t2'] - ref); u = ref + (tav - ref) / tk
                k5 = dict(k, t1=min(k['t1'], u), t2=u) if ref + atr <= tav < t2 else k
                ekle('S5', k5, PM.yol(k5, dd, n, tk, h, ac) if k5 is not k else rb)
                ekle('K1', k, yolk(k, dd, n, tk, h, t5))
    except Exception as ex: print('olay hata', t, type(ex).__name__, ex, flush=True)
    return out, oz


def calis(a):
    f, L_, var, rep = a; g = G[f]; Y = g['H']; Y = Y[Y.lik_ok]; Y = Y[~Y.form] if L_ == '2a' else Y; key = 'hk'
    if var in ('S1', 'S2'):
        m = Y['taze' if var == 'S1' else 'yakin'].astype(bool)
        if rep >= 0: m = pd.Series(plasebo_bayrak(Y.assign(_f=m.to_numpy()), '_f', 1000 * rep + 31 + f), index=Y.index).astype(bool)
        if var == 'S1': Y = Y.assign(sk=Y.hk + 1e6 * m); key = 'sk'
        else: Y = Y[~m]
    Y = Y[CE.SUT + ['yakin'] + (['sk'] if key == 'sk' else [])]
    S = PM.sec_hafta(Y, N=3, key=key) if L_ == '2h' else PM.sec_ay(Y, key=key, N=1)
    ad = var if var in ('S4', 'S5', 'K1') else 'baz'
    T_ = S.merge(g['OK'][g['OK'].sec == f'{CE.LKEY[L_]}|{ad}'].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    tb = (lambda k: 0.01) if L_ == '2h' else (lambda k: 0.02 if k['dur'] == 'normal' else 0.01)
    rf = (lambda k: tb(k) * (0.5 if k['yakin'] else 1.0)) if var == 'S3' else tb
    cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], 0.002, True, G['irx'], G['gunler'])
    e = T_[T_.gun >= '2010-01-01']; pay = float((e.degisti if var in ('S4', 'S5', 'K1') else e.yakin if var == 'S3' else e.rid.isin(g['taze' if var == 'S1' else 'yakinset'])).mean())
    return a, (cv, len(e), round(100 * pay, 1))


def main(u):
    t0 = time.time(); D0 = {t: d[d.index <= SON] for t, d in veri().items()}; spy = D0['SPY']; gunler = spy.index; G['gunler'] = gunler
    hv = pd.read_csv(f'{SA_}/hedge_veri.csv.gz', parse_dates=['Date']).set_index('Date'); G['irx'] = hv['^IRX'].dropna().reindex(gunler).ffill().shift(1).to_dict()
    if u == 'U2':
        DU = pd.read_csv(f'{SA_}/sp500_fiyat_durum.csv.gz'); Tp = sorted(DU[DU.fiyatli].t.unique()); D = SY.indir(Tp); T = [t for t in Tp if t in D]; dosya = {f: f'{SA_}/kurulum_u2_f{f}.csv.gz' for f in BH.FAZ}
    else: D = D0; T = [t for t in D0 if t != 'SPY']; dosya = {f: f'{SA_}/{CE.FAZ[f]}' for f in BH.FAZ}
    R, _ = CE.gercek(T); print(u, 'hisse', len(T), 'gerçek', len(R), 'sn', round(time.time() - t0), flush=True); kapan = {t: D[t].Close.to_dict() for t in T}
    for f in BH.FAZ:
        H = pd.read_csv(dosya[f], parse_dates=['gun']); H = H[H.t.isin(D.keys()) & (H.gun >= CE.BAS)].reset_index(drop=True); H['rid'] = np.arange(len(H)); H['hk'] = H.hk.fillna(0.0); H = CE.bayrak(H, R, CE.MUAF)
        with cf.ProcessPoolExecutor() as ex: Z = list(ex.map(olay, [(t, D[t], g_.to_dict('records')) for t, g_ in H.groupby('t')], chunksize=4))
        OK = pd.DataFrame([r for z in Z for r in z[0]]); OZ = pd.DataFrame([r for z in Z for r in z[1]])
        for c in ('h1_t', 'h1_f'): OK[c] = OK[c].astype(object).where(OK[c].notna(), None)
        H = H.merge(OZ, on='rid', how='left'); print(u, f, 'kurulum', len(H), 'eşleşmeyen', int(H.olcek.isna().sum()), 'ölçek sapması >%2', int((H.olcek - 1).abs().gt(.02).sum()), 'taze', round(H.taze.mean(), 3) if H.taze.notna().all() else round(H.taze.dropna().astype(float).mean(), 3), 'yakın', round(H.yakin.dropna().astype(float).mean(), 3), 'sn', round(time.time() - t0), flush=True)
        H['taze'] = H.taze.eq(True); H['yakin'] = H.yakin.eq(True)
        G[f] = dict(H=H, OK=OK, kapan=kapan, taze=set(H[H.taze].rid), yakinset=set(H[H.yakin].rid))
    is_ = [(f, L_, v, -1) for f in BH.FAZ for L_ in ('2h', '2a') for v in ['baz'] + ADAY] + [(f, L_, v, r) for f in BH.FAZ for L_ in ('2h', '2a') for v in ('S1', 'S2') for r in range(NPL)]
    with cf.ProcessPoolExecutor(mp_context=mp.get_context('fork')) as ex: RR = dict(ex.map(calis, is_, chunksize=2))
    sat = []
    for L_ in ('2h', '2a'):
        base = [RR[(f, L_, 'baz', -1)][0] for f in BH.FAZ]; ob = BH.ort_egri(base)
        for v in ['baz'] + ADAY:
            cv = [RR[(f, L_, v, -1)][0] for f in BH.FAZ]; oc = BH.ort_egri(cv)
            for p, (a, z) in CE.PEN.items():
                c, dd = PM.ist(oc, a, z); r = dict(grup=u, liste=L_, aday=v, donem=p, yillik=c, dusus=dd, fazlar=' · '.join(str(PM.ist(x, a, z)[0]) for x in cv))
                if v != 'baz':
                    q = BH.fark(oc, ob, a, z); r |= dict(fark=round(c - PM.ist(ob, a, z)[0], 1), t=q['t'], boot90=str(q['boot90']), iyi_faz=sum(PM.ist(x, a, z)[0] > PM.ist(b, a, z)[0] for x, b in zip(cv, base)))
                    if v in ('S1', 'S2'):
                        ps = [PM.ist(BH.ort_egri([RR[(f, L_, v, k)][0] for f in BH.FAZ]), a, z)[0] for k in range(NPL)]; r |= dict(plasebo=float(np.median(ps)), p=round((sum(x >= c for x in ps) + 1) / (NPL + 1), 3))
                r |= dict(islem=RR[(0, L_, v, -1)][1], etkilenen_pay=RR[(0, L_, v, -1)][2] if v != 'baz' else None); sat.append(r)
    X = pd.DataFrame(sat); X.to_csv(f'{HERE}/sonuc_{u}.csv', index=False); pd.set_option('display.width', 260, 'display.max_columns', 30)
    print(X[X.donem.isin(['ANA_2010_2026', 'ESKI_1996_2009'])].to_string()); print('süre', round(time.time() - t0))


if __name__ == '__main__': main(sys.argv[1])
