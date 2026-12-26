"""#21 26 Dec 2026. Reuse 2016-25. Alongside 02499ab3.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21m.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
NYSE auction timing https://www.nyse.com/trade/auctions motivates
excluding the first return. Next close is a simulation convention.
Refit to the actual holding window to omit risk preceding execution.
Five paired tests on same new labels. Require lower Brier and ECE10,
Brier wins >=15/20 offsets and 60-session circular paired interval
below zero (5 refits and 6 incremental tests). Exploratory reuse.
Separate rank policies require higher end AND smaller DD >=15/20
vs respective original. No tuning. No cash interest. Adjusted close
proxies, not quote/vintage data. 6dp shares, $1.50+10bp per order.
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
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            clf=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[cols],tr.target)
            h.loc[test.index,'pn'+k]=clf.predict_proba(test[cols])[:,1]
    z=h.loc['2016':].copy()
    assert z.index.equals(s.loc['2016':'2025'].index) and len(z)==2514
    old=z.y.copy()
    z['y']=label.loc[z.index]
    for dt,y in z.y.items():
        i=s.index.get_loc(dt)
        assert s.index[i+21]==end[dt] and y==int(s.iloc[i+2:i+22].min()<=.95*s.iloc[i+1])
    assert old.iloc[1:].tolist()==z.y.iloc[:-1].tolist()
    print('old new lost gained',old.sum(),z.y.sum(),(old>z.y).sum(),(old<z.y).sum())
    n=len(z)
    starts=np.random.default_rng(2113).integers(n,size=(20000,(n+59)//60))
    def compare(k,b):
        d=((z['p'+k]-z.y)**2-(z['p'+b]-z.y)**2).values
        cum=np.r_[0,np.cumsum(np.tile(d,2))]
        total=(cum[starts+60]-cum[starts]).sum(axis=1)
        total-=cum[starts[:,-1]+60]-cum[starts[:,-1]+n%60]
        ci=np.quantile(total/n,[.025/11,1-.025/11])
        wins=sum(d[j::20].mean()<0 for j in range(20))
        passed=d.mean()<0 and score(z,k)[1]<score(z,b)[1] and wins>=15 and ci[1]<0
        print(k,b,'delta CI wins pass',round(d.mean(),7),ci.round(7),wins,passed)
    modes=['hold']
    for k in keys:
        for v in [k,'n'+k]:
            p=h['p'+v]
            q=p.shift().rolling(252).quantile(.8)
            assert q.loc[z.index].notna().all()
            f=p>=q
            idx=alerts(f)
            ix=idx[idx>=len(h)-n]-(len(h)-n)
            hits=z.y.iloc[ix].sum()
            if v in ['vix','rv']:
                assert (hits,len(ix))==dict(vix=(9,51),rv=(10,33))[v]
            z['pr'+v]=f.astype(float)
            modes.append('r'+v)
            print(v,'Brier ECE bias hits alarms',score(z,v).round(7),hits,len(ix))
        compare('n'+k,k)
        if k not in keys[:2]:
            for base in keys[:2]:
                compare('n'+k,'n'+base)
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders / median end DD')
    for k in modes:
        print(k,rows[0][k].round(5).tolist(),np.median([r[k] for r in rows],axis=0)[[0,2]])
    assert rows[0]['rvix'][0]==1887.65 and rows[0]['hold'][0]==1986.41
    for k in keys:
        for b in dict.fromkeys(['r'+k,'rvix','hold']):
            diff=np.array([r['rn'+k]-r[b] for r in rows])
            print(k,'vs',b,'end DD joint',sum(diff[:,0]>0),sum(diff[:,2]>0),
                  sum((diff[:,0]>0)&(diff[:,2]>0)))
    if optional: print('220 ledger checks passed')
if __name__=='__main__': main()

# Log 26 Dec. 02499ab SKEW failed both gates. Claude a1927a6 rerun
# VIX 9/51 RV 10/33 SKEW 9/47 after execution. New label lost 48
# gained 47 of 2514. All 5 refits and 6 incremental tests failed.
# New Brier VIX .126370 RV .126477 term .126950 credit .126440
# breadth .126604. Conditional on fitted scores, all 11 intervals span 0.
# Separate dynamic policy (past 252, 80th percentile, every 20 closes)
# failed 5/5 vs original with joint wins 0/0/1/1/0 (threshold 15/20).
# Offset zero unchanged: VIX $1887.65 DD -19.47%, passive $1986.41
# DD -33.72%. No refit beat passive on end in any grid. 220 checks.
# Next: decompose net performance into time in cash, timing and costs
# against an exposure-matched constant allocation. No new holdout.
