"""ON_KAYIT_2.md: 2 aylık kural + durum kapısı + boştaki para SPY'de. Çıktı: sonuc_kapi_spy.json"""
import json, concurrent.futures as cf, multiprocessing as mp
import canli_kapi as CK, canli_esle as CE
from ortak import *
from tarihsel_sinama import veri
P = dict(ana=ANA, eski=ESKI, y2010_17=('2010-01-01', '2017-12-31'), y2018_26=('2018-01-01', '2026-12-31')); AD = ['canli', 'G1', 'K1', 'G1K1', 'K1_2x', 'G1K1_2x']


def alfa(e, sp, rf, p):
    k = lambda c: PM.aylik(c[(c.index >= p[0]) & (c.index <= p[1])]); m = pd.concat([k(e), k(sp), k(rf)], axis=1).dropna(); y, x = (m.iloc[:, 0] - m.iloc[:, 2]).to_numpy(), (m.iloc[:, 1] - m.iloc[:, 2]).to_numpy()
    b = np.cov(x, y)[0, 1] / x.var(ddof=1); a = y - b * x; return dict(beta=round(float(b), 2), alfa_yil=round(float(a.mean()) * 1200, 1), t=PM.nwt(a))


if __name__ == '__main__':
    V = pickle.load(open(os.path.join(WK, 'veri.pkl'), 'rb')); D1 = V['D1']; spy = D1['SPY']; sp = spy.Close; X = durumlar(D1); gun = spy.index[spy.index >= '1996-01-02']; out = dict(spy={p: ist(sp, w) for p, w in P.items()})
    KAY = [int(x) for x in np.random.default_rng(2026).integers(250, len(X) - 250, 200)]
    for u in ('U2', 'U0'):
        D, fn = (V['D'], 'canli.pkl') if u == 'U2' else (veri(), 'canli_u0.pkl')
        if not os.path.exists(os.path.join(WK, fn)): R, _ = CE.gercek([t for t in D if t != 'SPY']); CK.hazir(D, R, spy.index, [CE.FAZ[f] for f in (0, 1, 2)], fn)
        TT, irx = pickle.load(open(os.path.join(WK, fn), 'rb')); ts = set().union(*[set(x.t) for x in TT.values()]); rf = (1 + pd.Series(irx).reindex(gun).fillna(0) / 25200).cumprod()
        CK.G.update(T=TT, X=X, X20=X, X40=X, S={}, kapan={t: D[t].Close.to_dict() for t in ts}, ac=None, irx=irx, gun=gun, spyr=sp.pct_change().fillna(0).to_dict())
        with cf.ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex:
            RR = {r[0]: r for r in ex.map(CK.kos, [(f, '2a', a, 0) for a in AD for f in (0, 1, 2)] + [(f, '2a', 'G1K1', k) for k in KAY for f in (0, 1, 2)], chunksize=4)}
        E = {a: ort([RR[(f, '2a', a, 0)][1] for f in (0, 1, 2)]) for a in AD}; o = {}
        for a in AD:
            o[a] = dict({p: ist(E[a], w) for p, w in P.items()}, faz_ana=[ist(RR[(f, '2a', a, 0)][1], ANA) for f in (0, 1, 2)], faz_eski=[ist(RR[(f, '2a', a, 0)][1], ESKI) for f in (0, 1, 2)], hisse_payi=round(float(np.mean([RR[(f, '2a', a, 0)][3] for f in (0, 1, 2)])), 2),
                        t_spy={p: ayt(E[a], sp, w) for p, w in P.items()}, alfa={p: alfa(E[a], sp, rf, w) for p, w in P.items()})
        o['fark_t'] = {n: {p: ayt(E[a], E[b], w) for p, w in P.items()} for n, a, b in (('Y-K', 'G1K1', 'K1'), ('K-C', 'K1', 'canli'), ('Y-C', 'G1K1', 'canli'), ('Y-K 2x', 'G1K1_2x', 'K1_2x'))}
        o['fark_t']['Y-K faz'] = {p: [ayt(RR[(f, '2a', 'G1K1', 0)][1], RR[(f, '2a', 'K1', 0)][1], P[p]) for f in (0, 1, 2)] for p in ('ana', 'eski')}
        pl = [ort([RR[(f, '2a', 'G1K1', k)][1] for f in (0, 1, 2)]) for k in KAY]; o['kaydirma'] = {}
        for p in ('ana', 'eski'):
            s = [ist(x, P[p]) for x in pl]; o['kaydirma'][p] = dict(medyan=[round(float(np.median([x[i] for x in s])), 1) for i in (0, 1)], getiriden_iyi=int(sum(o['G1K1'][p][0] > x[0] for x in s)), dususten_iyi=int(sum(o['G1K1'][p][1] > x[1] for x in s)), n=len(s))
        out[u] = o; print(u, json.dumps(o, ensure_ascii=False, default=float), flush=True)
    json.dump(out, open(os.path.join(BU, 'sonuc_kapi_spy.json'), 'w'), ensure_ascii=False, indent=1, default=float); print(out['spy'])
