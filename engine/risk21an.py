"""#21 after 3e0c0d71. Reused dates, correlated funds, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21an.py yahoo.csv [trusted dailycheck.py per risk21af]
Cederburg et al doi:10.1016/j.jfineco.2020.04.015 motivates transfer
and passive controls. QQQ/DIA missing. RSP (equal weight), IWM (small
cap) test whether SPY rebound effect travels across size exposures.
Require frozen first_only higher end and Sharpe0, no deeper DD vs
own RV on same >=15/20 starts in each fund. Hold and annual reset
to 2013-15 mean first target descriptive. SPY replication. Each
period starts fresh with $500, next adjusted close proxy, 6dp,
$1.50+10bp per order, cash zero return, no borrowing. Trading only.
"""
import numpy as np
import pandas as pd
import sys,runpy
from risk21am import first_only,test
from risk21ai import signals,book,schedule,path
from risk21z import run

def main():
    test()
    mirror=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    assert d.index.is_unique and (d[['SPY','IWM','RSP']]>0).all().all()
    for symbol in ['SPY','RSP','IWM']:
        s=d[symbol]
        flags=signals(d.assign(SPY=s))[0].rv
        raw=np.log(s.pct_change().rolling(20).std())
        for day in flags.index[::37]:
            assert flags[day]==(raw[day]>=np.quantile(raw.loc[:day].iloc[-253:-1],.8))
        train=flags.loc['2013':'2015']
        fixed=1-.5*first_only(train.values)[:-2].mean()
        print(symbol,'fixed',fixed)
        for start,end in [('2016','2025'),('2016','2020'),('2021','2025')]:
            f=flags.loc[start:end]
            rows={k:[] for k in ['first','rv','hold','annual']}
            for j in range(20):
                b=f.iloc[j:]
                p=s.loc[b.index].values
                rv,starts=schedule(b.values,True)
                first=first_only(b.values)
                check=np.zeros(len(b),bool)
                for i in starts[np.r_[True,np.diff(starts)>20]]:
                    check[i:i+20]=True
                np.testing.assert_array_equal(check[:-2],first[:-2])
                for k,half in [('first',first),('rv',rv),('hold',np.zeros(len(b),bool)),('annual',None)]:
                    if half is None:
                        target=np.full(len(p),np.nan)
                        target[0]=fixed
                        target[np.flatnonzero(np.diff(b.index.year))]=fixed
                    else:
                        target=np.where(np.r_[True,half[1:]!=half[:-1]],1-.5*half,np.nan)
                    nav,n,c,w=book(p,target)
                    if half is not None:
                        np.testing.assert_array_equal(nav,path(p,half,True)[0])
                        if mirror and start=='2016' and end=='2025':
                            trades,value=mirror['hesap'](pd.DataFrame({'signal':half.astype(float)},index=b.index),s,'signal','sonra',True)
                            assert trades==n and float(value)==nav[-1]
                    peak=np.maximum.accumulate(nav)
                    r=np.diff(nav)/nav[:-1]
                    yr=pd.Series(nav).groupby(b.index.year).last()
                    row=[nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
                         100*(nav/peak-1).min(),(nav-peak).min(),252**.5*r.mean()/r.std(),
                         (yr<yr.shift(fill_value=500)).sum(),n,c,w]
                    if k=='annual':
                        np.testing.assert_allclose(row,run(b,s,k,fixed)[:9],atol=1e-8)
                    rows[k].append(row)
            print(start,end,'end CAGR DD dollarDD Sharpe losses orders fees weight | end DD Sharpe joint wins vs ref')
            for k,values in rows.items():
                diff=np.array(rows['first'])-values
                wins=np.c_[diff[:,0]>0,diff[:,2]>=0,diff[:,4]>0]
                print(k,np.median(values,axis=0).round(4).tolist(),'' if k=='first' else (wins.sum(0),wins.all(1).sum()))
    if mirror: print('180 mirror checks passed')
if __name__=='__main__':
    main()

# 28 Dec 2026 log. Claude 1c03bc01 confirms SPY failure 3e0c0d71.
# At least 45 prior questions. New transfer fails 2/2 fund checks,
# each 20/20 higher end but 0/20 DD and joint vs own RV. First vs
# passive end RSP 1563.255/1591.49 (8 wins), IWM 1290.675/1375.64
# (0). Beats annual mix 20/20 jointly both, actual exposures differ.
# 2021-25 reset passive end ahead in all 3 x 20. 180 mirror checks.
# SPY risk21ag scores unchanged, no probability model change.
# Next: separate common SPY alarm vs own ETF alarm on identical ETFs.
