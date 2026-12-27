"""#21 27 Dec 2026. Reuse 2016-25. Alongside 5119ab4c.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21aa.py yahoo.csv
Estrada https://blog.iese.edu/jestrada/files/2012/06/BSMTDow.pdf
Is RV timing broad? Require positive re-centered timing after removing
10 best AND 10 worst SPY returns together, and after EVERY contiguous
20-return deletion, on same >=15/20 starts. One-sided diagnostics only.
Fixed realized paths, no synthetic trades. Paired log wealth attribution
vs annual includes initial fee outside deleted intervals. Not a forecast.
next return, not a tradable benchmark. No tuning. Next adjusted close,
6dp SPY, no interest or borrowing, $1.50+10bp. Simulation only.
"""
from risk21y import schedule,ledger
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
import pandas as pd
from risk21l import score
import sys,contextlib,io,runpy
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def run(frame,s,mode,fixed):
    p=s.loc[frame.index].values
    years=frame.index.year.to_numpy()
    if mode in ('rv','vix','cal'):
        k='rv' if mode=='rv' else 'vix'
        half=schedule(frame['pR'+k].values,mode!='cal')[0]
        target=1-.5*half
        ix=np.flatnonzero(np.diff(target[:-2]))+2
    else:
        target=np.full(len(p),1. if mode=='hold' else fixed)
        ix=np.flatnonzero(np.diff(years))+1 if mode=='annual' else []
    cash,q=D(500),D(0)
    nav=np.full(len(p),500.)
    weights=np.zeros(len(p))
    fees=[]
    def money(v):
        return v.quantize(D('.01'),rounding=ROUND_HALF_EVEN)
    times=sorted({1,len(p)-1,*ix})
    for i,j in zip(times,times[1:]+[len(p)]):
        f=D(str(p[i]))
        w=D(str(target[i-1])) if i<len(p)-1 else D(0)
        gap=w*(cash+q*f-D('1.50'))-q*f
        delta=(gap/(f*(1+w*D('.001').copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
        gross=money(abs(delta)*f)
        fee=money(D('1.50')+gross*D('.001'))
        if gross>fee:
            q+=delta
            cash-=gross.copy_sign(delta)+fee
            fees.append(float(fee))
            assert cash>=0 and q>=0
        else:
            assert mode=='annual' and 1<i<len(p)-1
        nav[i:j]=float(cash)+float(q)*p[i:j]
        weights[i:j]=float(q)*p[i:j]/nav[i:j]
    assert q==0
    if mode=='drift':
        buy=D(str(p[1]))
        units=(D(str(fixed))*D('498.50')/(buy*(1+D(str(fixed))*D('.001')))).quantize(D('.000001'),rounding=ROUND_DOWN)
        def proceeds(px,side):
            v=money(px*units)
            return side*money(v)-money(D('1.50')+v*D('.001'))
        expected=D(500)+proceeds(buy,-1)+proceeds(D(str(p[-1])),1)
        assert money(expected)==cash
    if mode in ('rv','vix','cal'):
        old,n,c=ledger(p,half)
        np.testing.assert_array_equal(nav,old)
        assert n==len(fees) and np.isclose(sum(fees),c)
    r=np.diff(nav)/nav[:-1]
    peak=np.maximum.accumulate(nav)
    yr=pd.Series(nav).groupby(years).last()
    exposure=weights[1:-1]
    ret=np.diff(p[1:])/p[1:-1]
    timing=(exposure-exposure.mean())*ret
    assert np.isclose(timing.mean(),np.cov(exposure,ret,ddof=0)[0,1])
    return exposure,ret,np.log1p(r),nav

def stress(w,r,loggap,dates):
    def cov(x,y):
        return 25200*np.mean((x-x.mean())*y)
    order=np.argsort(r,kind='stable')
    trims=[order[10:],order[:-10],order[10:-10]]
    n=len(r)-20
    def left(a):
        return a.sum()-np.convolve(a,np.ones(20),'valid')
    blocks=25200*(left(w*r)/n-left(w)*left(r)/n**2)
    i=blocks.argmin()
    keep=np.r_[:i,i+20:len(r)]
    assert np.isclose(blocks[i],cov(w[keep],r[keep]))
    # Cross-check every removal via cumulative moments, no convolution.
    def retained(x):
        c=np.r_[0.,np.cumsum(x)]
        return c[-1]-(c[20:]-c[:-20])
    check=25200*(retained(w*r)*n-retained(w)*retained(r))/n**2
    np.testing.assert_allclose(check,blocks,atol=1e-10)
    assert np.argmin(check)==i
    assert len(loggap)==len(r)+1==len(dates)+1
    net=loggap[0]+left(loggap[1:])
    assert np.isclose(net[i],loggap[0]+loggap[1:][keep].sum())
    return [cov(w,r),*[cov(w[t],r[t]) for t in trims],blocks[i],
            sum(blocks<=0),100*loggap.sum(),100*net[i],100*net.min(),
            100*(loggap[0]+loggap[1:][trims[-1]].sum())],(dates[i],dates[i+19])

def main():
    original=sys.argv
    try:
        sys.argv=original[:2]
        with contextlib.redirect_stdout(io.StringIO()):
            core=runpy.run_path(str(Path(__file__).with_name('risk21d.py')))
    finally:
        sys.argv=original
    s,x,h=core['s'],core['x'].copy(),core['z'].copy()
    end=s.index.to_series().shift(-21)
    label=(s.rolling(20).min().shift(-21)<=.95*s.shift(-1)).astype(int)
    x['until']=end
    x['target']=label
    keys=['vix','rv','term','credit','breadth']
    x=x.loc['2008-05-08':]
    assert x.index[252].strftime('%F')=='2009-05-08'
    for yr in range(2013,2026):
        test=x[x.index.year==yr]
        tr=x[x.until<test.index.min()]
        assert tr.until.max()<test.index.min() and test.until.notna().all()
        for k in keys:
            cols=[k] if k in keys[:2] else ['vix',k]
            def fit(b):
                return make_pipeline(StandardScaler(),LogisticRegression()).fit(b[cols],b.target)
            long=fit(tr)
            ref=x.loc[:test.index[-1]].tail(252+len(test))
            assert ref.index[252:].equals(test.index)
            # Rescored history is used only for the current threshold.
            p=long.predict_proba(ref[cols])[:,1]
            history=np.lib.stride_tricks.sliding_window_view(p,253)[:,:252]
            h.loc[test.index,'p'+k]=p[252:]
            h.loc[test.index,'pR'+k]=(p[252:]>=np.quantile(history,.8,axis=1)).astype(float)
            if k in keys[:2]:
                assert long[-1].coef_[0,0]>0
                raw=ref[k]
                direct=(raw>=raw.shift().rolling(252).quantile(.8)).iloc[252:]
                np.testing.assert_array_equal(direct,h.loc[test.index,'pR'+k])
    for k in keys:
        p=h['p'+k]
        q=p.shift().rolling(252).quantile(.8)
        assert q.loc['2016':].notna().all()
        h['pA'+k]=(p>=q).astype(float)
    z=h.loc['2016':].copy()
    z['y']=label.loc[z.index]
    assert len(z)==2514 and z.y.sum()==374
    train=h.loc['2013':'2015','pRrv']
    assert train.notna().all() and train.index.max()<z.index.min()
    fixed=1-.5*schedule(train.values,True)[0][:-2].mean()
    print('fixed',fixed)
    for k in keys: print(k,score(z,k).round(7))
    from risk21z import run as original_run
    for frame in [z,z.loc[:'2020'],z.loc['2021':]]:
        rows=[]
        windows=[]
        for j in range(20):
            b=frame.iloc[j:]
            w,r,lr,nav=run(b,s,'rv',fixed)
            _,_,la,ref=run(b,s,'annual',fixed)
            assert np.isclose((lr-la).sum(),np.log(nav[-1]/ref[-1]))
            a,window=stress(w,r,lr-la,b.index[2:])
            stats=original_run(b,s,'rv',fixed)
            np.testing.assert_allclose([nav[-1],a[0]],stats[[0,9]])
            rows.append(a)
            windows.append(window)
        x=np.array(rows)
        print(frame.index[0],frame.index[-1], 'base noLow noHigh neither minBlock nNonPositive logGap atBlock minGap neitherGap')
        print(np.median(x,axis=0).round(5), 'joint',sum((x[:,3]>0)&(x[:,4]>0)))
        print('worst windows',set(windows))
        print('positive counts', (x>0).sum(axis=0))
        if len(frame)==2514:
            for m in ['rv','cal','annual','drift','hold']:
                print(m,np.median([original_run(frame.iloc[j:],s,m,fixed) for j in range(20)],axis=0).round(4))
if __name__=='__main__': main()

# Log 27 Dec. Prior 5119ab4c joint 1/20 confirmed via Claude
# rv_sabit_kontrol. New robustness gate failed 0/20 vs required 15.
# RV gross timing pp/year 0.816 -> 1.035 after symmetric tails,
# -0.549 excluding Feb 25 - Mar 23 2020 (same worst block all starts).
# Median 7 overlapping block deletions flip sign. Net cumulative log
# wealth gap x100 vs annual 3.077 -> -11.949 at that block.
# 2021-25 0.568 -> 0.073 symmetric, -0.441 excluding Mar 10-Apr 4 2025.
# RV $1862.37 DD -19.39 vs annual $1800.185/-30.12 and SPY
# $2101.285/-33.72. No trades removed or recomputed for attribution.
# Next: predefine crisis windows by prior information only and test
# whether first RV reduction precedes losses or follows the initial gap.
