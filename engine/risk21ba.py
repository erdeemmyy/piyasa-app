"""#59 after fd4b7f7a. Reused data, correlated starts. Simulation only.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21ba.py yahoo.csv [trusted Claude ilk_alarm.py in denetim at 94b56e51]
Cederburg et al doi:10.1016/j.jfineco.2020.04.015 motivates direct
comparisons. Past breaches might identify rebounds across funds.
Freeze SPY signals #58, change only asset. Require higher net end,
higher Sharpe0 and no deeper DD vs BOTH unrestricted RV and passive
jointly on >=15/20 starts in each fund (RSP/IWM) in each separate
2016-19 and 2021-25 account. SPY and full sample descriptive.
Prior observations including 2020 available for signals, no positions
carried into accounts. Next adjusted close proxy, $500, zero cash yield,
6 decimals, $1.50+10bp/order. No prediction refit on test outcomes.
"""
import contextlib, io, runpy, sys
from pathlib import Path
import numpy as np
import pandas as pd
from risk21az import forecast
from risk21y import ledger, schedule

def measure(b, asset, flag, mirror):
    p=b[asset].to_numpy()
    state,starts=schedule(flag,True)
    check=np.zeros(len(flag),bool)
    for i in np.flatnonzero(flag[:-2]):
        if not check[i]:
            check[i:i+20]=True
    np.testing.assert_array_equal(state,check)
    nav,n,fee=ledger(p,state)
    if mirror:
        np.testing.assert_allclose(nav,mirror(p[1:],1-.5*state[:-2]),rtol=0,atol=1e-9)
    r=np.diff(nav)/nav[:-1]
    annual=pd.Series(1+r,index=b.index[1:]).groupby(b.index[1:].year).prod()-1
    assert np.isclose((annual+1).prod(),nav[-1]/500)
    return [nav[-1],100*((nav[-1]/500)**(365.25/(b.index[-1]-b.index[1]).days)-1),
            100*min(nav/np.maximum.accumulate(nav)-1),np.sqrt(252)*r.mean()/r.std(ddof=1),
            (annual<0).sum(),100*annual.min(),fee,n]

def main():
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    z,names=forecast(d)
    rv=np.log(d.SPY.pct_change().rolling(20).std())
    np.testing.assert_array_equal(z.rv,(rv>=rv.shift().rolling(252).quantile(.8))[z.index])
    z=z.join(d[['SPY','RSP','IWM']])
    assert (z[['SPY','RSP','IWM']]>0).all().all()
    mirror=None
    if len(sys.argv)>2:
        script=Path(sys.argv.pop()).resolve()
        sys.path.insert(0,str(script.parent))
        with contextlib.redirect_stdout(io.StringIO()):
            mirror=runpy.run_path(str(script))['defter']
    print('end CAGR DD Sharpe0 lossYears worstYear fees orders')
    for lo,hi in [('2016','2019'),('2021','2025'),('2016','2025')]:
        for asset in ['SPY','RSP','IWM']:
            rows=[]
            for j in range(20):
                b=z.loc[lo:hi].iloc[j:]
                flags=[np.zeros(len(b),bool),b.rv.values,(b.rv & b.clear).values]
                rows.append([measure(b,asset,f,mirror) for f in flags])
            a=np.array(rows)
            print(lo,hi,asset,'hold/RV/filter',np.median(a,axis=0).round(4).tolist())
            g=a[:,2:]-a[:,:2]
            passed=(g[:,:,0]>0)&(g[:,:,2]>=0)&(g[:,:,3]>0)
            print('end wins', (g[:,:,0]>0).sum(0),'joint',passed.all(1).sum())
            if (lo,hi,asset)==('2016','2025','SPY'):
                np.testing.assert_allclose(np.median(a[:,:,0],axis=0),[2101.285,1862.37,2367.86],atol=.001)
    print('mirror',540 if mirror else 'skipped')
if __name__=='__main__':
    main()

# 30 Dec 2026 log. #58 three feature failures. Claude 94b56e51 rerun
# confirmed ex-2020 growth attribution 1/20 positive, median -1.8835%.
# #59 one failed transfer hypothesis, 3/4 fund-period cells fail.
# 2016-19 joint RSP/IWM 0/0 of 20, DD deeper vs RV by 6.20/7.86 pp.
# 2021-25 joint 0/20 and 20/20. End hold/RV/filter RSP 787.43/704.07/
# 743.78, IWM 616.635/586.605/640.485. Claude defter matches 540 paths.
# No fresh holdout. Next: isolate IWM-specific excess return from
# changing common market exposure using paired daily log differences.
