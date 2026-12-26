"""#21 2026-12-26. Reuse 2016-25, no fresh validation.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21j.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Alongside risk21i and risk21d from 6c7282e. Directional change
doi:10.1007/s10462-022-10307-0. Identify peaks retrospectively ONLY for scoring.
Risk may rise too late. For 5% drawdowns in <=20 closes, seek a flag
in p-5..p-1 (next close executable by peak), >=50% coverage AND beat
>99.375% circular shifts of five-day alert coverage (8 rules, .05/8).
Descriptive placebo, nonstationarity precludes exact inference.
Policy: avoid selling after declines by requiring a trailing 20-close
high on dynamic VIX decision day. Require both higher end and milder
DD vs dynamic VIX on >=15/20 dependent grids. No threshold tuning.
"""
from risk21i import measure
import contextlib,io,runpy,sys
from pathlib import Path
from types import FunctionType
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def falls(a):
    turning=0
    up=True
    for i,v in enumerate(a):
        if up:
            if v>=a[turning]:
                turning=i
            elif v<=.95*a[turning]:
                yield turning,i
                turning,up=i,False
        elif v<=a[turning]:
            turning=i
        elif v>=1.05*a[turning]:
            turning,up=i,True

def verify(h,z):
    start=(h.y.eq(1)&h.y.shift().eq(0)).loc[z.index]
    assert start.sum()==47 and start.loc['2022'].sum()==8
    i,j=np.flatnonzero(start),np.flatnonzero(z.y.eq(0))
    gap=np.abs(i[:,None]-j)
    yr=z.index.year.values
    for mask,n in [((gap>=20)&(yr[i,None]==yr[j]),8169),((gap>=20)&(gap<=252),17576)]:
        assert mask.sum()==n
        for k in ['pvix','prv']:
            a=z[k].values
            d=(a[i,None]-a[j])[mask]
            print(n,k,((d>0)+.5*(d==0)).mean())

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
    verify(h,z)
    assert list(falls([100,100,95,90,94,94.6,89]))==[(1,2),(5,6)]
    series=s.loc[:z.index[-1]]
    pairs=[(series.index[i],series.index[j]) for i,j in falls(series.values)
           if series.index[i]>=z.index[0]]
    loc=h.index.get_loc
    events=[(loc(i),loc(j)) for i,j in pairs if loc(j)-loc(i)<=20]
    peaks=np.array([i for i,j in events])
    assert h.y.iloc[peaks].eq(1).all()
    print('confirmed, fast',len(pairs),len(events))
    print([(str(h.index[i].date()),j-i) for i,j in events])
    flags={k:h['p'+k]>=.2 for k in keys}
    for k in keys:
        err=z['p'+k]-z.y
        bins=(z['p'+k]*10).astype(int)
        print(k,'Brier bias ECE10',np.round([(err**2).mean(),err.mean(),
              err.groupby(bins).sum().abs().sum()/len(z)],6))
    for k in ['vix','rv']:
        p=h['p'+k]
        flags['r'+k]=p>=p.shift().rolling(252).quantile(.8)
    for k,f in flags.items():
        covered=f.shift().rolling(5).max().loc[z.index].to_numpy()
        ix=peaks-loc(z.index[0])
        counts=covered[(ix[:,None]-np.arange(len(z)))%len(z)].sum(axis=0)
        early=sum(f.iloc[i-5:i].any() for i,j in events)
        late=sum(not f.iloc[i-5:i].any() and f.iloc[i:j-1].any() for i,j in events)
        assert counts[0]==early
        other=[i for i,j in events if h.index[i].year not in (2020,2022)]
        print(k,"posthoc excluding 2020 and 2022",sum(f.iloc[i-5:i].any() for i in other),len(other))
        better=(counts[1:]<early).mean()
        print(k,'early later missed shiftedMean fractionBeaten pass',
              early,late,len(events)-early-late,counts[1:].mean(),better,
              early*2>=len(events) and better>.99375)
    z['prvix']=flags['rvix'].astype(float)
    z['phigh']=(flags['rvix'] & s.eq(s.rolling(20).max()).loc[h.index]).astype(float)
    modes=['hold','vix','rv','rvix','high']
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders / median end')
    for k in modes:
        print(k,rows[0][k].round(5).tolist(),np.median([r[k][0] for r in rows]))
    assert rows[0]['rvix'][0]==1887.65 and rows[0]['hold'][0]==1986.41
    for k in modes[:-1]:
        diff=np.array([r['high']-r[k] for r in rows])
        print('vs',k,'end DD joint',sum(diff[:,0]>0),sum(diff[:,2]>0),
              sum((diff[:,0]>0)&(diff[:,2]>0)))
    if optional: print('100 ledger checks passed')
if __name__=='__main__': main()

# Log 26 Dec. Previously 14/14 calibration contrasts failed, 2/2 rank
# policies failed (6c7282e). Claude 7c32e09 replicated 47 label starts.
# New 8/8 warning screens failed. 32 fast peaks of 33 confirmed, rearm
# after 5% rebound. Early VIX/RV/term/credit/breadth/disp 14/20/13/15/14/18.
# Post hoc excluding 2020 and 2022 peaks: 1/5/2/1/1/3 of 15. Cluster risk.
# Brier .126159/.126011/.126647/.126241/.126308/.127495 respectively.
# New high policy failed 1/1. Higher end 20/20 vs dynamic, smaller DD 0/20.
# First grid end/DD: high and SPY 1986.41/-33.72%, dynamic 1887.65/-19.47%.
# 100 ledger matches. $500, zero cash yield, adjusted close proxies,
# no live spread or vintage history. $1.50 + 10bp/order, 6dp, next close.
# Next: separate first shocks from repeated shocks after incomplete recovery.
