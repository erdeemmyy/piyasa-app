"""#21 trial 58 after 58512fbb. python engine/risk21az.py yahoo.csv
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Reused 2016-25. Lerch et al arxiv.org/abs/1512.09244 motivates
conditioning on information available at forecast time, retaining
non-events. Does term, credit or sector breadth anticipate fresh
risk before any trailing 5% breach? Require lower Brier and no
higher ECE10 than BOTH VIX and RV overall and on clear dates.
Descriptive stress: remove one connected group of overlapping
positive outcome windows at a time (scoring only, not selection).
Separate diagnostic: skip new half-state starts after breaches,
compare end and DD vs unrestricted and passive. Next adjusted close
proxy, $500, 6dp, $1.50+10bp/order, zero cash interest. No tuning.
"""
import numpy as np
import pandas as pd
import sys
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from risk21ag import schedule,path,score

def forecast(d):
    s=d.SPY
    sectors=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rv=np.log(s.pct_change().rolling(20).std()),
        term=np.log(d['^VIX']/d['^VIX3M']),credit=np.log(d.HYG/d.IEF).diff(20),
        breadth=(sectors>sectors.rolling(50).mean()).mean(axis=1))).loc['2008-05-08':]
    names=list(x)
    breach=s<=.95*s.shift().rolling(20).max()
    clear=breach.rolling(20).sum().eq(0)
    until=s.index.to_series().shift(-21)
    label=(s.shift(-21).rolling(20).min()<=.95*s.shift(-1)).astype(int)
    out=[]
    for yr in range(2016,2026):
        idx=x.index[x.index.year==yr]
        train=x.loc[until.loc[x.index]<idx[0]]
        assert until[train.index].max()<idx[0] and until[idx].notna().all()
        ref=x.loc[:idx[-1]].tail(len(idx)+252)
        z=pd.DataFrame(dict(y=label[idx],clear=clear[idx],price=s[idx]))
        for k in names:
            cols=[k] if k in names[:2] else ['vix',k]
            fit=make_pipeline(StandardScaler(),LogisticRegression()).fit(train[cols],label[train.index])
            p=pd.Series(fit.predict_proba(ref[cols])[:,1],index=ref.index)
            z['p'+k]=p[idx]
            z[k]=(p>=p.shift().rolling(252).quantile(.8))[idx]
        out.append(z)
    z=pd.concat(out)
    assert len(z)==2514 and z.y.sum()==374
    for t,row in enumerate(z.itertuples(),s.index.get_loc(z.index[0])):
        assert row.y==(min(s.values[t+2:t+22])<=.95*s.values[t+1])
        assert row.clear==all(s.values[i]>.95*max(s.values[i-20:i]) for i in range(t-19,t+1))
    return z,names

def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    z,names=forecast(d)
    pos=np.flatnonzero(z.y)
    groups=np.split(pos,np.flatnonzero(np.diff(pos)>=20)+1)
    print('clusters',len(groups),'largest',sorted(map(len,groups))[-5:])
    for sub in (z,z[z.clear],z[~z.clear]):
        print(len(sub),sub.y.sum())
        for k in names:
            print(k,score(sub,k).round(6))
    for k in names[1:]:
        gap=((z['p'+k]-z.y)**2-(z.pvix-z.y)**2).values
        drops=[(gap.sum()-gap[g].sum())/(len(z)-len(g)) for g in groups]
        print(k,'minus VIX range',min(drops),max(drops))
    years={}
    for k in names+['hold']:
        for restrict in ([False,True] if k!='hold' else [False]):
            rows=[]
            yearly=[]
            for j in range(20):
                b=z.iloc[j:]
                flag=b[k].values.copy() if k!='hold' else np.zeros(len(b),bool)
                if restrict:
                    flag &= b.clear.values
                nav,_=path(b.price.values,schedule(flag,True)[0],True)
                r=np.diff(nav)/nav[:-1]
                annual=pd.Series(r,index=b.index[1:]).add(1).groupby(b.index[1:].year).prod()
                yearly.append(annual.values)
                rows.append([nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
                    100*min(nav/np.maximum.accumulate(nav)-1),np.sqrt(252)*r.mean()/r.std(ddof=1),
                    (annual<1).sum(),100*(annual.min()-1)])
            years[k,restrict]=np.array(yearly)
            print(k,restrict,'end CAGR DD Sharpe0 losingYears worstYear',np.round(np.median(rows,axis=0),4))
    # Post hoc attribution, existing positions carried through 2020.
    for key in [("hold",False),("rv",False)]:
        rel=years["rv",True]/years[key]
        print(key,"annual relative %",np.round(100*(np.median(rel,axis=0)-1),2))
        print("ex 2020 relative %",100*(np.median(np.delete(rel,4,axis=1).prod(axis=1))-1))
if __name__=='__main__':
    main()

# Log 2026-12-29. #57 no-increase failed 0/9, Claude e5aff113
# reproduced locally, 2x1000 ledger matches. #58 three repeat failures
# (not three new independent hypotheses). 374 positives, 21 groups.
# Clear 191/1672. Brier VIX/RV/term/credit/breadth .102443/.100370/
# .102482/.102510/.102919. ECE10 .026698/.035482/.019309/.026590/.024969.
# RV clear-only alerts $2367.86 vs RV $1862.37 and hold $2101.285.
# Excluding 2020 growth factors leaves -1.88% relative to hold.
# Next: does the filter transfer to other funds outside 2020?
