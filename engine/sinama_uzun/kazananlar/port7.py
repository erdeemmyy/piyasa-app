from kural import *
from panel import fiyat
U=pd.read_pickle(C+'U.pkl');X=yukle();M=matris(X[X.ay<='2026-11-30'])
ev=pd.Series({a:M.loc[a,[t for t in g.t if t in M]].mean() for a,g in U.groupby('ay') if a in M.index})
P=pickle.load(open(C+'px.pkl','rb'));sp=fiyat(P['SPY']);sp=pd.Series(sp.a.values,[pd.Timestamp.fromordinal(d) for d in sp.d]);ay=pd.date_range('2010-05-31','2026-12-31',freq='ME');sp=pd.Series([sp[:a].iloc[-1] for a in ay],ay);sr=(sp.shift(-1)/sp-1).dropna().loc['2011-07':'2026-11']
k5=U.fs2.groupby(U.ay).rank(ascending=False,method='first')<=20;Z={'D7':U[U.D7],'K5':U[k5]}
R={}
for k,q in Z.items():
    q=q[q.ay<='2026-10-31'];R[k]=portfoy(q.groupby('ay').t.apply(list).to_dict(),M,36).loc['2011-07':'2026-11']
R['evren']=ev.loc['2011-07':'2026-11'];R['SPY']=sr
def s(r): e=(1+r).cumprod();return f"{(e.iloc[-1]**(12/len(r))-1)*100:.1f}/{(e/e.cummax().clip(lower=1)-1).min()*100:.0f}"
for k,r in R.items(): print(k,s(r),{a:s(r.loc[a:b]) for a,b in(('2011','2014'),('2015','2018'),('2019','2022'),('2023','2026'))},'t evren %.2f t SPY %.2f'%(nw((r-R['evren']).dropna()) if k!='evren' else 0,nw((r-sr).dropna()) if k!='SPY' else 0))
# plasebo: ayni ay ayni oynaklik, portfoy
rng=np.random.default_rng(1);gr={k:g.t.values for k,g in U.groupby(['ay','ko'])}
for k,q in Z.items():
    q=q[q.ay<='2026-10-31'];c=[(a,b,len(g)) for (a,b),g in q.groupby(['ay','ko'])];w=[]
    for _ in range(100):
        d={}
        for a,b,n in c: d.setdefault(a,[]).extend(rng.choice(gr[(a,b)],n,replace=False))
        r=portfoy(d,M,36).loc['2011-07':'2026-11'];w.append((1+r).prod()**(12/len(r))-1)
    print(k,'plasebo yil %',np.round(np.quantile(w,[.05,.5,.95,1])*100,1))
pd.DataFrame(R).to_csv('portfoy_aylik.csv')
