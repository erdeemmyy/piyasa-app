"""#21 after de159e02. Reused SPY 2016-25. Run alongside risk21ag.py
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21aj.py yahoo.csv
Recovery concept arxiv.org/abs/1506.08408. Custom retrospective diagnostic.
RV may cushion multiple large declines but miss rebounds while volatility
is elevated. Drop deepest completed >=10% SPY drawdown, require positive
median paired return advantage vs hold in strict majority of remaining
episodes at trough and separately at recovery. Both required for joint
claim on same majority. No episode information used to trade. No tuning.
"""
import numpy as np
import pandas as pd
import sys
from risk21ai import signals,book,schedule,path

def episodes(s,first,last):
    highs=np.flatnonzero(s.eq(s.cummax()))
    out=[]
    for i,j in zip(highs,highs[1:]):
        if s.index[i]<first or s.index[j]>last or j==i+1:
            continue
        b=i+np.argmin(s.values[i:j])
        if s.iloc[b]<=.9*s.iloc[i]:
            assert i<b<j and s.iloc[j]>=s.iloc[i]>s.iloc[i+1:j].max()
            out.append((s.index[i],s.index[b],s.index[j]))
    return out

def main():
    toy=pd.Series([100,100,90,94,100,80])
    assert episodes(toy,0,5)==[(1,2,4)]
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    assert d.index.is_unique and (d.SPY>0).all()
    f=signals(d)[0].loc['2016':'2025']
    s=d.SPY.loc[f.index]
    events=episodes(d.SPY,f.index[20],f.index[-1])
    ix=np.array([[s.index.get_loc(day) for day in row] for row in events])
    assert len(ix)>=3 and np.all(ix[1:,0]>=ix[:-1,2])
    deepest=np.argmin(s.values[ix[:,1]]/s.values[ix[:,0]])
    print('peak trough recovery',events,'deepest index',deepest)
    panels={}
    for k in ['hold','rv','vix']:
        rows=[]
        for j in range(20):
            p=s.values[j:]
            flags=np.zeros(len(p),bool) if k=='hold' else f[k].values[j:]
            half=schedule(flags,True)[0]
            target=np.where(np.r_[True,half[1:]!=half[:-1]],1-.5*half,np.nan)
            nav=book(p,target)[0]
            np.testing.assert_array_equal(nav,path(p,half,True)[0])
            a,b,c=nav[ix-j].T
            legs=np.stack([b/a,c/b,c/a],axis=1)
            np.testing.assert_allclose(legs[:,0]*legs[:,1],legs[:,2])
            rows.append(100*(legs-1))
        panels[k]=np.stack(rows)
        print(k,'down rebound cycle pp',np.median(panels[k],0).round(4))
    for k in ['rv','vix']:
        gap=panels[k]-panels['hold']
        med=np.median(gap,0)
        print(k,'paired pp',med.round(4))
        keep=np.delete(med,deepest,axis=0)
        print('excluding deepest n, trough wins, cycle wins, both',len(keep),
              (keep[:,0]>0).sum(),(keep[:,2]>0).sum(),(keep[:,[0,2]]>0).all(1).sum())
        print('whole-cycle wins by start', (gap[:,:,2]>0).sum(0))
if __name__=='__main__':
    main()

# 28 Dec 2026 log. Reproduced de159e02 (slow failed 0/20), checked
# Claude 36d6a01f wording and numbers. Slower response not isolated.
# 5 complete historical episodes, 20 dependent starts. Excluding 2020
# RV cushions 4/4 vs hold but leads at recovery only 2/4. One joint
# hypothesis failed. VIX descriptive 4/4 and 2/4. Recovery lag matters
# in 2025 (RV cycle -1.699 vs hold +.423%). No signal tuning.
# Same 500 USD, fractional adjusted close proxy, next close, no yield,
# $1.50+10bp. RV net 1862.37, VIX 1292.155, passive 2101.285.
# No new probabilities. Three additions still miss VIX Brier.
# Next: compare downside protection to a static cash buffer fixed
# before 2016, to separate exposure reduction from timing.
