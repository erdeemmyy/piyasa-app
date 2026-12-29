"""#21 after e75730bb. Reused data. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21aw.py yahoo.csv
NBER w9049 motivates separating average exposure and timing.
Custom gross log attribution, mean realized weights ex post only.
Rank timing vs hold must have positive within-year median in >=6/9
years excluding 2020 for BOTH ETFs. Zero ties fail. Covariance check
and fixed sizing descriptive. Frozen #53 cohorts (20 overlapping
starts x 230 sessions per year), next adjusted close proxy, 6dp,
$500, zero cash yield, $1.50+10bp/order. No new probability model.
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
    weights=[]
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
        if not last:
            weights.append(float(q)*p[i]/nav[i])
    assert q==0
    return nav,n,np.array(weights)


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
        effects={k:[] for k in ['fixed','rank']}
        for year in range(2016,2026):
            for i in np.flatnonzero(flags.index.year==year)[:20]:
                s=slice(i,i+231)
                b=flags.index[s]
                assert len(b)==231 and b[-1].year==year
                p=d[sym].loc[b].values
                r=p[2:]/p[1:-1]-1
                for k,u,m in [('hold',np.ones(231),no),('fixed',1-.5*h[s],no),('rank',w[s],z[s])]:
                    gross,n,a=run(p,u,m,D(0),D(0))
                    target=np.where(np.r_[True,np.diff(u)!=0]|m,u,np.nan)
                    ref,count,_,weight=book(p,target,False)
                    np.testing.assert_array_equal(ref,gross)
                    assert n==count and abs(a.mean()*100-weight)<1e-9
                    net,_,_,_=replay(p,u,m)
                    rows[k].append(stats(net,b))
                    # The next return is earned by the post-order position.
                    actual=np.log1p(a*r).sum()
                    constant=np.log1p(a.mean()*r).sum()
                    cov=np.dot(a-a.mean(),r)
                    assert abs(cov-len(a)*np.cov(a,r,ddof=0)[0,1])<1e-12
                    g=np.log(gross[-1]/500)
                    paid=np.log(net[-1]/500)
                    parts=np.array([constant,actual-constant,g-actual,paid-g,paid,cov])
                    if k=='hold':
                        base=parts
                        passive=net[-1]
                    else:
                        x=parts-base
                        assert abs(x[:4].sum()-np.log(net[-1]/passive))<1e-12
                        effects[k].append(100*x)
        print(sym,'end CAGR DD dollarDD Sharpe losses, loss rate, worst end/DD')
        for k,r in rows.items():
            a=np.array(r)
            print(k,np.median(a,axis=0).round(4),np.mean(a[:,0]<500),a[:,0].min(),a[:,2].min())
            sub=a[np.repeat(np.arange(10)!=4,20)]
            print("ex2020",k,np.median(sub,axis=0).round(4),sum(sub[:,0]<500),sub[:,0].min(),sub[:,2].min())
        for k,r in effects.items():
            x=np.array(r).reshape(10,20,6)
            yr=np.median(x,axis=1)
            other=np.arange(10)!=4
            print(k,'log x100 exposure timing rounding costs net simple covariance')
            print(yr.round(4))
            print('non2020 wins',(yr[other]>1e-10).sum(0),'means',x[other].mean((0,1)).round(5))
            print('2020 means',x[4].mean(0).round(5))


if __name__=='__main__':
    main(sys.argv[1])

# 29 Dec 2026 log. Claude ad0d10fa rerun matched #54 (3/6 and 1/3).
# #55 diagnostic passed both (zero new failures, #50-54 five failed
# joint hypotheses). Outside 2020 rank timing positive 7/9 both,
# fixed 4/9 and 5/9. Mean rank log points exposure/timing/cost/net
# RSP -.220/.605/-1.357/-.973 IWM -.072/.947/-1.379/-.504.
# 2020 timing alone +28.469/+27.836. Median paired net wins outside
# 2020 only 1/9 and 3/9. Ex post constant weights include drift
# effects in timing, no inference of skill. Starts overlap.
# risk21ag repeated Brier/ECE VIX .126406/.02639 RV .126472/.03842
# term .127142/.03228 credit .126514/.02766 breadth .126675/.02385.
# Three prior Brier failures. Next: test whether skipping midpoint
# orders when expected fee exceeds prior realized benefit survives
# strict past-only training. Scarce alarms may preclude estimation.
