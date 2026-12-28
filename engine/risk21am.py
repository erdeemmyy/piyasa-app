"""#21 after 4abe941d. Reused SPY 2016-25. No tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21am.py yahoo.csv [trusted dailycheck.py per risk21af]
Daniel & Moskowitz nber.org/papers/w20439 motivate rebound risk only.
Does maintaining half exposure after first 20 sessions miss rebounds?
Suppress contiguous renewals, preserving first alerts via shadow schedule.
Require higher end and Sharpe0, no deeper DD vs RV on >=15/20 starts
jointly. Subperiods diagnostic. No added probability model (risk21ag).
Next adjusted close proxy, $500, 6dp, $1.50+10bp, zero cash yield.
"""
import numpy as np
import pandas as pd
import sys,runpy
from risk21ai import signals,book,schedule,path

def first_only(flags):
    # At block expiry, a continuing alert extends the shadow block
    # only. A clear decision day rearms the next first alert.
    state=np.zeros(len(flags),bool)
    remaining=0
    armed=True
    for i,flag in enumerate(flags):
        if not remaining:
            if not flag:
                armed=True
                continue
            active=armed
            armed=False
            remaining=20
        state[i]=active
        remaining-=1
    return state

def test():
    f=np.ones(82,bool)
    f[40]=False
    expected=np.zeros(82,bool)
    expected[:20]=expected[41:61]=True
    np.testing.assert_array_equal(first_only(f),expected)
    for i in range(len(f)):
        np.testing.assert_array_equal(first_only(f[:i]),expected[:i])

def main():
    test()
    mirror=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    assert d.index.is_unique and (d.SPY>0).all()
    f=signals(d)[0].loc['2016':'2025']
    assert len(f)==2514
    for period in [f,f.loc[:'2020'],f.loc['2021':]]:
        rows={k:[] for k in ['rv','first','hold','vix']}
        blocks=[]
        for j in range(20):
            b=period.iloc[j:]
            p=d.SPY.loc[b.index].values
            rv,starts=schedule(b.rv.values,True)
            first=first_only(b.rv.values)
            onset=np.flatnonzero(np.diff(np.r_[False,rv[:-2]].astype(int))==1)
            expect=np.zeros(len(p),bool)
            for i in onset:
                expect[i:i+20]=True
            np.testing.assert_array_equal(first[:-2],expect[:-2])
            full=starts[starts+21<len(p)]
            ret=p[full+21]/p[full+1]-1
            renew=~np.isin(full,onset)
            blocks.append([(~renew).sum(),renew.sum(),sum(ret[renew]>0),
                           100*np.median(ret[~renew]),100*np.median(ret[renew])])
            for k,half in [('rv',rv),('first',first),('hold',np.zeros(len(p),bool)),
                           ('vix',schedule(b.vix.values,True)[0])]:
                target=np.where(np.r_[True,half[1:]!=half[:-1]],1-.5*half,np.nan)
                nav,n,c,w=book(p,target)
                np.testing.assert_array_equal(nav,path(p,half,True)[0])
                if mirror:
                    count,end=mirror['hesap'](b.assign(signal=half.astype(float)),d.SPY,'signal','sonra',True)
                    assert n==count and nav[-1]==float(end)
                peak=np.maximum.accumulate(nav)
                r=np.diff(nav)/nav[:-1]
                yr=pd.Series(nav).groupby(b.index.year).last()
                rows[k].append([nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
                   100*(nav/peak-1).min(),(nav-peak).min(),252**.5*r.mean()/r.std(),
                   (yr<yr.shift(fill_value=500)).sum(),n,c,w])
        print(period.index[[0,-1]],'first renew up medFirst medRenew',np.median(blocks,0))
        print('end CAGR DD dollarDD Sharpe lossYears orders fees weight')
        for k in rows:
            rows[k]=np.array(rows[k])
            print(k,np.median(rows[k],0).round(4).tolist())
        diff=rows['first']-rows['rv']
        wins=np.c_[diff[:,0]>0,diff[:,2]>=0,diff[:,4]>0]
        print('end DD Sharpe joint paired end',wins.sum(0),wins.all(1).sum(),np.median(diff[:,0]))
    if mirror: print('240 mirror matches')
if __name__=='__main__':
    main()

# 28 Dec 2026 log. Claude 6e436df3 agrees on 4abe941d attribution
# (1/2 contrasts failed). At least 44 prior questions. This round 1/1
# candidate failed. End wins 20/20 but DD and Sharpe0 each 0/20.
# First/RV/hold end 2340.17/1862.37/2101.285. Median SPY weight rises
# 86.21 to 93.58%. Reset 2021-25 first 898.12 vs hold 958.115.
# Median 12/18 positive renewal blocks. 240 adapted mirror matches.
# No change to probability forecasts, three additions still miss VIX
# Brier. Dependent offsets. Next: test frozen rule on another ETF
# against an exposure control before considering any refinements.
