"""#21 SPY 79 | 2027-01-01. Run as for risk21bt.py, replacing bt with bu.
Almgren & Chriss, Optimal Execution of Portfolio Transactions motivates
testing timing risk. No impact model inferred from adjusted closes.
Paired delays may mask offsetting costs. Test the frozen RV rule over
four combinations of 0/1 additional close delay on sale and repurchase.
Require all four to beat hold jointly on net end, DD and Sharpe0 on
>=15/20 starts both 2019-25 and 2021-25 (post-2020, still reused).
2026 descriptive. No timing selection. Cash 0, $500, 6dp, $1.50+10bp.
"""
import contextlib, io, sys, runpy, hashlib
import numpy as np
import pandas as pd
from risk21bt import forecast,predict,ledger,stats,schedule,spans

def delay(state,sale,buy):
    # Use only current and previous desired allocation. Adjacent
    # scheduled repurchase and sale at one close cancel each other.
    prev=np.r_[False,state[:-1]]
    if sale==buy:
        out=prev if sale else state
    else:
        out=state & prev if sale else state | prev
    check=np.zeros_like(state)
    for a,b in spans(state):
        check[a+sale:b+buy]=True
    np.testing.assert_array_equal(out[:-2],check[:-2])
    return out

def test(d,mirror):
    h,keys=forecast(d)
    for t in (h.loc['2019':],h.loc['2021':],predict(d,2026)):
        print(t.index[0].date(),t.index[-1].date(),'end CAGR DD Sharpe lossYears worstYear fees worstDayUSD lossDayPct jointHold')
        panels=[]
        for j in range(20):
            b=t.iloc[j:]
            p=b.price.values
            flag=(b.clear & b.prv.ge(.20)).to_numpy()
            state=schedule(flag,True)[0]
            paths=[np.zeros_like(state)]+[delay(state,a,c) for a,c in [(0,0),(1,0),(0,1),(1,1)]]
            if mirror:
                w=mirror['kural_agirlik'](flag[:-2])[0]
                np.testing.assert_array_equal(w,1-.5*state[:-2])
            row=[]
            for st in paths:
                nav,n,fees=ledger(p,st)
                if mirror:
                    alt,count,cost=mirror['defter2'](p[1:],1-.5*st[:-2])
                    np.testing.assert_allclose(nav,alt,atol=1e-8,rtol=0)
                    assert n==count and abs(cost-fees)<1e-8
                row.append(stats(nav,b.index)+[fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
            panels.append(row)
        a=np.array(panels)
        wins=(a[:,:,[0,2,3]]>a[:,0:1,[0,2,3]]+1e-9).all(axis=2)
        for k,r,w in zip(['hold','base','sell+1','buy+1','both+1'],np.median(a,axis=0),wins.sum(0)):
            print(k,*r.round(4),w)
        joint=wins[:,1:].all(axis=1).sum()
        print('same starts',joint)
        yield joint>=15

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    d=pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6)
    print('primary',all(list(test(d,mirror))[:2]))

# Günlük 79 | 78'deki tek işlem etkisi nedeniyle 2021 başında 500 USD ile yeniden başlat.
# 2019–25 ve 2021–25 dört zamanlamada ortak 20/20. 2026 kısmi 0/20.
# 76–79 birincil testlerde 2 başarısız, 2 geçti. Bağımlı ve yeniden kullanılan
# veri. Saatlik fiyat ve gerçek makas yok. 300 hesap Claude defter2 ile aynı.
# Sonraki soru 2021–25 farkının 2022 dışındaki net katkısı nedir?
# Tekrar: OPENBLAS_NUM_THREADS=1 python engine/risk21bu.py yahoo.csv
# 2019-01-02 2025-12-31 end CAGR DD Sharpe lossYears worstYear fees worstDayUSD lossDayPct jointHold
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 4.945 -65.8549 44.2951 0
# base 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 44.045 -73.2056 44.4095 20
# sell+1 1602.075 18.2528 -21.0613 1.0797 1.0 -11.9171 44.075 -73.3215 44.4667 20
# buy+1 1609.36 18.3298 -20.8906 1.0875 1.0 -10.409 44.075 -73.6548 44.3523 20
# both+1 1611.825 18.3561 -21.0613 1.0878 1.0 -10.783 44.1 -73.7672 44.4095 20
# same starts 20
# 2021-01-04 2025-12-31 end CAGR DD Sharpe lossYears worstYear fees worstDayUSD lossDayPct jointHold
# hold 958.115 13.9911 -24.4964 0.8518 1.0 -18.1754 4.46 -43.8772 45.3119 0
# base 978.54 14.4752 -18.8388 0.9198 1.0 -12.2837 33.24 -44.811 45.4728 20
# sell+1 974.19 14.3721 -18.8398 0.913 1.0 -12.6532 33.21 -44.6126 45.5533 20
# buy+1 988.08 14.7007 -18.766 0.9359 1.0 -11.1412 33.28 -45.2472 45.3924 20
# both+1 983.615 14.5951 -18.7665 0.929 1.0 -11.5211 33.25 -45.0434 45.4728 20
# same starts 20
# 2026-01-02 2026-12-11 end CAGR DD Sharpe lossYears worstYear fees worstDayUSD lossDayPct jointHold
# hold 509.6 2.1274 -11.4595 0.2111 0.0 1.92 4.01 -24.5255 50.6608 0
# base 512.265 2.7168 -11.4595 0.2482 0.0 2.453 7.55 -24.6531 50.6608 0
# sell+1 511.91 2.6365 -11.4595 0.2433 0.0 2.382 7.55 -24.6361 50.6608 0
# buy+1 507.985 1.7735 -11.4595 0.19 0.0 1.597 7.55 -24.4481 50.6608 0
# both+1 507.64 1.6979 -11.4595 0.1852 0.0 1.528 7.55 -24.4314 50.6608 0
# same starts 0
# primary True
