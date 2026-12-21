from kural import *
import json,sys
X=yukle();m=joblib.load('loj.joblib');U=evren(X);U=U[U.ay>='2017-01-01'];S=skorlar(U,m)
T=U[(U.ay<='2023-11-30')&U.s36.notna()].copy();T['oq']=np.ceil(T.groupby('ay').oyn.rank(pct=True).fillna(.5)*10)
print('hisse-ay',len(T),'sirket',T.t.nunique(),'5x sirket',T[T.K5==1].t.nunique());tab=T[['K5','K3','K1','Y']].mean();print(tab.round(4).to_dict(),'med',T.s36.median(),'ort',T.s36.mean())
print((T.groupby(T.ay.dt.year)[['K5','K3','Y','s36']].mean()).round(3))
R=X[X.ay>='2017-01-01'];M=matris(R[R.ay<='2026-11-30']);ev=pd.Series({a:M.loc[a,[t for t in g.t if t in M]].mean() for a,g in U.groupby('ay') if a in M.index})
P=pickle.load(open(C+'px.pkl','rb'))
from panel import fiyat
sp=fiyat(P['SPY']);sp=pd.Series(sp.a.values,[pd.Timestamp.fromordinal(d) for d in sp.d]);ay=pd.date_range('2016-12-31','2026-12-31',freq='ME');sp=pd.Series([sp[:a].iloc[-1] for a in ay],ay);spr=(sp.shift(-1)/sp-1).dropna()
rng=np.random.default_rng(7);O=[]
gr={a:g for a,g in T.groupby('ay')}
def plas(q,tip):
    c=[]
    B={}
    for a,g in q.groupby('ay'):
        G=gr[a]
        if tip=='a': B[a]=[(G.s36.clip(upper=50).values,len(g))]
        else: B[a]=[(G[G.oq==k].s36.clip(upper=50).values,n) for k,n in g.oq.value_counts().items()]
    for _ in range(200): c.append(np.concatenate([rng.choice(v,n,replace=False) for L in B.values() for v,n in L]))
    c=np.array(c); return c.mean(1),(c>=5).mean(1),(c>=3).mean(1),(c<=.5).mean(1)
def satir(ad,q,s_all,U_):
    d=dict(kural=ad,n=len(q),sirket=q.t.nunique(),x5=q.K5.mean(),x3=q.K3.mean(),yari=q.Y.mean(),med=q.s36.median(),ort=q.s36.clip(upper=50).mean(),L5=q.K5.mean()/tab.K5,L3=q.K3.mean()/tab.K3,LY=q.Y.mean()/tab.Y,x5sirket=q[q.K5==1].t.nunique())
    for a,b,k in(('2017','2020-12-31','d1'),('2021','2023-12-31','d2')):
        w=(q.ay>=a)&(q.ay<=b);v=(T.ay>=a)&(T.ay<=b);d[k]=q[w].s36.mean()/T[v].s36.mean();d[k+'_L5']=q[w].K5.mean()/T[v].K5.mean()
    for tip in 'ab':
        o,f,h,y=plas(q,tip);d.update({f'p{tip}_ort95':np.quantile(o,.95),f'p{tip}_yuz':(o<d['ort']).mean(),f'p{tip}_x5':f.mean(),f'p{tip}_x3':h.mean(),f'p{tip}_yari':y.mean()})
    z=ustN(U_,s_all,20);sec=z[z.ay<='2026-10-31'].groupby('ay').t.apply(list).to_dict()
    for tut in(12,36):
        r=portfoy(sec,M,tut);o=ozet(r,ev);d.update({f'y{tut}':o['yil'],f'dd{tut}':o['dusus'],f't{tut}':o['t']})
        for a,b in(('2017','2020'),('2021','2023'),('2024','2026')): 
            w=r.loc[a:b];d[f'f{tut}_{a}']=(1+w).prod()**(12/len(w))-(1+ev.reindex(w.index)).prod()**(12/len(w))
        d[f'tSPY{tut}']=nw((r-spr).dropna())
    O.append(d)
if __name__=='__main__':
    for k in S: satir(k,ustN(T,S[k][T.index],20),S[k],U)
    for ad,mk in(('yazilim haric',~U.yazilim),('<10 milyar',U.pd<1e10)):
        V=U[mk]
        for k in S: satir(k+' | '+ad,ustN(T[mk[T.index]],S[k][T.index][mk[T.index]],20),S[k][V.index],V)
    D=pd.DataFrame(O).set_index('kural');D.to_csv('sinama_sonuc.csv')
    print(D.T.round(3).iloc[:,:5].to_string());print(D.T.round(3).iloc[:,5:].to_string())
    for a,s in(('evren',ev),('SPY',spr)): print(a,ozet(s,spr))
