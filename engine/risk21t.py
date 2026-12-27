"""#21 27 Dec 2026. Historical reuse 2016-25. Alongside 8c8143ba.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21t.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Motivation doi:10.1016/j.irfa.2012.06.011 and BIS Liang paper
https://www.bis.org/events/confresearchnetwork1803/Liang_paper.pdf
Our hypothesis only: ETF credit weakness despite low VIX may flag
risk missed by linear scores. Prior 252 sessions median VIX and bottom
decile adjusted HYG-LQD. Require >=20 nonoverlapping alarms and >=5
hits before simulating overlay. Require lower Brier and ECE10 vs VIX,
RV20 and VIX+adjusted credit and negative adjusted upper Brier gaps.
Primary all dates, secondary low VIX. Trading overlay forces half at
scheduled alarm decisions. Require end and DD gains >=15/20 vs dynamic
VIX. Adjusted close proxies, next close, 6dp shares, no cash yield,
$1.50+10bp assumed. No bond-level cash flows. No retuning.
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
    long_history=x.copy()
    # Define thresholds on prior common dates only.
    v=x.vix.shift().rolling(252).median()
    c=x.adj.shift().rolling(252).quantile(.10)
    x['low']=x.vix<v
    x['flag']=(x.low & (x.adj<=c)).astype(int)
    x=x.loc[v.notna() & c.notna()].copy()
    print('common start',x.index.min())
    keys+=['adj','flag']
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            if k=="flag": cols=["vix","adj","flag"]
            clf=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[cols],tr.target)
            h.loc[test.index,'pn'+k]=clf.predict_proba(test[cols])[:,1]
    z=h.loc['2016':].copy()
    assert z.index.equals(s.loc['2016':'2025'].index) and len(z)==2514
    old=z.y.copy()
    z['y']=label.loc[z.index]
    for dt in z.index[::20]:
        prior=x.loc[:dt].iloc[-253:-1]
        assert x.at[dt,'flag']==int(x.at[dt,'vix']<prior.vix.median() and x.at[dt,'adj']<=prior.adj.quantile(.1))
    low=x.low.loc[z.index]
    flag=x.flag.loc[z.index].astype(bool)
    dates=x.index[alerts(x.flag.values)]
    dates=dates[(dates>=z.index.min()) & (dates<=z.index.max())]
    assert (np.diff(s.index.get_indexer(dates))>=20).all()
    hits=int(z.loc[dates,'y'].sum())
    enough=len(dates)>=20 and hits>=5
    # Post hoc: isolate training history sensitivity. Both controls
    # permit earlier dates because they require no flag warm-up.
    for k in ['vix','rv']:
        for yr in range(2016,2026):
            test=x[x.index.year==yr]
            tr=long_history[long_history.until<test.index.min()]
            model=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[[k]],tr.target)
            z.loc[test.index,'plong'+k]=model.predict_proba(test[[k]])[:,1]
        print('history',k,score(z,'long'+k).round(7),score(z,'n'+k).round(7))
    assert round(score(z,'longvix')[0],7)==.1264059
    assert round(score(z,'longrv')[0],7)==.1264723
    for dt in dates:
        i=s.index.get_loc(dt)
        assert z.at[dt,'y']==int(s.iloc[i+2:i+22].min()<=.95*s.iloc[i+1])
    print('alerts hits sufficient',len(dates),hits,enough)
    print('dates',[(str(d.date()),int(z.at[d,'y'])) for d in dates])
    for name,b in [('all',z),('low',z[low]),('stress',z[flag]),('otherLow',z[low & ~flag])]:
        print(name,len(b),b.y.sum(),b.y.mean())
        if len(b):
            for k in keys:
                print(k,'Brier ECE bias',score(b,'n'+k).round(7))
    n=len(z)
    starts=np.random.default_rng(21020).integers(n,size=(20000,(n+59)//60))
    for k in ['vix','rv','adj']:
        gap=((z.pnflag-z.y)**2-(z['pn'+k]-z.y)**2).values
        cum=np.r_[0,np.cumsum(np.tile(gap,2))]
        total=(cum[starts+60]-cum[starts]).sum(axis=1)
        total-=cum[starts[:,-1]+60]-cum[starts[:,-1]+n%60]
        print(k,'delta adjusted CI',gap.mean(),np.quantile(total/n,[.025/3,1-.025/3]))
    modes=['hold']
    for k in ['vix','nvix','nrv','nterm','ncredit','nbreadth','nadj']:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc[z.index].notna().all()
        z['pr'+k]=(p>=q).astype(float)
        modes.append('r'+k)
    if enough:
        z['poverlay']=np.maximum(z.prvix,flag.astype(float))
        modes.append('overlay')
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    assert rows[0]['rvix'][0]==1887.65 and rows[0]['hold'][0]==1986.41
    print('median end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders')
    for k in modes:
        a=np.stack([r[k] for r in rows])
        print(k,np.median(a,axis=0).round(5))
        if enough:
            diff=np.stack([r['overlay']-r[k] for r in rows])[:,[0,2]]
            wins=diff>[.005,.000001]
            print('wins end DD joint',wins.sum(axis=0),wins.all(axis=1).sum())
    if optional: print(20*len(modes),'external checks passed')
if __name__=='__main__': main()

# 27 Dec. 8c8143ba failed both gates. Claude f1df73e rerun 8/12 confirmed.
# One new hypothesis failed sample and forecast gates. No overlay run.
# 16 disjoint alerts, 3 hits. Overlapping 5/67 vs 112/1299 other low.
# Flag Brier/ECE .126000/.035787 vs VIX .125397/.032454. All 3 CIs span 0.
# Post hoc moving training start May 2008 to May 2009 flips VIX/RV Brier
# order and mean bias signs, not fresh validation. No parameter tuning.
# 160 external checks, median end/DD SPY 2101.285/-33.72, original VIX
# 1577.015/-26.55, aligned RV 1651.785/-25.62. Next: isolate sensitivity
# to crisis-heavy training history with chronological cohort influence.
