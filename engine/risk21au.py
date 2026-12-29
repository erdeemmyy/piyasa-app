"""#21 after 1fb7aca0. Reused data. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21au.py yahoo.csv [trusted Claude yavas_kural_kontrol.py per risk21aq]
quantconnect.com/docs/v2/writing-algorithms/historical-data/common-errors
motivates preloading state without orders. Does rank survive independent
account funding dates when live alarm state is carried? 2016-25 first
20 signals each year, 230 sessions including entry and exit (229 returns) each. Year passes if within-year
median paired terminal gains vs fixed and hold and DD gain vs hold all
positive. Require >=7/10 years both ETFs. Reset with same past ranks
isolates restart. Refresh $500 only between simulations, never within.
Next adjusted close proxy, six decimals, $1.50+10bp/order, zero yield.
"""
import contextlib
import hashlib
import io
import runpy
import sys
import pandas as pd
import numpy as np
from risk21ar import omit, plan, signals, replay, stats, test_cent


def main(file,mirror):
    test_cent()
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv
    rv=d.SPY.pct_change().rolling(20).std().loc[flags.index].values
    h,w,z=plan(flags.values,rv,[])
    starts=np.array([i for i,_ in omit(h)])
    assert d.index.is_unique and len(flags.loc['2016':])==2514
    no=np.zeros(231,bool)
    for sym in ['RSP','IWM']:
        rows={k:[] for k in ['hold','fixed','rank','reset']}
        changes=matches=0
        for year in range(2016,2026):
            for i in np.flatnonzero(flags.index.year==year)[:20]:
                s=slice(i,i+231)
                b=flags.index[s]
                assert len(b)==231 and b[-1].year==year
                p=d[sym].loc[b].values
                # Check that later prices cannot alter any executable target.
                _,prefix,mid=plan(flags.values[:s.stop],rv[:s.stop],[])
                np.testing.assert_array_equal(prefix[i:-2],w[s][:-2])
                np.testing.assert_array_equal(mid[i:-2],z[s][:-2])
                _,cold,reb=plan(flags.values[s],rv[s],rv[starts[starts<i]])
                changes+=int(np.any(cold[:-2]!=w[s][:-2]))
                for k,u,m in [('hold',np.ones(231),no),('fixed',1-.5*h[s],no),
                              ('rank',w[s],z[s]),('reset',cold,reb)]:
                    v,n,c,e=replay(p,u,m)
                    assert v[0]==500
                    if mirror:
                        cash,orders=mirror(p[1:],u[:-2],m[:-2])
                        matches+=int(n==orders and float(cash)==v[-1])
                    a=stats(v,b)
                    rows[k].append(a+[n,c,e])
        print(sym,'changed',changes,'mirror',matches,'end CAGR DD dollarDD Sharpe0 losses orders fees exposure')
        for k,r in rows.items():
            r=rows[k]=np.array(r)
            assert len(r)==200
            print(k,np.median(r,axis=0).round(4).tolist(),'loss count',sum(r[:,0]<500),
                  'worst end',r[:,0].min(),'worst DD',r[:,2].min())
        x=rows['rank']
        delta=np.c_[x[:,0]-rows['fixed'][:,0],x[:,0]-rows['hold'][:,0],
                    x[:,2]-rows['hold'][:,2],x[:,0]-rows['reset'][:,0]]
        annual=np.median(delta.reshape(10,20,4),axis=1)
        print('annual paired vs fixed, hold, DD vs hold, vs reset',annual.round(3))
        print('wins by column, joint',(annual>0).sum(0),(annual[:,:3]>0).all(1).sum())
        print('vs reset lower equal higher',[(np.sign(delta[:,3])==a).sum().item() for a in [-1,0,1]])


if __name__=='__main__':
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()):
            mirror=runpy.run_path(sys.argv[2])['hesap500_genel']
    main(sys.argv[1],mirror)

# 29 Dec 2026. Claude e26321d0 rerun exactly matched #52 (18/9).
# #53 failed one joint hypothesis. 230 returns crossed year boundary
# for last starts in 2023/25, so 230 inclusive sessions used throughout.
# RSP/IWM yearly wins 1/10 and 2/10. Rank beat hold in 2/4 years
# respectively. 2020 median paired advantage +162.715/+163.005 USD.
# Changed weights vs reset in 55/200 starts per ETF. All 1600 terminal
# and order checks matched Claude. Overlapping starts, reused data.
# risk21ag repeated unchanged Brier/ECE VIX .126406/.02639,
# RV .126472/.03842, term .127142/.03228, credit .126514/.02766,
# breadth .126675/.02385. Three earlier failures. Next: decompose
# short-account relative losses into fees and gross timing by year.
