"""#21 26 Dec 2026. Reuse 2016-25. Alongside 08644a4f.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21l.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Cboe cdn.cboe.com/resources/indices/documents/SKEWwhitepaperjan2011.pdf
BIS bis.org/publications/early-warning-indicators-banking-crises-expanding-family.pdf
Does option skew add tail asymmetry to VIX? Require lower daily Brier,
lower ECE10 and higher precision on distinct alerts vs BOTH VIX and RV.
Same cap one alert per 20 sessions. No daily retriggers during horizon.
Separate $500 rank strategy must improve end and DD vs dynamic VIX
in >=15/20 starts. Exploratory, dependent offsets, no parameter selection.
"""
from risk21k import score,measure,falls,active
import sys,contextlib,io,runpy
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def alerts(flags):
    out=[]
    for i in np.flatnonzero(flags):
        if not out or i>=out[-1]+20:
            out.append(i)
    return np.array(out,dtype=int)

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
    assert alerts(np.ones(42)).tolist()==[0,20,40]
    # Lag SKEW a full session. Only use training median for missing quotes.
    x['skew']=core['d']['^SKEW'].shift()
    cols=['vix','skew']
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.end<test.index.min()]
        assert tr.end.max()<test.index.min()
        med=tr['skew'].median()
        clf=make_pipeline(StandardScaler(),LogisticRegression()).fit(tr[cols].fillna(med),tr.y)
        h.loc[test.index,'pskew']=clf.predict_proba(test[cols].fillna(med))[:,1]
    z=h.loc['2016':].copy()
    assert z.index.equals(s.loc['2016':'2025'].index) and len(z)==2514
    ok=x.loc[z.index,'skew'].notna()
    print('missing lagged',sum(~ok))
    keys=['vix','rv','term','credit','breadth','skew']
    # Preserve pre-2016 cooldown. A hit is an actual 5% drop from alert
    # close, not necessarily a local peak or profitable sale at next close.
    a=active(s)
    t=s.loc[:z.index[-1]]
    first=[t.index[i] for i,j in falls(t.values) if t.index[i]>=z.index[0]
           and j-i<=20 and not a.iloc[i]]
    assert len(first)==13
    stats={}
    prefix=len(h)-len(z)
    for k in keys:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc[z.index].notna().all()
        f=p>=q
        z['pr'+k]=f.astype(float)
        idx=alerts(f)
        assert (np.diff(idx)>=20).all()
        early=sum(np.any((idx<h.index.get_loc(d))&(idx>=h.index.get_loc(d)-5)) for d in first)
        ix=idx[idx>=prefix]-prefix
        b=z.iloc[ix]
        hits=int(b.y.sum())
        # Post hoc, preserve each alarm count and circular spacing. Diagnostic
        # only; regime shifts and boundary wrap preclude exact inference.
        placebo=z.y.values[(ix[:,None]+np.arange(len(z)))%len(z)].sum(axis=0)
        assert placebo[0]==hits
        prepeak=np.zeros(len(z),dtype=int)
        for d in first:
            j=z.index.get_loc(d)
            assert j>=5
            prepeak[j-5:j]+=1
        peakhits=prepeak[(ix[:,None]+np.arange(len(z)))%len(z)].sum(axis=0)
        assert peakhits[0]==early
        print("check",k,"early coverage shifts tied or better",np.mean(peakhits[1:]>=early))
        print('check',k,'fraction shifts tied or better',np.mean(placebo[1:]>=hits))
        for d in first:
            for i in idx[(idx<h.index.get_loc(d))&(idx>=h.index.get_loc(d)-5)]:
                print('check',k,'signal, peak, 20d hit',h.index[i].date(),d.date(),h.y.iloc[i])
        # Independent cooldown implementation
        emitted=[]
        for i,v in enumerate(f):
            if v and (not emitted or emitted[-1]<=i-20):
                emitted.append(i)
        assert np.array_equal(emitted,idx)
        raw=z.loc[f.loc[z.index]]
        for dt,y in b.y.items():
            n=s.index.get_loc(dt)
            assert y==int(s.iloc[n+1:n+21].min()<=.95*s.iloc[n])
        prec=hits/len(ix)
        stats[k]=np.r_[score(z,k)[:2],-prec]
        print(k,'Brier ECE bias',score(z,k).round(6),'complete-case',score(z[ok],k).round(6),
              'daily flags/hits',len(raw),int(raw.y.sum()),'alerts/hits/false',len(ix),hits,len(ix)-hits,
              'precision',round(prec,4),'first peaks',early,'mean forecast',round(b['p'+k].mean(),4))
    print('forecast pass',all((stats['skew']<stats[k]).all() for k in keys[:2]))
    modes=['hold','vix','rv','rvix','rskew']
    rows=[{k:measure(core['simulate'],z.iloc[j:],s,k,optional['hesap'] if optional else None)
           for k in modes} for j in range(20)]
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears orders / median end DD')
    for k in modes:
        print(k,rows[0][k].round(5).tolist(),np.median([r[k] for r in rows],axis=0)[[0,2]])
    assert rows[0]['rvix'][0]==1887.65 and rows[0]['hold'][0]==1986.41
    for k in modes[:-1]:
        diff=np.array([r['rskew']-r[k] for r in rows])
        print('vs',k,'end DD joint',sum(diff[:,0]>0),sum(diff[:,2]>0),
              sum((diff[:,0]>0)&(diff[:,2]>0)))
    if optional: print('100 ledger checks passed')
if __name__=='__main__': main()

# Log 26 Dec. 08644a4f state failed both gates, Claude dfaea28 replicated.
# New 1 candidate failed both forecast and trade gates. Hits/alerts in
# key order 11/51 11/33 12/53 11/50 11/52 12/47. SKEW flagged just one
# first peak of 13 (25 Jan 2018), matched by 72.86% of shifted calendars.
# Brier/ECE .126269/.028198 vs VIX .126159/.021384 and RV .126011/.050508.
# 55 lagged missing. Excluding them at scoring also fails Brier vs both.
# Independent of alert cooldown, rebalance by rank every 20 sessions:
# first grid end/DD SKEW 1463.75/-33.92%, VIX 1887.65/-19.47%, passive
# 1986.41/-33.72%. Joint 9/20 vs dynamic VIX. 100 ledger matches.
# Adjusted close proxy, no historical spreads/vintages. Next close, 6dp,
# $1.50+10bp/order, no interest. Next: measure how much risk remains
# after the first executable close compared with the signal-close label.
