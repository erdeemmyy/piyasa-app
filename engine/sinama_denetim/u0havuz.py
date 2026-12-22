import ortak as o,pandas as pd,numpy as np
D=o.yukle('u0'); L=[]
for f,n in ((0,''),(1,'_f1'),(2,'_f2')):
    x=pd.read_csv(o.HER+f'canli_havuz{n}.csv.gz',parse_dates=['gun']); L.append(x[x.t.isin(D)].assign(faz=f))
H=pd.concat(L,ignore_index=True); H=H[H.gun>='1996-01-02'].reset_index(drop=True); H['rid']=np.arange(len(H)); H['dv20']=np.nan
for t,q in H.groupby('t'):
    d=D[t]; H.loc[q.index,'dv20']=(d.Close*d.Volume).rolling(20).mean().reindex(q.gun).to_numpy()
H.to_pickle('h_u0.pkl'); print(len(H),H.faz.value_counts().to_dict(),H.gun.max())
