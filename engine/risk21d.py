"""#21. Run python risk21d.py yahoo.csv [path/to/kucuk500.py]
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Optional cross-check f4c196c:engine/kucuk_hesap/kucuk500.py (trusted copy).
Python 3.12 numpy 2.3.5 pandas 2.2.3 sklearn 1.8.0. Past sample reused.
Motivation: local forecast comparisons (Giacomini/Rossi doi:10.1002/jae.1177).
Our test is a phase sensitivity diagnostic, not their fluctuation test.
20 separate grids of disjoint future windows. Grids are mutually dependent.
Pre-rule: beat BOTH in >=15 grids, also after excluding windows touching
2020 on pooled dates, and paired block lower bounds >0 vs both (six contrasts).
Secondary: risk21c $500 policy with cent accounting and no cash yield.
"""
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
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
x=x.dropna()
names=['vix','rv','term','credit','breadth']
parts=[]
for year in range(2013,2026):
    test=x[x.index.year==year].copy()
    tr=x.loc[x.end<test.index.min()]
    assert len(tr)>800 and tr.end.max()<test.index.min()
    for k in names:
        cols=[k] if k in names[:2] else ['vix',k]
        model=make_pipeline(StandardScaler(), LogisticRegression())
        model.fit(tr[cols],tr.y)
        test['p'+k]=model.predict_proba(test[cols])[:,1]
    parts.append(test)
z=pd.concat(parts)
assert len(z)==3270 and z.index.equals(s.loc['2013':'2025'].index)
for j in range(20):
    block=z.iloc[j::20]
    assert (block.end.iloc[:-1].values==block.index[1:].values).all()
ok=(z.end<'2020')|(z.index>='2021')
assert (~ok).sum()==273
loss={k:(z['p'+k]-z.y)**2 for k in names}
assert round(loss['vix'].mean(),6)==.116518
n=len(z)
starts=np.random.default_rng(21).integers(n,size=(10000,(n+59)//60))
def interval(g):
    a=g.to_numpy()
    total=sum(np.roll(a,-i) for i in range(60))[starts].sum(axis=1)
    if n%60:
        total-=sum(a[(starts[:,-1]+i)%n] for i in range(n%60,60))
    return np.quantile(total/n,[.025/6,1-.025/6])
failed=0
for k in names:
    p=z['p'+k]
    print(k,'Brier, bias, AUC',loss[k].mean(),p.mean()-z.y.mean(),roc_auc_score(z.y,p))
    if k in names[:2]:
        continue
    wins=np.ones(20,dtype=bool)
    stable=True
    for b0 in names[:2]:
        gain=loss[b0]-loss[k]
        phase=np.array([gain.iloc[i::20].mean() for i in range(20)])
        bounds=interval(gain)
        wins &= phase>0
        stable &= bounds[0]>0 and gain[ok].mean()>0
        print('vs',b0,'x1e4 full/no2020/CI',np.round(np.r_[gain.mean(),gain[ok].mean(),bounds]*1e4,3),'wins',sum(phase>0))
    passed=bool(stable and wins.sum()>=15)
    failed+=int(not passed)
    print('joint wins',wins.sum(),'passed',passed)
print('failed robustness checks',failed,'of 3')
def cents(v):
    return v.quantize(D('.01'),rounding=ROUND_HALF_EVEN)

def simulate(k,mode='post'):
    # Hold a fraction until the next state change. Final sale is compulsory.
    c,q,old=D(500),D(0),None
    nav=[500.]
    book=[]
    price=s.reindex(z.index)
    assert price.notna().all()
    for i,dt in enumerate(z.index[1:]):
        f=D(str(price.at[dt]))
        w=old
        if i==len(z)-2:
            w=D(0)
        elif i%20==0:
            w=D(1) if k=='hold' or z['p'+k].iloc[i]<.2 else D('.5')
        if w!=old:
            v=c+q*f
            delta=w*(v-D('1.50'))-q*f
            sign=1 if delta>0 else -1
            u=delta/(f*(1+sign*D('.001')*w))
            if mode=='pre' and sign>0:
                u=min(w*(v-D('1.50'))-q*f,(c-D('1.50'))/D('1.001'))/f
            if mode=='legacy' and sign>0:
                u=delta/(f*D('1.001'))
            if mode=='pre' and sign<0:
                u=(w*v-q*f)/f
            if mode=='legacy' and sign<0:
                u=delta/f
            u=u.quantize(D('.000001'),rounding=ROUND_DOWN)
            gross=cents(abs(u)*f)
            fee=cents(D('1.50')+gross*D('.001'))
            c-=sign*gross+fee
            q+=u
            assert c>=0 and q>=0 and gross>fee
            book.append((dt,w,u,fee,c))
            old=w
        nav.append(float(c+q*f))
    assert q==0
    return pd.Series(nav,index=z.index),book

for k in ['hold']+names:
    v,book=simulate(k)
    a=v.groupby(v.index.year).last()
    annual=a/a.shift(fill_value=500)-1
    r=v.pct_change().dropna()
    print(k,'end, CAGR, DD, DD dollars, Sharpe0, worst year, losing years, orders',
          np.round([v.iloc[-1],(v.iloc[-1]/500)**(365.25/(v.index[-1]-v.index[1]).days)-1,
          (v/v.cummax()-1).min(),(v-v.cummax()).min(),r.mean()/r.std()*252**.5,
          annual.min(),(annual<0).sum(),len(book)],5))
    if k=='vix':
        assert v.iloc[-1]==1885.30
        print('annual values',a.round(2).tolist())
    if k=='hold':
        assert v.iloc[-1]==2914.44
if len(sys.argv)>2:
    import runpy
    K=runpy.run_path(sys.argv[2])
    for k in ['hold']+names:
        weights=pd.Series(np.nan,index=z.index)
        for dt,w,*_ in simulate(k)[1]:
            weights.loc[dt]=float(w)
        o=K['calistir'](dict(spy=s,ief=s),weights.ffill().to_frame('SPY'),z.index[1],z.index[-1])
        pre,bpre=simulate(k,'pre')
        legacy,bleg=simulate(k,'legacy')
        assert pre.iloc[-1]==float(o['son'])
        assert [(d,abs(u),fee) for d,w,u,fee,c in bpre]==[(t,u,fee) for t,_,_,u,_,fee in o['defter']]
        print(k,'pre, legacy',o['son'],legacy.iloc[-1])
        if k=='vix':
            print('first divergence',next((a,b) for a,b in zip(bpre,bleg) if a!=b))

# 2026-12-21 research log, reused dates 2013-25, not fresh validation.
# b99c24c: 3 add-ons inconclusive. e508e71: 3 more failed. 6a8e83c:
# 1 split failed. This retest fails 3/3 again, not three new candidates.
# Term/credit/breadth beat both in 0/3/1 grids out of 20 respectively.
# Removing 273 evaluation windows touching 2020 (no retraining) reverses
# credit and breadth gains vs RV. All six intervals include zero.
# Fee reconciliation: on a sale in pre mode target w*V, not w*(V-1.50).
# Next: separate timing from average equity exposure with a cash control.
if len(sys.argv)>3:
    # Optional fourth input from 6a8e83c: python risk21c.py yahoo.csv
    prior=pd.read_csv(sys.argv[3],index_col=0,parse_dates=True).loc[:'2025']
    assert z.index.equals(prior.index) and np.allclose(z.pvix,prior.base)
    z['psplit']=prior.split
    assert simulate('split','pre')[0].iloc[-1]==2002.44
    assert simulate('split','post')[0].iloc[-1]==2001.05  # round terminal gross and fee separately
    print('split target checks passed')
