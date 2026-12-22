"""Sürüklenmesiz (beklenen getirisi tam sıfır) rastgele yürüyüş evreni: düzen ileri bakıyorsa ya da dolum fiyatı kayırıyorsa burada artı çıkar."""
import numpy as np, pandas as pd, sys
G=pd.read_pickle('/tmp/sd/u0.pkl')['SPY'].index; G=G[G>='2008-01-01']; N=len(G); rng=np.random.default_rng(22); M=26
def yurut(mkt,beta,vol,seed):
    r=np.random.default_rng(seed); v=np.exp(np.cumsum(r.normal(0,.05,N))*0.3); v=np.clip(v/np.median(v),.5,2.2)*vol
    z=r.standard_t(5,(N,M))/np.sqrt(5/3)/np.sqrt(M)*(v[:,None]); step=beta*mkt+z
    step=step-np.log(np.mean(np.exp(step)))        # örneklem ortalaması ~0 aritmetik getiri
    p=np.cumsum(step.ravel()).reshape(N,M); p=30*np.exp(p-p[0,0]); O=p[:,2]; H=p[:,2:].max(1); L=p[:,2:].min(1); C=p[:,-1]   # ilk 2 adım = gece boşluğu
    ret=np.abs(np.diff(np.log(C),prepend=np.log(C[0])))/v
    V=np.exp(r.normal(0,.35,N)+.35*ret)*3e6
    return pd.DataFrame(dict(Open=O,High=H,Low=L,Close=C,Volume=V),index=G)
mk=rng.standard_t(5,(N,M))/np.sqrt(5/3)/np.sqrt(M)*0.010; D={'SPY':yurut(mk,1.0,0.0005,1)}
for i in range(360): D[f'S{i:03d}']=yurut(mk,rng.uniform(.8,1.8),rng.uniform(.018,.045),1000+i)
pd.to_pickle(D,'/tmp/sd/sen.pkl')
print(np.mean([d.Close.pct_change().mean()*252 for d in D.values()]))
