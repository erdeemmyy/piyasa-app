"""#21 26 Dec 2026. Historical reuse 2016-25. Alongside d5fd9de6.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21k.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Goldberg & Mahmoud arXiv:1404.7493 motivates running peak. Our flag
marks a 5% drawdown until full recovery, even past 252 sessions.
Hypothesis: unrecovered losses add path information beyond today's VIX.
Require lower Brier and ECE10 than BOTH VIX and RV before activation,
and better Brier on >=15/20 disjoint grids vs both. Descriptive only.
Separate trading gate: dynamic rank of augmented score must improve
end and DD vs dynamic VIX on >=15/20 starts. No re-tuning.
"""
from risk21j import falls
from risk21i import measure
import contextlib,io,runpy,sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def active(s):
    peak=s.cummax()
    hit=s.le(.95*peak)
    return hit.groupby(s.eq(peak).cumsum()).cummax().astype(int)

def score(z,k):
    p=z['p'+k]
    err=p-z.y
    return np.array([(err**2).mean(),err.groupby((10*p).astype(int)).sum().abs().sum()/len(z),err.mean()])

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
    a=active(s)
    assert active(type(s)([100,95,98,100,99])).tolist()==[0,1,1,0,0]
    peak=0
    on=False
    for v,b in zip(s,a):
        peak=max(v,peak)
        on=(v<peak) and (on or v<=.95*peak)
        assert on==b
    x['open_loss']=a
    cols=['vix','open_loss']
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.end<test.index.min()]
        assert tr.end.max()<test.index.min()
        clf=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[cols],tr.y)
        h.loc[test.index,'pstate']=clf.predict_proba(test[cols])[:,1]
    h['active']=a
    z=h.loc['2016':].copy()
    assert z.index.equals(s.loc['2016':'2025'].index) and len(z)==2514
    keys=['vix','rv','term','credit','breadth','state']
    # Exploratory conditional contrasts. Resample whole calendar blocks,
    # never concatenate filtered dates before defining 60-session blocks.
    n=len(z)
    starts=np.random.default_rng(21011).integers(n,size=(20000,(n+59)//60))
    def sums(v):
        totals=np.r_[0,np.cumsum(np.tile(v,2))]
        return (totals[starts+60]-totals[starts]).sum(axis=1)-(
            totals[starts[:,-1]+60]-totals[starts[:,-1]+n%60])
    for state in [0,1]:
        mask=z.active.eq(state).to_numpy()
        count=sums(mask)
        assert count.min()>0
        for k in ['term','credit','breadth','state']:
            for base in ['vix','rv']:
                delta=((z['p'+k]-z.y)**2-(z['p'+base]-z.y)**2).to_numpy()
                ci=np.quantile(sums(delta*mask)/count,[.025/16,1-.025/16])
                print('block',state,k,base,delta[mask].mean(),ci.round(6))
    for name,b in [('all',z),('before',z[z.active==0]),('unrecovered',z[z.active==1])]:
        print(name,len(b),b.y.sum(),b.y.mean(),'Brier ECE10 bias')
        for k in keys:
            print(k,score(b,k).round(6))
    def pre(b):
        return b[b.active==0]
    def beats(b):
        return all(score(b,'state')[0]<score(b,k)[0] for k in keys[:2])
    wins=sum(beats(pre(z.iloc[j::20])) for j in range(20))
    print('grids',wins,'pass',wins>=15 and all((score(pre(z),'state')[:2]<score(pre(z),k)[:2]).all() for k in keys[:2]))
    t=s.loc[:z.index[-1]]
    dates=[t.index[i] for i,j in falls(t.values) if t.index[i]>=z.index[0] and j-i<=20]
    old=t.ge(t.shift().rolling(252).max()).loc[dates]
    new=a.loc[dates].eq(0)
    assert len(dates)==32 and old.sum()==13
    print('changed',[str(d.date()) for d in old.index[old!=new]])
    for tag,mask in [('Claude',old),('first',new),('repeat',~new)]:
        print(tag,mask.sum())
        for k in keys:
            f=h['p'+k].ge(.2).shift(1).rolling(5).max().loc[mask.index[mask]]
            print(k,int(f.sum()),[str(d.date()) for d in f.index[f==1]] if tag=='Claude' else '')
    for k in ['vix','state']:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc[z.index].notna().all()
        z['pr'+k]=(p>=q).astype(float)
    modes=['hold','vix','rv','rvix','rstate']
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders / median end DD')
    for k in modes:
        print(k,rows[0][k].round(5).tolist(),np.median([r[k] for r in rows],axis=0)[[0,2]])
    assert rows[0]['rvix'][0]==1887.65 and rows[0]['hold'][0]==1986.41
    for k in modes[:-1]:
        diff=np.array([r['rstate']-r[k] for r in rows])
        print('vs',k,'end DD joint',sum(diff[:,0]>0),sum(diff[:,2]>0),
              sum((diff[:,0]>0)&(diff[:,2]>0)))
    if optional: print('100 ledger checks passed')
if __name__=='__main__': main()

# 26 Dec log. d5fd9de6 failed 8/8 screens + 1/1 policy. Claude 5e6286c
# corrected count replicated (13 first, 19 repeats), same split here.
# 1 new feature failed prediction (0/20 grids) and allocation (5/20).
# Pre-activation Brier/ECE .100273/.034316 vs .099177/.035136 VIX
# and .098607/.042395 RV. Term .098086/.025180 but 1/13 like VIX,
# credit, breadth and state, all flag only 2 Sep 2020. All 16 exploratory
# paired intervals include 0. Overlapping windows, conditional on fitted
# forecasts, not corrected for previous experiments. No fresh holdout.
# First grid end/DD: state rank 1894.32/-19.47%, VIX rank 1887.65/-19.47%,
# SPY 1986.41/-33.72%. 100 cross-checks. Adjusted closes, no vintage
# feed or quotes. Next close, 6dp shares, $1.50+10bp/order, zero cash yield.
# Next: assess false alerts per distinct episode with fixed warning budget.
