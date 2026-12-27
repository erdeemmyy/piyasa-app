"""#21 27 Dec 2026. Reuse 2016-25. Alongside bc8f2c0f.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21x.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Tatbul et al arxiv.org/abs/1803.03639 motivates timing-aware event
scoring. Custom criterion: on >=15/20 starts per A/R, more distinct
events than both VIX and RV with a TP decision executed strictly before
the cluster's earliest 5% breach. Not a measure of realized protection.
Event labels for evaluation only. Also check 10 and 19 session gaps.
Separate net end and DD both better vs each baseline >=15/20 per A/R.
Dependent days and starts. No tuning. Prior 252 days, 80th percentile.
SPY t+2..t+21 close <=95% of t+1. Reused adjusted prices, no vintage
guarantee. Every 20 sessions decide half/full, change at next close,
$1.50+10bp per order, 6dp, no leverage or cash yield. Simulation only.
"""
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
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            def fit(b):
                return make_pipeline(StandardScaler(),LogisticRegression()).fit(b[cols],b.target)
            long=fit(tr)
            ref=x.loc[:test.index[-1]].tail(252+len(test))
            assert ref.index[252:].equals(test.index)
            # Rescored history is used only for the current threshold.
            p=long.predict_proba(ref[cols])[:,1]
            history=np.lib.stride_tricks.sliding_window_view(p,253)[:,:252]
            h.loc[test.index,'p'+k]=p[252:]
            h.loc[test.index,'pR'+k]=(p[252:]>=np.quantile(history,.8,axis=1)).astype(float)
            if k in keys[:2]:
                assert long[-1].coef_[0,0]>0
                raw=ref[k]
                direct=(raw>=raw.shift().rolling(252).quantile(.8)).iloc[252:]
                np.testing.assert_array_equal(direct,h.loc[test.index,'pR'+k])
    for k in keys:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc['2016':].notna().all()
        h['pA'+k]=(p>=q).astype(float)
    z=h.loc['2016':].copy()
    z['y']=label.loc[z.index]
    assert len(z)==2514 and z.y.sum()==374
    price=s.loc[z.index[0]:].to_numpy()
    assert s.loc[z.index[0]:].index[:len(z)].equals(z.index)
    paths=np.lib.stride_tricks.sliding_window_view(price,22)[:len(z)]
    hit=paths[:,2:]<=.95*paths[:,1,None]
    np.testing.assert_array_equal(hit.any(axis=1),z.y)
    pos=np.flatnonzero(z.y)
    trough=pos+2+paths[pos,2:].argmin(axis=1)
    breach=pos+2+hit[pos].argmax(axis=1)
    assert (breach<=trough).all()
    assert breach.max()<len(z)
    for k in keys:
        print(k,'Brier ECE bias',score(z,k).round(7))
    for gap in (20,19,10):
        order=np.argsort(trough)
        cluster=np.zeros(len(pos),int)
        cluster[order]=np.r_[0,np.cumsum(np.diff(trough[order])>gap)]
        n=cluster.max()+1
        assert n==(29 if gap==10 else 22)
        first=np.full(n,len(z))
        np.minimum.at(first,cluster,breach)
        early=pos+1<first[cluster]
        assert len(set(cluster[early]))==n
        print('gap events',gap,n)
        for tag in 'AR':
            counts={}
            dates={}
            for k in keys:
                flag=z['p'+tag+k].to_numpy()[pos].astype(bool)
                dates[k]=np.full(n,len(z))
                np.minimum.at(dates[k],cluster[flag],pos[flag])
                timely=flag & early
                counts[k]=np.array([len(set(cluster[timely & (pos%20==j)])) for j in range(20)])
                a=counts[k]
                print(tag,k,'any daily, early daily, scheduled min med max, wins vs both',
                      sum(dates[k]<len(z)),len(set(cluster[timely])),a.min(),np.median(a),a.max(),
                      sum((a>counts['vix'])&(a>counts['rv'])) if k in keys[2:] else '-')
            lag=dates['breadth']-dates['vix']
            assert (lag>=0).all() and (lag>0).sum()==(2 if tag=='A' else 4)
            assert np.array_equal(dates['breadth']<len(z),dates['vix']<len(z))
    modes=['hold']+[tag+k for tag in 'AR' for k in keys]
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    print('median end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    for k in modes:
        a=np.stack([r[k] for r in rows])
        print(k,np.median(a,axis=0).round(5))
        if k=='hold':
            continue
        if k[0]=='R':
            diff=a[:,0]-np.array([r['A'+k[1:]][0] for r in rows])
            print('R-A paired min median max equal',np.round([min(diff),np.median(diff),max(diff),sum(diff==0)],3))
        for base in keys[:2]:
            b=np.stack([r[k[0]+base] for r in rows])
            joint=((a[:,0]-b[:,0]>.005)&(a[:,2]-b[:,2]>1e-6)).sum()
            print(base,joint)
    if optional: print('220 checks passed')
if __name__=='__main__': main()

# Log 27 Dec. bc8f2c0f failed 3/3 additions on daily and trading gates.
# Claude 002d823d rerun and independent check: breadth late A2/R4 of 10,
# never earlier. First breach = earliest across positive origins in group,
# not peak-to-trough. Scheduled flags include half-to-half holds.
# New early decision gate failed 3/3. Gap20 early daily -> scheduled
# median of 22 A/R: VIX 6->1/7->2 RV 6->2/7->2 term 8->2/8->2
# credit 6->1/7->2 breadth 6->1/6->1. Term beats both 2/20 A, 1/20 R.
# Gap19 same. Gap10 term 14/29 ->4, wins A0/R1. No independence claim.
# Unchanged trading gates 0/3 pass. 220 count/end checks. A term median
# 1509.11/-27.18 vs VIX 1577.015/-26.55 and hold 2101.285/-33.72.
# Term Brier/ECE .127142/.032278 vs VIX .126406/.026391.
# Next: daily first alert with a fixed 20-day holding period vs calendar,
# including trading costs, false alarms and time out of market.
