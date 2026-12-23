"""1. bölüm: canlı 2h/2a kuralına yazının kapıları, sağlık oranı, devre kesicisi ve kendi adaylarım (ON_KAYIT.md). Çıktı: sonuc_canli.json"""
import json, time, concurrent.futures as cf, multiprocessing as mp
from ortak import *
import canli_esle as CE
NP = int(os.environ.get('NP', 100)); ISCI = 4; G = {}
RISK = {'2h': lambda k: 0.01, '2a': lambda k: 0.02 if k['dur'] == 'normal' else 0.01}


def hazir(D, R, gun, dosya, cikti):
    hv = pd.read_csv(os.path.join(SA_DIR, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date'); irx = hv['^IRX'].dropna().reindex(gun).ffill().shift(1).to_dict()
    out = {}
    for f in (0, 1, 2):
        H = pd.read_csv(os.path.join(SA_DIR, dosya[f]), parse_dates=['gun']); H = H[H.t.isin(D.keys()) & (H.gun >= CE.BAS)].reset_index(drop=True)
        H['rid'] = np.arange(len(H)); H['hk'] = H.hk.fillna(0.0); H = CE.bayrak(H, R, CE.MUAF); Y0 = H[H.lik_ok]
        S = {'2h': PM.sec_hafta(Y0[CE.SUT], N=3), '2a': PM.sec_ay(Y0[~Y0.form][CE.SUT], N=1)}
        for L, s in S.items():
            q = H[H.rid.isin(s.rid)]; ck = {CE.LKEY[L]: CE.CKS[CE.LKEY[L]]}
            with cf.ProcessPoolExecutor(ISCI) as ex: oc = [r for l in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), ck) for t, g in q.groupby('t')], chunksize=8) for r in l]
            OK = pd.DataFrame(oc); OK = OK[OK.neden.isna()].drop(columns=['neden']) if 'neden' in OK else OK
            T_ = s.merge(OK.drop(columns=['sec']), on='rid').merge(H[['rid', 'stop']], on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            for c in ('h1_t', 'h1_f'): T_[c] = T_[c].astype(object).where(T_[c].notna(), None)
            h1 = pd.to_numeric(T_.h1_f, errors='coerce'); x = np.where(h1.notna(), (h1 + T_.cikis_f) / 2, T_.cikis_f)
            T_['R'] = (x - T_.giris_f - 0.002 * T_.giris_f) / (T_.giris_f - T_.stop); out[(f, L)] = T_
    pickle.dump((out, irx), open(os.path.join(WK, cikti), 'wb'))


def saglik(T_):
    """Sinyal günü bilinen (o güne dek kapanmış) gölge işlemlerden sağlık çarpanı."""
    k = T_[~T_.acik.astype(bool)].sort_values('cikis_t'); ct = k.cikis_t.to_numpy(); r = k.R.to_numpy(); cs = np.r_[0, np.cumsum(r)]; o = {}
    for g in T_.gun.unique():
        b = np.searchsorted(ct, np.datetime64(g), 'right'); a = np.searchsorted(ct, np.datetime64(g) - np.timedelta64(30, 'D'), 'right')
        if b < 50 or b == a: o[g] = 1.0; continue
        uz = cs[b] / b; ky = (cs[b] - cs[a]) / (b - a); o[g] = 0.0 if uz <= 0 else (1.0 if ky / uz >= .8 else (.5 if ky / uz >= .4 else 0.0))
    return o


def kos(a):
    f, L, ad, k = a; T_ = G['T'][(f, L)]; X = G['X']; rf = RISK[L]; kw = {}
    kap = {'G1': X.G1, 'G1K1': X.G1, 'G1K2': X.G1, 'G1K1_2x': X.G1, 'G1_20': G['X20'].G1, 'G1_40': G['X40'].G1, 'G2': X.G1 & ~X.makro, 'G5': X.G1, 'K3': ~X.ters}.get(ad)
    if kap is not None:
        if k: kap = kaydir(kap, k)
        T_ = T_[T_.gun.map(kap).fillna(False).astype(bool)]
    if ad in ('G3', 'G5'):
        s = pd.Series(G['S'][(f, L)]).sort_index()
        if k: s = kaydir(s, k // 3)
        T_ = T_.assign(olcek=T_.gun.map(s)); T_ = T_[T_.olcek > 0]
    if ad in ('G4', 'G4_20', 'G4v', 'G5'):
        vk = X.rvyuz >= 90; kw['vkis'] = (kaydir(vk, k) if k else vk).to_dict()
    if ad in ('G4', 'G4p', 'G5'): kw['kesici'] = 5
    if ad == 'G4_20': kw['kesici'] = 20
    if ad == 'G6': rf0 = rf; rf = lambda q: rf0(q) / 2
    if ad.startswith('sabit'): c = float(ad[5:]); T_ = T_.assign(olcek=c)
    if ad in ('K1', 'K2', 'G1K1', 'G1K2', 'K1_2x', 'G1K1_2x'): kw['spyr'] = G['spyr']; kw['spyizin'] = None if not ad.endswith('K2') else X.sma200.shift(1).fillna(False).to_dict()
    olc = []; cv, say = pf(T_, rf, G['kapan'], 0.004 if ad.endswith('_2x') else 0.002, G['irx'], G['gun'], G['ac'], olc=olc, gecis=0.001 if ad.endswith('_2x') else 0.0005, **kw)
    return a, cv, say, float(np.mean(olc)), len(T_)


if __name__ == '__main__':
    t0 = time.time()
    V = pickle.load(open(os.path.join(WK, 'veri.pkl'), 'rb'))
    if not os.path.exists(os.path.join(WK, 'canli.pkl')): hazir(V['D'], V['R'], V['D1']['SPY'].index, [f'kurulum_u2_f{f}.csv.gz' for f in (0, 1, 2)], 'canli.pkl')
    print('hazır', round(time.time() - t0), flush=True); D1 = V['D1']; spy = D1['SPY']; TT, irx = pickle.load(open(os.path.join(WK, 'canli.pkl'), 'rb')); D = V['D']
    ts = set().union(*[set(x.t) for x in TT.values()]); O = {t: D[t].Open.to_dict() for t in ts}
    X = durumlar(D1); G.update(T=TT, X=X, X20=durumlar(D1, .2), X40=durumlar(D1, .4), S={k: saglik(v) for k, v in TT.items()}, kapan={t: D[t].Close.to_dict() for t in ts},
        ac=lambda t, d: O[t].get(d), irx=irx, gun=spy.index[spy.index >= '1996-01-02'], spyr=spy.Close.pct_change().fillna(0).to_dict())
    b0 = PM.portfoy(TT[(0, '2a')].assign(kaynak=''), RISK['2a'], G['kapan'], .002, True, irx, G['gun'])[0]; b1 = kos((0, '2a', 'canli', 0))[1]
    print('portfoy_mtm ile en büyük fark', float((b0 - b1).abs().max()), 'sn', round(time.time() - t0), flush=True); assert (b0 - b1).abs().max() < 1e-9
    if os.environ.get('DENE'): t1 = time.time(); kos((0, '2h', 'G4', 0)); print('tek koşu', time.time() - t1); sys.exit()
    AD = ['canli', 'canli_2x', 'G1', 'G1_20', 'G1_40', 'G2', 'G3', 'G4', 'G4_20', 'G4v', 'G4p', 'G5', 'G6', 'K1', 'K2', 'K3'] + [f'sabit{c}' for c in (.1, .2, .3, .4, .5, .6, .7, .8, .9)]
    KAY = [int(x) for x in np.random.default_rng(56).integers(250, len(spy) - 250, NP)]; PL = ('G1', 'G3', 'G4v', 'K3')
    is_ = [(f, L, a, 0) for a in AD for L in ('2h', '2a') for f in (0, 1, 2)] + [(f, L, a, k) for a in PL for k in KAY for L in ('2h', '2a') for f in (0, 1, 2)]
    with cf.ProcessPoolExecutor(ISCI, mp_context=mp.get_context('fork')) as ex: RR = {r[0]: r[1:] for r in ex.map(kos, is_, chunksize=4)}
    print('koşu', len(RR), 'sn', round(time.time() - t0), flush=True)
    pickle.dump({k: v[0] for k, v in RR.items() if k[3] == 0}, open(os.path.join(WK, 'egriler_canli.pkl'), 'wb')); sp = spy.Close
    out = dict(spy=dict(ana=ist(sp, ANA), eski=ist(sp, ESKI)), durum={p: X.durum[(X.index >= a) & (X.index <= b)].value_counts(normalize=True).round(3).to_dict() for p, (a, b) in dict(ana=ANA, eski=ESKI).items()},
               g1_acik=round(float(X.G1[X.index >= '2010'].mean()), 3), dar_chop=round(float((X.dar_chop & X.CHOP)[X.index >= '2010'].sum() / X.CHOP[X.index >= '2010'].sum()), 3), liste={})
    for L in ('2h', '2a'):
        E = {a: ort([RR[(f, L, a, 0)][0] for f in (0, 1, 2)]) for a in AD}; o = {}; b = E['canli']
        sab = {p: sorted([(ist(E[a], q)[1], ist(E[a], q)[0]) for a in AD if a.startswith('sabit') or a == 'canli']) for p, q in dict(ana=ANA, eski=ESKI).items()}
        for a in AD:
            fz = [ist(RR[(f, L, a, 0)][0], ANA)[0] for f in (0, 1, 2)]; r = dict(ana=ist(E[a], ANA), eski=ist(E[a], ESKI), faz=fz, t=None if a == 'canli' else ayt(E[a], b, ANA),
                 t_eski=None if a == 'canli' else ayt(E[a], b, ESKI), t_spy=ayt(E[a], sp, ANA), yatirim=round(np.mean([RR[(f, L, a, 0)][2] for f in (0, 1, 2)]), 3), islem=[RR[(f, L, a, 0)][3] for f in (0, 1, 2)], say=RR[(0, L, a, 0)][1])
            r['ayni_dususte_sabit'] = {p: round(float(np.interp(r[p][1], [x for x, _ in sab[p]], [y for _, y in sab[p]])), 1) for p in ('ana', 'eski')}
            if a in PL:
                pl = [ort([RR[(f, L, a, k)][0] for f in (0, 1, 2)]) for k in KAY]; ps = [ist(x, ANA) for x in pl]
                r['kaydirma'] = dict(getiri_medyan=round(float(np.median([x[0] for x in ps])), 1), getiriden_iyi=int(sum(r['ana'][0] > x[0] for x in ps)), dusus_medyan=round(float(np.median([x[1] for x in ps])), 1), dususten_iyi=int(sum(r['ana'][1] > x[1] for x in ps)))
            o[a] = r; print(L, a, json.dumps(r, ensure_ascii=False, default=str), flush=True)
        out['liste'][L] = o
    json.dump(out, open(os.path.join(BU, 'sonuc_canli.json'), 'w'), ensure_ascii=False, indent=1, default=float); print({k: v for k, v in out.items() if k != 'liste'}, 'sn', round(time.time() - t0))
