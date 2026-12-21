"""#21 Re-entry, research only. Run python engine/risk21f.py yahoo.csv
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Optional argument 2: trusted baaae2c6:engine/algoritma/dusus20/denetim/hesap500.py
Depends on risk21d/e in ca2a4f0d. Reuses 2013-25, not new validation.
Daniel/Moskowitz doi:10.3386/w20439 motivate rebounds in volatile markets.
Close-only analogue of help.trendspider.com/kb/indicators/donchian-channel.
Hypothesis: direction beyond volatility helps restore SPY exposure. No refit.
Each model must beat BOTH standard and unconditional five-session reset
on terminal value with no worse DD than standard in >=15/20 starts, and
both lower bounds for net log growth must exceed zero (4 contrasts total).
"""
import sys, runpy, io, contextlib
from pathlib import Path
import numpy as np
import pandas as pd

def schedule(price, prob, mode):
    # Index i denotes a decision close, execution on price[i+1].
    if (len(price)<3 or len(price)!=len(prob) or not np.isfinite(price).all()
        or min(price)<=0 or not np.isfinite(prob).all() or min(prob)<0 or max(prob)>1):
        raise ValueError('bad prices or probabilities')
    events={}
    state=None
    for i in range(len(price)-2):
        aim=state
        if i%20==0:
            aim=.5 if prob[i]>=.20 else 1.
        elif state==.5:
            if mode=='timer' and i%20==5:
                aim=1.
            if mode=='break' and i>=5 and price[i]>max(price[i-5:i]):
                aim=1.
        if aim!=state:
            events[i]=state=aim
    return events

def tests():
    p=np.ones(45)
    p[7]=2
    q=np.full(45,.3)
    assert schedule(p,q,'base')=={0:.5}
    assert schedule(p,q,'timer')=={0:.5,5:1.,20:.5,25:1.,40:.5}
    assert schedule(p,q,'break')=={0:.5,7:1.,20:.5}
    p[8:]=3
    assert schedule(p,q,'break')[7]==1.
    for bad in (np.nan,np.inf,-.01,1.01):
        q[0]=bad
        try:
            schedule(p,q,'break')
        except ValueError:
            continue
        raise AssertionError('invalid signal accepted')

def logdiff(a,b):
    v=np.diff(np.log(np.r_[500.,a]))-np.diff(np.log(np.r_[500.,b]))
    assert np.isclose(v.sum(),np.log(a[-1]/b[-1]))
    n=len(v)
    starts=np.random.default_rng(21).integers(n,size=(10000,(n+59)//60))
    t=sum(np.roll(v,-i) for i in range(60))[starts].sum(axis=1)
    if n%60:
        t-=sum(v[(starts[:,-1]+i)%n] for i in range(n%60,60))
    return np.r_[v.sum(),np.quantile(t,[.025/4,1-.025/4])]*25200/n

def run():
    tests()
    check=runpy.run_path(sys.argv[2])['hesap'] if len(sys.argv)>2 else None
    original=sys.argv
    try:
        sys.argv=original[:2]
        with contextlib.redirect_stdout(io.StringIO()):
            core=runpy.run_path(str(Path(__file__).with_name('risk21e.py')))
    finally:
        sys.argv=original
    z,s=core['z'],core['spy']
    assert z.index.equals(s.index) and s.index.is_unique and s.index.is_monotonic_increasing
    print('finish CAGR DD dollarDD Sharpe0 worstYear negativeYears orders meanWeight')
    for k in ['vix','rv']:
        results=[]
        for j in range(20):
            dates=z.index[j+1:]
            p=s.iloc[j:].to_numpy()
            prob=z['p'+k].iloc[j:].to_numpy()
            # Same warmup for all: require five decision closes since start.
            stats,paths={},{}
            for mode in ['base','timer','break','hold']:
                e={0:1.} if mode=='hold' else schedule(p,prob,mode)
                nav,w=core['ledger'](p[1:],e)
                paths[mode]=nav
                stats[mode]=core['stats'](nav,dates)
                if j==0:
                    print(k,mode,np.round(stats[mode]+[len(e)+1,w.mean()],5))
                if mode=='base':
                    if check:
                        orders,final=check(z.iloc[j:],s,'p'+k,'sonra',True)
                        assert len(e)+1==orders and nav[-1]==float(final)
                    if j==0:
                        assert nav[-1]==dict(vix=1885.30,rv=1925.39)[k]
                        # First 5 vs next 15 sessions after each cut, SPY gross.
                        # Exclude incomplete windows, no overlapping 20-day episodes.
                        cuts=[i+1 for i,t in e.items() if t==.5 and i+21<len(p)]
                        r=np.array([[p[i+5]/p[i]-1,p[i+20]/p[i+5]-1,p[i+20]/p[i]-1] for i in cuts])
                        print('cuts',len(r),'positive counts',sum(r>0),'medians',100*np.median(r,axis=0))
            b,t,c,h=[stats[m] for m in ['base','timer','break','hold']]
            if j==0:
                ci=[logdiff(paths['break'],paths[m]) for m in ('base','timer')]
                print('annual log growth pp and simultaneous intervals',ci)
            # Post-hoc attribution. Remove 2020 return dates only, no refitting
            # or rebuilding wealth. This is not a new portfolio simulation.
            diff=np.diff(np.log(np.r_[500.,paths['break']]))-np.diff(np.log(np.r_[500.,paths['timer']]))
            ex=diff[dates.year!=2020].sum()
            results.append([c[0]>b[0],c[0]>t[0],c[2]>=b[2],c[0]>h[0],c[4]>b[4],c[0]-b[0],ex])
        a=np.array(results)
        print('ex2020 vs timer log-return wins',sum(a[:,6]>0),'median log gap',np.median(a[:,6]))
        joint=int(a[:,:3].all(axis=1).sum())
        print('wins vs base/timer, DD, vs SPY, Sharpe, median gain, joint, pass',
              a[:,:5].sum(axis=0),np.median(a[:,5]),joint,joint>=15 and min(v[1] for v in ci)>0)
if __name__=='__main__':
    run()

# 2026-12-21 #21 log. ca2a4f0d: 2/2 timing tests failed vs matched exposure.
# d5202af: term, credit, breadth failed 3/3 robustness checks on reused dates.
# One new rule, failed on both models. In 20 dependent starts VIX/RV20
# beat base 18/16 times but timer 0/1 times. Zero joint wins in either case.
# First start: SPY 2914.44, VIX base/timer/break 1885.30/2264.43/2134.62,
# RV20 1925.39/2128.55/2006.06. Intervals address this round only.
# Next: can a longer-horizon cross-sector signal add return after turnover
# costs relative to the same fixed sector ETF universe and passive SPY?
