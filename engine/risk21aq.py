"""#21 after 118857d4, reused 2016-25. Run from repo root
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21aq.py yahoo.csv [trusted Claude denetim/yavas_kural_kontrol.py at 70ae6b6d]
Moreira & Muir nber.org/papers/w22208 motivate scaling by recent
risk. Custom percentile sizing instead of leverage. First-only SPY
RV20 alarm, high volatility rank implies smaller weight for 20 days.
51 midpoint weights average 50% under uniform high ranks, realized
exposure can differ. No fitted parameters. Net worst single omission
must beat hold and fixed's worst, normal DD no deeper than fixed,
joint >=15/20 starts in each fund. Deletion is ex post stress only.
$500, 6dp, next adjusted close proxy, $1.50+10bp, idle cash earns zero.
"""
import contextlib
import hashlib
import io
import runpy
import sys
import numpy as np
import pandas as pd
from risk21ap import first_only, omit, signals, stats, book, ledger, test


def weights(spy):
    vol=spy.pct_change().rolling(20).std()
    rank=vol.rolling(253).rank(method='max')-1
    return ((252.5-rank)/51).clip(upper=1)


def apply(p,w):
    t=np.where(np.r_[True,np.diff(w)!=0],w,np.nan)
    nav,n,c,a=book(p,t)
    return nav,n,c,a


def main(file,mirror):
    test()
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv.loc['2016':]
    sizes=weights(d.SPY).loc[flags.index]
    assert len(flags)==2514 and d.index.is_unique and sizes[flags].between(0,1).all()
    for date in flags[flags].index[::15]:
        v=d.SPY.loc[:date].pct_change().rolling(20).std().iloc[-253:]
        assert sizes[date]==((v.iloc[:-1]>v.iloc[-1]).sum()+.5)/51
    for sym in ['RSP','IWM']:
        rows={k:[] for k in ['hold','fixed','scaled','fixed_skip','scaled_skip']}
        for j in range(20):
            b=flags.index[j:]
            p=d[sym].loc[b].values
            h=first_only(flags.iloc[j:].values)
            blocks=[i for i,_ in omit(h)]
            for k in ['hold','fixed','scaled']:
                w=np.ones(len(b))
                if k!='hold':
                    for i in blocks:
                        w[i:i+20]=.5 if k=='fixed' else sizes[b[i]]
                nav,n,c,a=apply(p,w)
                if k!='scaled':
                    np.testing.assert_array_equal(nav,ledger(p,w==.5)[0])
                if mirror:
                    cash,orders=mirror(p[1:],w[:-2],np.zeros(len(b)-2,bool))
                    assert float(cash)==nav[-1] and n==orders
                rows[k].append(stats(nav,b)+[n,c,a])
                if k=='hold':
                    continue
                trials=[]
                for i in blocks:
                    u=w.copy()
                    u[i:i+20]=1.
                    alt=apply(p,u)
                    np.testing.assert_array_equal(nav[:i+1],alt[0][:i+1])
                    trials.append(alt)
                v,m,fee,avg=min(trials,key=lambda t:t[0][-1])
                rows[k+'_skip'].append(stats(v,b)+[m,fee,avg])
        print(sym,'end CAGR DD dollarDD Sharpe0 losses orders fees exposure')
        for k,r in rows.items():
            rows[k]=np.array(r)
            print(k,np.median(r,axis=0).round(4).tolist())
        stress=rows['scaled_skip'][:,0]
        wins=np.c_[stress>rows['hold'][:,0],stress>rows['fixed_skip'][:,0],
                   rows['scaled'][:,2]>=rows['fixed'][:,2]]
        print('vs hold, vs fixed skip, DD, joint',wins.sum(0),wins.all(1).sum())


if __name__=='__main__':
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()):
            mirror=runpy.run_path(sys.argv[2])['hesap500_genel']
    main(sys.argv[1],mirror)

# 29 Dec 2026 log. Claude 6e3325be block replay rerun matched 118857d4.
# Question 49 after 48. One failed hypothesis, both funds 0/20 joint.
# Scaled normal RSP/IWM $1659.48/1490.72, DD -34.19/-36.61 vs fixed
# -21.90/-31.12. Worst omission $1534.115/1369.04 beats fixed 20/20
# both but hold only 0/20 and 9/20. 120 normal ledgers match Claude.
# Initial crossing ranks nonuniform, 21 Feb 2020 weight 85.29%.
# Exposure ~97.14 vs 93.57%, sizing and idle cash confounded.
# risk21ag repeated unchanged. Brier/ECE VIX .126406/.02639,
# RV .126472/.03842, term .127142/.03228, credit .126514/.02766,
# breadth .126675/.02385. Three earlier Brier failures, no new fits
# selected. Dependent starts. Next test rank among prior onsets only
# with prior-only exposure control, not unconditional daily ranks.
