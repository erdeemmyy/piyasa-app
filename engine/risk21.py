"""SPY 20-session risk, #21. python engine/risk21.py [yahoo.csv].
Exploratory. Require positive Brier gain in both halves and positive
lower bound of paired 60-session block interval adjusted for 3 add-ons.
"""
import numpy as np, pandas as pd, sys
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
d=pd.read_csv(sys.argv[1] if len(sys.argv)>1 else 'engine/piyasa_yonu/data/yahoo.csv',index_col=0,parse_dates=True).sort_index().loc['2006':].dropna(subset=['SPY']).round(6)
s=d.SPY
sec=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
b=sec/sec.rolling(50).mean()
x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rv=np.log(s.pct_change().rolling(20).std()),
 term=np.log(d['^VIX']/d['^VIX3M']),credit=np.log(d.HYG/d.IEF).diff(20),
 breadth=(b>1).mean(axis=1).where(b.notna().all(axis=1))))
x['end']=s.index.to_series().shift(-20)
x['y']=(s.rolling(20).min().shift(-20)<=.95*s).astype(int)
x=x.dropna()
out=[]
for yr in range(2013,2026):
    test=x[x.index.year==yr].copy()
    train=x[x.end<test.index.min()]
    assert len(train)>800 and len(test)>225
    for name in ['vix','rv','term','credit','breadth']:
        cols=[name] if name in ['vix','rv'] else ['vix',name]
        model=make_pipeline(StandardScaler(),LogisticRegression())
        model.fit(train[cols],train.y)
        test['p'+name]=model.predict_proba(test[cols])[:,1]
    out.append(test)
z=pd.concat(out)
print(z.index.min(),z.index.max(),len(z),z.y.mean())
rng=np.random.default_rng(21)
n=len(z)
starts=rng.integers(n,size=(10000,(n+59)//60))
for name in ['vix','rv','term','credit','breadth']:
    p=z['p'+name]
    err=(p-z.y)**2
    g=(z.pvix-z.y)**2-err
    a=g.values
    sums=sum(np.roll(a,-i) for i in range(60))
    boot=sums[starts].sum(axis=1)
    if n%60:
        boot-=sum(a[(starts[:,-1]+i)%n] for i in range(n%60,60))
    ci=np.quantile(boot/n,[.05/6,1-.05/6])
    print(name,round(err.mean(),6),'bias',round((p-z.y).mean(),4),'gain and CI x1e4',np.round(np.r_[g.mean(),ci,g.loc[:'2018'].mean(),g.loc['2019':].mean()]*1e4,2))
