"""#21 27 Dec 2026. Reuse 2016-25. Alongside 50887a35.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21u.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Pesaran & Pick Forecast Combination Across Estimation Windows.
Equal mean of full and trailing 756,1008,... eligible sessions.
Pre-rule per model: halve mean absolute forecast sensitivity to start
and improve Brier and ECE10 for both histories. No window selection.
Separate $500 strategy: end and DD beats single window >=15/20 starts
for both histories. Adjusted close proxies, next close, 6dp shares,
no yield or leverage, $1.50+10bp assumed. Dependent offsets.
"""
from risk21l import alerts,score,measure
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
    def fit(b,k,test):
        cols=[k] if k in keys[:2] else ['vix',k]
        assert b.until.max()<test.index.min()
        clf=make_pipeline(StandardScaler(),LogisticRegression()).fit(b[cols],b.target)
        return clf.predict_proba(test[cols])[:,1]
    # Group deletion diagnostics for seven equally long pre-test
    # cohorts. Delete training origins only, not overlapping returns.
    influence={k:[] for k in keys[:2]}
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert len(tr)-252>=756 and test.until.notna().all()
        for k in keys:
            common={w:fit(tr.iloc[-w:],k,test) for w in range(756,len(tr),252)}
            for code,b in [('L',tr),('S',tr.iloc[252:])]:
                full=fit(b,k,test)
                parts=[full]+[m for w,m in common.items() if w<len(b)]
                h.loc[test.index,'p'+code+k]=full
                h.loc[test.index,'pA'+code+k]=np.mean(parts,axis=0)
            if yr>=2016 and k in influence:
                diff=[]
                for i in range(7):
                    b=tr.drop(tr.index[252*i:252*(i+1)])
                    assert len(b)==len(tr)-252
                    p=fit(b,k,test)
                    if i==0: np.testing.assert_allclose(p,h.loc[test.index,'pS'+k])
                    diff.append(abs(p-h.loc[test.index,'pL'+k].values))
                influence[k].append(np.array(diff))
    z=h.loc['2016':].copy()
    z['y']=label.loc[z.index]
    assert len(z)==2514 and z.y.sum()==374
    assert round(score(z,'Lvix')[0],7)==.1264059 and round(score(z,'Srv')[0],7)==.1251477
    for k in influence:
        print('cohort MAD pp',k,(100*np.hstack(influence[k]).mean(axis=1)).round(4))
    for k in keys:
        err=np.array([score(z,c+k) for c in ['L','AL','S','AS']])
        delta=np.array([abs(z['p'+c+'L'+k]-z['p'+c+'S'+k]).mean() for c in ['','A']])
        print(k,'L AL S AS Brier ECE bias',err.round(7),'MAD pp',100*delta,
              'pass',delta[1]<=delta[0]/2 and (err[1::2,:2]<err[::2,:2]).all())
    modes=['hold']
    for k in ['vix']+[c+k for c in ['L','AL','S','AS'] for k in keys[:2]]:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc[z.index].notna().all()
        z['pr'+k]=(p>=q).astype(float)
        modes.append('r'+k)
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    print('median end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    for k in modes:
        a=np.stack([r[k] for r in rows])
        print(k,np.median(a,axis=0).round(5))
        if k.startswith('rA'):
            for b in [k.replace('A',''),'rvix','hold']:
                wins=a[:,[0,2]]-np.stack([r[b][[0,2]] for r in rows])>[.005,.000001]
                print('vs',b,'end DD joint',wins.sum(axis=0),wins.all(axis=1).sum())
    if optional: print('200 external checks passed')
if __name__=='__main__': main()

# Log 27 Dec. 50887a35 credit flag failed evidence and forecast gates.
# Claude 60420f98 replicated 3/16 disjoint (not independent) and bias flip.
# New window averaging failed 5/5 forecast and 2/2 policy applications.
# First of 7 equal pre-test origin groups most influential in both models.
# VIX start MAD 2.122 -> .354 pp, RV 2.503 -> .465. Long VIX Brier/ECE
# .126406/.026391 -> .126445/.030174. Short RV .125148/.023948 ->
# .126719/.028060. Joint net end/DD wins long/short VIX 0/1 RV 2/5
# out of 20 each. Long median end/DD SPY 2101.285/-33.72, dynamic VIX
# 1577.015/-26.55, averaged VIX 1474.345/-26.91, averaged RV
# 1607.60/-25.62. 200 ledger checks. Overlapping training windows share
# observations by design. Next: separate base-rate changes from conditional
# risk slope changes via intercept-only counterfactual, no tuning.
