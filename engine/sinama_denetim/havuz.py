import ortak as o, sys, time, concurrent.futures as cf, numpy as np, pandas as pd
u=sys.argv[1]; fazlar=[int(c) for c in sys.argv[2]]; bas=sys.argv[3]; cik=sys.argv[4] if len(sys.argv)>4 else u
D=o.yukle(u); spy=D['SPY'] if 'SPY' in D else o.yukle('u0')['SPY']; g=spy.index; T=[t for t in D if t not in('SPY','QQQ')]
if u=='u3':   # ayarda hiç kullanılmamış hisseler: yeterli geçmiş ve o gün likit olabilecekler
    T=[t for t in T if len(D[t])>=700 and (D[t].Close*D[t].Volume).rolling(20).mean().max()>=2e7]
if u=='sen': T=T[:200]
if u=='u3': T=T[:550]
print(u,len(T),flush=True); t0=time.time(); H=[]
with cf.ProcessPoolExecutor(4) as ex:
    for f in fazlar:
        n=0
        for L in ex.map(o.kur,[(t,D[t],spy,set(g[f::3]),bas) for t in T],chunksize=2): H+=[dict(k,faz=f) for k in L]
        print('faz',f,len(H),round(time.time()-t0),flush=True)
H=pd.DataFrame(H); H['gun']=pd.to_datetime(H.gun); H['dur']=H.gun.map(o.dur_(spy)); H['tp']=H.gun.map(pd.Series(np.arange(len(g)),index=g)); H['hk']=H.hk.fillna(0.0); H['rid']=np.arange(len(H))
ek=[]
for t,q in H.groupby('t'):
    d=D[t]; ek.append(pd.DataFrame(dict(rid=q.rid,dv20=(d.Close*d.Volume).rolling(20).mean().reindex(q.gun).to_numpy())))
H=H.merge(pd.concat(ek),on='rid')
if u=='u2':
    from sp500_vix import uye_maskesi
    DU=pd.read_csv(o.HER+'sp500_fiyat_durum.csv.gz',parse_dates=['bas','bit']); H['uye']=uye_maskesi(H,DU)
H.to_pickle(f'/tmp/sd/h_{cik}.pkl'); print('bitti',len(H),round(time.time()-t0))
