"""#60 after 7e6bf6fe. Reused SPY/IWM 2021-25. No tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bb.py yahoo.csv [trusted Claude ilk_alarm.py per #59]
NBER w12658 motivates caution interpreting relative exposure as alpha.
Does #59 depend on a single contiguous defensive spell? Suppress each
spell separately, keeping subsequent signals fixed and recomputing fees.
Require #59 joint pass for every omission on >=15 same starts of 20.
Also compare net active log growth for synchronized IWM and SPY, not
beta-neutral. Ex post diagnostics only, no selection of trades.
Next adjusted close proxy, 6dp, $500, zero cash yield, $1.50+10bp/order.
"""
import numpy as np
import pandas as pd
import sys
from risk21ba import forecast,ledger,schedule
from risk21ag import path

def spans(state):
    return np.flatnonzero(np.diff(np.r_[False,state[:-2],False])).reshape(-1,2)

def stats(p,state):
    nav,n,cost=ledger(p,state)
    ret=np.diff(nav)/nav[:-1]
    return np.array([nav[-1],min(nav/np.maximum.accumulate(nav)-1)*100,
                     np.sqrt(252)*ret.mean()/ret.std(ddof=1),cost,n]),np.diff(np.log(nav))

def main():
    np.testing.assert_array_equal(spans(np.array([1,1,0,1,1,1],bool)),[[0,2],[3,4]])
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    z,_=forecast(d)
    z=z.loc['2021':'2025'].join(d[['SPY','IWM']])
    assert (z[['SPY','IWM']]>0).all().all()
    mirror=None
    if len(sys.argv)>2:
        import runpy,contextlib,io
        from pathlib import Path
        script=Path(sys.argv.pop()).resolve()
        sys.path.insert(0,str(script.parent))
        with contextlib.redirect_stdout(io.StringIO()):
            mirror=runpy.run_path(str(script))['defter2']
    rows=[]
    for j in range(20):
        b=z.iloc[j:]
        st=schedule((b.rv & b.clear).values,True)[0]
        rv=schedule(b.rv.values,True)[0]
        zero=np.zeros_like(st)
        p=b.IWM.values
        h,lh=stats(p,zero)
        r,_=stats(p,rv)
        f,lf=stats(p,st)
        def passes(x):
            return all(x[0]>k[0] and x[1]>=k[1] and x[2]>k[2] for k in (h,r))
        assert passes(f)
        sp=b.SPY.values
        sf,ls=stats(sp,st)
        sh,lp=stats(sp,zero)
        paired=(lf-lh)-(ls-lp)
        assert np.isclose(paired.sum(),np.log(f[0]/h[0]/(sf[0]/sh[0])))
        for a,e in spans(st):
            alt=st.copy()
            alt[a:e]=False
            x,lx=stats(p,alt)
            other,_=stats(sp,alt)
            assert len(spans(alt))==len(spans(st))-1
            annual=np.expm1(pd.Series(lx,index=b.index[1:]).groupby(b.index[1:].year).sum())
            cagr=100*((x[0]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1)
            if mirror:
                v=mirror(p[1:],1-.5*alt[:-2])[0]
                np.testing.assert_allclose(v,500*np.exp(np.r_[0,lx.cumsum()]),rtol=1e-10)
            if j==0:
                np.testing.assert_allclose(path(p,alt,True)[0],500*np.exp(np.r_[0,lx.cumsum()]),rtol=1e-10)
            rows.append([j,b.index[a+1].date(),b.index[e+1].date(),f[0],h[0],x[0],x[0]-h[0],x[1],x[2],x[3],passes(x),
                         cagr,(annual<0).sum(),100*annual.min(),100*paired.sum(),100*np.log(x[0]/h[0]/(other[0]/sh[0]))])
    t=pd.DataFrame(rows,columns='j sell buy base hold omit gap dd sharpe fees passed CAGR lossYears worstYear paired pairedOmit'.split())
    print(t.groupby(['sell','buy']).median().round(4).to_string())
    print('all omissions joint / above passive / paired positive',
          t.groupby('j').passed.all().sum(),(t.groupby('j').gap.min()>0).sum(),
          (t.groupby('j').pairedOmit.min()>0).sum())
    print('Claude mirror',bool(mirror))
    print(t.groupby('sell').agg({'passed':'sum','gap':'max'}))
    print('total',len(t),'pass',t.passed.sum())
if __name__=='__main__':
    main()

# 30 Dec 2026 log. #59 transfer failed 3/4 cells. Reproduced 736cd6a9
# history truncation IWM 20/20 RSP 0/20. #60 one new failed hypothesis.
# 100/140 joint but 0/20 robust to all omissions. Apr12-May11 2022
# omission flips IWM end vs hold from +23.85 to -19.11 USD median.
# Nov08-Dec09 2024 omission loses DD vs RV. Claude defter2 matched
# all 140 paths. IWM minus SPY active log spread survives (minimum
# median +4.7432 log points). Next: check prior-only market beta
# exposure before interpreting that spread. No independent holdout.
