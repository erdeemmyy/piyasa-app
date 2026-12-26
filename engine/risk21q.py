"""#21 27 Dec 2026. Reuse 2016-25. Alongside ed9e182f.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21q.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Motivation doi:10.1016/j.econmod.2020.04.006. Our 9-sector ETF proxy
is not constituent breadth. Positive 5-day participation may signal
recovery after a 20-day SPY decline. VIX plus participation must beat
VIX and RV in Brier and ECE10, paired Brier intervals below zero.
Independent policy: skip rank cut after decline if >=5 rising sectors.
Require better end and DD vs rank in >=15/20 starts (1e-6 pp tolerance).
Rotate overrides within eligible full blocks to match exposure duration.
Retrospective control only. Adjusted close proxies, next close, $1.50
plus assumed 10bp/order, 6dp shares, no cash interest or borrowing.
"""
from risk21n import ledger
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
    sec=core['sec']
    def participation(df):
        r=df.pct_change(5,fill_method=None)
        return r.gt(0).sum(axis=1).where(r.notna().all(axis=1))
    count=participation(sec)
    assert count.iloc[:5].isna().all()
    assert count.iloc[:-100].equals(participation(sec.iloc[:-100]))
    x['five']=count/9
    assert x.five.notna().all()
    keys.append('five')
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
    starts=np.random.default_rng(21017).integers(n,size=(20000,(n+59)//60))
    for k in keys[:2]:
        d=((z.pnfive-z.y)**2-(z['pn'+k]-z.y)**2).values
        cum=np.r_[0,np.cumsum(np.tile(d,2))]
        total=(cum[starts+60]-cum[starts]).sum(axis=1)
        total-=cum[starts[:,-1]+60]-cum[starts[:,-1]+n%60]
        print(k,'delta and adjusted CI',d.mean(),np.quantile(total/n,[.0125,.9875]))
    z['prank']=(h.pvix>=h.pvix.shift().rolling(252).quantile(.8)).astype(float)
    z['down']=s.lt(s.shift(20))
    z['pveto']=z.prank*(~z.down)
    z['pconfirm']=z.prank*(~(z.down & count.loc[z.index].ge(5)))
    z['pprice']=z.prank*(~(z.down & s.diff(5).loc[z.index].gt(0)))
    for dt in z.index:
        i=sec.index.get_loc(dt)
        assert count[dt]==sum(sec.values[i]>sec.values[i-5])
    eligible=z.iloc[:-2].query("down and prank == 1")
    print("diagnostic agreement",len(eligible),sum(eligible.pconfirm==eligible.pprice),sum(eligible.pconfirm==0),sum(eligible.pprice==0))
    modes=['hold','rank','veto','price','confirm']
    rows=[]
    for j in range(20):
        f=z.iloc[j:]
        rec={k:measure(core['simulate'],f,s,k,optional['hesap'] if optional else None) for k in modes}
        p=s.loc[f.index].values[1:]
        n=len(p)-1
        blocks=f.iloc[:n:20]
        ix=np.flatnonzero((blocks.down & blocks.prank.eq(1)).values[:n//20])
        base=blocks.pconfirm.values.copy()
        rot=[]
        for shift in range(len(ix)):
            alt=base.copy()
            alt[ix]=np.roll(base[ix],shift)
            w=np.repeat(1-.5*alt,20)[:n]
            assert w.sum()==np.repeat(1-.5*base,20)[:n].sum()
            v,_,_=ledger(p,w)
            rot.append([v[-1],100*(v/np.maximum.accumulate(v)-1).min()])
        assert len(rot)>1
        np.testing.assert_allclose(rot[0],rec['confirm'][[0,2]],atol=1e-8,rtol=0)
        rec['rot']=np.median(rot[1:],axis=0)
        rec['eligible']=len(ix)
        rows.append(rec)
    print('median end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    a=np.stack([r['confirm'][[0,2]] for r in rows])
    for k in modes+['rot']:
        m=np.stack([r[k] for r in rows])
        print(k,np.median(m,axis=0).round(5))
        diff=a-(m if k=='rot' else m[:,[0,2]])
        good=diff>[.005,.000001]
        print("diagnostic",k,"DD >1pp and higher end",sum((diff[:,1]>1)&good[:,0]),"same end",sum(abs(diff[:,0])<.005))
        print('wins end DD joint',good.sum(axis=0),good.all(axis=1).sum(),'paired median',np.median(diff,axis=0))
    print('eligible', [r['eligible'] for r in rows])
    if optional: print('100 external checks passed')
if __name__=='__main__': main()

# 27 Dec. ed9e182f policy failed 0/20. Claude 3bb7e3f 4 tests and
# corrected warm-up verified. New feature failed forecast and policy.
# Brier/ECE .126539/.022198 vs VIX .126370/.021896 and RV .126477/.050279.
# Median end/DD 1720.785/-27.43 vs rank 1577.015/-26.55 and passive
# 2101.285/-33.72. Joint 10/20 vs rank, 9/20 vs matched rotations.
# Post hoc: >1pp DD improvement with higher end 1/20 vs rank.
# 334/354 eligible decisions identical to SPY 5-day sign. 100 checks.
# Next: measure residual sector participation after controlling SPY
# direction and size, rather than tuning the vote count. No fresh holdout.
