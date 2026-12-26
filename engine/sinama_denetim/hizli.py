"""portfoy_mtm.portfoy'un hızlı (float, numba) eşi: yalnız ARAŞTIRMA istatistiği için binlerce tekrar koşabilmek amacıyla.
Doğruluğu dogrula() ile Decimal sürüme karşı ölçülür (canlı para hesabında kullanılmaz)."""
import ortak as o, numpy as np, pandas as pd
from numba import njit
@njit(cache=True)
def _pf(gd,ge,st,hd,hp,xd,xp,xa,si,rk,KP,ir,d0,mh,maxpay,yuva,tekil=False):
    N=KP.shape[0]; n=len(gd); cash=1.0; eqd=1.0; cur=np.ones(N); 
    A=np.zeros((4000,3)); K=np.zeros(4000,np.int64); H=np.zeros(4000,np.int64); m=0; j=0; atl=0; al=np.zeros(n,np.int8); kar=np.zeros(n)
    for d in range(d0,N):
        if ir[d]==ir[d]: cash+=cash*ir[d]/100/252
        while j<n and gd[j]<d: j+=1
        while j<n and gd[j]==d:
            rp=(ge[j]-st[j])/ge[j]
            acik=False
            if tekil:   # aynı hissede GERÇEKTEN açık pozisyon varsa yeni alım yok (aynı gün açılışta satılan sayılmaz)
                for i in range(m):
                    k=K[i]
                    if si[k]==si[j] and not (xd[k]==d and xa[k]==0): acik=True
            if rp>0 and not acik:
                if yuva>0: pos=eqd/yuva
                else: pos=min(rk[j]*eqd/rp,maxpay*eqd)
                if yuva>0 and m>=yuva: atl+=1
                elif pos*(1+mh)>cash and not (yuva>0 and cash>0.5*pos): atl+=1
                else:
                    if pos*(1+mh)>cash: pos=cash/(1+mh)
                    cash-=pos*(1+mh); K[m]=j; A[m,0]=pos/ge[j]; A[m,1]=ge[j]; H[m]=0; al[j]=1; kar[j]=-pos*(1+mh); m+=1
            j+=1
        i=0
        while i<m:
            k=K[i]
            if hd[k]>=0 and hd[k]<=d and H[i]==0 and not (xd[k]<d or (xd[k]==d and xa[k]==0)):
                q=A[i,0]/2; t=q*hp[k]*(1-mh); cash+=t; kar[k]+=t; A[i,0]-=q; H[i]=1
            if xd[k]<=d:
                t=A[i,0]*xp[k]*(1-mh); cash+=t; kar[k]+=t; m-=1; K[i]=K[m]; A[i,0]=A[m,0]; A[i,1]=A[m,1]; H[i]=H[m]; continue
            c=KP[d,si[k]]
            if c==c: A[i,1]=c
            i+=1
        eq=cash
        for i in range(m): eq+=A[i,0]*A[i,1]
        cur[d]=eq; eqd=eq
    return cur,atl,al,kar
class Ev:
    """Bir evrenin fiyat matrisi ve olay tabloları."""
    def __init__(s,u,D=None):
        s.D=D or o.yukle(u); s.spy=s.D['SPY'] if 'SPY' in s.D else o.yukle('u0')['SPY']; s.g=s.spy.index
        s.T=[t for t in s.D if t not in('SPY','QQQ')]; s.ti={t:i for i,t in enumerate(s.T)}
        s.KP=np.column_stack([s.D[t].Close.reindex(s.g).to_numpy() for t in s.T]).astype(float)
        if u=='sen': s.ir=np.zeros(len(s.g))
        else:
            h=pd.read_csv(o.HER+'hedge_veri.csv.gz',parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(s.g).ffill(); s.ir=h.shift(1).to_numpy()
        s.gi=pd.Series(np.arange(len(s.g)),index=s.g)
    def arr(s,T_):
        T_=T_.sort_values(['giris_t','sira'],kind='stable'); f=lambda c:s.gi.reindex(pd.to_datetime(T_[c])).fillna(-1).to_numpy().astype(np.int64)
        xa=T_.cikis_an.map({'acilis':0,'gun':1,'kapanis':2}).to_numpy().astype(np.int64)
        return T_,(f('giris_t'),T_.giris_f.to_numpy(float),T_.stop.to_numpy(float),f('h1_t'),T_.h1_f.astype(float).fillna(0).to_numpy(),f('cikis_t'),T_.cikis_f.to_numpy(float),xa,T_.t.map(s.ti).to_numpy().astype(np.int64))
    def pf(s,T_,riskf,mal=0.002,maxpay=.5,yuva=0,faiz=True,tekil=False):
        T_,a=s.arr(T_); rk=np.array([riskf(k) for k in T_[['dur']].to_dict('records')],float) if callable(riskf) else np.asarray(T_[riskf],float)
        c,atl,al,kar=_pf(*a,rk,s.KP,s.ir if faiz else np.zeros(len(s.g)),max(int(a[0].min()),0),mal/2,maxpay,yuva,tekil)
        return pd.Series(c,index=s.g)[int(a[0].min()):],atl,T_.assign(alindi=al,kar=kar)
r2h=lambda k:0.01
r2a=lambda k:0.02 if k['dur']=='normal' else 0.01
KEY={'2h':'10_1.0_1_1','2a':'60_1.5_0_1','2hx':'20_2.0_1_1'}
CKS={'10_1.0_1_1':(10,1.0,True,True),'60_1.5_0_1':(60,1.5,False,True),'20_2.0_1_1':(20,2.0,True,True)}
def olaylar(E,H,cks=CKS):
    import concurrent.futures as cf
    with cf.ProcessPoolExecutor(4) as ex: L=[r for x in ex.map(o.PM.olay,[(t,E.D[t],g.to_dict('records'),cks) for t,g in H.groupby('t')],chunksize=2) for r in x]
    O=pd.DataFrame(L); O=O[O.neden.isna()].drop(columns=['neden']) if 'neden' in O else O
    return O.merge(H[['rid','stop']],on='rid')
def ist(c,a,b): return o.PM.ist(c,a,b)
