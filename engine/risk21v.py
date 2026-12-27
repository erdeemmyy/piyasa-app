"""#21 27 Dec 2026. Reuse 2016-25. Alongside 4e585a53.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21v.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Offset method pure.manchester.ac.uk/ws/portalfiles/portal/51109933/SuJakiHickeyBuchanSperrinDec15_2_.pdf
Does removing the first crisis cohort mostly shift baseline odds?
C keeps L slopes, matches S training prevalence. Require >=50% MAD
reduction vs S and lower Brier and ECE10 than L and S. Separate
end + DD improvement vs both on >=15/20 starts each for VIX and RV.
No tuning. Overlapping samples. Next adjusted close proxy, 6dp,
$1.50 + 10bp/order, cash earns zero, no leverage.
"""
from scipy.special import expit
from scipy.optimize import brentq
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
        short=tr.iloc[252:]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            def fit(b):
                return make_pipeline(StandardScaler(),LogisticRegression()).fit(b[cols],b.target)
            long=fit(tr)
            a=long.decision_function(short[cols])
            def residual(d):
                return expit(a+d).mean()-short.target.mean()
            shift=brentq(residual,-50,50)
            assert abs(residual(shift))<1e-10
            v=long.decision_function(test[cols])
            assert np.array_equal(np.argsort(v),np.argsort(v+shift))
            h.loc[test.index,'pL'+k]=expit(v)
            h.loc[test.index,'pC'+k]=expit(v+shift)
            h.loc[test.index,'pS'+k]=fit(short).predict_proba(test[cols])[:,1]
    z=h.loc['2016':].copy()
    z['y']=label.loc[z.index]
    assert len(z)==2514 and z.y.sum()==374
    assert round(score(z,'Lvix')[0],7)==.1264059 and round(score(z,'Srv')[0],7)==.1251477
    for k in keys:
        err=np.array([score(z,c+k) for c in 'LSC'])
        delta=np.array([abs(z['p'+c+k]-z['pS'+k]).mean() for c in 'LC'])
        print(k,'L S C Brier ECE bias',err.round(7),'MAD pp',100*delta,
              'pass',delta[1]<=delta[0]/2 and (err[2,:2]<err[:2,:2]).all())
    modes=['hold']
    for k in ['vix']+[c+k for c in 'LSC' for k in keys[:2]]:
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
        if k.startswith('rC'):
            print('changed flags',int((z['p'+k]!=z['p'+k.replace('C','L')]).sum()))
            for b in [k.replace('C','L'),k.replace('C','S'),'rvix','hold']:
                wins=a[:,[0,2]]-np.stack([r[b][[0,2]] for r in rows])>[.005,.000001]
                print('vs',b,'end DD joint',wins.sum(axis=0),wins.all(axis=1).sum())
    if optional: print('160 external checks passed')
if __name__=='__main__': main()

# Log 27 Dec. Previous 4e585a53 averaging failed 5/5 forecast, 2/2 policy.
# Reproduced Claude 73c0f8f6 pencere_kontrol.py including 2.122/2.503 pp.
# This offset failed 5/5 forecast and 2/2 policy applications (dependent).
# L -> C MAD vs S 2.122 -> 1.354 pp VIX, 2.503 -> 1.654 pp RV.
# C Brier/ECE VIX .126091/.033767 RV .126037/.027489 term .126774/.040139
# credit .126208/.034652 breadth .126224/.032980. All S Briers lower.
# C joint wins vs L/S VIX 1/2 RV 0/3 of 20. Median $/DD VIX 1539.445/-26.55%
# RV 1626.085/-25.62%, dynamic VIX 1577.015/-26.55%, hold 2101.285/-33.72%.
# 160 external count/end matches. Yearly ranks unchanged, archived 252-day
# thresholds mix fits (9/2 changed days). Next: rescore the reference
# window with current coefficients to isolate year-boundary effects.
