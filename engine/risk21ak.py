"""#21 after 901973a8. Reused SPY 2016-25. Run with risk21ag.py for scores.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ak.py yahoo.csv
Cederburg et al doi:10.1016/j.jfineco.2020.04.015 motivates feasible
unmanaged controls. Freeze 2013-15 mean RV target per risk21z. Annual
reset vs initial only. Require RV to beat BOTH at trough and recovery
(median paired net returns) in >=3/4 completed >=10% episodes excluding
deepest. Secondary log attribution on all five episodes and complement.
Dates retrospective only, no re-entry at boundaries, no tuning.
Next adjusted close proxy, 6dp, $1.50+10bp, zero cash yield, $500.
"""
import numpy as np
import pandas as pd
import sys
from risk21aj import episodes
from risk21ai import signals,schedule,book
from risk21z import run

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
    legs={k:[] for k in stats}
    logs={k:[] for k in stats}
    for j in range(20):
        b=f.iloc[j:]
        p=s.values[j:]
        inside=np.zeros(len(p)-1,bool)
        for start,_,end in ix-j:
            assert not inside[start:end].any()
            inside[start:end]=True
        for k in stats:
            target=np.full(len(p),np.nan)
            target[0]=1 if k=='hold' else fixed
            if k=='annual':
                target[np.flatnonzero(np.diff(b.index.year))]=fixed
            if k in ['rv','vix']:
                half=schedule(b['pR'+k].values,True)[0]
                target=np.where(np.r_[True,half[1:]!=half[:-1]],1-.5*half,np.nan)
            nav,n,fees,w=book(p,target)
            ref=run(b,s,k,fixed)
            top=np.maximum.accumulate(nav)
            r=np.diff(nav)/nav[:-1]
            yr=pd.Series(nav).groupby(b.index.year).last()
            measured=[nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
                100*(nav/top-1).min(),(nav-top).min(),252**.5*r.mean()/r.std(),
                (yr<yr.shift(fill_value=500)).sum(),n,fees,w]
            np.testing.assert_allclose(measured,ref[:9],atol=1e-8)
            stats[k].append(measured)
            a,t,c=nav[ix-j].T
            legs[k].append(100*np.stack([t/a-1,c/a-1],axis=1))
            L=np.log1p(r)
            parts=[L[inside].sum(),L[~inside].sum()]
            assert np.isclose(parts[0],np.log(c/a).sum())
            assert np.isclose(sum(parts),np.log(nav[-1]/500))
            logs[k].append(parts)
    ok=np.ones((5,2),bool)
    print('episode sessions',inside.sum())
    for k in stats:
        print(k,'net CAGR DD USD Sharpe losses orders fees weight',np.median(stats[k],0).round(4).tolist())
        if k=='rv':
            continue
        gap=np.array(legs['rv'])-legs[k]
        med=np.median(gap,0)
        if k in ['annual','drift']:
            ok &= med>0
        print('RV minus',k,'trough recovery pp',med.round(4).tolist())
        rel=np.expm1(np.array(logs['rv'])-logs[k])*100
        print('relative wealth % inside/outside, wins',np.median(rel,0).round(4),(rel>0).sum(0))
    keep=np.delete(ok,worst,axis=0)
    print('both controls, trough recovery joint',keep.sum(0),keep.all(1).sum())
if __name__=='__main__':
    main()

# 28 Dec 2026 log. Claude bece9f6e and 901973a8 agree 2/4 vs hold.
# This round 1/1 joint test failed. Both buffers beaten at 4/4 troughs,
# only 2/4 recoveries ex 2020. All five cycles (969 returns) RV relative
# wealth vs hold +6.01%, outside -16.72%. Vs annual +6.09/-2.81%.
# 100 ledger checks. Ends RV 1862.37, annual 1800.185, drift 1923.785,
# hold 2101.285. Exposure differs. No unseen sample or causal inference.
# Same scores as 5be0425a, three additions still fail VIX Brier.
# Next: attribute outside-cycle drag to exposure vs fees vs turnover timing.
