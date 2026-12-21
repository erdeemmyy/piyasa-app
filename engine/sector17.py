"""#17 research only. python engine/sector17.py yahoo.csv [kucuk500.py]
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
Optional trusted Claude file from f4c196c:engine/kucuk_hesap/kucuk500.py.
Novy-Marx & Velikov NBER w20721. Buy top two, keep through rank four.
Hypothesis: mild rank erosion need not offset fixed costs. Primary 2010-25
continuous test requires fewer orders, higher CAGR and Sharpe0 vs original,
higher CAGR vs SPY and static nine. Additional turnover-only control.
Reused dates, no optimization. End-of-day adjusted prices proxy fills.
"""
import numpy as np
import pandas as pd
import sys,runpy
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
secs='XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()
def cents(x):
    return x.quantize(D('0.01'),rounding=ROUND_HALF_EVEN)
def rank(data):
    u=data[secs]
    # rank only through the previous close, including 126 completed returns
    return (u.shift(1)/u.shift(127)).loc['2010':'2025']
def rebalance(held,r,mode):
    if mode=='spy': return ['SPY']
    if mode=='nine': return secs
    if mode=='weak': return r[-2:]
    if mode in ('band','minimal'):
        keep=[x for x in held if x in r[:4 if mode=='band' else 2]]
        return (keep+[x for x in r if x not in keep])[:2]
    return r[:2]
def simulate(data,orders,mode,mirror=None,fixed=D('1.50'),rate=D('.001')):
    cash=D(500)
    pos={}
    fees=D(0)
    count=0
    nav=[]
    other=mirror(D(500)) if mirror else None
    def deal(x,amount=None):
        nonlocal cash,fees,count
        if amount is None:
            units=pos.pop(x)
            sign=-1
            if other: other.sat(x,units,px[x])
        else:
            units=(amount/px[x]).quantize(D('.000001'),rounding=ROUND_DOWN)
            sign=1
            if other: other.al(x,amount,px[x])
            pos[x]=units
        gross=cents(units*px[x])
        fee=cents(fixed+gross*rate)
        assert gross>fee and units>0
        fees+=fee
        count+=1
        cash-=sign*gross+fee
        assert cash>=0
        if other:
            assert (cash,pos,count,fees)==(other.nakit,other.adet,other.emir,other.ucret)
    for i,dt in enumerate(data.index):
        if dt in orders or i==len(data)-1:
            px={x:D(str(data.at[dt,x])) for x in data.columns}
            if other: other.gun=dt
            new=rebalance(list(pos),orders[dt],mode) if i<len(data)-1 else []
            # Legacy sells both on set changes. Paired control and band replace
            # only exits, without touching survivors or injecting more cash.
            if set(pos)!=set(new):
                for x in list(pos):
                    if x not in new or mode in ('legacy','weak'):
                        deal(x)
                need=sorted(set(new)-set(pos))
                if need:
                    budget=(cash/len(need)-fixed-D('.01'))/(1+rate)
                    for x in need:
                        deal(x,budget)
                assert set(pos)==set(new)
        nav.append(float(cash)+sum(float(q)*data.at[dt,x] for x,q in pos.items()))
    assert not pos and cash==cents(cash)
    return pd.Series(nav,index=data.index),count,float(fees)
def summary(v):
    year=v.groupby(v.index.year).last()
    yr=year/year.shift(fill_value=500)-1
    a=np.r_[500.,v]
    peak=np.maximum.accumulate(a)
    ret=np.diff(a)/a[:-1]
    return [a[-1],100*((a[-1]/500)**(365.25/(v.index[-1]-v.index[0]).days)-1),
            100*(a/peak-1).min(),(a-peak).min(),ret.mean()/ret.std(ddof=1)*252**.5,
            100*yr.min(),int((yr<0).sum())]
