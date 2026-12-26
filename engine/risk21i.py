"""26 Dec 2026 #21 | python engine/risk21i.py yahoo.csv [path/to/hesap500.py]
Alongside risk21d.py d5202af, optional trusted Claude mirror bb51b16
engine/algoritma/dusus20/denetim/hesap500.py
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Matched concordance idea: PMC4666552 section 4.1.1. Match forecast year
and require disjoint 20-return windows. Year labels are diagnostics only.
Hypothesis: aggregate discrimination may reflect differences across years.
If matched concordance <=.5, evidence of within-year ordering is weak.
Test one new policy on VIX and RV20, pre-rule: require higher terminal AND
shallower drawdown vs fixed probability in >=15/20 starts per model.
Secondary six-model ranking diagnostic. Offsets and pairs are dependent.
Historical 2016-25 reused, not fresh validation. No parameter tuning.
"""
import contextlib,io,runpy,sys
from pathlib import Path
from types import FunctionType
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score

def matched(y,p):
    pos,neg=np.flatnonzero(y==1),np.flatnonzero(y==0)
    eligible=np.abs(pos[:,None]-neg[None,:])>=20
    diff=p[pos,None]-p[None,neg]
    scores=(diff>0)+.5*(diff==0)
    if scores.size:
        assert np.isclose(scores.mean(),roc_auc_score(y,p))
    return scores[eligible].sum(),eligible.sum(),scores.sum(),scores.size

def inspect(z,k):
    p=z['p'+k]
    err=p-z.y
    byyear=err.groupby(z.index.year).transform('mean')
    assert np.isclose((err**2).mean(),(byyear**2).mean()+((err-byyear)**2).mean())
    parts=[]
    for year,b in z.groupby(z.index.year):
        parts.append(matched(b.y.values,b['p'+k].values))
    hits,n,all_hits,all_n=np.sum(parts,axis=0)
    pooled=roc_auc_score(z.y,p)
    total=z.y.sum()*(len(z)-z.y.sum())
    across=(pooled*total-all_hits)/(total-all_n)
    auc=[round(h/m,3) if m else None for h,m,_,_ in parts]
    print(k,'Brier bias pooled within within-disjoint cross-year n',
          np.round([(err**2).mean(),err.mean(),pooled,all_hits/all_n,hits/n,across,n],6))
    print('annual',auc,'wins',sum(h>.5*m for h,m,_,_ in parts),'valid',sum(m>0 for h,m,_,_ in parts))
    # Post-hoc diagnostic: shift the boundaries. Keep partial edge blocks.
    shifted=[]
    for offset in range(12):
        blocks=z.index.year*12+z.index.month-1-offset
        pairs=[matched(b.y.values,b['p'+k].values) for _,b in z.groupby(blocks//12)]
        hi,ni,*_=np.sum(pairs,axis=0)
        shifted.append(hi/ni)
    assert np.isclose(shifted[0],hits/n)
    print('year boundary sensitivity min median max and >.5 count',
          np.round(np.percentile(shifted,[0,50,100]),5),sum(u>.5 for u in shifted))
    # Calendar-free post-hoc check, compare only pairs 20..252 sessions apart.
    i,j=np.flatnonzero(z.y.values==1),np.flatnonzero(z.y.values==0)
    lag=np.abs(i[:,None]-j[None,:])
    gap=p.values[i,None]-p.values[None,j]
    eligible=(lag>=20)&(lag<=252)
    print('local20-252',((gap>0)+.5*(gap==0))[eligible].mean(),eligible.sum())
    # Omit targets that extend outside the forecast year as a sensitivity.
    u=z[z.end.dt.year==z.index.year]
    counts=[matched(b.y.values,b['p'+k].values) for _,b in u.groupby(u.index.year)]
    a,m,*_=np.sum(counts,axis=0)
    print('same year target',round(a/m,5))

def measure(sim,frame,s,k,check):
    f=FunctionType(sim.__code__,dict(sim.__globals__,z=frame),sim.__name__,sim.__defaults__)
    v,book=f(k)
    if check:
        n,end=check(frame,s,'hold' if k=='hold' else 'p'+k,'sonra',True)
        assert n==len(book) and float(end)==v.iloc[-1]
    y=v.groupby(v.index.year).last()
    yr=y/y.shift(fill_value=500)-1
    r=v.pct_change().dropna()
    return np.array([v.iloc[-1],100*((v.iloc[-1]/500)**(365.25/(v.index[-1]-v.index[1]).days)-1),
        (v/v.cummax()-1).min()*100,(v-v.cummax()).min(),252**.5*r.mean()/r.std(),
        yr.min()*100,(yr<0).sum(),len(book)])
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
    assert len(z)==2514 and z.index.is_unique and z.index.is_monotonic_increasing
    assert matched(np.r_[1,np.zeros(20)],np.ones(21))[:2]==(.5,1)
    for k in keys:
        assert z['p'+k].between(0,1).all()
        inspect(z,k)
    for k in ['vix','rv']:
        p=h['p'+k]
        q=p.shift(1).rolling(252).quantile(.8).loc[z.index]
        assert q.notna().all()
        # A binary policy flag, never scored or interpreted as a probability.
        z['pr'+k]=(z['p'+k]>=q).astype(float)
        for t in z.index[::20]:
            assert np.isclose(q[t],np.quantile(p.loc[:t].iloc[-253:-1],.8))
    modes=['hold','vix','rv','rvix','rrv']
    rows=[]
    for j in range(20):
        rows.append({k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None) for k in modes})
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    for k in modes:
        print(k,rows[0][k].round(5).tolist())
    for k in modes:
        print('across starts',k,'median end DD Sharpe and DD range',
              np.median([r[k] for r in rows],axis=0)[[0,2,4]].round(4),
              np.round(np.percentile([r[k][2] for r in rows],[0,100]),4))
    print('event windows by year',z.groupby(z.index.year).y.sum().to_dict())
    assert rows[0]['hold'][0]==1986.41 and rows[0]['vix'][0]==1334.15
    for k in ['vix','rv']:
        a=np.array([row['r'+k]-row[k] for row in rows])
        wins=(a[:,0]>0)&(a[:,2]>0)
        print(k,'wins end DD Sharpe joint pass medianEndGap vsSPY',
              (a[:,0]>0).sum(),(a[:,2]>0).sum(),(a[:,4]>0).sum(),wins.sum(),wins.sum()>=15,
              np.median(a[:,0]),sum(row['r'+k][0]>row['hold'][0] for row in rows))
    if optional: print('100 ledger checks passed')
if __name__=='__main__': main()

# Log 2026-12-26. e67aa271 calibration failed 14/14 contrasts. One new
# rank policy failed both applications (VIX 7/20 and RV20 12/20 joint).
# Raw VIX pooled .615 vs Jan-Dec disjoint .455. Post-hoc 12 boundaries
# .455-.610, calendar-free 20..252 lag .588. Do not infer reversal.
# $500 offset zero SPY 1986.41, VIX 1334.15, rank VIX 1887.65,
# rank RV20 1507.95. Same adjusted-close proxies, no interest or borrowing.
# Next: separate pre-drawdown onset from repeat warnings in a continuing selloff.
