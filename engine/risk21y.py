"""#21 27 Dec 2026. Reuse 2016-25. Alongside 285d5fda.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
python engine/risk21y.py yahoo.csv [trusted bb51b16 engine/algoritma/dusus20/denetim/hesap500.py]
Moreira & Muir nber.org/papers/w22208 motivates lower exposure during
high volatility. Custom test per d7236829 ONKAYIT_ilk_alarm.md.
R VIX first alert vs hold AND R VIX calendar: require higher terminal
and shallower DD against both on same >=15/20 starts. A sensitivity,
RV and term descriptive. Reused history, dependent starts, no tuning.
Next adjusted close proxy, $1.50+10bp/order, zero yield, fractional.
Optional trusted mirror as above for calendar and hold. To also check
daily supply third path to same mirror with '(i - 1) % 20 == 0 and '
removed once (precomputed daily states). No live integration.
"""
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
import pandas as pd

def schedule(flags,daily):
    state=np.zeros(len(flags),bool)
    starts=[]
    i=0
    while i<len(flags)-2:
        if flags[i]:
            starts.append(i)
            state[i:i+20]=True
            i+=20
        else:
            i+=1 if daily else 20
    return state,np.array(starts,dtype=int)

def coverage(t,first,last):
    return (first>=t+2)&(first<=np.minimum(t+21,last))

def ledger(p,half):
    cash,q=D(500),D(0)
    def cents(v):
        return v.quantize(D('.01'),rounding=ROUND_HALF_EVEN)
    nav=np.full(len(p),500.)
    fees=D(0)
    changes=np.r_[1,np.flatnonzero(np.diff(half[:-2]))+2,len(p)-1]
    for i,j in zip(changes,np.r_[changes[1:],len(p)]):
        f=D(str(p[i]))
        w=D(0) if i==len(p)-1 else D('.5') if half[i-1] else D(1)
        gap=w*(cash+q*f-D('1.50'))-q*f
        u=(gap/(f*(1+w*D('.001').copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
        gross=cents(abs(u)*f)
        fee=cents(D('1.50')+gross*D('.001'))
        fees+=fee
        cash-=gross.copy_sign(u)+fee
        q+=u
        assert cash>=0 and q>=0 and gross>fee
        nav[i:j]=float(cash)+float(q)*p[i:j]
    assert q==0
    return nav,len(changes),float(fees)

def trial(frame,s,first,mode,mirror):
    daily=mode.startswith('D')
    flags=frame['p'+mode[1:]].values if mode!='hold' else np.zeros(len(frame))
    state,t=schedule(flags,daily)
    p=s.loc[frame.index].values
    nav,n,cost=ledger(p,state)
    if mirror:
        a,b=mirror['hesap'](frame.assign(signal=state.astype(float)),s,'signal','sonra',True)
        assert a==n and float(b)==nav[-1]
    peak=np.maximum.accumulate(nav)
    yr=pd.Series(nav).groupby(frame.index.year).last()
    r=np.diff(nav)/nav[:-1]
    full=t[t+21<len(p)]
    covered=coverage(t[:,None],first,len(p)-1)
    assert (covered.sum(axis=0)<=1).all()
    false=(~covered[:len(full)].any(axis=1)).sum()
    return np.array([nav[-1],100*((nav[-1]/500)**(365.25/(frame.index[-1]-frame.index[1]).days)-1),
        100*(nav/peak-1).min(),(nav-peak).min(),np.sqrt(252)*r.mean()/r.std(),
        (yr<yr.shift(fill_value=500)).sum(),n,cost,state[:-2].mean()*100,
        covered.sum(),false,len(full),len(t)-len(full),(p[full+21]>p[full+1]).sum()])

from risk21l import score
import sys,contextlib,io,runpy
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

def main():
    optional=runpy.run_path(sys.argv[2]) if len(sys.argv)>2 else None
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
    price=s.loc[z.index[0]:].to_numpy()
    assert s.loc[z.index[0]:].index[:len(z)].equals(z.index)
    paths=np.lib.stride_tricks.sliding_window_view(price,22)[:len(z)]
    hit=paths[:,2:]<=.95*paths[:,1,None]
    np.testing.assert_array_equal(hit.any(axis=1),z.y)
    pos=np.flatnonzero(z.y)
    trough=pos+2+paths[pos,2:].argmin(axis=1)
    breach=pos+2+hit[pos].argmax(axis=1)
    assert (breach<=trough).all()
    assert breach.max()<len(z)
    dailycheck=runpy.run_path(sys.argv[3]) if len(sys.argv)>3 else None
    assert schedule(np.ones(43),True)[1].tolist()==[0,20,40]
    assert schedule(np.r_[1,np.ones(19),0,1,0,0],True)[1].tolist()==[0,21]
    assert coverage(0,np.array([1,2,21,22]),30).tolist()==[False,True,True,False]
    order=np.argsort(trough)
    idx=np.r_[0,np.cumsum(np.diff(trough[order])>20)]
    first=np.full(22,len(z))
    np.minimum.at(first,idx,breach[order])
    assert first.max()<len(z)
    for k in keys:
        print(k,score(z,k).round(6))
    modes=['hold','CRvix','DRvix','DRrv','DRterm','CAvix','DAvix','DArv','DAterm']
    for frame in [z,z.loc[:'2020'],z.loc['2021':]]:
        offset=z.index.get_loc(frame.index[0])
        events=first-offset
        print(frame.index[0],frame.index[-1],'end CAGR DD dollarDD Sharpe losses orders fees half% events false full partial up')
        result={}
        for m in modes:
            a=np.stack([trial(frame.iloc[j:],s,events-j,m,dailycheck if m.startswith('D') else optional) for j in range(20)])
            result[m]=a
            print(m,np.median(a,axis=0).round(3))
            if m.startswith('D'):
                wins=[((a[:,0]-b[:,0]>.005)&(a[:,2]-b[:,2]>1e-6)) for b in [result['hold'],result['C'+m[1]+'vix']]]
                print('vs hold calendar both',*[w.sum() for w in wins],(wins[0]&wins[1]).sum())
    if optional and dailycheck: print('540 matches')
if __name__=='__main__': main()

# 27 Dec log. 285d5fda three additions failed early decision gate.
# Reproduced Claude d7236829 timing label correction. Here coverage counts
# any half-risk interval containing first breach, even if its own target
# was negative. Not directly comparable with prior true-positive counts.
# 1 primary failure, common 0/20 vs required 15. R daily VIX $1292.155
# DD -20.842 vs calendar 1588.165/-25.985 and hold 2101.285/-33.717.
# Daily VIX 67 orders $127.725 costs, 39.02% half, 38 false of 49 full,
# 33 up, 10/22 events vs calendar 3. A daily 1279.075/-21.28.
# Separate reset 2016-20 and 2021-25: R daily VIX 767/805 vs calendar
# 941/828. Secondary RV 1862.37/-19.393 Sharpe0 1.09 (18 vs calendar,
# 0 vs hold), term 1438.595/-17.223. VIX Brier/ECE .126406/.026391.
# 540 order/end matches incl cadence-adapted mirror, no new holdout.
# Next: compare RV to static matched exposure fixed on training data
# to isolate timing from lower beta. No retrospective parameter search.
