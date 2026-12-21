"""#21 2026-12-21. Run python risk21c.py yahoo.csv
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Earlier e508e71 trend did not beat VIX in both periods. Here fit separate
logits for three price locations. TrendSpider Bollinger %B inspired, custom
one sigma boundaries. Require positive Brier gain in both historical slices,
positive 95% paired block lower bound and positive 2026 gain. No tuning.
Secondary 500 USD scenario, adjusted-close proxies, no executable quotes.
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
from sklearn.metrics import roc_auc_score
assert s.index.is_unique and (s>0).all()
m=s.rolling(20)
gap=s-m.mean()
sd=m.std(ddof=0)
x['state']=np.sign(gap).where(gap.abs()>sd,0)
x=x.dropna()
def fit(a,b):
    assert a.end.max()<b.index.min() and a.y.nunique()==2
    model=make_pipeline(StandardScaler(),LogisticRegression())
    return model.fit(a[['vix']],a.y).predict_proba(b[['vix']])[:,1]
parts=[]
for yr in range(2013,2027):
    t=x[x.index.year==yr].copy()
    train=x[x.end<t.index.min()]
    t['base']=fit(train,t)
    for state,block in t.groupby('state'):
        t.loc[block.index,'split']=fit(train[train.state==state],block)
    parts.append(t)
z=pd.concat(parts)
assert z.index.equals(s.loc[z.index.min():z.index.max()].index)
assert all(int(s.iloc[i+1:i+21].min()<=.95*s.iloc[i])==v for i,v in zip(s.index.get_indexer(z.index),z.y))
z['gain']=(z.base-z.y)**2-(z.split-z.y)**2
h=z.loc[:'2025']
assert len(h)==3270 and round(((h.base-h.y)**2).mean(),6)==.116518
for p in [h,h.loc[:'2018'],h.loc['2019':],z.loc['2026']]+[g for _,g in h.groupby('state')]:
    print(p.index[0].date(),p.index[-1].date(),len(p),p.state.unique(),p.y.mean(),p.gain.mean())
    for k in ['base','split']:
        print(k,((p[k]-p.y)**2).mean(),roc_auc_score(p.y,p[k]),p[k].mean()-p.y.mean())
n=len(h)
start=np.random.default_rng(21).integers(n,size=(10000,(n+59)//60))
a=h.gain.to_numpy()
boot=sum(np.roll(a,-i) for i in range(60))[start].sum(axis=1)
boot-=sum(a[(start[:,-1]+i)%n] for i in range(n%60,60))
ci=np.quantile(boot/n,[.025,.975])
print('CI',ci,'pass',min(ci[0],h.loc[:'2018'].gain.mean(),h.loc['2019':].gain.mean(),z.loc['2026'].gain.mean())>0)
def account(p,k,report=True):
    cash,q,old,orders=500.,0,None,0
    values=[]
    for i,(dt,price) in enumerate(s.loc[p.index[1]:p.index[-1]].items()):
        if i%20==0 and i<len(p)-2:
            w=1 if k=='hold' or p[k].iloc[i]<.2 else .5
            if w!=old:
                delta=w*(cash+q*price-1.5)-q*price
                units=np.floor(delta/(price*(1+np.sign(delta)*.001*w))*1e6)/1e6
                assert q+units>=0 and abs(units)*price>1.5
                cash-=units*price+abs(units)*price*.001+1.5
                q+=units
                old=w
                orders+=1
        assert cash>=-1e-8 and q>=0
        values.append(cash+price*q)
    values[-1]-=1.5+.001*q*price
    nav=pd.Series([500.]+values,index=p.index)
    ret=nav.pct_change().dropna()
    yr=nav.groupby(nav.index.year).last()
    annual=yr/yr.shift(fill_value=500)-1
    dd=nav/nav.cummax()-1
    if report: print(k,orders+1,nav.iloc[-1],(nav.iloc[-1]/500)**(365.25/(nav.index[-1]-nav.index[1]).days)-1,
          dd.min(),(nav-nav.cummax()).min(),ret.mean()/ret.std()*252**.5,annual.min(),(annual<0).sum(),len(annual))
    return nav
curves=pd.DataFrame({k:account(h,k) for k in ['hold','base','split']})
curves.to_csv('curve21c.csv')
z[['state','end','y','base','split','gain']].to_csv('pred21c.csv')
# Robustness only. Same start and end within each pair. Never select an offset.
rows=[]
for j in range(20):
    row=[]
    for k in ['hold','base','split']:
        q=account(h.iloc[j:],k,False)
        row.extend([q.iloc[-1],(q/q.cummax()-1).min()])
    rows.append(row)
r=pd.DataFrame(rows,columns='hold dh base db split ds'.split())
print('vs hold and base, higher terminal / less drawdown')
for k,dd in [('hold','dh'),('base','db')]:
    print(k,(r.split>r[k]).sum(),(r.ds>r[dd]).sum())
print(r['split'].agg(['min','median','max']))
