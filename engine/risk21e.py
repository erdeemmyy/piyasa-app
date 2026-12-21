"""#21 Run python engine/risk21e.py yahoo.csv from root at d5202af + this file.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Optional third argument kucuk500.py from f4c196c:engine/kucuk_hesap for
risk21d's independent same-data pre-fee ledger tests (trusted source only).
Reused 2013-25 dates. No new forecast or tuning. Inputs and versions in risk21d.
Hypothesis: VIX or RV20 avoids losses beyond just holding cash. Require
higher net terminal AND shallower drawdown in >=15/20 starts vs exposure-
matched buy/hold AND positive lower bound on gross timing covariance
(60-day circular paired resampling, 95% family coverage for two models).
Timing idea: Grinblatt and Titman, GT measure, terpconnect.umd.edu/~wermers/ftpsite/FAME/GT_Book_Chapter.pdf
The two-trade match uses hindsight. Fixed initial 80/20 is a separate
implementable control. Cash earns zero. Adjusted closes proxy fills only.
"""
import contextlib
import io
import runpy
import sys
from pathlib import Path
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
import numpy as np
import pandas as pd

with contextlib.redirect_stdout(io.StringIO()):
    prev=runpy.run_path(str(Path(__file__).with_name('risk21d.py')))
z=prev['z']
spy=prev['s'].loc[z.index]

def cents(v):
    return v.quantize(D('0.01'),rounding=ROUND_HALF_EVEN)

def ledger(prices,signals):
    # Signals keyed by execution slot. Always liquidate on final close.
    cash,units=D(500),D(0)
    nav=np.empty(len(prices))
    weight=np.empty(len(prices)-1)
    events=sorted([*signals,len(prices)-1])
    assert events[0]==0 and len(set(events))==len(events)
    for j,i in enumerate(events):
        f=D(str(prices[i]))
        target=D(str(signals.get(i,0)))
        amount=target*(cash+units*f-D('1.50'))-units*f
        side=1 if amount>0 else -1
        trade=(amount/(1+side*target*D('.001'))/f).quantize(D('.000001'),rounding=ROUND_DOWN)
        gross=cents(abs(trade)*f)
        fee=cents(D('1.50')+gross*D('.001'))
        units+=trade
        cash-=side*gross+fee
        assert units>=0 and cash>=0 and gross>fee
        if i<len(prices)-1:
            section=slice(i,events[j+1])
            stock=prices[section]*float(units)
            nav[section]=float(cash)+stock
            weight[section]=stock/nav[section]
    assert units==0 and 0<=weight.min()<=weight.max()<=1
    nav[-1]=float(cash)
    return nav,weight

def match(prices,goal):
    # Solve once for initial allocation, allowing the SPY share to drift.
    lo,hi=0.,1.
    for _ in range(25):
        w=(lo+hi)/2
        nav,actual=ledger(prices,{0:w})
        if actual.mean()<goal:
            lo=w
        else:
            hi=w
    assert abs(actual.mean()-goal)<.00005
    return nav,actual,w

def stats(nav,dates):
    a=np.r_[500.,nav]
    r=np.diff(a)/a[:-1]
    y=pd.Series(nav,index=dates).groupby(dates.year).last()
    yr=y/y.shift(fill_value=500)-1
    peak=np.maximum.accumulate(a)
    return [nav[-1],100*((nav[-1]/500)**(365.25/(dates[-1]-dates[0]).days)-1),
            100*(a/peak-1).min(),(a-peak).min(),252**.5*r.mean()/r.std(ddof=1),
            100*yr.min(),int((yr<0).sum())]

def timing(w,prices):
    # Center both series again inside each bootstrap draw.
    r=np.diff(prices)/prices[:-1]
    n=len(w)
    starts=np.random.default_rng(20261221).integers(n,size=(10000,(n+59)//60))
    def avg(a):
        sums=sum(np.roll(a,-i) for i in range(60))
        t=sums[starts].sum(axis=1)
        if n%60:
            t-=sum(a[(starts[:,-1]+i)%n] for i in range(n%60,60))
        return t/n
    cov=((w-w.mean())*r).mean()
    assert abs(cov-np.cov(w,r,ddof=0)[0,1])<1e-12
    return 25200*np.r_[cov,np.quantile(avg(w*r)-avg(w)*avg(r),[.0125,.9875])]

print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears')
for k in ['vix','rv']:
    checks=[]
    for offset in range(20):
        dates=z.index[offset+1:]
        p=spy.loc[dates].to_numpy()
        assert np.isfinite(p).all() and (p>0).all()
        events={}
        last=None
        for i in range(0,len(p)-1,20):
            w=1. if z['p'+k].iloc[i+offset]<.2 else .5
            if w!=last:
                events[i]=last=w
        active,weights=ledger(p,events)
        passive,wp,initial=match(p,weights.mean())
        fixed,wf=ledger(p,{0:.8})
        a,b,c=[stats(v,dates) for v in (active,passive,fixed)]
        checks.append([a[0]>b[0],a[2]>b[2],a[4]>b[4],a[0]>c[0],a[2]>c[2]])
        if offset==0:
            baseline=prev['simulate'](k)[0].to_numpy()[1:]
            np.testing.assert_allclose(active,baseline,atol=1e-8,rtol=0)
            hold=ledger(p,{0:1})[0]
            assert hold[-1]==2914.44
            for name,v,wt,init in [('hold',hold,1,1),('80/20',fixed,wf.mean(),.8),
                    (k,active,weights.mean(),events[0]),('matched',passive,wp.mean(),initial)]:
                print(name,'initial/mean',round(init,5),round(wt,5),np.round(stats(v,dates),4))
            t=timing(weights,p)
            # Secondary descriptive sensitivity, skip daily returns dated 2020.
            keep=dates[1:].year!=2020
            ex=25200*np.cov(weights[keep],(np.diff(p)/p[:-1])[keep],ddof=0)[0,1]
            print("ex2020 gross timing pp (diagnostic, no refit)",ex)
            print('annual gross timing pp + adjusted interval',t)
    m=np.array(checks)
    joint=int((m[:,0]&m[:,1]).sum())
    print(k,'wins',m.sum(axis=0),'joint',joint,'passed',joint>=15 and t[1]>0)

# 2026-12-21 research log. d5202af found no reliable gain for term,
# credit, breadth (3/3 failed robustness checks, 7 distinct past candidates).
# This round: both timing tests failed, 0/20 joint wins for each model.
# VIX and RV20 limited drawdown in 15 and 14 starts respectively.
# VIX 1885.30 vs 2399.41 matched, RV20 1925.39 vs 2289.71 matched.
# Sharpe0, no leverage. The 20 offsets overlap. Intervals address only
# these two contrasts, not the entire research history or parameter risk.
# Next: does the risk-off state miss early rebounds more than it avoids losses?
