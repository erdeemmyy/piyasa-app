"""#21 after 1d716181. Reused data. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21at.py yahoo.csv
Baker et al nber.org/papers/w26945 motivate extreme event sensitivity.
Does rank add value beyond both delayed and flat protection independent
of a single sizing decision? For each comparator separately substitute
its policy in exactly one alarm, keeping alarm history unchanged.
Worst net end must exceed respective all-comparator end for BOTH
comparisons jointly in >=15/20 starts per fund. Worst case is ex post
only, no trading. Same $500, next adjusted close proxy, six decimals,
$1.50+10bp/order and zero interest. Feb 2020 descriptive.
"""
from collections import Counter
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
        counts=[Counter(),Counter()]
        cases=0
        for j in range(20):
            b=flags.index[j:]
            p=d[sym].loc[b].values
            h,w,z=plan(flags.iloc[j:].values,rv.loc[b].values,init)
            starts=[i for i,_ in omit(h)]
            assert starts[-1]+21<len(b)
            a=w[starts]
            no=np.zeros(len(b),bool)

            late=assign(len(b),starts,np.full(len(a),.75))
            fixed=1-.5*h
            def summary(v):
                nav,n,c,e=v
                return stats(nav,b)+[n,c,e]
            for k,u,m in [('hold',np.ones_like(w),no),('fixed',fixed,no),
                          ('late',late,z),('rank',w,z)]:
                rows[k].append(summary(replay(p,u,m)))
            base=replay(p,w,z)[0]
            line=[]
            for idx,(key,target,reset) in enumerate([('fixed',fixed,no),('late',late,z)]):
                control=rows[key][-1][0]
                results=[]
                feb=None
                for i in starts:
                    x=w.copy()
                    mask=z.copy()
                    x[i:i+20]=target[i:i+20]
                    mask[i:i+20]=reset[i:i+20]
                    assert abs(x.sum()-w.sum())<1e-8
                    v=replay(p,x,mask)
                    np.testing.assert_array_equal(v[0][:i+1],base[:i+1])
                    if b[i+1]==pd.Timestamp('2020-02-24'):
                        feb=v[0][-1]
                    results.append((v,i))
                    cases+=1
                assert feb is not None
                worst,pos=min(results,key=lambda t:t[0][0][-1])
                counts[idx][str(b[pos+1].date())]+=1
                rows.setdefault(key+'_stress',[]).append(summary(worst))
                line.extend([worst[0][-1]-control,feb-control,base[-1]-control])
            checks.append(line)
        print(sym,cases,'end CAGR DD dollarDD Sharpe0 losses orders fees exposure')
        for k,r in rows.items():
            print(k,np.median(r,axis=0).round(5).tolist())
        x=np.array(checks)
        print('fixed then late: worst Feb original paired medians, wins, joint')
        print(np.median(x,axis=0),(x>0).sum(0),(x[:,[0,3]]>0).all(1).sum(),counts)


if __name__=='__main__':
    main(sys.argv[1])

# 29 Dec 2026 log. Claude e4c97d03 rerun matches #51 (20/14).
# #52 one more failed two-fund gate, 1284 substitutions. Joint 18/9.
# Worst single switch to fixed vs fixed median paired +55.67/-6.06 USD,
# to late vs late +211.055/+134.22 (20/20 both). Most influential
# execution 12 Jun 2020 RSP and 19 Aug 2019 IWM (14/20 each).
# Feb 24 2020 switch to fixed +113.49/+83.60 vs fixed, 20/20 each.
# Claude hesap500_genel terminal-only cross-check matched these counts
# and paired medians. Does not resolve missed alarm risk (#50).
# risk21ag repeated unchanged Brier/ECE VIX .126406/.02639,
# RV .126472/.03842, term .127142/.03228, credit .126514/.02766,
# breadth .126675/.02385. Three earlier failures. Dependent starts,
# reused sample. Next: separate initial inventory effects by carrying
# pre-period alarm state into evaluation with a fresh $500 account.
