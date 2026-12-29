"""#21 after 64a064c. Reused history, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21ar.py yahoo.csv [trusted Claude yavas_kural_kontrol.py per risk21aq]
Conditional volatility targeting doi:10.1080/0015198X.2020.1790853
motivates conditioning only. Hypothesis: stronger initial RV relative
to prior alarm onsets warrants earlier protection at constant planned
exposure. Use complementary 10+10 targets. Require higher end and
Sharpe0 and no deeper DD vs frozen fixed, worst single skipped alarm
above hold, jointly >=15/20 starts both funds. Midpoint rebalance
control descriptive. Next adjusted close proxy, $500, 6dp, zero yield,
$1.50+10bp/order. No trading. Skips are diagnostics only.
"""
import contextlib
import hashlib
import io
import runpy
import sys
import numpy as np
import pandas as pd
from risk21ap import first_only, omit, signals, stats, test
from risk21y import ledger


def plan(flags,rv,history):
    h=first_only(flags)
    w=np.ones(len(h))
    reb=np.zeros(len(h),bool)
    past=list(history)
    for i,_ in omit(h):
        x=rv[i]
        a=(sum(v>x for v in past)+.5*sum(v==x for v in past)+.5)/(len(past)+1)
        past.append(x)
        w[i:i+10]=a
        w[i+10:i+20]=1-a
        if i+10<len(w):
            reb[i+10]=True
        if i+20<=len(w)-2:
            assert abs(w[i:i+20].sum()-10)<1e-10
    return h,w,reb


from decimal import Decimal as D, ROUND_DOWN, ROUND_UP
repairs=[]
matches=[]

def book(p,target,paid=True):
    assert np.isfinite(p).all() and (p>0).all()
    cash,q=D(500),D(0)
    fixed,rate=(D('1.50'),D('.001')) if paid else (D(0),D(0))
    n=0
    nav=np.full(len(p),500.)
    fees=D(0)
    exposure=[]
    for i in range(1,len(p)):
        price=D(str(p[i]))
        t=0 if i==len(p)-1 else target[i-1]
        if np.isfinite(t):
            w=D(str(t))
            assert 0<=w<=1
            equity=cash+q*price
            side=1 if w*(equity-fixed)>=q*price else -1
            newq=w*(equity-fixed+side*rate*q*price)/(price*(1+side*w*rate))
            delta=(newq-q).quantize(D('.000001'),rounding=ROUND_DOWN)
            amount=round(delta*price,2)
            fee=round(fixed+abs(amount)*rate,2)
            if amount>0 and amount+fee>cash:
                # Independent rounding of fee and gross may overspend a cent.
                assert amount+fee-cash<=D('.01')
                delta-= (D('.01')/price).quantize(D('.000001'),rounding=ROUND_UP)
                amount=round(delta*price,2)
                fee=round(fixed+abs(amount)*rate,2)
                repairs.append(i)
            if abs(amount)>fee:
                cash-=amount+fee
                q+=delta
                fees+=fee
                n+=1
                assert cash>=0 and q>=0
        nav[i]=float(cash)+float(q)*p[i]
        if i<len(p)-1:
            exposure.append(float(q)*p[i]/nav[i])
    assert q==0
    return nav,n,float(fees),100*np.mean(exposure)

def replay(p,w,reb):
    return book(p,np.where(np.r_[True,np.diff(w)!=0]|reb,w,np.nan))


def main(file,mirror):
    test()
    with open(file,'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    d=pd.read_csv(file,index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).loc['2011':'2025'].round(6)
    flags=signals(d)[0].rv
    rv=d.SPY.pct_change().rolling(20).std()
    pre=flags.loc[:'2015']
    # Pad only for onset detection on the final two pre-period dates.
    init=[rv[pre.index[i]] for i,_ in omit(first_only(np.r_[pre.values,False,False]))]
    flags=flags.loc['2016':]
    assert len(flags)==2514 and d.index.is_unique and init
    for sym in ['RSP','IWM']:
        rows={k:[] for k in ['hold','fixed','mid','rank','stress']}
        for j in range(20):
            b=flags.index[j:]
            p=d[sym].loc[b].values
            f=flags.iloc[j:].values
            r=rv.loc[b].values
            h,w,reb=plan(f,r,init)
            np.testing.assert_array_equal(w[:1498],plan(f[:1500],r[:1500],init)[1][:1498])
            no=np.zeros(len(w),bool)
            fixed=1-.5*h
            if j==0:
                i=b.get_loc('2020-02-21')
                print('history',len(init),'Feb21',w[i],w[i+10])
            for k,u,z in [('hold',np.ones_like(w),no),('fixed',fixed,no),
                          ('mid',fixed,reb),('rank',w,reb)]:
                before=len(repairs)
                nav,n,c,a=replay(p,u,z)
                if mirror and before==len(repairs):
                    cash,orders=mirror(p[1:],u[:-2],z[:-2])
                    matches.append(k)
                    assert float(cash)==nav[-1] and orders==n
                if k=='fixed':
                    np.testing.assert_array_equal(nav,ledger(p,h)[0])
                rows[k].append(stats(nav,b)+[n,c,a])
            trials=[]
            for i,_ in omit(h):
                u,z=w.copy(),reb.copy()
                u[i:i+20]=1
                z[i:i+20]=False
                alt=replay(p,u,z)
                np.testing.assert_array_equal(nav[:i+1],alt[0][:i+1])
                trials.append(alt)
            v,m,fee,avg=min(trials,key=lambda t:t[0][-1])
            rows['stress'].append(stats(v,b)+[m,fee,avg])
        print(sym,'end CAGR DD dollarDD Sharpe0 losses orders fees exposure')
        for k,r in rows.items():
            rows[k]=np.array(r)
            print(k,np.median(r,axis=0).round(4).tolist())
        for ref in ['fixed','mid']:
            gap=rows['rank']-rows[ref]
            wins=np.c_[gap[:,0]>0,gap[:,4]>0,gap[:,2]>=0,rows['stress'][:,0]>rows['hold'][:,0]]
            print(ref,'end sharpe DD stress joint',wins.sum(0),wins.all(1).sum())


if __name__=='__main__':
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()):
            mirror=runpy.run_path(sys.argv[2])['hesap500_genel']
    main(sys.argv[1],mirror)
    print('cent repairs',len(repairs),'mirror matches',len(matches))

def test_cent():
    # 16.51 cash, rounded gross 15.00 plus 1.52 exceeds available.
    w=np.array([481.51/(498.5-.48151),1,1,1])
    before=len(repairs)
    nav,n,c,_=book(np.ones(4),w)
    assert repairs[before:]==[2] and n==3 and c==5.49 and nav[-1]==494.51

# 29 Dec 2026. #49 failed both, confirmed by Claude 425e4668.
# #50 one additional failed hypothesis, 0/20 joint each. Initial 7 onsets.
# RSP/IWM end 1946.655/1787.61 vs fixed 1844.175/1723.91, CAGR
# 14.64/13.64%, DD -22.10/-31.54 vs -21.91/-31.12. End wins 20/19,
# Sharpe wins 20/17, stress vs hold 1/12. Actual exposure within 0.04pp
# on medians. 8 cent guards, 159/160 normal paths compared with Claude
# (one guarded path excluded). risk21ag Brier/ECE rerun identical to #49,
# 3 previous Brier failures, no new probability models. Dependent starts.
# Next: separate generic late protection from rank information via
# cyclic reassignment of paired targets, diagnostic only.
if __name__=='__main__':
    test_cent()
