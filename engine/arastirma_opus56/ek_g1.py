"""SONRADAN EKLENEN kontrol (ön kayıtta yoktu, sonuç görüldükten sonra yazıldı): 2 ayda G1 'riski düşürüyor' ölçütünü geçti. Bu azalma durum ayrımından mı, yoksa yalnız
daha az işlem yapmaktan mı? (1) Aynı kapının 300 rastgele kaydırması, getiri/düşüş oranı iki dönemde ayrı ve birlikte. (2) Durumlara göre işlem başı R. Çıktı: sonuc_ek_g1.json"""
import json, concurrent.futures as cf, multiprocessing as mp
import canli_kapi as CK
from ortak import *
from strateji import farkt

if __name__ == '__main__':
    V = pickle.load(open(os.path.join(WK, 'veri.pkl'), 'rb')); D, D1 = V['D'], V['D1']; TT, irx = pickle.load(open(os.path.join(WK, 'canli.pkl'), 'rb')); X = durumlar(D1); gun = D1['SPY'].index
    ts = set().union(*[set(x.t) for x in TT.values()]); CK.G.update(T=TT, X=X, X20=X, X40=X, kapan={t: D[t].Close.to_dict() for t in ts}, ac=None, irx=irx, gun=gun[gun >= '1996-01-02']); out = {}
    KAY = [int(x) for x in np.random.default_rng(99).integers(250, len(gun) - 250, 300)]
    with cf.ProcessPoolExecutor(4, mp_context=mp.get_context('fork')) as ex: RR = {r[0]: r[1] for r in ex.map(CK.kos, [(f, '2a', 'G1', k) for k in [0] + KAY for f in (0, 1, 2)], chunksize=4)}
    o = lambda k, p: ist(ort([RR[(f, '2a', 'G1', k)] for f in (0, 1, 2)]), p); q = lambda x: x[0] / -x[1]
    g = {p: o(0, w) for p, w in dict(ana=ANA, eski=ESKI).items()}; pl = [(o(k, ANA), o(k, ESKI)) for k in KAY]
    out['kaydirma_300'] = dict(g1=g, ana_getiriden_iyi=sum(g['ana'][0] > a[0] for a, _ in pl), ana_dususten_iyi=sum(g['ana'][1] > a[1] for a, _ in pl), ana_orandan_iyi=sum(q(g['ana']) > q(a) for a, _ in pl),
        eski_getiriden_iyi=sum(g['eski'][0] > e[0] for _, e in pl), eski_dususten_iyi=sum(g['eski'][1] > e[1] for _, e in pl), eski_orandan_iyi=sum(q(g['eski']) > q(e) for _, e in pl),
        medyan=dict(ana=[float(np.median([a[i] for a, _ in pl])) for i in (0, 1)], eski=[float(np.median([e[i] for _, e in pl])) for i in (0, 1)]))
    for L in ('2h', '2a'):
        t = pd.concat([TT[(f, L)] for f in (0, 1, 2)]); t['durum'] = t.gun.map(X.durum); t['g1'] = t.gun.map(X.G1).astype(bool)
        for p, (a, z) in dict(ana=ANA, eski=ESKI).items():
            s = t[(t.gun >= a) & (t.gun <= z)]; ac, ka = s[s.g1], s[~s.g1]
            out[f'{L}_{p}'] = dict(islem_3faz=len(s), R=round(s.R.mean(), 3), durum={d: [len(x), round(x.R.mean(), 3)] for d, x in s.groupby('durum')}, g1_acik=round(ac.R.mean(), 3), g1_kapali=round(ka.R.mean(), 3), t_ay=farkt(list(zip(ac.gun, ac.R)), list(zip(ka.gun, ka.R))))
    json.dump(out, open(os.path.join(BU, 'sonuc_ek_g1.json'), 'w'), ensure_ascii=False, indent=1, default=float); print(json.dumps(out, ensure_ascii=False, default=str))
