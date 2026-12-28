"""#21 after 722e0ce3. Reused SPY 2016-25. Run with risk21ag.py for scores.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21al.py yahoo.csv
Holdings attribution inspired by Andreu et al doi:10.1016/j.iref.2018.02.003.
Custom exact log bridge, paid weights, realized net paths. No tuning.
Outside five risk21ak episodes, mean underweight might explain most
RV drag as SPY rises. Require negative gap AND exposure contribution
more negative than half the net gap on >=15/20 starts vs hold. Same
secondary test vs annual. Ex post diagnostics only, no trading on labels.
Next adjusted close proxy, $500, 6dp, $1.50+10bp, zero cash yield.
"""
from decimal import Decimal as D, ROUND_DOWN
import numpy as np
import pandas as pd
import sys
from risk21aj import episodes
from risk21ai import signals,schedule,book

def audit(p,target):
    # Sparse replay. Mark positions before the closing order, then
    # isolate the cent rounding of notional from explicit fees.
    ref,n,fees,avg=book(p,target)
    trades=np.r_[np.flatnonzero(np.isfinite(target[:-2]))+1,len(p)-1]
    cash,q=D(500),D(0)
    weights=np.zeros(len(p))
    cost=np.zeros(len(p)-1)
    rounding=np.zeros_like(cost)
    paid=[]
    for i,j in zip(trades,np.r_[trades[1:],len(p)]):
        f=D(str(p[i]))
        w=D(0) if i==len(p)-1 else D(str(target[i-1]))
        pre=cash+q*f
        gap=w*(pre-D('1.50'))-q*f
        u=(gap/(f*(1+w*D('.001').copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
        value=round(u*f,2)
        fee=round(D('1.50')+abs(value)*D('.001'),2)
        if abs(value)>fee:
            mid=pre+u*f-value
            rounding[i-1]=np.log(float(mid/pre))
            cost[i-1]=np.log(float((mid-fee)/mid))
            paid.append(fee)
            cash-=value+fee
            q+=u
        assert cash>=0 and q>=0
        np.testing.assert_array_equal(ref[i:j],float(cash)+float(q)*p[i:j])
        weights[i:j]=float(q)*p[i:j]/ref[i:j]
    assert q==0 and len(paid)==n and float(sum(paid))==fees
    assert np.isclose(100*weights[1:-1].mean(),avg)
    r=weights[:-1]*np.diff(p)/p[:-1]
    np.testing.assert_allclose(np.diff(np.log(ref)),np.log1p(r)+cost+rounding,atol=1e-13)
    return ref,weights[:-1],cost,rounding

def split(data,p,mask):
    nav,w,c,e=data
    r=np.diff(p)/p[:-1]
    # First return carries entry costs only. No pre-entry exposure.
    active=mask.copy()
    active[0]=False
    x,y=w[active],r[active]
    level=x.mean()*y.sum()
    timing=(x-x.mean())@y
    assert np.isclose(timing,len(x)*np.cov(x,y,ddof=0)[0,1])
    compound=(np.log1p(x*y)-x*y).sum()
    net=np.diff(np.log(nav))[mask].sum()
    parts=[level,timing,compound,c[mask].sum(),e[mask].sum()]
    assert abs(sum(parts)-net)<1e-10
    return np.array([*parts,net,x.mean()])
def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    assert d.index.is_unique and (d.SPY>0).all()
    f=signals(d)[0]
    train=f.loc['2013':'2015','rv'].values
    fixed=1-.5*schedule(train,True)[0][:-2].mean()
    assert np.isclose(fixed,.8892572944297082)
    f=f.loc['2016':'2025'].rename(columns={'rv':'pRrv','vix':'pRvix'})
    s=d.SPY.loc[f.index]
    ev=episodes(d.SPY,f.index[20],f.index[-1])
    ix=np.array([[s.index.get_loc(day) for day in row] for row in ev])
    worst=np.argmin(s.values[ix[:,1]]/s.values[ix[:,0]])
    assert len(ev)==5 and ev[worst][1].year==2020
    print('fixed',fixed,'troughs',[str(b.date()) for a,b,c in ev])
    stats={k:[] for k in ['rv','annual','drift','hold','vix']}
    for j in range(20):
        b=f.iloc[j:]
        p=s.values[j:]
        inside=np.zeros(len(p)-1,bool)
        for start,_,end in ix-j:
            assert not inside[start:end].any()
            inside[start:end]=True
        rows={}
        for k in stats:
            target=np.full(len(p),np.nan)
            target[0]=1 if k=='hold' else fixed
            if k=='annual':
                target[np.flatnonzero(np.diff(b.index.year))]=fixed
            if k in ['rv','vix']:
                half=schedule(b['pR'+k].values,True)[0]
                target=np.where(np.r_[True,half[1:]!=half[:-1]],1-.5*half,np.nan)
            data=audit(p,target)
            rows[k]=split(data,p,~inside)
            assert np.isclose(rows[k][5]+split(data,p,inside)[5],np.log(data[0][-1]/500))
        for k in stats:
            stats[k].append(rows['rv']-rows[k])
    print('RV minus ref, exposure timing compounding fees rounding net weightDifference')
    for k in ['hold','annual','drift','vix']:
        a=np.array(stats[k])
        gap=a[:,5]
        dominant=(gap<0)&(a[:,0]<gap/2)
        # Common log-to-simple conversion per path preserves additivity.
        scaled=100*a[:,:6]*(np.expm1(gap)/gap)[:,None]
        np.testing.assert_allclose(scaled[:,:5].sum(1),scaled[:,5],atol=1e-8)
        print(k,'dominant',dominant.sum(),'negative',sum(gap<0),'weight pp',100*np.median(a[:,6]))
        print('mean pp',scaled.mean(0).round(6),'median pp',np.median(scaled,0).round(6))
        if k in ['hold','annual']:
            assert round(np.median(scaled[:,5]),4)=={'hold':-16.7167,'annual':-2.8079}[k]
if __name__=='__main__':
    main()

# 28 Dec 2026 log. Reproduced 722e0ce3 and verified Claude 6866c3af
# caveat. Prior joint cycle gate failed 2/4. New 1 of 2 contrasts fails.
# Outside, RV underweight dominates vs hold 20/20 but annual 0/20.
# Mean pp vs hold -9.400 level -5.016 timing +.581 compound -2.504 fees
# -.001 rounding = -16.339 (median -16.717). Vs annual level +4.204,
# timing -4.899, fees -1.574, net -2.463. Mean terms additive before
# rounding. 100 paths checked. Net ends RV/annual/hold 1862/1800/2101.
# At least 43 prior questions, dependent starts, no causal or OOS claim.
# Brier unchanged: term, credit, breadth all miss VIX. Next: isolate
# first half vs renewal blocks of defensive spells without retuning.
