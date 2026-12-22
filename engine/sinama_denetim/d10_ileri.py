"""İleri bakma sınaması: rastgele kurulum günlerinde geleceğin fiyatları tamamen bozulur (rastgele ×0,3-3); o güne kadarki kurulumlar aynı kalmalı."""
import ortak as o,numpy as np,pandas as pd
D=o.yukle('u0'); s=D['SPY']; r=np.random.default_rng(3); T=[t for t in D if len(D[t])>2500 and t not in('SPY','QQQ')]; ay=0;fark=0;n=0
for t in r.choice(T,14,replace=False):
    d=D[t].iloc[-900:].astype(float); f=set(s.index[0::3]); A=pd.DataFrame(o.kur((t,d,s,f,'2010-01-01')))
    k=int(r.integers(450,800)); b=d.copy(); m=np.exp(np.cumsum(r.normal(0,.1,len(b)-k-1)))[:,None]; b.iloc[k+1:,:4]=b.iloc[k+1:,:4].to_numpy()*m; b.iloc[k+1:,4]*=r.uniform(.2,5,len(b)-k-1)
    B=pd.DataFrame(o.kur((t,b,s,f,'2010-01-01'))); g=d.index[k]; q=['gun','kaynak','stop','t1','t2','hk']
    if not len(A) or not len(B): continue
    a=A[A.gun<=g][q].reset_index(drop=True) if len(A) else A; bb=B[B.gun<=g][q].reset_index(drop=True) if len(B) else B; n+=len(a); es=len(a)==len(bb) and np.allclose(a[['stop','t1','t2','hk']].to_numpy(float),bb[['stop','t1','t2','hk']].to_numpy(float),equal_nan=True); ay+=es; fark+=not es
print('hisse aynı',ay,'farklı',fark,'karşılaştırılan kurulum',n)
