"""#61 after eadb1723. Reused data. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bc.py yahoo.csv
Historical market regression motivated by doi:10.1111/fima.12438.
Our version: equal-weight 252 prior daily simple returns with intercept,
zero cash rate, SPY proxy. Is #60 IWM vs SPY active log spread robust
after removing differential market exposure? Require positive residual
for baseline AND every single spell omission on >=15 same starts of 20
in BOTH separate 2016-19 and 2021-25 accounts. Correlated starts.
Attribution only, not a hedge or alpha estimate. Residual retains costs,
rounding, compounding and omitted risks. Keep all subsequent signals.
Next adjusted close proxy, $500, 6dp, $1.50+10bp/order. No tuning.
"""
import numpy as np
import pandas as pd
import sys
from risk21bb import forecast,schedule,path,spans

def beta(r):
    m=r.SPY
    return (r.IWM.rolling(252).cov(m)/m.rolling(252).var()).shift()

def active(p,st,hold):
    nav,w=path(p,st,True)
    h,wh=hold
    net=np.log(nav[-1]/h[-1])
    ret=p[2:]/p[1:-1]-1
    gross=np.log1p(w*ret)-np.log1p(wh*ret)
    return net,w-wh,net-gross.sum()

def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    r=d[['SPY','IWM']].pct_change(fill_method=None)
    z,_=forecast(d)
    z=z.join(d[['SPY','IWM']]).join(beta(r).rename('beta'))
    assert np.isfinite(z[['SPY','IWM','beta']]).all().all()
    for t in z.index[::40]:
        prior=r.loc[:t].iloc[-253:-1]
        assert prior.index.max()<t and len(prior)==252
        np.testing.assert_allclose(z.at[t,'beta'],np.polyfit(prior.SPY,prior.IWM,1)[0],atol=1e-10)
    for lo,hi in [('2016','2019'),('2021','2025')]:
        rows=[]
        for j in range(20):
            b=z.loc[lo:hi].iloc[j:]
            st=schedule((b.rv & b.clear).values,True)[0]
            p,s=b.IWM.values,b.SPY.values
            hp,hs=[path(v,np.zeros_like(st),True) for v in (p,s)]
            market=s[2:]/s[1:-1]-1
            bet=b.beta.values[2:]
            # w[0] is post-fill exposure at close 1 for return ending at 2.
            for a,e in [(0,0),*spans(st)]:
                alt=st.copy()
                alt[a:e]=False
                i,wi,ci=active(p,alt,hp)
                f,wf,cf=active(s,alt,hs)
                spread=i-f
                systematic=((wi*bet-wf)*market).sum()
                rest=spread-systematic
                specific=(wi*(p[2:]/p[1:-1]-1-bet*market)).sum()
                nonlinear=rest-specific-(ci-cf)
                tag=str(b.index[a+1].date()) if e else 'full'
                rows.append([j,tag,*[100*v for v in (spread,systematic,rest,specific,ci-cf,nonlinear)]])
        t=pd.DataFrame(rows,columns='j omitted spread market residual specific costs compound'.split())
        print(lo,len(t),t.groupby('omitted').median().round(5).to_string())
        print('pass',sum(t.groupby('j').residual.min()>0))
        if lo=='2021':
            assert len(t)==160
            assert round(t[t.omitted=='full'].spread.median(),4)==7.9066
if __name__=='__main__':
    main()

# Log 30 Dec 2026. #60 Claude a6ba199a rerun: joint 100/140,
# 0/20 robust vs hold+RV, 20/20 relative to SPY. #61 one failed
# cross-period test. Median full log points (spread, market, residual)
# 2016-19 (-1.94693,+0.52274,-2.46965) robust 0/20, 61 scenarios
# (first 2016 spell only in j=0). 2021-25 (+7.90664,-0.64463,+8.55137)
# robust 20/20, 160 scenarios. Medians need not sum. #59 unchanged
# IWM filter vs hold $844.18 vs 857.835 and 640.485 vs 616.635.
# No fresh holdout. Next: test whether matched non-signal windows
# generate similar spreads under the same exposure and trading costs.