def old_convention(data,orders):
    # Reconcile #17's historical float convention only. Not a strategy.
    yearly=[]
    for _,g in data.groupby(data.index.year):
        held=[]
        cash=500.
        for dt in [d for d in orders if d in g.index]+[g.index[-1]]:
            new=sorted(orders[dt][:2]) if dt!=g.index[-1] else []
            if held==new:
                continue
            if held:
                cash=(qty*g.loc[dt,held]).sum()*.999-3
            if new:
                qty=(cash-3)/2/1.001/g.loc[dt,new]
            held=new
        yearly.append(cash)
    return np.median(yearly)

def main():
    raw=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True)[['SPY']+secs]
    assert raw.index.is_monotonic_increasing and raw.index.is_unique
    raw=raw.loc['2009':'2025'].dropna(subset=['SPY']).round(6)
    assert np.isfinite(raw.values).all() and (raw.values>0).all()
    score=rank(raw)
    data=raw.loc[score.index]
    assert len(data)==4024 and score.notna().all().all()
    turns=data.groupby(data.index.to_period('Q')).head(1).index
    assert len(turns)==64
    orders={dt:sorted(secs,key=lambda x:(-score.at[dt,x],x)) for dt in turns}
    for dt in turns:
        prior=raw.loc[:dt].iloc[:-1]
        np.testing.assert_allclose(score.loc[dt],(prior.iloc[-1]/prior.iloc[-127])[secs])
    assert rebalance(['B','D'],list('ABCDE'),'band')==['B','D']
    assert rebalance(['B','E'],list('ABCDE'),'band')==['B','A']
    mirror=runpy.run_path(sys.argv[2])['Hesap'] if len(sys.argv)>2 else None
    modes=['spy','nine','legacy','minimal','band','weak']
    results={}
    annual={}
    curves={}
    print('end CAGR DD dollarDD Sharpe0 worstYear negativeYears trades costs freeEnd')
    for m in modes:
        v,n,c=simulate(data,orders,m,mirror)
        gross=simulate(data,orders,m,None,D(0),D(0))[0]
        results[m]=summary(v)+[n,c,gross.iloc[-1]]
        curves[m]=v
        annual[m]=[simulate(g,orders,m)[0].iloc[-1] for _,g in data.groupby(data.index.year)]
        print(m,np.round(results[m],5))
    a=pd.DataFrame(annual,index=range(2010,2026))
    print('reset medians',a.median().to_dict(),'wins',a.gt(a.spy,axis=0).sum().to_dict())
    print('legacy reset',a.legacy.to_dict())
    print('band vs legacy annual reset wins',sum(a.band>a.legacy))
    print('year end',pd.DataFrame(curves).groupby(data.index.year).last().round(2).to_string())
    b,l=results['band'],results['legacy']
    historical=old_convention(data,orders)
    print('float convention legacy median',historical)
    assert round(historical,2)==540.86
    assert round(a.legacy.median(),2)==540.85
    assert b[7]==90 and l[7]==208
    print('net premium, gross premium, cost drag difference',
          b[0]-l[0],b[-1]-l[-1],(l[-1]-l[0])-(b[-1]-b[0]))
    print('diagnostic proportional only', {m:simulate(data,orders,m,None,D(0))[0].iloc[-1] for m in ['legacy','minimal','band']})
    print('pass',b[7]<l[7] and b[4]>l[4] and b[1]>max(results[m][1] for m in ('spy','nine','legacy')))
if __name__=='__main__': main()

# 2026-12-21 #17. 4626a16 re-entry failed on both models. Here 1 new
# hypothesis failed: 2738.12 vs 2238.60 original, 3250.16 nine, 3988.39 SPY.
# No-cost counterfactual 3274.10 vs 3585.03 original. Benefit is lower
# cost drag including compounding. Only 7/16 annual resets beat original.
# Fixed nine ETFs, no later entrants. Residual 1 cent per buy reserved
# against rounding. Zero idle interest. Weak and minimal are diagnostics.
# Old 532.21 is unreproduced and withdrawn. Historical float 540.86.
# Next: is cross-sector dispersion informative about future relative returns?
