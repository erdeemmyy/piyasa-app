import pandas as pd,numpy as np,yfinance as yf,os,json
D=pd.read_pickle('u3.pkl');X=pd.read_pickle('/tmp/ma/engine/x_u3.pkl');H=pd.read_pickle('h_u3.pkl')
T=[t for t in D if t not in('SPY','QQQ')]; lik=lambda t:(D[t].Close*D[t].Volume).rolling(20).mean().max()>=2e7
F=[t for t in T if len(D[t])>=700 and lik(t)]; son=T.index(F[549]); pre=T[:son+1]
kisa=[t for t in pre if len(D[t])<700 and lik(t)]
print('inen',len(T),'suzulen',len(F),'ilk550 onek',len(pre),'kisa-gecmis atilan',len(kisa),'x',X.t.nunique(),'h',H.t.nunique())
koz={}
for t in X.t.unique():
    d=D[t];c=d.Close;neg=(d[['Open','High','Low','Close']]<=0).any(axis=1);p=c.pct_change();j=p>3
    if neg.any() or j.any():koz[t]=(int(neg.sum()),int(j.sum()),str(p.idxmax().date()),round(float(p.max()),1))
print(len(koz));pd.to_pickle((list(koz),kisa,pre),'koz.pkl')
R=yf.download(list(koz),start='1989-01-01',end='2026-12-19',auto_adjust=False,actions=True,group_by='ticker',progress=False)
pd.to_pickle({t:R[t].dropna(subset=['Close']) for t in koz},'koz_ham.pkl')
for t,(n,j,g,m) in koz.items():
    r=R[t].dropna(subset=['Close']);c=r.Close;p=c.pct_change();o=X[X.t==t]
    gg=pd.Timestamp(g);k=r.index.get_indexer([gg])[0];w=r.iloc[max(0,k-2):k+2] if k>=0 else r.iloc[:0]
    print(t.ljust(5),'neg',n,'j',j,g,m,'| ham neg',int((c<=0).sum()),'ham max',round(float(p.max()),1),str(p.idxmax().date()),'c',[float('%.4g'%x) for x in w.Close],'v',[int(x) for x in w.Volume],'spl',[(str(i.date()),round(x,4)) for i,x in r['Stock Splits'][r['Stock Splits']>0].items()][-3:],'olay',len(o),str(o.gun.min().date()),str(o.gun.max().date()))
