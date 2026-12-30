"""#63 after 3cb63a64. Reused SPY. Simulation, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21be.py yahoo.csv
Kull et al proceedings.mlr.press/v54/kull17a.html. Asymmetric errors
at low/high risk may benefit from separate log slopes. Our variant
uses nonnegative slopes and L2, C=1, annual purged recalibration.
#58 label: t+2..21 close <=95% of t+1. Seed 2016-18. Require lower
Brier AND ECE10 than raw and #21h-style logit in 2019-21 AND 2022-25.
Addons also need both scores better than beta VIX and RV in both.
Separate descriptive rule: p>=.20 starts 20 half sessions, next
adjusted close proxy. $500, 6dp, $1.50+10bp, cash 0. No new holdout.
"""
import numpy as np
import pandas as pd
import sys
from scipy.optimize import minimize
from scipy.special import expit,logit
from sklearn.linear_model import LogisticRegression
from risk21az import forecast,score,schedule
from risk21bd import ledger

def design(p):
    return np.column_stack([np.ones(len(p)),np.log(p),-np.log1p(-p)])

def calibrate(z,k,yr):
    te=z[z.index.year==yr]
    tr=z[z.end<te.index[0]]
    assert tr.end.max()<te.index[0] and len(tr)>600
    p=tr['p'+k].values
    q=te['p'+k].values
    y=tr.y.values
    m=LogisticRegression(C=1,tol=1e-10,max_iter=500).fit(logit(p[:,None]),y)
    x=design(p)
    def loss(w):
        a=x@w
        penalty=w.copy()
        penalty[0]=0
        return np.sum(np.logaddexp(0,a)-y*a)+penalty@penalty/2,x.T@(expit(a)-y)+penalty
    fit=minimize(loss,[0,1,1],jac=True,bounds=[(None,None),(0,None),(0,None)],
                 method='L-BFGS-B',options={'ftol':1e-14,'gtol':1e-8})
    assert fit.success
    b=expit(design(q)@fit.x)
    assert np.all(np.diff(b[np.argsort(q)])>=-1e-12)
    return np.column_stack([q,m.predict_proba(logit(q[:,None]))[:,1],b])

def account(z,p):
    rows=[]
    for j in range(20):
        b=z.iloc[j:]
        st=schedule(p[j:]>=.2,True)[0]
        nav,n,fees=ledger(b.price.values,st)
        r=np.diff(nav)/nav[:-1]
        annual=pd.Series(1+r,index=b.index[1:]).groupby(b.index[1:].year).prod()-1
        assert np.isclose((annual+1).prod(),nav[-1]/500)
        rows.append([nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
                     100*min(nav/np.maximum.accumulate(nav)-1),np.sqrt(252)*r.mean()/r.std(ddof=1),
                     sum(annual<0),100*annual.min(),n,fees])
    return np.round(np.median(rows,axis=0),4)

def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    z,keys=forecast(d)
    z['end']=d.index.to_series().shift(-21)
    out=z.loc['2019':].copy()
    print(len(out),out.y.sum(),'end CAGR DD Sharpe0 lossYears worstYear orders fees')
    print('hold',account(out,np.zeros(len(out))))
    results={}
    for k in keys:
        v=np.vstack([calibrate(z,k,y) for y in range(2019,2026)])
        changed=z.copy()
        mask=changed.end>=out.loc['2022'].index[0]
        changed.loc[mask,'y']=1-changed.loc[mask,'y']
        np.testing.assert_array_equal(calibrate(changed,k,2022),v[out.index.year==2022])
        out[['praw','plogit','pbeta']]=v
        names=['raw','logit','beta']
        a=np.array([[score(s,n)[:2] for n in names] for s in
                    [out.loc[:'2021'],out.loc['2022':],out]])
        results[k]=a
        if k=='vix':
            for sub in (out.loc[:'2021'],out.loc['2022':],out):
                print('observed raw logit beta',sub[['y','praw','plogit','pbeta']].mean().round(6).tolist())
        print(k,'raw/logit/beta split1 split2 pooled',a.round(6).tolist())
        for n in names:
            print(n,account(out,out['p'+n].values))
    for k,a in results.items():
        own=(a[:2,2:3]<a[:2,:2]).all()
        both=all((a[:2,2]<results[t][:2,2]).all() for t in keys[:2])
        print(k,'own',own,'beats both',both)
if __name__=='__main__':
    main()

# 30 Dec log. #62 timing failed 0/20 both, Claude 911c3fe1 tests 3/3.
# #63 one failed recipe, 0/5 models pass. All five Brier gains vs raw
# reverse after 2021. VIX raw mean error +8.34 then -3.67 pp, beta
# +1.76 then -5.51. Pooled Brier raw/logit/beta .136564/.138685/.139897.
# $500 hold/raw/logit/beta 1438.77/862.49/1194.545/1216.64.
# Next: separate covariate mix from conditional frequency shift using
# frozen risk bins and common support. No independent holdout.
