"""26 Dec 2026 #21 | python engine/risk21h.py yahoo.csv [path/to/hesap500.py]
Alongside risk21d.py d5202af, optional trusted Claude mirror bb51b16
engine/algoritma/dusus20/denetim/hesap500.py
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Logistic recalibration (doi:10.1002/sim.1844). Past forecasts may
systematically overstate the frequency and spread of SPY drawdown risk.
One recipe: annual expanding intercept and logit slope, fixed C=1.
Use only completed prior walk-forward outcomes. No refit on test year.
Prior 2013-15 forecasts seed calibration. Reused 2016-25 evaluation.
Require Brier gains 2016-20 AND 2021-25, lower absolute mean bias,
and positive lower paired block bound. 6 own + 8 calibrated benchmark
contrasts. Only these 14 tests covered, not historical research choices.
"""
import contextlib,io,runpy,sys
from pathlib import Path
from types import FunctionType
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
from scipy.special import logit

def correct(history,k,report=True):
    out=history.loc['2016':].copy()
    for year in range(2016,2026):
        dates=out.index[out.index.year==year]
        tr=history[history.end<dates.min()]
        assert tr.index.max()<tr.end.max()<dates.min() and tr.y.nunique()==2
        model=LogisticRegression(C=1,tol=1e-10,max_iter=500)
        model.fit(logit(tr[['p'+k]].values),tr.y)
        if report and k in ('vix','disp') and year in (2016,2020,2021,2025):
            print('diagnostic',k,year,'prior event rate / slope',tr.y.mean(),model.coef_[0,0])
        out.loc[dates,'q']=model.predict_proba(logit(out.loc[dates,['p'+k]].values))[:,1]
    return out.q

def interval(a,starts):
    n=len(a)
    totals=sum(np.roll(a,-i) for i in range(60))[starts].sum(axis=1)
    if n%60:
        totals-=sum(a[(starts[:,-1]+i)%n] for i in range(n%60,60))
    return np.quantile(totals/n,[.025/14,1-.025/14])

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
    x['disp']=np.log(core['sec'].pct_change(21,fill_method=None).std(axis=1,skipna=False))
    cols=['vix','disp']
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.end<test.index.min()]
        assert tr.end.max()<test.index.min()
        clf=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[cols],tr.y)
        h.loc[test.index,'pdisp']=clf.predict_proba(test[cols])[:,1]
    assert round(((h.pdisp-h.y)**2).mean(),6)==.116877
    keys=['vix','rv','term','credit','breadth','disp']
    z=h.loc['2016':].copy()
    assert z.index.equals(s.loc['2016':'2025'].index)
    for k in keys:
        assert h['p'+k].between(0,1,inclusive='neither').all()
        z['pc'+k]=correct(h,k)
        assert z['pc'+k].between(0,1).all()
    # Corrupt outcomes not knowable at start of 2021. Forecast through
    # 2021 must be identical, including late 2020 forecasts not yet mature.
    changed=h.copy()
    late=changed.end>=z.loc['2021'].index[0]
    changed.loc[late,'y']=1-changed.loc[late,'y']
    np.testing.assert_array_equal(correct(changed,'disp',False).loc[:'2021'],z.pcdisp.loc[:'2021'])
    n=len(z)
    starts=np.random.default_rng(26).integers(n,size=(20000,(n+59)//60))
    print('dates',n,z.y.mean())
    loss,bias={},{}
    names=keys+['c'+k for k in keys]
    for k in names:
        p=z['p'+k]
        loss[k]=(p-z.y)**2
        bias[k]=(p-z.y).mean()
        print(k,'Brier bias AUC',np.round([loss[k].mean(),bias[k],roc_auc_score(z.y,p)],7))
    pairs=[('c'+k,k) for k in keys]+[('c'+k,b) for k in keys[2:] for b in ['cvix','crv']]
    assert len(pairs)==14
    failed=0
    for a,b in pairs:
        g=loss[b]-loss[a]
        lo,hi=interval(g.to_numpy(),starts)
        early,late=g.loc[:'2020'].mean(),g.loc['2021':].mean()
        passed=min(early,late,lo)>0 and abs(bias[a])<abs(bias[b])
        failed+=int(not passed)
        print(a,b,'gain x1e4 full early late CI',np.round(np.array([g.mean(),early,late,lo,hi])*1e4,3),passed)
    print('failed',failed)
    original_sim=core['simulate']
    def simulate(frame,k):
        f=FunctionType(original_sim.__code__,dict(original_sim.__globals__,z=frame),
                       original_sim.__name__,original_sim.__defaults__)
        v,book=f(k)
        if optional:
            count,end=optional['hesap'](frame,s,'hold' if k=='hold' else 'p'+k,'sonra',True)
            assert count==len(book) and float(end)==v.iloc[-1]
        if len(frame)==n and k in ('disp','cdisp','vix','cvix'):
            units=v.copy()*0
            for dt,w,u,fee,c in book:
                units.loc[dt]=float(u)
            exposure=(units.cumsum()*s.loc[v.index]/v).iloc[1:-1]
            assert exposure.between(-1e-8,1.000001).all()
            sig=frame['p'+k].iloc[:-2:20]
            print('diagnostic',k,'SPY mean weight, high risk / reviews',exposure.mean(),sum(sig>=.2),len(sig))
        r=v.pct_change().dropna()
        years=v.groupby(v.index.year).last()
        yr=years/years.shift(fill_value=500)-1
        return np.array([v.iloc[-1],100*((v.iloc[-1]/500)**(365.25/(v.index[-1]-v.index[1]).days)-1),
              100*(v/v.cummax()-1).min(),(v-v.cummax()).min(),252**.5*r.mean()/r.std(),
              100*yr.min(),(yr<0).sum(),len(book)])
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    for k in ['hold']+names:
        print(k,np.round(simulate(z,k),5).tolist())
    subset=['disp','cdisp','vix','cvix','rv','crv','hold']
    rows=[{k:simulate(z.iloc[i:],k) for k in subset} for i in range(20)]
    for k in subset:
        diff=np.array([row['cdisp']-row[k] for row in rows])
        print('cdisp vs',k,'wins end/DD/Sharpe, median gap',sum(diff[:,[0,2,4]]>0),round(np.median(diff[:,0]),2))
    if optional: print('153 paired ledger checks passed')
if __name__=='__main__': main()

# Research log 2026-12-26. 26868606: 4/4 failed before recalibration.
# One new recipe: all six own Briers worse. 14/14 contrasts failed gates.
# VIX + dispersion Brier .127495 -> .127982. Bias +2.88 -> -3.75 pp.
# Decision-day risk flags 36 -> 4 of 126, average SPY 85.98% -> 98.50%.
# $1235.19 -> $1633.59 but below SPY $1986.41 on first start and 0/20 wins.
# 2016 fitted slopes negative. Next: test whether forecasts carry information
# within each year after separating shifts in base rates from discrimination.
# No executable quotes: adjusted closes only, zero cash yield, no borrowing.
