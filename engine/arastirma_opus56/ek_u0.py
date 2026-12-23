"""SONRADAN EKLENEN kontroller (ön kayıtta yoktu): (1) 2 ayda G1 kapısı bizim canlı hisse havuzunda (U0: bugün yaşayan hisseler, düzey yukarı yanlı; yalnız kapılı-kapısız farkı okunur).
(2) U2'de G1 ile boştaki nakdi SPY'de tutmak birlikte (G1K1, G1K2). Çıktı: sonuc_ek_u0.json"""
import json, concurrent.futures as cf, multiprocessing as mp
import canli_kapi as CK, canli_esle as CE
from ortak import *
from tarihsel_sinama import veri

if __name__ == '__main__':
    V = pickle.load(open(os.path.join(WK, 'veri.pkl'), 'rb')); D1 = V['D1']; spy = D1['SPY']; X = durumlar(D1); out = {}
    KAY = [int(x) for x in np.random.default_rng(77).integers(250, len(X) - 250, 100)]
    for u in ('U2', 'U0'):
        if u == 'U2': D, fn = V['D'], 'canli.pkl'
        else:
            D = veri(); fn = 'canli_u0.pkl'
            if not os.path.exists(os.path.join(WK, fn)): R, _ = CE.gercek([t for t in D if t != 'SPY']); print('U0', len(D), len(R), flush=True); CK.hazir(D, R, spy.index, [CE.FAZ[f] for f in (0, 1, 2)], fn)
        TT, irx = pickle.load(open(os.path.join(WK, fn), 'rb')); ts = set().union(*[set(x.t) for x in TT.values()])
        CK.G.update(T=TT, X=X, X20=X, X40=X, S={}, kapan={t: D[t].Close.to_dict() for t in ts}, ac=None, irx=irx, gun=spy.index[spy.index >= '1996-01-02'], spyr=spy.Close.pct_change().fillna(0).to_dict())
        AD = ['canli', 'G1'] + (['K1', 'K2', 'G1K1', 'G1K2'] if u == 'U2' else [])
        is_ = [(f, L, a, 0) for a in AD for L in ('2h', '2a') for f in (0, 1, 2)] + ([(f, '2a', 'G1', k) for k in KAY for f in (0, 1, 2)] if u == 'U0' else [])
        with cf.ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: RR = {r[0]: r[1] for r in ex.map(CK.kos, is_, chunksize=4)}
        for L in ('2h', '2a'):
            b = ort([RR[(f, L, 'canli', 0)] for f in (0, 1, 2)])
            for a in AD:
                e = ort([RR[(f, L, a, 0)] for f in (0, 1, 2)]); r = dict(ana=ist(e, ANA), eski=ist(e, ESKI), faz=[ist(RR[(f, L, a, 0)], ANA) for f in (0, 1, 2)], t=ayt(e, b, ANA) if a != 'canli' else None, t_spy=ayt(e, spy.Close, ANA))
                if u == 'U0' and L == '2a' and a == 'G1':
                    q = lambda x: x[0] / -x[1]; pl = [(ist(p, ANA), ist(p, ESKI)) for p in (ort([RR[(f, L, 'G1', k)] for f in (0, 1, 2)]) for k in KAY)]
                    r['kaydirma_100'] = dict(ana_oran=sum(q(r['ana']) > q(x) for x, _ in pl), eski_oran=sum(q(r['eski']) > q(x) for _, x in pl), ana_getiri=sum(r['ana'][0] > x[0] for x, _ in pl), ana_dusus=sum(r['ana'][1] > x[1] for x, _ in pl))
                out[f'{u} {L} {a}'] = r; print(u, L, a, json.dumps(r, default=float, ensure_ascii=False), flush=True)
    json.dump(out, open(os.path.join(BU, 'sonuc_ek_u0.json'), 'w'), ensure_ascii=False, indent=1, default=float)
