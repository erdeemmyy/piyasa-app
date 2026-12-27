"""#21 27 Dec 2026. Historical reuse 2016-25. Alongside f680c41e.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21s.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Motivation federalreserve.gov/monetarypolicy/files/FOMC20160304memo05.pdf
ETF proxy only, no bond cash flows or true duration matching. HYG less
LQD adjusted for historical IEF/TLT exposures may isolate credit stress.
Require lower Brier and ECE10 vs VIX, RV20, VIX+HYG/IEF and VIX+HYG/LQD,
upper paired 60-session circular bootstrap bounds below zero (4 tests).
Same training dates. Separate rank policy needs higher end and milder
DD vs dynamic VIX in >=15/20 starts (1e-6pp tolerance). Adjusted close
proxies, next close, 6dp shares, no cash yield, $1.50+10bp assumed.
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
    d=core['d']
    diff=np.log(d.HYG/d.LQD).diff()
    rates=np.log(d[['IEF','TLT']]).diff()
    X=np.column_stack([np.ones(len(s)),rates])
    y=diff.values
    def proxy(X,y):
        out=np.full(len(y),np.nan)
        for i in range(272,len(y)):
            train=slice(i-271,i-19)
            window=slice(i-19,i+1)
            if not np.isfinite(y[i-271:i+1]).all(): continue
            beta,_,rank,_=np.linalg.lstsq(X[train],y[train],rcond=None)
            assert rank==3
            out[i]=(y[window]-X[window]@beta).sum()
        return out
    signal=proxy(X,y)
    assert np.isnan(signal[:272]).all()
    np.testing.assert_allclose(signal[:-100],proxy(X[:-100],y[:-100]),equal_nan=True)
    for i in range(s.index.get_loc(h.index[0]),s.index.get_loc(h.index[-1])+1,20):
        A=X[i-271:i-19]
        b=np.linalg.solve(A.T@A,A.T@y[i-271:i-19])
        assert abs(signal[i]-(y[i-19:i+1].sum()-X[i-19:i+1].sum(0)@b))<1e-10
    x['raw']=diff.rolling(20).sum()
    x['adj']=signal[s.index.get_indexer(x.index)]
    x=x.dropna()
    print('common start',x.index.min())
    keys+=['raw','adj']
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
    for k in keys:
        print(k,'Brier ECE bias',score(z,'n'+k).round(7))
    n=len(z)
    starts=np.random.default_rng(21019).integers(n,size=(20000,(n+59)//60))
    for k in ['vix','rv','credit','raw']:
        gap=((z.pnadj-z.y)**2-(z['pn'+k]-z.y)**2).values
        cum=np.r_[0,np.cumsum(np.tile(gap,2))]
        total=(cum[starts+60]-cum[starts]).sum(axis=1)
        total-=cum[starts[:,-1]+60]-cum[starts[:,-1]+n%60]
        print(k,'delta adjusted CI',gap.mean(),np.quantile(total/n,[.025/4,1-.025/4]))
    modes=['hold']
    for k in ['vix','nvix','nrv','ncredit','nraw','nadj']:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc[z.index].notna().all()
        z['pr'+k]=(p>=q).astype(float)
        modes.append('r'+k)
    # Post hoc decision disagreement on all tradable signal dates.
    for k in ["rvix","rnvix"]:
        changed=(z.prnadj!=z["p"+k]).iloc[:-2]
        print("changes",k,changed.sum(),len(changed),sum(changed.iloc[j::20].any() for j in range(20)))
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    assert rows[0]['rvix'][0]==1887.65 and rows[0]['hold'][0]==1986.41
    print('median end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    for k in modes:
        a=np.stack([r[k] for r in rows])
        diff=np.stack([r['rnadj']-r[k] for r in rows])[:,[0,2]]
        wins=diff>[.005,.000001]
        print(k,np.median(a,axis=0).round(5),'wins end DD joint',wins.sum(axis=0),wins.all(axis=1).sum())
    if optional: print('140 external checks passed')
if __name__=='__main__': main()

# 27 Dec. f680c41e failed both gates. Claude b9e2d16 reproduced
# 176/354 and 8/20. New candidate failed both gates. Common train data
# from 2008-05-08. Brier/ECE .126446/.026978 vs .126406/.026391 VIX.
# All four intervals include zero. Median end/DD 1577.015/-26.85%
# vs original VIX 1577.015/-26.55 and passive 2101.285/-33.72.
# Joint 0/20 vs original and aligned VIX. Post hoc 12/2512 and
# 8/2512 decisions differ respectively. 140 external ledger checks.
# Next: assess nonlinear credit stress conditional on low VIX with
# fixed rule and adequate independent episodes before any trading test.
