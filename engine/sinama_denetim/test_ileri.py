"""ChatGPT ikinci tur (8085400072): (1) sonraki sahte sıçrama önceki gerçek sıçramayı silmemeli; (2) gelecek fiyatlar değişince güç grubu değişmemeli."""
import numpy as np, pandas as pd, onar_u3 as O, d3_guc as G
g=pd.bdate_range('2020-01-01',periods=120); c=np.full(120,1.); c[40:]=5.; c[80:]=50.; v=np.full(120,1e5); v[40]=1.5e6; v[80:]=1e4
d=pd.DataFrame(dict(Open=c,High=c,Low=c,Close=c,Volume=v),index=g); y,ger,h,n=O.onar(d); assert ger==[g[40]] and (h,n)==(1,1) and abs(y.Close.iloc[79]-50)<1e-9
E=G.d.E; q0=pd.Timestamp('2012-04-01'); a=G.grup(E.KP,E.g,q0,np.random.default_rng(23)); G._G.clear(); KP=E.KP.copy(); m=E.g>=q0; KP[m]*=np.exp(np.random.default_rng(1).normal(0,.5,KP[m].shape)); b=G.grup(KP,E.g,q0,np.random.default_rng(23)); G._G.clear()
assert len(a)>50 and (a==b).all()
f=G.kume(np.random.default_rng(23)); x=G.H0.gun>='2010'; print('testler geçti; işaretli pay 2010+',round(f[x].mean(),3))
