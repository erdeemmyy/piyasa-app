"""#21 after c16717b1. Reused data. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ay.py yahoo.csv [trusted Claude yavas_kural_kontrol.py per risk21au]
Daniel and Moskowitz nber.org/papers/w20439 motivate rebound risk.
Can suppressing midpoint target increases save fees while preserving
protective reductions? Require positive annual paired median end gaps
vs rank AND hold with median DD gap >=0 vs rank in >=6/9 non-2020
years AND no deeper median paired DD in 2020, both ETFs. Other arms
diagnostic. First 20 signals/year, next adjusted close proxy, 230
sessions, $500, six decimals, $1.50+10bp/order, no interest or debt.
"""
import contextlib
import hashlib
import io
import runpy
import sys
import pandas as pd
import numpy as np
from risk21ar import plan, signals, replay, stats, test_cent


def suppress(w,z,sides):
    u,m=w.copy(),z.copy()
    # Do not suppress initial allocation, including mid-block starts.
    # Side means target change, not realized fill direction after drift.
    for i in np.flatnonzero(z):
        if 0<i<len(w)-2 and np.sign(w[i]-w[i-1]) in sides:
            u[i:i+10]=w[i-1]
            m[i]=False
    return u,m


def main(file,mirror):
    test_cent()
    x=np.r_[.2,np.repeat(.8,10),1.,1.]
    y=np.arange(len(x))==1
    assert np.all(suppress(x,y,[1])[0][:11]==.2)
    np.testing.assert_array_equal(suppress(x[1:],y[1:],[1])[0],x[1:])
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv
    rv=d.SPY.pct_change().rolling(20).std().loc[flags.index].values
    h,w,z=plan(flags.values,rv,[])
    for sym in ['RSP','IWM']:
        rows={k:[] for k in ['hold','rank','noBuy','noSell','neither']}
        matches=0
        events={1:set(),-1:set(),0:set()}
        for year in range(2016,2026):
            for i in np.flatnonzero(flags.index.year==year)[:20]:
                s=slice(i,i+231)
                b=flags.index[s]
                assert len(b)==231 and b[-1].year==year
                p=d[sym].loc[b].values
                for j in np.flatnonzero(z[s]):
                    if 0<j<229:
                        events[np.sign(w[i+j]-w[i+j-1])].add(str(b[j].date()))
                for k,sides in [('hold',[]),('rank',[]),('noBuy',[1]),('noSell',[-1]),('neither',[1,-1])]:
                    u,m=suppress(w[s],z[s],sides)
                    if k=='hold':
                        u[:]=1.
                        m[:]=False
                    v,n,c,e=replay(p,u,m)
                    if mirror:
                        cash,orders=mirror(p[1:],u[:-2],m[:-2])
                        matches+=int(n==orders and float(cash)==v[-1])
                    rows[k].append(stats(v,b)+[n,c,e])
        print(sym,events,'matches',matches)
        print('end CAGR DD dollarDD Sharpe losses orders fees exposure')
        other=np.arange(10)!=4
        for k,r in rows.items():
            a=rows[k]=np.array(r)
            sub=a[np.repeat(other,20)]
            print(k,np.median(sub,axis=0).round(4).tolist(),sum(sub[:,0]<500),sub[:,0].min(),sub[:,2].min(),
                  '2020',np.median(a[80:100],axis=0)[:3])
        base=rows['rank']
        for k in ['noBuy','noSell']:
            x=rows[k]
            diff=np.c_[x[:,0]-base[:,0],x[:,0]-rows['hold'][:,0],
                       x[:,2]-base[:,2],x[:,7]-base[:,7]]
            yr=np.round(np.median(diff.reshape(10,20,4),axis=1),8)
            print(k,'annual paired vs rank, hold, DD vs rank, fees',yr.round(3))
            v=yr[other]
            joint=sum((v[:,0]>0)&(v[:,1]>0)&(v[:,2]>=0))
            print('wins rank hold DD joint crisis DD',sum(v[:,0]>0),sum(v[:,1]>0),sum(v[:,2]>=0),joint,yr[4,2])
        # Average marginal effect of keeping each side in two orderings.
        a,b,c,t=[rows[k][:,0] for k in ['rank','noBuy','noSell','neither']]
        buy=(a-b+c-t)/2
        sell=(a-c+b-t)/2
        np.testing.assert_allclose(buy+sell,a-t,atol=1e-10)
        pair=np.c_[buy,sell].reshape(10,20,2)
        print('mean keep buy/sell outside 2020, in 2020',pair[other].mean((0,1)),pair[4].mean(0))


if __name__=='__main__':
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()):
            mirror=runpy.run_path(sys.argv[2])['hesap500_genel']
    main(sys.argv[1],mirror)

# Post hoc diagnostic because only three non-2020 years contain
# increase targets. Isolate each full alarm with a fresh account.
def isolated(file):
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv
    rv=d.SPY.pct_change().rolling(20).std().loc[flags.index].values
    _,w,z=plan(flags.values,rv,[])
    for m in np.flatnonzero(z):
        if flags.index[m].year<2016 or w[m]<=w[m-1]:
            continue
        s=slice(m-10,m+13)
        u,t=w[s],z[s]
        assert len(u)==23 and u[20]==1
        gaps=[]
        for sym in ['RSP','IWM']:
            p=d[sym].loc[flags.index[s]].values
            gaps.append(round(replay(p,u,t)[0][-1]-replay(p,*suppress(u,t,[1]))[0][-1],2))
        print(flags.index[m].date(),gaps)

if __name__=='__main__':
    isolated(sys.argv[1])

# 29 Dec 2026 log. Claude 3f7dde25 output matched #56 (failed).
# #57 missed gate 0/9 both. Infeasible 6-year hurdle: only 3 years
# with buy targets outside 2020, Jan 2016 mostly before account entry.
# NoBuy vs rank median terminal differences negative in 2019/2022,
# seven ties. 2020 DD unchanged, noSell worsened DD 6.87/6.76pp.
# 2000 mirror matches. Isolated keep-buy positive 4/6 RSP 3/6 IWM
# including Jan 2016 block funded in Dec 2015. Overlapping accounts.
# risk21ag repeated Brier/ECE VIX .126406/.02639 RV .126472/.03842
# term .127142/.03228 credit .126514/.02766 breadth .126675/.02385.
# Three prior Brier failures. Next: move beyond rare alarms, assess
# clustered SPY forecast errors by independent drawdown episode.
