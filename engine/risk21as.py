"""#21 after f6fa6c65. Reuse 2016-25. Run from repo root
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21as.py yahoo.csv
Does onset severity help beyond generic late protection? Require
net end strictly above >=75% of nonzero rotations AND a causal
75/25 schedule on same >=15/20 starts both ETFs. Adjacent shifts
on identical interior blocks as wrap check motivated by
doi:10.1371/journal.pbio.3002758. No stationarity assumed, no p-value.
Shifts incl future values are retrospective controls only, never
candidates. $500, next adjusted close proxy, six decimals, cash 0%
yield, $1.50+10bp/order. No parameter selection.
"""
import sys
import hashlib
import pandas as pd
import numpy as np
from risk21ar import omit, plan, first_only, signals, replay, stats, test_cent


def assign(length,starts,values):
    w=np.ones(length)
    assert len(starts)==len(values)
    for i,a in zip(starts,values):
        w[i:i+10]=a
        w[i+10:i+20]=1-a
    return w


def main(file):
    test_cent()
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv
    rv=d.SPY.pct_change().rolling(20).std()
    pre=flags.loc[:'2015']
    init=[rv[pre.index[i]] for i,_ in omit(first_only(np.r_[pre.values,False,False]))]
    flags=flags.loc['2016':]
    assert len(init)==7 and len(flags)==2514 and d.index.is_unique
    for sym in ['RSP','IWM']:
        rows={k:[] for k in ['hold','fixed','late','rank']}
        checks=[]
        for j in range(20):
            b=flags.index[j:]
            p=d[sym].loc[b].values
            h,w,z=plan(flags.iloc[j:].values,rv.loc[b].values,init)
            starts=[i for i,_ in omit(h)]
            assert starts[-1]+21<len(b)
            a=w[starts]
            no=np.zeros(len(b),bool)
            def run(v):
                return replay(p,assign(len(b),starts,v),z)[0][-1]
            np.testing.assert_array_equal(w,assign(len(b),starts,a))
            late=assign(len(b),starts,np.full(len(a),.75))
            for k,u,m in [('hold',np.ones_like(w),no),('fixed',1-.5*h,no),
                          ('late',late,z),('rank',w,z)]:
                nav,n,c,e=replay(p,u,m)
                rows[k].append(stats(nav,b)+[n,c,e])
            shifts=np.array([run(np.roll(a,s)) for s in range(1,len(a))])
            assert len(shifts)==len(a)-1
            pct=np.mean(nav[-1]>shifts)
            # Same edge weights for all three variants, no wrapping.
            adj=[]
            for offset in [-1,0,1]:
                v=a.copy()
                v[1:-1]=a[np.arange(1,len(a)-1)+offset]
                adj.append(run(v))
            assert adj[1]==nav[-1]
            checks.append([len(shifts),pct,np.median(shifts),pct>=.75,
                           nav[-1]>rows['late'][-1][0],adj[1]>max(adj[0],adj[2])])
        print(sym,'end CAGR DD dollarDD Sharpe0 losses orders fees exposure')
        for k,r in rows.items():
            print(k,np.median(r,axis=0).round(5).tolist())
        x=np.array(checks)
        print('rotations, median fraction and control, gates, joint, range',
              x[:,0].sum(),np.median(x[:,1:3],axis=0),x[:,3:].sum(0),
              x[:,3:5].all(1).sum(),x[:,1].min(),x[:,1].max())


if __name__=='__main__':
    main(sys.argv[1])

# 29 Dec 2026 log. #50 failed joint both. Claude corrected event log
# rerun with updated hesap500 and rv_sabit_kontrol matches sirali_blok.txt.
# #51 one more failed two-fund hypothesis. RSP 20/20, IWM 14/20.
# 301 rotations per ETF. Median fractions beaten 1 and .9333.
# Both adjacent comparisons and causal late control beaten 20/20 each.
# Rank vs late $1946.655/1647.98 and 1787.61/1519.375. Rank DD
# still deeper than fixed and #50 omission risk stands. Dependent
# starts, few distinct blocks. risk21ag rerun unchanged Brier/ECE
# VIX .126406/.02639 RV .126472/.03842 term .127142/.03228
# credit .126514/.02766 breadth .126675/.02385. Three prior Brier
# failures. Next: measure concentration of rank advantage by replacing
# each single block with late weights, including Feb 2020.
