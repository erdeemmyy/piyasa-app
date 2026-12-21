"""SPY 20-session risk, #21. python engine/risk21b.py [yahoo.csv].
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
from sklearn.preprocessing import SplineTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

assert s.index.is_unique and (s>0).all()
ma=s.rolling(200).mean()
x['below']=(s<ma).astype(float).where(ma.notna())
x['interaction']=(x.vix-np.log(20))*x.below
x=x.dropna()
names=['vix','spline','regime','trees']
out=[]
with threadpool_limits(limits=1):
    for yr in range(2013,2026):
        test=x[x.index.year==yr].copy()
        train=x[x.end<test.index.min()]
        assert len(train)>800 and len(test)>225 and train.end.max()<test.index.min()
        for name in names:
            cols=['vix']
            model=make_pipeline(StandardScaler(),LogisticRegression())
            if name=='spline':
                model=make_pipeline(SplineTransformer(n_knots=4,degree=2,knots='quantile',
                                    include_bias=False),LogisticRegression())
            if name=='regime':
                cols+=['below','interaction']
            if name=='trees':
                cols+=['rv','term','credit','breadth','below']
                model=HistGradientBoostingClassifier(max_leaf_nodes=4,max_iter=50,
                    learning_rate=.05,min_samples_leaf=80,l2_regularization=5,
                    early_stopping=False,random_state=21)
            model.fit(train[cols],train.y)
            test['p'+name]=model.predict_proba(test[cols])[:,1]
        out.append(test)
z=pd.concat(out)
assert len(z)==3270 and np.isclose(((z.pvix-z.y)**2).mean(),.116518,atol=1e-6,rtol=0)
assert all(int(s.iloc[i+1:i+21].min()<=.95*s.iloc[i])==v for i,v in zip(s.index.get_indexer(z.index),z.y))
z[['end','y']+['p'+name for name in names]].to_csv('predictions.csv')
rows=[]
print(z.index.min(),z.index.max(),len(z),z.y.mean())
rng=np.random.default_rng(21)
n=len(z)
starts=rng.integers(n,size=(10000,(n+59)//60))
for name in names:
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

    first,last=g.loc[:'2018'].mean(),g.loc['2019':].mean()
    rows.append([name,err.mean(),roc_auc_score(z.y,p),p.mean()-z.y.mean(),
                 first,last,g.mean(),*ci,min(first,last,ci[0])>0])
r=pd.DataFrame(rows,columns='model brier auc bias first last gain low high passed'.split())
print(r.to_string(index=False))
r.to_csv('results.csv',index=False)
fig,ax=plt.subplots(figsize=(8,3.15))
ax.axvline(0,color='#687484',ls='--')
for i,row in r.iloc[1:].iterrows():
    ax.plot([row.low*1e4,row.high*1e4],[i,i],lw=3,color='#83b2ce')
    ax.scatter(row.gain*1e4,i,s=72,color='#123d62',zorder=3)
ax.set_yticks([1,2,3],['Esnek VIX eğrisi','200 günlük trend','Karar ağaçları'])
ax.set_ylim(3.55,.45)
ax.set_title('SPY  •  2013–2025    |    VIX modeline göre hata azalması',loc='left',weight='bold',pad=14)
ax.set_xlabel('Brier farkı × 10.000     •     Sağ taraf daha iyi')
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=7)
fig.tight_layout()
fig.savefig('SPY-risk.png',dpi=180)
