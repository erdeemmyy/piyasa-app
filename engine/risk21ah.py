"""#21 after 5be0425a, reuse 2016-25. Run risk21ag.py then
python engine/risk21ah.py yahoo.csv with same frozen input.
Hoffstein et al SSRN 3319045 motivates date sensitivity. Here only
measurement boundaries move, no trades move. Fixed gross exposures.
H1 RV absolute median within-year timing remains negative for every
fiscal start month. H2 RV minus VIX stays positive after worst deletion
on >=15/20 starts in each month. Keep edge blocks. Secondary diagnostics
drop edge blocks or use all 252 session offsets. No independent trials.
"""
import numpy as np
import pandas as pd
import sys
from risk21ag import path, schedule, attribution

def split(w,r,g):
    _,ix=np.unique(g,return_inverse=True)
    n=np.bincount(ix)
    avg=np.bincount(ix,weights=w)/n
    a=np.bincount(ix,weights=(w-avg[ix])*r)
    between=np.dot(avg-w.mean(),np.bincount(ix,weights=r))
    assert np.isclose(a.sum()+between,np.dot(w-w.mean(),r))
    return a,n

def compare(w,v,r,g):
    a,n=split(w,r,g)
    b,_=split(v,r,g)
    delta=a-b
    loo=25200*(delta.sum()-delta)/(n.sum()-n)
    return [25200*a.sum()/n.sum(),25200*b.sum()/n.sum(),
            25200*delta.sum()/n.sum(),loo.min(),
            25200*a[1:-1].sum()/n[1:-1].sum()],loo

def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    s=d.SPY
    raw=pd.DataFrame(dict(rv=np.log(s.pct_change().rolling(20).std()),vix=np.log(d['^VIX'])))
    flags=(raw>=raw.shift().rolling(252).quantile(.8)).loc['2016':'2025']
    assert len(flags)==2514 and flags.index.is_unique
    months,offsets,jan,ends=[],[],[],[]
    for j in range(20):
        f=flags.iloc[j:]
        p=s.loc[f.index].to_numpy()
        t=f.index[2:]
        r=np.diff(p[1:])/p[1:-1]
        weights=[]
        values=[]
        for k in ['rv','vix']:
            state=schedule(f[k].to_numpy(),True)[0]
            net,_=path(p,state,True)
            gross,w=path(p,state,False)
            weights.append(w)
            values.extend([net[-1],gross[-1]])
        ends.append(values)
        w,v=weights
        row=[]
        for m in range(1,13):
            g=t.year.to_numpy()-(t.month.to_numpy()<m)
            assert np.array_equal(g,(12*t.year.to_numpy()+t.month.to_numpy()-m)//12)
            result,loo=compare(w,v,r,g)
            if m==1:
                a,n=attribution(w-v,r,g)
                np.testing.assert_allclose(loo,25200*(a.sum()-a)/(n.sum()-n))
                jan.append(loo)
            row.append(result)
        months.append(row)
        offsets.append([compare(w,v,r,(np.arange(len(r))+i)//252)[0] for i in range(252)])
    np.testing.assert_allclose(np.median(ends,axis=0),[1862.37,1991.25,1292.155,1536.45],atol=.0001,rtol=0)
    jan=np.array(jan)
    assert jan.shape==(20,10)
    print('Jan all, minima, excluded years',jan.min(),jan.max(),jan.min(1).min(),jan.min(1).max(),np.unique(2016+jan.argmin(1),return_counts=True))
    for label,x in [('months',months),('offsets',offsets)]:
        x=np.array(x)
        mid=np.median(x,axis=0)
        wins=(x[:,:,3]>0).sum(axis=0)
        print(label,'RV VIX paired worstDeletion RVinterior wins')
        if label=='months':
            print(np.c_[mid,wins].round(5))
        print('min/max medians',mid.min(0),mid.max(0))
        print('negative RV, positive worst gap >=15 starts, min wins',
              (mid[:,0]<0).sum(),(wins>=15).sum(),wins.min())
if __name__=='__main__':
    main()

# 28 Dec 2026 log. Claude b23fb3db rerun and independently matched.
# Jan 200 deletions 0.8484..1.9368, 20 minima 0.8484..1.0230,
# minimizing deletion 2016 x12, 2018 x8. Previous 5be0425a replicated.
# 1/2 hypotheses failed. H1 negative only Jan (-.3545 pp), April
# +.4305. Interior blocks all positive. 40/252 negative on session grid.
# H2 passes every month 20/20 and all session offsets 20/20. Annual
# pp are gross attribution, not portfolio return or significance.
# Same orders, 500 USD net RV/VIX/hold 1862.37/1292.155/2101.285.
# No change to probability tests, 3/3 additions still miss VIX Brier.
# Next: use a causal trailing exposure benchmark to avoid ex post year means.
