"""#21 after a7708836. Reused history, simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21av.py yahoo.csv
Barber & Odean doi:10.1111/0022-1082.00226 motivate gross/net separation.
Costs explain most annual underperformance only if strictly more than
half the years with negative median paired rank-minus-hold net end
turn strictly positive gross in BOTH ETFs. Ties excluded. Factorial
fee scenarios re-size all orders, no tuning. Commissions $1.50 and
spread/slippage proxy 10bp each side. Same cost for hold and fixed.
2016-25 first 20 signals each year, next adjusted close proxy, 230
sessions inclusive, fresh $500, cash yield 0. No new probability fit.
"""
from decimal import Decimal as D, ROUND_DOWN, ROUND_UP
import sys
import hashlib
import numpy as np
import pandas as pd
from risk21ar import plan, signals, replay, stats, book, test_cent


def run(p,w,z,f,r):
    cash,q=D(500),D(0)
    nav=np.full(len(p),500.)
    n=0
    for i in range(1,len(p)):
        price=D(str(p[i]))
        last=i==len(p)-1
        if last or i==1 or z[i-1] or w[i-1]!=w[i-2]:
            t=D(0) if last else D(str(w[i-1]))
            gap=t*(cash+q*price-f)-q*price
            u=(gap/(price*(1+t*r.copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
            for attempt in range(2):
                value=round(u*price,2)
                fee=round(f+r*abs(value),2)
                if value+fee<=cash or u<=0:
                    break
                assert attempt==0 and value+fee-cash<=D('.01')
                u-=(D('.01')/price).quantize(D('.000001'),rounding=ROUND_UP)
            if abs(value)>fee:
                cash-=value+fee
                q+=u
                n+=1
                assert cash>=0 and q>=0
        nav[i]=float(cash)+float(q)*p[i]
    assert q==0
    return nav,n


def main(file):
    test_cent()
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv
    rv=d.SPY.pct_change().rolling(20).std().loc[flags.index].values
    h,w,z=plan(flags.values,rv,[])
    no=np.zeros(231,bool)
    for sym in ['RSP','IWM']:
        rows={k:[] for k in ['hold','fixed','rank']}
        for year in range(2016,2026):
            for i in np.flatnonzero(flags.index.year==year)[:20]:
                s=slice(i,i+231)
                b=flags.index[s]
                assert len(b)==231 and b[-1].year==year
                p=d[sym].loc[b].values
                for k,u,m in [('hold',np.ones(231),no),('fixed',1-.5*h[s],no),('rank',w[s],z[s])]:
                    paths=[run(p,u,m,D(f),D(r)) for f in ['0','1.50'] for r in ['0','.001']]
                    target=np.where(np.r_[True,np.diff(u)!=0]|m,u,np.nan)
                    for idx,ref in [(0,book(p,target,False)),(3,replay(p,u,m))]:
                        np.testing.assert_array_equal(paths[idx][0],ref[0])
                        assert paths[idx][1]==ref[1]
                    rows[k].append([v[-1] for v,n in paths]+stats(paths[-1][0],b)[1:])
        print(sym,'gross spread commission net CAGR DD dollarDD Sharpe0 losses')
        for k,r in rows.items():
            a=rows[k]=np.array(r)
            print(k,np.median(a,axis=0).round(4),'loss count',sum(a[:,3]<500),
                  'worst end and DD',a[:,3].min(),a[:,5].min())
        x=np.round(rows['rank'][:,:4]-rows['hold'][:,:4],2)
        # Average marginal effect over both possible orders of applying costs.
        commission=(x[:,0]-x[:,2]+x[:,1]-x[:,3])/2
        spread=(x[:,0]-x[:,1]+x[:,2]-x[:,3])/2
        np.testing.assert_allclose(x[:,0]-commission-spread,x[:,3],atol=1e-10)
        yr=np.round(np.median(x.reshape(10,20,4),axis=1),3)
        print(yr)
        bad=yr[:,3]<0
        print('net losses vs hold, yearly flips, wins per scenario',bad.sum(),
              (bad & (yr[:,0]>0)).sum(),(yr>0).sum(0))
        print('paired mean gross, commission drag, spread drag, net',
              np.mean(np.c_[x[:,0],commission,spread,x[:,3]],axis=0))
        print('start losses, flips',sum(x[:,3]<0),sum((x[:,3]<0)&(x[:,0]>0)))


if __name__=='__main__':
    main(sys.argv[1])

# 29 Dec 2026 log. Claude fba5c4e0 #53 rerun matched 1/2 joint years.
# #54 one failed hypothesis. Gross/spread only/commission only/net
# winning years 6/6/3/2 RSP and 7/7/4/4 IWM. Strict annual reversals
# 3/6 and 1/3, overlapping account reversals 77/126 and 28/74.
# Mean incremental commission/spread drag $6.83/1.21 and $7.01/1.21.
# 4800 terminal cash/order matches with Claude hesap500_genel using
# H.SAB=f and H.ORAN=r for each scenario. Reused, 2020 skews means.
# risk21ag Brier/ECE unchanged VIX .126406/.02639 RV .126472/.03842
# term .127142/.03228 credit .126514/.02766 breadth .126675/.02385.
# Three previous Brier failures. Next: isolate cash drag vs timing
# in gross log excess via realized weights, with 2020 reported apart.
