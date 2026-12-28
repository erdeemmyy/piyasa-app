"""#21 28 Dec 2026. Reuse 2016-25. Alongside 80e026c2.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ad.py yahoo.csv [trusted dailycheck.py]
Optional ledger as in 85e06a50 risk21y, Claude bb51b16 hesap500.py
with "(i - 1) % 20 == 0 and " removed to check daily supplied states.
Cboe https://www.cboe.com/tradable_products/vix/term_structure
Is relative implied volatility an echo of existing losses? Add known
log drawdown to VIX, then term (primary), credit or breadth separately.
Require lower Brier and ECE10 than VIX, RV and VIX+DD, and lower Brier
than all three on >=15/20 disjoint 20-return grids. Separately require
higher end and shallower DD vs all three jointly on >=15/20 starts.
Dependent grids. Compare at same dates, report DD strata descriptively.
SPY t+2..21 vs t+1, 5% barrier, reused 2016-25. No tuning.
R first alert, half for 20 sessions at next adjusted close, fractional
6dp, $500, $1.50+10bp/order, no interest or borrowing. Simulation only.
"""
from risk21ab import events,evaluate,test_readonly
from risk21z import run
from risk21y import schedule,ledger
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
import pandas as pd
from risk21l import score
import sys,contextlib,io,runpy
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def main():
    test_readonly()
    original=sys.argv
    try:
        sys.argv=original[:2]
        with contextlib.redirect_stdout(io.StringIO()):
            core=runpy.run_path(str(Path(__file__).with_name('risk21d.py')))
    finally:
        sys.argv=original
    s,x,h=core['s'],core['x'].copy(),core['z'].copy()
    end=s.index.to_series().shift(-21)
    label=(s.rolling(20).min().shift(-21)<=.95*s.shift(-1)).astype(int)
    x['until']=end
    x['target']=label
    keys=['vix','rv','term','credit','breadth']
    x['dd']=np.log(s/s.rolling(20).max())
    extra={'base':['vix','dd'],**{'d'+k:['vix','dd',k] for k in keys[2:]}}
    keys+=list(extra)
    x=x.loc['2008-05-08':]
    assert x.index[252].strftime('%F')=='2009-05-08'
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=extra.get(k,[k] if k in keys[:2] else ['vix',k])
            def fit(b):
                return make_pipeline(StandardScaler(),LogisticRegression()).fit(b[cols],b.target)
            long=fit(tr)
            ref=x.loc[:test.index[-1]].tail(252+len(test))
            assert ref.index[252:].equals(test.index)
            # Rescored history is used only for the current threshold.
            p=long.predict_proba(ref[cols])[:,1]
            history=np.lib.stride_tricks.sliding_window_view(p,253)[:,:252]
            h.loc[test.index,'p'+k]=p[252:]
            h.loc[test.index,'pR'+k]=(p[252:]>=np.quantile(history,.8,axis=1)).astype(float)
            if k in keys[:2]:
                assert long[-1].coef_[0,0]>0
                raw=ref[k]
                direct=(raw>=raw.shift().rolling(252).quantile(.8)).iloc[252:]
                np.testing.assert_array_equal(direct,h.loc[test.index,'pR'+k])
    for k in keys:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc['2016':].notna().all()
        h['pA'+k]=(p>=q).astype(float)
    z=h.loc['2016':].copy()
    z['y']=label.loc[z.index]
    assert len(z)==2514 and z.y.sum()==374
    train=h.loc['2013':'2015','pRrv']
    assert train.notna().all() and train.index.max()<z.index.min()
    fixed=1-.5*schedule(train.values,True)[0][:-2].mean()
    print('fixed',fixed)
    for k in keys: print(k,score(z,k).round(7))
    pairs,down=events(s,z.index)
    peaks,hits=pairs.T
    refs=['vix','rv','base']
    dd=x.loc[z.index,'dd']
    assert dd.notna().all() and (dd<=0).all()
    for i,dt in enumerate(z.index):
        hist=s.loc[:dt].iloc[-20:]
        assert abs(dd.iloc[i]-np.log(hist.iloc[-1]/hist.max()))<1e-12
    scores={k:score(z,k) for k in keys}
    mirror=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
    portfolio={}
    for k in keys:
        rows=[]
        for j in range(20):
            b=z.iloc[j:]
            flags=b['pR'+k].eq(1).to_numpy()
            a=evaluate(b,s,flags,peaks-j,hits-j)
            if mirror and k in extra:
                state=schedule(flags,True)[0]
                n,end=mirror['hesap'](b.assign(signal=state.astype(float)),s,'signal','sonra',True)
                assert a[6]==n and a[0]==float(end)
            if k in refs[:2]:
                np.testing.assert_allclose(a[:8],run(b,s,k,fixed)[:8])
            rows.append(a)
        portfolio[k]=np.stack(rows)
        print(k,'end CAGR DD dollarDD Sharpe losses orders fees peak pre late both half%',
              np.median(portfolio[k],axis=0).round(4).tolist())
    for k in ['hold','cal']:
        print(k,np.median([run(z.iloc[j:],s,k,fixed) for j in range(20)],axis=0).round(4).tolist())
    # Post hoc baseline diagnostic only.
    print('base grids vs vix and rv',sum(all(score(z.iloc[j::20],'base')[0]<
        score(z.iloc[j::20],r)[0] for r in refs[:2]) for j in range(20)))
    if mirror: print('80 ledger matches')
    for k in list(extra)[1:]:
        daily=all((scores[k][:2]<scores[r][:2]).all() for r in refs)
        grids=0
        for j in range(20):
            g=z.iloc[j::20]
            grids+=int(all(score(g,k)[0]<score(g,r)[0] for r in refs))
        joint=np.ones(20,bool)
        for r in refs:
            win=(portfolio[k][:,[0,2]]-portfolio[r][:,[0,2]])>[.005,.000001]
            joint &= win.all(axis=1)
            print(k,r,'net/DD wins',win.sum(axis=0),win.all(axis=1).sum())
        print(k,'daily grids joint',daily,grids,joint.sum())
        for mask in [dd>=np.log(.98),dd<np.log(.98)]:
            b=z[mask]
            print(k,'stratum n, Brier delta vs base',len(b),score(b,k)[0]-score(b,'base')[0])
    assert round(scores['term'][0],7)==.1271415
if __name__=='__main__': main()

# 28 Dec. Reran Claude e8c20ebc confirming 80e026c2 shift failure 0/20.
# New forecast and net gates failed for 3/3 additions (term primary).
# DD = log(SPY/max last 20 incl today). VIX+DD Brier/ECE .125738/.020146
# vs VIX .126406/.026391 RV .126472/.038421. Post hoc 12/20 grids.
# Adding term .127156/.031061, credit .125720/.021812, breadth
# .126181/.021538. Grid wins 3/8/1, net joint 0/0/0. Descriptive 2%
# split: term Brier delta +.000196 near peak and +.004475 further down.
# Base $1385.215/-17.20% vs term $1388.29/-17.61%, RV $1862.37/-19.39%
# and passive $2101.285/-33.72%. 80 ledger matches. No new holdout.
# Next: separate one-day shock from gradual drawdown at equal depth.
