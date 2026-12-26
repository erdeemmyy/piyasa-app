"""#21. python engine/risk21g.py yahoo.csv [path/to/hesap500.py]
Alongside risk21d.py d5202af, optional trusted Claude ledger from bb51b16
engine/algoritma/dusus20/denetim/hesap500.py
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Byun (2016) doi:10.1016/j.jempfin.2016.01.013 motivates asking if
dispersion reflects heterogeneous shocks beyond VIX. Our proxy is log
cross-sector SD of 21-day returns (9 ETFs, not constituent stocks).
2013-25 reused, not fresh validation. No tuning. Two targets scored
separately. For each addon require gains vs both VIX and RV20 in both
periods and positive adjusted lower bounds (4 addons x 2 targets x 2 refs).
"""
from pathlib import Path
import contextlib, io, runpy, sys
import numpy as np
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score

def interval(a,starts):
    n=len(a)
    totals=sum(np.roll(a,-i) for i in range(60))[starts].sum(axis=1)
    if n%60:
        totals-=sum(a[(starts[:,-1]+i)%n] for i in range(n%60,60))
    return np.quantile(totals/n,[.025/16,1-.025/16])

def main():
    optional=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
    original=sys.argv
    try:
        sys.argv=original[:2]
        with contextlib.redirect_stdout(io.StringIO()):
            core=runpy.run_path(str(Path(__file__).with_name('risk21d.py')))
    finally:
        sys.argv=original
    s,x,z=core['s'],core['x'].copy(),core['z']
    x['disp']=np.log(core['sec'].pct_change(21,fill_method=None).std(axis=1,skipna=False))
    x['forward']=np.log(s.pct_change(fill_method=None).rolling(20).std().shift(-20))
    assert np.isfinite(x[['disp','forward']]).all().all()
    z['forward']=x.forward.reindex(z.index)
    keys=['vix','rv','term','credit','breadth','disp']
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.end<test.index.min()]
        assert tr.end.max()<test.index.min() and len(tr)>800
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            reg=make_pipeline(StandardScaler(),LinearRegression()).fit(tr[cols],tr.forward)
            z.loc[test.index,'f'+k]=reg.predict(test[cols])
            clf=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[cols],tr.y)
            p=clf.predict_proba(test[cols])[:,1]
            if k!='disp':
                np.testing.assert_allclose(z.loc[test.index,'p'+k],p,atol=1e-12)
            z.loc[test.index,'p'+k]=p
    # Independently verify forward horizon, threshold and direction.
    windows=np.lib.stride_tricks.sliding_window_view(s.to_numpy(),21)[s.index.get_indexer(z.index)]
    ret=windows[:,1:]/windows[:,:-1]-1
    np.testing.assert_allclose(np.log(ret.std(axis=1,ddof=1)),z.forward,atol=1e-9)
    np.testing.assert_array_equal(windows[:,1:].min(axis=1)<=windows[:,0]*.95,z.y)
    n=len(z)
    starts=np.random.default_rng(26).integers(n,size=(20000,(n+59)//60))
    ok=(z.end<'2020')|(z.index>='2021')
    for prefix,target in [('p','y'),('f','forward')]:
        losses={}
        for k in keys:
            pred=z[prefix+k]
            assert np.isfinite(pred).all()
            err=pred-z[target]
            losses[k]=err**2
            if prefix=='p':
                assert pred.between(0,1).all()
                print(k,'Brier/bias/AUC',np.round([losses[k].mean(),err.mean(),roc_auc_score(z.y,pred)],7))
            else:
                print(k,'log-RV MSE/bias',np.round([losses[k].mean(),err.mean()],7))
        failed=0
        for k in keys[2:]:
            passed=True
            for b in keys[:2]:
                g=losses[b]-losses[k]
                ci=interval(g.to_numpy(),starts)
                a,c=g.loc[:'2018'].mean(),g.loc['2019':].mean()
                passed &= min(a,c,ci[0])>0
                print(k,b,'gain x1e4 all/early/late/ex2020/CI',
                      np.round(np.r_[g.mean(),a,c,g[ok].mean(),ci]*1e4,3))
            failed+=int(not passed)
        print(target,'failed',failed,'of 4')
    # risk21d uses its own z by reference. Require exact index alignment.
    simulate=core['simulate']
    assert simulate.__globals__['z'] is z and z.index.equals(s.loc['2013':'2025'].index)
    for k in ['hold']+keys:
        v,book=simulate(k)
        if optional:
            count,end=optional['hesap'](z,s,'hold' if k=='hold' else 'p'+k,'sonra',True)
            assert count==len(book) and float(end)==v.iloc[-1]
        r=v.pct_change().dropna()
        years=v.groupby(v.index.year).last()
        yr=years/years.shift(fill_value=500)-1
        print(k,'end/CAGR/DD/dollarDD/Sharpe0/worstYear/negativeYears/orders',
              np.round([v.iloc[-1],100*((v.iloc[-1]/500)**(365.25/(v.index[-1]-v.index[1]).days)-1),
              100*(v/v.cummax()-1).min(),(v-v.cummax()).min(),252**.5*r.mean()/r.std(),
              100*yr.min(),(yr<0).sum(),len(book)],5))
    if optional: print('7 Claude ledger comparisons passed')
    # Post-hoc robustness, no model selection. 20 overlapping offsets.
    # Clone the existing ledger function namespace to keep the full index intact.
    from types import FunctionType
    rows=[]
    for i in range(20):
        sub=z.iloc[i:]
        sim=FunctionType(simulate.__code__,dict(simulate.__globals__,z=sub),
                         simulate.__name__,simulate.__defaults__)
        row={}
        for k in ['disp','vix','rv','hold']:
            v,book=sim(k)
            if optional:
                count,end=optional['hesap'](sub,s,'hold' if k=='hold' else 'p'+k,'sonra',True)
                assert count==len(book) and float(end)==v.iloc[-1]
            r=v.pct_change().dropna()
            row[k]=np.array([v.iloc[-1],(v/v.cummax()-1).min(),r.mean()/r.std()*252**.5])
        rows.append(row)
    for k in ['vix','rv','hold']:
        diff=np.array([row['disp']-row[k] for row in rows])
        print(k,'disp wins end/DD/Sharpe and median diff',sum(diff>0),np.median(diff,axis=0))
    print('disp finish min/median/max',np.percentile([a['disp'][0] for a in rows],[0,50,100]))
    for k in ['disp','vix','rv']:
        for block in (z.loc[:'2018'],z.loc['2019':]):
            p=block['p'+k]
            print(k,block.index[0].year,'AUC, forecast and realized',
                  roc_auc_score(block.y,p),p.mean(),block.y.mean())
if __name__=='__main__': main()

# 26 Dec log: 5adddf2d found weak sector allocation timing. Here risk,
# not rotation. 4/4 failed each endpoint including 3 previously seen Brier
# checks (d5202af). New dispersion Brier .116877 vs .116518 VIX, bias
# +3.38 vs +2.06 pp. AUC .624 vs .598 is descriptive, not a passed gate.
# Log-RV MSE .144946 vs .143306. $2151.09 vs $1885.30 at offset zero
# but median paired gap $17.66, 11/20 positive, 0/20 beat SPY.
# No quotes, only adjusted prices. Next: test intercept drift correction
# on matured labels only, against the same correction on the VIX-only model.
