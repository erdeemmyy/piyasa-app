"""#21 27 Dec 2026. Reuse 2016-25. Alongside c9a398e2.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21w.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
BIS https://www.bis.org/publications/early-warning-indicators-banking-crises-expanding-family.pdf
Can term, credit or sector breadth replace false alarms with true hits
under both archived (A) and current-fit (R) reference distributions?
Require more hits AND fewer false positives vs both VIX and RV for
each method. Separately lower Brier and ECE10 than both. Trading:
higher end and shallower DD jointly >=15/20 starts vs both per method.
Dependent days and starts. No tuning. Prior 252 days, 80th percentile.
SPY t+2..t+21 close <=95% of t+1. Reused adjusted prices, no vintage
guarantee. Every 20 sessions decide half/full, change at next close,
$1.50+10bp per order, 6dp, no leverage or cash yield. Simulation only.
"""
from risk21l import score,measure
import sys,contextlib,io,runpy
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def main():
    optional=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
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
    assert round(score(z,'vix')[0],7)==.1264059
    for k in keys:
        changed=(z['pA'+k]!=z['pR'+k]).sum()
        if k in keys[:2]:
            assert changed==dict(vix=30,rv=15)[k]
        print(k,score(z,k).round(7),'changed',changed)
        for tag in 'AR':
            alarm=z['p'+tag+k].eq(1)
            print(tag,'TP FP',int(z.y[alarm].sum()),int((1-z.y[alarm]).sum()))
            if k in keys[2:]:
                v=z['p'+tag+'vix'].eq(1)
                print('added, hits, removed, hits',sum(alarm&~v),z.y[alarm&~v].sum(),
                      sum(v&~alarm),z.y[v&~alarm].sum())
    modes=['hold']+[tag+k for tag in 'AR' for k in keys]
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    print('median end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    for k in modes:
        a=np.stack([r[k] for r in rows])
        print(k,np.median(a,axis=0).round(5))
        if k=='hold':
            continue
        if k[0]=='R':
            diff=a[:,0]-np.array([r['A'+k[1:]][0] for r in rows])
            print('R-A paired min median max equal',np.round([min(diff),np.median(diff),max(diff),sum(diff==0)],3))
        for base in keys[:2]:
            b=np.stack([r[k[0]+base] for r in rows])
            joint=((a[:,0]-b[:,0]>.005)&(a[:,2]-b[:,2]>1e-6)).sum()
            print(base,joint)
    if optional: print('220 checks passed')
if __name__=='__main__': main()

# Log 27 Dec. Prior c9a398e2 offset failed 5/5 forecast and 2/2 policy.
# Reran Claude c92b2c1f kaydirma_sabit_kontrol.py. Independent R vs A
# VIX/RV flags 30/15, unchanged end 4/11 of 20, matching Claude.
# New 3/3 additions fail each of probability, alarm and trading gates.
# A -> R TP/FP among 374 positive and 2140 negative overlapping days
# VIX 119/355 ->128/350, RV 140/365 ->147/369, term 120/366 ->133/363,
# credit 117/353 ->127/349, breadth 123/368 ->127/368. Breadth ECE
# .0238465 vs VIX .0263912 but Brier .1266754 vs .1264059.
# Joint wins vs VIX/RV in A then R: term 3/4 4/5, credit 2/6 1/7,
# breadth 3/5 3/5. Median R end/DD VIX 1588.165/-25.99 RV 1673.625/-25.01
# term 1561.315/-26.63 credit 1588.165/-25.99 breadth 1531.755/-26.64
# vs hold 2101.285/-33.72. 220 count/end checks. No fresh holdout.
# Next: do added alarms precede distinct selloffs or repeat existing ones?
