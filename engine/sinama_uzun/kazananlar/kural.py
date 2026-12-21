"""Dondurulan adaylar. Skorlar ay ici yuzdelik siralarla; eksik deger 0,5 (tarafsiz)."""
from ortak import *
import joblib,os
LOJ=['oyn','r12_1','egim40','z5y','dip52','ort40','gq','ivme','ivme4','g','g3','rd_s','rd_pd','d_bmq','d_fmq','bm','fm','fcfm','hac_art','yuk_hac','seyr','nn_pd','fs','fs_kendi','rev_tepe','lpd','oz_a','cx_s','yas','roic']
def siralar(U):
    g=U.groupby('ay'); return pd.DataFrame({f:g[f].rank(pct=True).fillna(.5) for f in set(LOJ+OZ)},index=U.index)
def skorlar(U,model=None):
    r=siralar(U); S=pd.DataFrame(index=U.index)
    trend=(r.dip52+r.egim40+r.z5y+r.r12_1)/4; hiz=(r.gq+r.ivme+r.ivme4+r.g3)/4; marj=(r.d_bmq+r.d_fmq)/2
    S['K1 lider']=trend+hiz+marj+r.rd_s
    S['K2 yuksek risk']=r.oyn+trend+hiz+r.rd_s
    S['K3 dongu']=r.oyn+r.ivme4+r.egim40+(1-r.rev_tepe)
    if model is not None: S['K4 lojistik']=model.predict_proba(r[LOJ]-.5)[:,1]
    evs=(U.pd-U.netn.fillna(0))/U.rev; evs=evs.where(U.usd==1); S['K5 fs2']=((-evs).groupby(U.ay).rank(pct=True)+U.gq.groupby(U.ay).rank(pct=True))/2
    return S
def evren(X): return X[X.uygun&X.g.notna()&~X.finans].copy()
def nw(x,L=6):
    x=np.asarray(pd.Series(x).dropna(),float);n=len(x);e=x-x.mean();v=e@e/n
    for l in range(1,min(L,n-1)+1): v+=2*(1-l/(L+1))*(e[l:]@e[:-l])/n
    return x.mean()/np.sqrt(v/n)
def matris(X): return X.pivot_table(index='ay',columns='t',values='s1')-1
def portfoy(sec,M,tut,son=None,trend=None,mal=.001):
    """sec: {ay:[t]}. her ay esit kohort, tut ay tutulur; trend: {ay x t bool} False olunca sonraki ay satilir. mal: tek yon."""
    A=list(M.index);ix={a:i for i,a in enumerate(A)};V=M.values;cl={t:j for j,t in enumerate(M.columns)}
    top=np.zeros(len(A));say=np.zeros(len(A));Tr=trend.reindex(index=M.index,columns=M.columns).values if trend is not None else None
    for a,L in sec.items():
        i=ix[a]; j=[cl[t] for t in L if t in cl]; w=np.ones(len(j))/len(j); nak=0.; w=w*(1-mal); v0=1.
        for k in range(i,min(i+tut,len(A))):
            if son is not None and A[k]>=son: break
            if Tr is not None and k>i:
                c=(Tr[k,j]==0)&(w>0); nak+=w[c].sum()*(1-mal); w[c]=0
            w=w*(1+np.nan_to_num(V[k,j])); v1=w.sum()+nak
            if k==i+tut-1: v1*=(1-mal)
            top[k]+=v1/v0-1; say[k]+=1; v0=v1
    s=pd.Series(np.where(say>0,top/np.maximum(say,1),np.nan),index=M.index); return s.dropna()
def ozet(r,b):
    r=r.dropna();b=b.reindex(r.index);n=len(r);e=(1+r).cumprod();f=(1+b).cumprod()
    return dict(yil=e.iloc[-1]**(12/n)-1,dusus=(e/e.cummax().clip(lower=1)-1).min(),kiyas=f.iloc[-1]**(12/n)-1,t=nw(r-b),ay=n)
def ustN(U,s,N): return U[s.groupby(U.ay).rank(ascending=False,method='first')<=N]
