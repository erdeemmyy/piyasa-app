"""#21 after 732bb474. Reused 2016-25. No tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ao.py yahoo.csv [trusted dailycheck.py per risk21af]
Campbell et al nber.org/papers/w7590 motivates separating broad and
specific volatility. SPY alarm may avoid local whipsaws. Replace ONLY
signal source in frozen first_only. Same traded fund, require higher net
end and Sharpe0 and no deeper DD vs own first in >=15/20 starts per
fund on both RSP and IWM. Own renewing RV, hold and reset halves are
diagnostics. $500, fractional 6dp, next adjusted close approximation,
$1.50+10bp/order, no interest or borrowing. risk21ag for SPY scores.
"""
import numpy as np
import pandas as pd
import sys,runpy
from risk21am import first_only,test
from risk21ai import signals,book,schedule,path


def main():
    test()
    mirror=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    assert d.index.is_unique and (d[['SPY','IWM','RSP']]>0).all().all()
    common=signals(d)[0].rv
    for symbol in ['RSP','IWM']:
        s=d[symbol]
        flags=signals(d.assign(SPY=s))[0].rv
        raw=np.log(s.pct_change().rolling(20).std())
        for day in flags.index[::37]:
            assert flags[day]==(raw[day]>=np.quantile(raw.loc[:day].iloc[-253:-1],.8))
        for start,end in [('2016','2025'),('2016','2020'),('2021','2025')]:
            f=flags.loc[start:end]
            rows={k:[] for k in ['common','first','rv','hold']}
            for j in range(20):
                b=f.iloc[j:]
                p=s.loc[b.index].values
                rv,starts=schedule(b.values,True)
                first=first_only(b.values)
                check=np.zeros(len(b),bool)
                for i in starts[np.r_[True,np.diff(starts)>20]]:
                    check[i:i+20]=True
                np.testing.assert_array_equal(check[:-2],first[:-2])
                flags_spy=common.loc[b.index].values
                shared=first_only(flags_spy)
                shadow=schedule(flags_spy,True)[0]
                onset=np.flatnonzero(np.diff(np.r_[False,shadow[:-2]].astype(int))==1)
                replay=np.zeros(len(b),bool)
                for i in onset:
                    replay[i:i+20]=True
                np.testing.assert_array_equal(shared[:-2],replay[:-2])
                for k,half in [('common',shared),('first',first),('rv',rv),('hold',np.zeros(len(b),bool))]:
                    target=np.where(np.r_[True,half[1:]!=half[:-1]],1-.5*half,np.nan)
                    nav,n,c,w=book(p,target)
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
                    rows[k].append(row)
            print(symbol,start,end,'end CAGR DD dollarDD Sharpe losses orders fees weight | end DD Sharpe joint wins vs ref')
            for k,values in rows.items():
                diff=np.array(rows['common'])-values
                wins=np.c_[diff[:,0]>0,diff[:,2]>=0,diff[:,4]>0]
                print(k,np.median(values,axis=0).round(4).tolist(),'' if k=='common' else (wins.sum(0),wins.all(1).sum()))
    if mirror: print('160 mirror checks passed')
if __name__=='__main__':
    main()

# 29 Dec 2026 log. Claude confirms 732bb474 failed both. At least
# 46 prior questions. Here 0/2 full-period failures vs own first.
# RSP/IWM end 1844.175/1723.91 vs own first 1563.255/1290.675,
# hold 1591.49/1375.64. Joint 20/20 both vs own first and hold,
# 0/20 both vs renewing RV (deeper DD). 2021-25 reset 721.09/598.335
# trails hold 787.43/616.635 on all starts. 160 adapted mirror matches.
# SPY Brier rerun unchanged. Calendar dependence, unequal exposures,
# no unseen sample. QQQ/DIA absent. Next: isolate 2020 contribution
# via paired yearly log gaps, leave each year out without changing trades.
