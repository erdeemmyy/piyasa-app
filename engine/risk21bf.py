"""#64 after b9c03fd9. Reused SPY, not a new holdout. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bf.py yahoo.csv
Kitagawa doi:10.1080/01621459.1955.10501299. Fixed VIX bands cut
at 15,20,25. Within-band change must account for >=half of the
positive 2019-21 to 2022-25 frequency gap and stay positive deleting
signals through outcomes touching 2022. Descriptive only, no refit
on deletions. Require all bands present. Secondary candidate: allow
nonlinear base risk by estimating each bin independently with add-one
smoothing. Require lower Brier and ECE10 than VIX and RV in both eras.
Same #58 annual purge, t+2..21 <=95% t+1. Separate #63 account rule:
p>=20% triggers half for 20 sessions, next adjusted close proxy, $500,
6dp, $1.50+10bp/order, zero cash interest. Starts overlap.
"""
import numpy as np
import pandas as pd
import sys
from risk21be import account,forecast,score

def split(a,b):
    def group(x):
        g=x.groupby('band').y.agg(['size','mean']).reindex(range(4))
        assert g.notna().all().all()
        return g['size'].values/len(x),g['mean'].values
    u,p=group(a)
    v,q=group(b)
    within=(u+v)@(q-p)/2
    mix=(v-u)@(q+p)/2
    gap=b.y.mean()-a.y.mean()
    assert abs(gap-mix-within)<1e-12
    print(len(a),len(b),'gap mix within pp',np.round(np.array([gap,mix,within])*100,5))
    print('rates %',np.round(100*p,3),np.round(100*q,3))
    return gap,within

def predict(x,yr):
    te=x[x.index.year==yr]
    tr=x[x.end<te.index[0]]
    assert tr.end.max()<te.index[0]
    g=tr.groupby('band').y.agg(['sum','size'])
    return te.band.map((g['sum']+1)/(g['size']+2))

def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    z,keys=forecast(d)
    s=d.SPY
    x=pd.DataFrame(dict(end=s.index.to_series().shift(-21),
        y=(s.rolling(20).min().shift(-21)<=.95*s.shift(-1)).astype(int),
        band=np.digitize(d['^VIX'],[15,20,25]))).loc['2008-05-08':]
    assert d['^VIX'].loc['2008-05-08':'2025'].notna().all()
    z=z.loc['2019':].join(x[['end','band']])
    assert z.y.equals(x.loc[z.index,'y'])
    z['pbin']=pd.concat([predict(x,k) for k in range(2019,2026)])
    assert z.pbin.between(0,1).all()
    changed=x.copy()
    late=x.end>='2022'
    changed.loc[late,'y']=1-x.loc[late,'y']
    pd.testing.assert_series_equal(predict(x,2022),predict(changed,2022))
    a,b=z.loc[:'2021'],z.loc['2022':]
    gap,w=split(a,b)
    _,wo=split(a[a.end<'2022'],b.loc['2023':])
    print('persistent',gap>0 and w>=gap/2 and wo>0)
    for yr in range(2019,2026):
        keep=(z.end.dt.year<yr)|(z.index.year>yr)
        print('omit',yr)
        split(a[keep.loc[a.index]],b[keep.loc[b.index]])
    # Post hoc phase sensitivity. Subsample before removing 2022.
    for omit in (False,True):
        vals=[]
        for j in range(20):
            h=z.iloc[j::20]
            assert (h.end.iloc[:-1].values<=d.index[d.index.get_indexer(h.index[1:])+1].values).all()
            if omit:
                h=h[(h.end<'2022')|(h.index>='2023')]
            left,right=h.loc[:'2021'],h.loc['2022':]
            groups=[g.groupby('band').y.agg(['mean','size']).reindex(range(4)) for g in (left,right)]
            u,v=groups
            if u.isna().any().any() or v.isna().any().any():
                continue
            weights=(u['size']/len(left)+v['size']/len(right))/2
            vals.append(100*weights.dot(v['mean']-u['mean']))
        print('phase omit2022',omit,'valid',len(vals),'positive',sum(x>0 for x in vals),
              'range',min(vals),max(vals))
    results={}
    for k in keys+['bin']:
        results[k]=np.array([score(h,k)[:2] for h in (a,b,z)])
        print(k,results[k].round(6).tolist(),account(z,z['p'+k].values).tolist())
    print('bin pass',all((results['bin'][:2]<results[k][:2]).all() for k in ('vix','rv')))
    print('hold',account(z,np.zeros(len(z))))
if __name__=='__main__':
    main()

# 30 Dec log. #63 Claude 11f02ef7 rerun confirms 0/5. #64 diagnostic
# passes: gap +8.91105 pp = mix -1.03952 + within 9.95057. Excluding
# 2022 and overlapping origins: +0.70826 = -1.27171 +1.97996.
# Post hoc disjoint phases positive 19/20 then 11/17 (3 missing bands).
# One new failed candidate: bin Brier/ECE .137836/.044285 vs VIX
# .136564/.024844, RV .137510/.044594. End bin/VIX/RV/hold
# 806.095/862.49/1058.245/1438.77. Next: separate first breach
# from repeated hits within one persistent bear market.
