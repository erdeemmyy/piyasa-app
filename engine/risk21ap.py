"""#21 after f4df128b. Reused 2016-25. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ap.py yahoo.csv
Baker et al nber.org/papers/w26945 document concentrated two-way
jumps. Is the common alarm edge robust to a single missed spell?
Keep every return and later alarm fixed. Recompute quantities and
fees after skipping each half-weight spell separately. Minimum net
end must beat hold in >=15/20 starts per ETF, both required.
Worst deletion is ex post stress only, never a trading signal.
$500, next adjusted close proxy, $1.50+10bp/order, 6dp, cash at 0.
"""
import hashlib
import sys
import numpy as np
import pandas as pd
from risk21am import first_only, test
from risk21ai import signals, book
from risk21y import ledger


def omit(h):
    for i in np.flatnonzero(h[:-2] & ~np.r_[False,h[:-3]]):
        skip=h.copy()
        skip[i:i+20]=False
        yield i,skip


def stats(v,b):
    peak=np.maximum.accumulate(v)
    r=np.diff(v)/v[:-1]
    y=pd.Series(v).groupby(b.year).last()
    return [v[-1],100*((v[-1]/500)**(365.25/(b[-1]-b[1]).days)-1),
            100*(v/peak-1).min(),(v-peak).min(),np.sqrt(252)*r.mean()/r.std(),
            (y<y.shift(fill_value=500)).sum()]


def main(file):
    test()
    h=np.r_[np.ones(20,bool),False,np.ones(8,bool)]
    assert [(i,x.sum()) for i,x in omit(h)]==[(0,8),(21,20)]
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    common=signals(d)[0].rv.loc['2016':]
    assert len(common)==2514 and d.index.is_unique
    for sym in ['RSP','IWM']:
        own=signals(d.assign(SPY=d[sym]))[0].rv
        rows={k:[] for k in ['hold','own','shared','stress']}
        worst=[]
        count=0
        for j in range(20):
            b=common.index[j:]
            p=d[sym].loc[b].values
            h=first_only(common.iloc[j:].values)
            base=ledger(p,h)[0]
            paths=[]
            for i,skip in omit(h):
                v,n,c=ledger(p,skip)
                np.testing.assert_array_equal(v[:i+1],base[:i+1])
                target=np.where(np.r_[True,skip[1:]!=skip[:-1]],1-.5*skip,np.nan)
                check=book(p,target)
                np.testing.assert_array_equal(check[0],v)
                assert check[1:3]==(n,c)
                paths.append((v,i))
                count+=1
            stress,i=min(paths,key=lambda x:x[0][-1])
            worst.append((b[i+1].date(),b[min(i+21,len(b)-1)].date()))
            for name,v in [('hold',ledger(p,np.zeros_like(h))[0]),
                           ('own',ledger(p,first_only(own.loc[b].values))[0]),
                           ('shared',base),('stress',stress)]:
                rows[name].append(stats(v,b))
        print(sym,count,pd.Series(worst).value_counts().to_dict())
        print('end CAGR DD dollarDD Sharpe0 lossYears | relative% wins vs hold')
        for k,r in rows.items():
            gap=np.array(r)[:,0]/np.array(rows['hold'])[:,0]-1
            print(k,np.median(r,axis=0).round(5),round(100*np.median(gap),4),sum(gap>0))


if __name__=='__main__':
    main(sys.argv[1])

# 29 Dec 2026 log. After 47+ earlier questions. Calendar exclusion
# agreed with Claude (-9.55/-3.61% relative). One new robustness
# hypothesis failed, 2/2 funds failed. All 642 replay paths match
# book. Worst spell Feb 24 to Mar 23 2020 for 40/40, also matched
# orders and net with adapted Claude dailycheck per risk21ao using
# shared mask with those 20 positions set False. Paired relative
# medians RSP +15.45 to -10.44%, IWM +24.40 to -5.33%, wins 20 to
# zero each. Not independent starts or new data. No live candidate.
# risk21ag rerun Brier/ECE VIX .126406/.02639 RV .126472/.03842
# +term .127142/.03228 +credit .126514/.02766 +breadth .126675/.02385
# 3/3 fail Brier again (not new attempts). Next: can a continuous
# risk budget reduce single-spell dependence under equal exposure?
