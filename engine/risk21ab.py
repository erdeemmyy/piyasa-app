"""#21 27 Dec 2026. Reuse 2016-25. Alongside 30a831aa.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ab.py yahoo.csv
BIS Working Paper 421 motivates evaluating lead times. Our event is
a close <=95% of prior 20-close high after 20 clear sessions. Last
high used in ties. Test RV half state at peak close (signal by peak-1)
on >=half events in >=15/20 starts. Compare half just before breach.
Separately require RV gated on current 5% drawdown vs ordinary RV
and calendar VIX higher end and milder DD jointly >=15/20 starts.
No event dates used by policy. R ranks. Reused data, dependent starts.
Next adjusted close proxy, $500, 6dp, $1.50+10bp, cash 0, no debt.
"""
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

def events(s,index):
    down=s.le(.95*s.shift().rolling(20).max())
    fresh=down & down.shift().rolling(20).sum().eq(0)
    t=np.flatnonzero(fresh.loc[index])
    p=s.loc[index].values
    pairs=[]
    for i in t:
        if i<20:
            continue
        peak=i-1-np.argmax(p[i-20:i][::-1])
        if peak>=20: # all starts can have executed at the peak
            assert p[i]<=.95*p[peak] and (p[peak:i]>.95*p[peak]).all()
            pairs.append((peak,i))
    return np.array(pairs),down.loc[index].to_numpy()

def evaluate(b,s,flags,peaks,hits):
    half,t=schedule(flags,True)
    p=s.loc[b.index].values
    nav,n,cost=ledger(p,half)
    covered=np.zeros(len(b),bool)
    for i in t:
        covered[i+2:i+22]=True
    assert np.array_equal(covered[2:],half[:-2])
    early=half[peaks-1]
    before=half[hits-2]
    assert np.array_equal(early,covered[peaks+1])
    assert np.array_equal(before,covered[hits])
    r=np.diff(nav)/nav[:-1]
    top=np.maximum.accumulate(nav)
    yr=pd.Series(nav).groupby(b.index.year).last()
    return np.array([nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
        (nav/top-1).min()*100,(nav-top).min(),252**.5*r.mean()/r.std(),
        (yr<yr.shift(fill_value=500)).sum(),n,cost,early.sum(),before.sum(),
        (before & ~early).sum(),(before & early).sum(),100*half[:-2].mean()])

def reaction(flags,down):
    return flags & down

def test_readonly():
    a=np.array([True,False,True])
    a.setflags(write=False)
    b=np.array([False,True,True])
    b.setflags(write=False)
    np.testing.assert_array_equal(reaction(a,b),[False,False,True])
    np.testing.assert_array_equal(a,[True,False,True])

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
    x=x.loc['2008-05-08':]
    assert x.index[252].strftime('%F')=='2009-05-08'
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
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
    assert (np.diff(hits)>20).all()
    px=s.loc[z.index].values
    manual=[i for i in range(20,len(px)) if px[i]<=.95*max(px[i-20:i])]
    assert [i for i in manual if i>=40 and not any(i-20<=v<i for v in manual)]==hits.tolist()
    assert z.index[hits[5]]==pd.Timestamp('2020-02-25')
    assert z.index[peaks[5]]==pd.Timestamp('2020-02-19')
    print('events',len(hits),[(str(z.index[a].date()),str(z.index[b].date())) for a,b in pairs])
    print('end CAGR DD dollarDD Sharpe lossYears orders fee peak preBreach late both half%')
    results={}
    for k in keys+['react','hold','cal']:
        rows=[]
        for j in range(20):
            b=z.iloc[j:]
            if k in ['hold','cal']:
                rows.append(run(b,s,k,fixed)[:8])
                continue
            flags=b['pR'+('rv' if k=='react' else k)].eq(1).to_numpy()
            if k=='react':
                flags=reaction(flags,down[j:])
                expected=np.zeros(len(b),bool)
                left=0
                for i,flag in enumerate(flags[:-2]):
                    if not left and flag:
                        left=20
                    expected[i]=left>0
                    left=max(0,left-1)
                np.testing.assert_array_equal(expected[:-2],schedule(flags,True)[0][:-2])
            if k=='rv':
                half=schedule(flags,True)[0]
                assert not half[peaks[5]-j-1] and half[hits[5]-j-2]
                assert not half[hits[5]-j-3]
            a=evaluate(b,s,flags,peaks-j,hits-j)
            if k in ('rv','vix'):
                np.testing.assert_allclose(a[:8],run(b,s,k,fixed)[:8])
            rows.append(a)
        results[k]=np.stack(rows)
        print(k,np.median(results[k],axis=0).round(4).tolist())
    print('early passes',sum(results['rv'][:,8]*2>=len(hits)))
    joint=np.ones(20,bool)
    for k in ['rv','cal']:
        better=(results['react'][:,[0,2]]-results[k][:,[0,2]])>[.005,.000001]
        print('vs',k,better.sum(axis=0),better.all(axis=1).sum())
        joint &= better.all(axis=1)
    print('joint',joint.sum())
if __name__=='__main__': main()

# 27 Dec. Prior 30a831aa stress failed 0/20, reran Claude 93e7212d
# confirming -0.54873. New RV early gate failed 0/20. 19 fresh
# breaches (new definition, not old 22 trough clusters). Peak/pre-breach
# half-state counts RV 3/4, VIX 5/9, term 5/11, credit and breadth 5/9.
# State at peak may predate peak. RV reduced Feb 24 2020 after Feb 19
# high but before Feb 25 breach. RV Brier/ECE .126472/.038421 vs VIX
# .126406/.026391. Reaction gate failed 0/20 vs RV+cal jointly, 19
# higher ends but 0 shallower DD vs RV. React $1927.19/-23.39% vs RV
# 1862.37/-19.39, cal 1588.165/-25.99, SPY 2101.285/-33.72.
# Next: does term coverage beat a control matched on time at half risk?
