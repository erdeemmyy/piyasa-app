"""d5'in (aynı tesisat, farklı giriş) üç tarama fazı birlikte: her fazın 20 tohum medyanı, üç faz ortalaması ve aylık getiri farkının t değeri
(önce tohumlar, sonra fazlar ortalanır; Newey-West). Fazlar birbirinden bağımsız sınama sayılmaz, aynı dönemi paylaşırlar."""
import ortak as o, pandas as pd, numpy as np, sys
KEN='CANLI kurulum, kendi stop/hedefiyle'; RAS='Rastgele gün/hisse (negatif kontrol)'; S=[]
for u in sys.argv[1:]:
    R=pd.concat([pd.read_pickle(f'd5_{u}_f{f}.pkl') for f in range(3)]); 
    ay=lambda c:o.PM.aylik(c[(c.index>='2010-01-01')&(c.index<='2026-12-31')]).rename(None)
    A=pd.DataFrame({i:ay(c) for i,c in enumerate(R.c)}); R['i']=range(len(R)); 
    def seri(L,s,hs): q=R[(R.L==L)&(R.sinyal==s)&((R.tohum<0) if hs else (R.tohum>=0))]; return pd.concat([A[g.i].mean(axis=1) for _,g in q.groupby('faz')],axis=1).mean(axis=1)
    t=lambda a,b:round(float(o.PM.nwt((a-b).dropna())),2)
    for L in('2a','2h'):
        ras=seri(L,RAS,0); ken=seri(L,KEN,0)
        for s in R.sinyal.unique():
            q=R[(R.L==L)&(R.sinyal==s)]; m=q[q.tohum>=0].groupby('faz')['2010-26'].median(); hs=q[q.tohum<0].groupby('faz')['2010-26'].first(); x=seri(L,s,0)
            S.append(dict(evren=u,L=L,sinyal=s,**{f'f{f}':m.get(f,np.nan) for f in range(3)},ort=m.mean(),hs_ort=hs.mean(),t_rastgeleye=t(x,ras) if s!=RAS else np.nan,t_hs_rastgeleye=t(seri(L,s,1),ras),t_canliya=t(x,ken) if s!=KEN else np.nan))
S=pd.DataFrame(S); S.to_csv(f"/tmp/sd/d17_{'_'.join(sys.argv[1:])}.csv",index=False); print(S.sort_values(['evren','L','ort'],ascending=[True,True,False]).round(2).to_string(index=False))
