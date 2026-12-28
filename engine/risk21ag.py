"""#21 28 Dec 2026 after 46df548e. Reused SPY 2016-25, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21ag.py yahoo.csv
Barber & Odean (2000) doi:10.1111/0022-1082.00226 motivates gross/net
comparison. RV reacts to realized shocks whereas VIX prices implied risk.
Does RV improve within-year timing over VIX even outside its best year?
Require positive within-year covariance spread after dropping best annual
contribution AND higher gross and net end on same >=15/20 starts.
Secondary contrasts descriptive. Year means are ex post attribution only.
Annual expanding logistic, t+2..21 barrier -5% from t+1. Daily alert
at 80th percentile prior 252, next adjusted close, half 20 sessions.
Fractional SPY 6dp, zero cash yield, $500, $1.50+10bp. Simulation.
"""
from risk21y import schedule,ledger
from risk21k import score
from decimal import Decimal as D, ROUND_DOWN
import numpy as np
import pandas as pd
import sys,contextlib,io,runpy
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def path(p,half,paid):
    assert (np.isfinite(p)&(p>0)).all()
    cash,q=D(500),D(0)
    fixed,rate=(D('1.50'),D('.001')) if paid else (D(0),D(0))
    nav=np.full(len(p),500.)
    w=np.zeros(len(p))
    count=0
    for i in range(1,len(p)):
        price=D(str(p[i]))
        if i==1 or i==len(p)-1 or half[i-1]!=half[i-2]:
            target=D(0) if i==len(p)-1 else D('.5') if half[i-1] else D(1)
            gap=target*(cash+q*price-fixed)-q*price
            u=(gap/(price*(1+target*rate.copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
            amount=(price*u).quantize(D('.01'))
            fee=(fixed+rate*abs(amount)).quantize(D('.01'))
            cash-=amount+fee
            q+=u
            count+=1
            assert cash>=0 and q>=0 and abs(amount)>fee
        nav[i]=float(cash)+float(q)*p[i]
        w[i]=float(q)*p[i]/nav[i]
    assert q==0
    if paid:
        ref,n,_=ledger(p,half)
        assert count==n
        np.testing.assert_array_equal(nav,ref)
    return nav,w[1:-1]

def attribution(w,r,year):
    years=np.unique(year)
    avg=pd.Series(w).groupby(year).transform('mean').to_numpy()
    a=(w-avg)*r
    np.testing.assert_allclose(a+avg*r,w*r,atol=1e-14)
    sums=np.array([a[year==y].sum() for y in years])
    n=np.array([(year==y).sum() for y in years])
    for y,v,m in zip(years,sums,n):
        mask=year==y
        assert np.isclose(v,m*np.cov(w[mask],r[mask],ddof=0)[0,1])
    return sums,n

def main():
    original=sys.argv
    try:
        sys.argv=original[:2]
        with contextlib.redirect_stdout(io.StringIO()):
            core=runpy.run_path(str(Path(__file__).with_name('risk21d.py')))
    finally:
        sys.argv=original
    s,x,h=core['s'],core['x'].copy(),core['z'].copy()
    end=s.index.to_series().shift(-21)
    label=(s.rolling(20).min().shift(-21)<=.95*s.shift(-1)).astype(int)
    x['until']=end
    x['target']=label
    keys=['vix','rv','term','credit','breadth']
    x=x.loc['2008-05-08':]
    assert x.index[252].strftime('%F')=='2009-05-08'
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            def fit(b):
                return make_pipeline(StandardScaler(),LogisticRegression()).fit(b[cols],b.target)
            long=fit(tr)
            ref=x.loc[:test.index[-1]].tail(252+len(test))
            assert ref.index[252:].equals(test.index)
            # Rescored history is used only for the current threshold.
            p=long.predict_proba(ref[cols])[:,1]
            history=np.lib.stride_tricks.sliding_window_view(p,253)[:,:252]
            h.loc[test.index,'p'+k]=p[252:]
            h.loc[test.index,'pR'+k]=(p[252:]>=np.quantile(history,.8,axis=1)).astype(float)
            if k in keys[:2]:
                assert long[-1].coef_[0,0]>0
                raw=ref[k]
                direct=(raw>=raw.shift().rolling(252).quantile(.8)).iloc[252:]
                np.testing.assert_array_equal(direct,h.loc[test.index,'pR'+k])
    for k in keys:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc['2016':].notna().all()
        h['pA'+k]=(p>=q).astype(float)
    z=h.loc['2016':].copy()
    z['y']=label.loc[z.index]
    assert len(z)==2514 and z.y.sum()==374
    for k in keys:
        print(k,score(z,k).round(7))
    keys+=['hold']
    rows={k:[] for k in keys}
    annual=[]
    for j in range(20):
        b=z.iloc[j:]
        p=s.loc[b.index].values
        yr=b.index.year.to_numpy()
        ret=np.diff(p[1:])/p[1:-1]
        timing={}
        for k in keys:
            flags=np.zeros(len(p),bool) if k=='hold' else b['pR'+k].eq(1).values
            half=schedule(flags,True)[0]
            nav,_=path(p,half,True)
            gross,w=path(p,half,False)
            assert gross[-1]>nav[-1]
            if k=='hold':
                assert abs(gross[-1]-500*p[-1]/p[1])<.05
            timing[k],n=attribution(w,ret,yr[2:])
            pooled=25200*np.mean((w-w.mean())*ret)
            between=25200*sum((w[yr[2:]==t].mean()-w.mean())*ret[yr[2:]==t].sum()
                              for t in np.unique(yr[2:]))/n.sum()
            assert np.isclose(pooled,between+25200*timing[k].sum()/n.sum())
            peak=np.maximum.accumulate(nav)
            r=np.diff(nav)/nav[:-1]
            y=pd.Series(nav).groupby(yr).last()
            rows[k].append([gross[-1],nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
                100*(nav/peak-1).min(),(nav-peak).min(),np.sqrt(252)*r.mean()/r.std(),
                (y<y.shift(fill_value=500)).sum(),100*w.mean(),25200*timing[k].sum()/n.sum(),pooled,between])
        a=timing['rv']-timing['vix']
        annual.append([25200*a.sum()/n.sum(),25200*((a.sum()-a)/(n.sum()-n)).min(),
                       (a>0).sum(),*list(100*a)])
    print('gross net CAGR DD dollarDD Sharpe0 lossYears meanGrossWeight within_pp pooled_pp between_pp')
    for k in keys:
        rows[k]=np.array(rows[k])
        print(k,np.median(rows[k],axis=0).round(5))
    diff=rows['rv']-rows['vix']
    a=np.array(annual)
    print('paired gross/net gap, avoided cost drag',np.median(diff[:,:2],axis=0),np.median(diff[:,1]-diff[:,0]))
    print('within pp, worst deletion pp, years positive, 2016-25 contributions',np.median(a,axis=0).round(5))
    print('worst deletion range',a[:,1].min(),a[:,1].max())
    print('joint wins',((diff[:,0]>0)&(diff[:,1]>0)&(a[:,1]>0)).sum())
    assert np.isclose(np.median(rows['rv'][:,1]),1862.37)
if __name__=='__main__':
    main()

# 28 Dec 2026 log. Prior 46df548e 2/2 failed. Claude 7cf35685 and #21
# agree age vs base driven by costs. This round one relative robustness
# test, zero failures, no new model selection. 120 net paths match ledger.
# RV vs VIX paired median gross +455.735 net +567.99, joint 20/20.
# Within-year timing gap +1.4623 annual pp, 7 positive years, worst
# deletion +1.023 median. RV within -0.3545 between +1.16927 pooled
# +0.81591. Arithmetic covariance, not CAGR. Medians need not add.
# VIX within -1.68916. RV/VIX/hold net 1862.37/1292.155/2101.285.
# All three previously failed additions still worse Brier than VIX.
# Reused overlapping starts. No independent holdout. Next: test whether
# yearly exposure effect survives shifting the calendar partition.
