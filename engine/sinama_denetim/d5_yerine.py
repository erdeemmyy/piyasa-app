"""Aynı tesisat, farklı giriş: canlı listenin yerine başka bir giriş sinyali konur. Tarama günleri, piyasa kapısı (SPY 200/50), ilk 3 / ilk 1, süre, hedef mantığı,
risk, maliyet, bono ve nakit kuralı canlıyla birebir aynı (portfoy_mtm.yol + portföy). Geometri ortak: stop 2 ATR, hedefler 1,5R / 2,5R.
Aynı gün birden çok aday varsa seçim RASTGELE (20 tohum) ya da canlıdaki gibi hacim katına göre. Kendi geometrisiyle canlı ayrıca verilir."""
import d4_turnuva as d4, hizli as h, ortak as o, pandas as pd, numpy as np, sys
from concurrent.futures import ProcessPoolExecutor
u=sys.argv[1]; FAZ=int(sys.argv[2]) if len(sys.argv)>2 else 0; P={'2010-26':('2010-01-01','2026-12-31'),'2017-26':('2017-01-01','2026-12-31'),'1996-09':('1996-01-01','2009-12-31')}
if u in('u3','u3b') or FAZ: P.pop('1996-09')
E=h.Ev(u); dur=o.dur_(E.spy)
def kos(Y,O,L,key):
    S=(o.PM.sec_hafta if L=='2h' else o.PM.sec_ay)(Y,key=key); T=S.join(O[L],on='rid',how='inner'); T['sira']=T.groupby('gun').cumcount()
    if len(T)<30: return None
    c,_,TT=E.pf(T,h.r2h if L=='2h' else h.r2a); return c,TT
def is_(a):
    ad,L,s=a; Y=HV[ad]; k='hk' if s<0 else 'k2'
    if s>=0: Y=Y.assign(k2=np.random.default_rng(s).random(len(Y)))
    r=kos(Y,OL[ad],L,k)
    if r is None: return None
    c,T=r; al=T[T.alindi==1]; return dict(sinyal=ad,L=L,tohum=s,n=int((al.gun>='2010-01-01').sum()),**{f'{p}':h.ist(c,*z)[0] for p,z in P.items()},dd=h.ist(c,*P['2010-26'])[1],c=c)
X=pd.read_pickle(f'x_{u}.pkl'); g0=set(E.g[FAZ::3]); X=X.sort_values(['t','gun']).reset_index(drop=True)
AD=[c for c in X.columns if X[c].dtype==bool and not c.startswith('CANLI, ')]
son3=X[['t','gun']+AD].copy()
for ad in AD:
    if ad.startswith(('Rast','CANLI','Mom')): continue
    son3[ad]=son3.groupby('t')[ad].rolling(3,min_periods=1).max().to_numpy()>0
M=X.gun.isin(g0).to_numpy(); B=son3[M].reset_index(drop=True); B['rid']=np.arange(len(B)); 
rows=[]
for t,q in B.groupby('t'):
    d=E.D[t]; dd=o.TE.ind(d); C=d.Close.reindex(q.gun).to_numpy(); A=dd.ATR.reindex(q.gun).to_numpy(); v=(d.Volume/d.Volume.rolling(20).mean()).reindex(q.gun).to_numpy()
    rows.append(pd.DataFrame(dict(rid=q.rid,ref=C,stop=C-2*A,t1=C+3*A,t2=C+5*A,hk=v)))
B=B.merge(pd.concat(rows),on='rid'); B['hk']=B.hk.fillna(0); B=B[B.stop>0]; B['dur']=B.gun.map(dur); B['tp']=B.gun.map(E.gi)
HV={ad:B[B[ad]][['t','gun','hk','dur','tp','rid','ref','stop','t1','t2']] for ad in AD}
K=pd.read_pickle(f'h_{u}.pkl'); K=K[K.faz==FAZ] if u!='u2' or FAZ==0 else pd.read_pickle('h_u2_f12.pkl').query('faz==@FAZ'); K=K[K.dv20>=2e7]   # likidite şartı bütün girişlerde aynı, muafiyet yok
if u=='u2': K=K[K.uye]
KEN='CANLI kurulum, kendi stop/hedefiyle'
HV[KEN]=K[['t','gun','hk','dur','tp','rid','ref','stop','t1','t2']].assign(rid=lambda z:z.rid+10**8)
OL={}
def hazir():
    tum=pd.concat(HV.values()).drop_duplicates('rid'); Q=h.olaylar(E,tum,{k:h.CKS[k] for k in (h.KEY['2h'],h.KEY['2a'])})
    Q={L:Q[Q.sec==h.KEY[L]].drop(columns='sec').set_index('rid') for L in ('2h','2a')}
    for ad,Y in HV.items(): OL[ad]={L:Q[L][Q[L].index.isin(Y.rid)] for L in Q}
hazir(); [HV.__setitem__(a,Y.drop(columns=['stop','ref','t1','t2'])) for a,Y in list(HV.items())]
if __name__=='__main__':
    import multiprocessing as mp
    J=[(ad,L,s) for ad in HV for L in ('2h','2a') for s in range(-1,20)]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as ex: R=pd.DataFrame([r for r in ex.map(is_,J,chunksize=4) if r])
    R['faz']=FAZ; R.to_pickle(f'd5_{u}_f{FAZ}.pkl'); r=R[R.tohum>=0]; hz=R[R.tohum<0].set_index(['L','sinyal'])
    z=r.groupby(['L','sinyal']).agg(n=('n','median'),**{p:(p,'median') for p in P},alt=('2010-26',lambda x:x.quantile(.05)),ust=('2010-26',lambda x:x.quantile(.95)),dd=('dd','median')); z['hacim_sirali']=hz['2010-26']; z['hs_dd']=hz.dd
    print(u,'faz',FAZ); print(z.round(1).sort_values(['L','2010-26'],ascending=[True,False]).to_string())
