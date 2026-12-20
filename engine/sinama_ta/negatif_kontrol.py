import sys,numpy as np,pandas as pd
import os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import ts_formasyon as F
def df_(m,rng,gur=0.006):
    n=len(m); c=m*(1+rng.normal(0,gur,n)); o=np.r_[c[0],c[:-1]]
    h=np.maximum(o,c)*(1+np.abs(rng.normal(0,gur,n))); l=np.minimum(o,c)*(1-np.abs(rng.normal(0,gur,n)))
    return pd.DataFrame(dict(Open=o,High=h,Low=l,Close=c,Volume=1e6),index=pd.bdate_range('2025-01-02',periods=n))
def on(n0=40,lev=100): return list(np.linspace(lev*0.85,lev,n0))
def sekil(t,rng):
    w=int(rng.integers(60,140)); D=rng.uniform(0.22,0.38); K=100.0
    u=np.linspace(-1,1,w)
    if t=='U': yol=K-D*K*(1-u**2)
    elif t=='U+kulp':
        yol=K-D*K*(1-u**2); k=int(rng.integers(8,18)); v=np.linspace(-1,1,k); yol=np.r_[yol,K-0.3*D*K*(1-v**2)]
    elif t=='V': yol=K-D*K*(1-np.abs(u))
    elif t=='W':
        yol=K-D*K*np.where(np.abs(u)<1,1,0)*(1-np.abs(np.abs(u)*2-1))*1.0
        yol=np.minimum(yol, K); yol=K-D*K*np.abs(np.sin(np.pi*(u+1)))  # iki dip, ortada kenara yakın tepe
    elif t=='duz':   # yatay bant: düşüş yok, iki seviye arası salınım
        yol=K-D*K*0.5*(1+np.sin(np.linspace(0,6*np.pi,w)))
    elif t=='yarimU': yol=K-D*K*(1-np.clip(u,-1,0)**2); yol[w//2:]=K-D*K+rng.normal(0,0.01*K,w-w//2).cumsum()*0.1
    elif t=='kutu':  # sert düşüş, uzun düz taban, sert çıkış
        q=w//8; yol=np.r_[np.linspace(K,K-D*K,q),np.full(w-2*q,K-D*K),np.linspace(K-D*K,K,q)]
    m=np.r_[on(),yol,np.full(3,yol[-1])]
    return df_(m,rng)
if __name__=="__main__":
  R={}
  for t in ["U","U+kulp","V","W",'duz','yarimU','kutu']:
    rng=np.random.default_rng(7); c=0
    for s in range(40):
        df=sekil(t,rng)
        if any(f['tur']=='fincan' for f in F.tara(df)): c+=1
    R[t]=c; print(t,c,'/40',flush=True)
