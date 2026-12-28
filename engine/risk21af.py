"""#21 28 Dec 2026. Reuse 2016-25. After adbe7278. Mahmoud https://arxiv.org/abs/1501.01573
motivates duration distinct from depth. Test concentration after controlling
for linear sessions since the most recent rolling high. Both must also beat
ageonly under both gates below. Ageonly vs three refs secondary.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21af.py yahoo.csv [trusted dailycheck.py]
Optional ledger as in 85e06a50 risk21y, Claude bb51b16 hesap500.py
with "(i - 1) % 20 == 0 and " removed to check daily supplied states.
Da, Gurun & Warachka doi:10.1093/rfs/hhu003 motivate continuous vs
discrete information. New proxy, not a replication. At a given VIX
and drawdown, gradual losses may imply more continuation. Add largest
negative log move as share of gross losses since latest 20-close high.
Set .5 at highs (no loss). Descriptive matching within year, 25bp DD,
1 VIX point, >=20 sessions apart, no reuse. Not used in trades.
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

def concentration(p):
    peak=len(p)-1-np.argmax(p[::-1])
    if peak==len(p)-1:
        return .5
    losses=np.maximum(-np.diff(np.log(p[peak:])),0)
    return losses.max()/losses.sum()

def matched(x):
    # Compare one dominant loss (>half) with distributed losses.
    depth=1-np.exp(x.dd.to_numpy())
    vix=np.exp(x.vix.to_numpy())
    year=x.index.year.to_numpy()
    a=np.flatnonzero((depth>0)&(x.share.to_numpy()>.5))
    b=np.flatnonzero((depth>0)&(x.share.to_numpy()<=.5))
    pairs=[]
    for i in a:
        d=abs(depth[i]-depth[b])/.0025
        v=abs(vix[i]-vix[b])
        ok=(year[i]==year[b])&(abs(i-b)>=20)&(d<=1)&(v<=1)
        pairs.extend((d[j]+v[j],i,b[j]) for j in np.flatnonzero(ok))
    used=set()
    out=[]
    for _,i,j in sorted(pairs):
        if i not in used and j not in used:
            used.update([i,j])
            out.append((i,j))
    assert len(used)==2*len(out)
    selected=[]
    for i,j in out:
        if abs(i-j)>=22 and all(min(abs(i-u),abs(j-u))>=22 for u in selected):
            selected.extend([i,j])
    assert np.diff(sorted(selected)).min()>=22
    check=(len(selected)//2,x.target.iloc[selected[::2]].sum(),x.target.iloc[selected[1::2]].sum())
    print('disjoint',check)
    assert check==(28,3,4)
    if out:
        i,j=np.array(out).T
        assert (year[i]==year[j]).all() and (abs(i-j)>=20).all()
        delta=x.target.values[j]-x.target.values[i]
        print('distributed minus dominant by year',
              pd.Series(delta).groupby(year[i]).sum().to_dict())
        print('leave one year out min/max',
              min(delta[year[i]!=yr].mean() for yr in np.unique(year)),
              max(delta[year[i]!=yr].mean() for yr in np.unique(year)))
        print('pairs, dominant/distributed hits, mean abs depth gap bp, VIX gap',
              len(i),x.target.iloc[i].sum(),x.target.iloc[j].sum(),
              10000*abs(depth[i]-depth[j]).mean(),abs(vix[i]-vix[j]).mean())

def main():
    assert concentration(np.array([100,95,100,98]))==1
    assert concentration(np.array([99,100]))==.5
    assert np.isclose(concentration(np.array([100,90,81])),.5)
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
    x['share']=s.rolling(20).apply(concentration,raw=True)
    x['age']=s.rolling(20).apply(lambda p:np.argmax(p[::-1]),raw=True)
    extra={'ageonly':['vix','dd','age'],'both':['vix','dd','age','share'],'base':['vix','dd'],'shock':['vix','dd','share']}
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
        p=hist.to_numpy()
        d=np.maximum(np.log(p[:-1]/p[1:]),0)
        start=np.flatnonzero(p==p.max())[-1]
        assert x.at[dt,'age']==19-start
        q=.5 if start==19 else max(d[start:])/sum(d[start:])
        assert np.isclose(q,x.at[dt,'share'])
    matched(x.loc[z.index])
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
    for k in ['ageonly','both','shock']:
        refs=['vix','rv','base']+(['ageonly'] if k=='both' else [])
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
    for year,b in z.groupby(z.index.year):
        print(year,'Brier delta',round(score(b,'both')[0]-score(b,'ageonly')[0],7))
    assert round(scores['term'][0],7)==.1271415
if __name__=='__main__': main()

# 28 Dec 2026 #21 log. Reused data, 2514 days, 374 overlapping hits.
# Previous risk21ae share failed both gates, 7/20 grids. Confirmed Claude
# fcfdecc3 correction independently: 28 disjoint pairs, 3 vs 4 hits.
# This round 2/2 new specifications fail both gates. Ageonly .1259912 /
# .0245305 vs base .1257377 / .0201456. Both .125469 / .0279616.
# Both improves Brier vs ageonly in 8/10 years but only beats all on
# 6/20 grids. Ageonly 2/20. Joint trading 0/20 each. Both $1358.79
# DD -17.57% vs ageonly $1419.105 -17.19%, RV $1862.37 -19.39%,
# passive $2101.285 -33.72%. 80 ledger matches using adapted mirror.
# VIX3M, HYG/IEF and nine-sector proxies still fail to lower VIX Brier.
# Next: decompose ageonly vs base net gap into gross P&L and costs
# with identical signals, to distinguish timing from fewer orders.
