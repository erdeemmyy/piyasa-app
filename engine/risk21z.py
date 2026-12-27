"""#21 27 Dec 2026. Reuse 2016-25. Alongside 85e06a50.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21z.py yahoo.csv
Cederburg et al doi:10.1016/j.jfineco.2020.04.015 motivates real-time
benchmarks. Freeze 2013-15 RV mean target before 2016, buy once or
reset yearly at first close (skip gross <= fee). Realized weights drift.
Require daily R RV higher net end, milder DD and higher Sharpe0 vs BOTH
on same >=15/20 starts. Reset halves as diagnostics. Reused data.
Separate gross timing attribution: realized exposure covariance with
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
    return np.array([nav[-1],100*((nav[-1]/500)**(365.25/(frame.index[-1]-frame.index[1]).days)-1),
        (nav/peak-1).min()*100,(nav-peak).min(),np.sqrt(252)*r.mean()/r.std(),
        (yr<yr.shift(fill_value=500)).sum(),len(fees),sum(fees),100*exposure.mean(),
        25200*timing.mean(),100*np.sqrt(252)*r.std()])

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
    for frame in [z,z.loc[:'2020'],z.loc['2021':]]:
        print(frame.index[0],frame.index[-1],'end CAGR DD dollarDD Sharpe lossYears orders cost exposure timing vol')
        rows={}
        for m in ['hold','cal','vix','drift','annual','rv']:
            rows[m]=np.stack([run(frame.iloc[j:],s,m,fixed) for j in range(20)])
            print(m,np.round(np.median(rows[m],axis=0),4).tolist())
        both=np.ones(20,bool)
        for m in ['drift','annual','cal','hold']:
            wins=((rows['rv']-rows[m])[:,[0,2,4]]>[.005,.000001,0])
            print(m,wins.sum(axis=0),wins.all(axis=1).sum())
            if m in ('drift','annual'): both &= wins.all(axis=1)
        print('joint',both.sum())
if __name__=='__main__': main()

# 27 Dec. Previous 85e06a50 primary VIX failed 0/20. Reran Claude
# 746e17e8 first alert: RV $1862.37, DD -19.393%, 33 orders. Claude
# compares RV to calendar RV (16), previous 18 was vs calendar VIX.
# New primary failure 1/20 joint vs required 15. Frozen SPY 88.9257%.
# RV, annual, drift median balances 1862.37, 1800.185, 1923.785.
# Realized exposure 86.21/89.54/93.92%, DD -19.39/-30.12/-31.67%.
# Reset halves joint 20 then 0. RV gross timing +0.816 pp annualized
# arithmetic, before fees. RV Brier/ECE .126472/.038421 vs VIX
# .126406/.026391. No fresh holdout. 180 path checks, 60 static checks.
# Next: is gross timing concentrated in a handful of crash sessions?
