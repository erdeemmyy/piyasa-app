"""#21 after c147c932. Reused SPY 2016-25. No tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ai.py yahoo.csv
Moreira & Muir nber.org/papers/w22208 motivates volatility management.
Custom causal benchmark: reduce turnover using last 252 RV targets
(exclude today) sampled every 63 sessions, execution next adjusted close.
Fail unless net end, DD and Sharpe0 all improve vs current RV on same
>=15/20 starts. Warm RV isolates initialization. VIX and hold descriptive.
500 USD, no cash yield, six decimals, $1.50 + 10bp. Simulation only.
"""
import numpy as np
import pandas as pd
from decimal import Decimal as D, ROUND_DOWN
from risk21ag import schedule,path
import sys

def signals(d):
    x=pd.DataFrame(dict(rv=np.log(d.SPY.pct_change().rolling(20).std()),vix=np.log(d['^VIX'])))
    ref=x.shift().rolling(252).quantile(.8)
    assert ref.loc['2013':].notna().all().all()
    f=(x>=ref).loc['2013':]
    # Extend for the two terminal non-trading rows ignored by schedule.
    warm=pd.Series(1-.5*schedule(np.r_[f.rv.values,False,False],True)[0][:-2],index=f.index)
    return f,warm,warm.shift().rolling(252).mean()

def book(p,target,paid=True):
    assert np.isfinite(p).all() and (p>0).all()
    cash,q=D(500),D(0)
    fixed,rate=(D('1.50'),D('.001')) if paid else (D(0),D(0))
    n=0
    nav=np.full(len(p),500.)
    fees=D(0)
    exposure=[]
    for i in range(1,len(p)):
        price=D(str(p[i]))
        t=0 if i==len(p)-1 else target[i-1]
        if np.isfinite(t):
            w=D(str(t))
            assert 0<=w<=1
            equity=cash+q*price
            side=1 if w*(equity-fixed)>=q*price else -1
            newq=w*(equity-fixed+side*rate*q*price)/(price*(1+side*w*rate))
            delta=(newq-q).quantize(D('.000001'),rounding=ROUND_DOWN)
            amount=round(delta*price,2)
            fee=round(fixed+abs(amount)*rate,2)
            if abs(amount)>fee:
                cash-=amount+fee
                q+=delta
                fees+=fee
                n+=1
                assert cash>=0 and q>=0
        nav[i]=float(cash)+float(q)*p[i]
        if i<len(p)-1:
            exposure.append(float(q)*p[i]/nav[i])
    assert q==0
    return nav,n,float(fees),100*np.mean(exposure)

def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    assert d.index.is_unique
    f,w,a=signals(d)
    f=f.loc['2016':'2025']
    assert len(f)==2514
    for date in f.index[::251]:
        _,_,prefix=signals(d.loc[:date])
        assert prefix.iloc[-1]==a.loc[date]==w.loc[:date].iloc[-253:-1].mean()
    results={k:[] for k in ['slow','rv','warm','vix','hold']}
    edges=[]
    for j in range(20):
        idx=f.index[j:]
        p=d.SPY.loc[idx].to_numpy()
        dates=idx[2:]
        row=[]
        for m in range(1,13):
            group=dates.year.to_numpy()-(dates.month.to_numpy()<m)
            row.append([(group==group[0]).sum(),(group==group[-1]).sum()])
        edges.append(row)
        for k in results:
            if k=='slow':
                target=np.full(len(p),np.nan)
                target[::63]=a.loc[idx[::63]].to_numpy()
            else:
                if k=='warm':
                    half=w.loc[idx].to_numpy()==.5
                elif k=='hold':
                    half=np.zeros(len(p),bool)
                else:
                    half=schedule(f[k].iloc[j:].values,True)[0]
                target=np.where(np.r_[True,half[1:]!=half[:-1]],1-.5*half,np.nan)
            nav,n,fees,exp=book(p,target)
            gross=book(p,target,False)[0]
            if k=='slow':
                cash,q=D(500),D(0)
                for i in [*range(1,len(p)-1,63),len(p)-1]:
                    price=D(str(p[i]))
                    wt=D(0) if i==len(p)-1 else D(str(w.loc[:idx[i-1]].iloc[-253:-1].mean()))
                    gap=wt*(cash+q*price-D('1.50'))-q*price
                    u=(gap/(price*(1+wt*D('.001').copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
                    value=round(u*price,2)
                    fee=round(D('1.50')+abs(value)*D('.001'),2)
                    if abs(value)>fee:
                        q+=u
                        cash-=value+fee
                    assert nav[i]==float(cash)+float(q)*p[i]
                assert q==0
            else:
                np.testing.assert_array_equal(nav,path(p,half,True)[0])
            r=np.diff(nav)/nav[:-1]
            peak=np.maximum.accumulate(nav)
            year=pd.Series(nav).groupby(idx.year).last()
            results[k].append([nav[-1],100*((nav[-1]/500)**(365.25/(idx[-1]-idx[1]).days)-1),
                100*(nav/peak-1).min(),(nav-peak).min(),np.sqrt(252)*r.mean()/r.std(),
                (year<year.shift(fill_value=500)).sum(),n,fees,exp,gross[-1]])
    e=np.array(edges)
    print('first min/max and last',np.c_[e[:,:,0].min(0),e[:,:,0].max(0),e[:,:,1].min(0)])
    assert np.all(np.ptp(e[:,:,1],axis=0)==0)
    print('net CAGR DD dollarDD Sharpe lossYears orders fees weight gross')
    for k in results:
        results[k]=np.array(results[k])
        print(k,np.median(results[k],0).round(4).tolist())
    for k in ['rv','warm','vix','hold']:
        diff=results['slow']-results[k]
        wins=diff[:,[0,2,4]]>0
        print(k,wins.sum(0),wins.all(1).sum(),'paired net/gross',np.median(diff[:,[0,9]],0))
if __name__=='__main__':
    main()

# 28 Dec 2026. Prior c147c932 1/2 failed. Claude 2b766ff0 edge
# lengths all reproduced. This round 1/1 failed, 0/20 joint or single
# wins vs RV and warm RV. Slow vs RV medians 1579.555 vs 1862.37,
# DD -31.45 vs -19.39, exposure 86.07 vs 86.21%, orders 38 vs 33.
# Paired end difference -273.57 net, -284.295 without costs. Hold
# 2101.285 DD -33.72. No new probabilities, same risk21ag inputs.
# Gross run skips only zero amounts. Skip paid orders <= fee.
# Adjusted closes proxy reinvested units. No actual historical fills.
# Next: is RV protection concentrated in a single crash? Compare
# independent peak-to-recovery episodes and missed rebounds.
