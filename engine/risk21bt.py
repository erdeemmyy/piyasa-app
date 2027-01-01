"""#21 SPY 78 | 2027-01-01. Same data as 77.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bt.py yahoo.csv
Optional second argument: Claude ilk_alarm.py with siblings.
Perold (1988) Implementation Shortfall and NBER w15205 motivate
delay stress. Freeze all signals. Shift both defensive transitions
one SPY close later. Keep common opening and liquidation. Require
strictly higher end, Sharpe0 and shallower DD vs hold on >=15/20
paired starts 2019-25. 2026 diagnostic. No tuning.
For each contiguous reduction, suppress just that spell. Compare
NAV after full re-entry and after liquidation, no summing effects.
Omit most beneficial spell as ex post concentration diagnostic.
$500, cash yield 0, 6dp, $1.50 + 10bp/order. Adjusted closes.
"""
import sys, hashlib, io, contextlib, runpy
import numpy as np
import pandas as pd
from risk21br import forecast, predict, measure, ledger, stats, schedule
from risk21bb import spans

def run(d,other):
    hist,keys=forecast(d)
    for t in (hist.loc['2019':],predict(d,2026)):
        q=t[t.clear & t.y.notna()]
        print(t.index[0].date(),t.index[-1].date(),len(q),'BS MCB')
        for k,r in zip(keys,measure(q,keys)):
            print(k,*r[:2].round(6))
        rows={}
        for j in range(20):
            b=t.iloc[j:]
            p=b.price.to_numpy()
            assert np.all(p>0) and np.isfinite(p).all()
            def account(state):
                nav,n,c=ledger(p,state)
                if other:
                    check,n2,c2=other['defter2'](p[1:],1-.5*state[:-2])
                    np.testing.assert_allclose(nav,check,rtol=0,atol=1e-8)
                    assert n==n2 and abs(c-c2)<1e-8
                return nav,stats(nav,b.index)+[n,c,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)]
            rows.setdefault('hold',[]).append(account(np.zeros(len(b),bool))[1])
            for k in keys:
                flag=(b.clear & b['p'+k].ge(.20)).to_numpy()
                now=schedule(flag,True)[0]
                late=schedule(np.r_[False,flag[:-1]],True)[0]
                np.testing.assert_array_equal(late[1:-2],now[:-3])
                if other:
                    w=other['kural_agirlik'](flag[:-2])[0]
                    np.testing.assert_array_equal(1-.5*now[:-2],w)
                for name,state in [(k,now),(k+'+1',late)]:
                    nav,a=account(state)
                    rows.setdefault(name,[]).append(a)
                    if k!='rv':
                        continue
                    effects=[]
                    for start,end in spans(state):
                        alt=state.copy()
                        alt[start:end]=False
                        ref,r=account(alt)
                        np.testing.assert_array_equal(nav[:start+1],ref[:start+1])
                        impact=nav[end+1]-ref[end+1]
                        effects.append((nav[-1]-ref[-1],r))
                        if j==0:
                            print(name,b.index[start+1].date(),b.index[end+1].date(),
                                  'net at return/end',round(impact,2),round(effects[-1][0],2))
                    if effects:
                        rows.setdefault(name+'-best',[]).append(max(effects,key=lambda x:x[0])[1])
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct jointVsHold jointVsRV')
        def win(a,ref):
            return np.all(a[:,[0,2,3]]>np.array(rows[ref])[:,[0,2,3]]+1e-9,axis=1).sum()
        for name,values in rows.items():
            assert len(values)==20
            a=np.array(values)
            print(name,*np.median(a,axis=0).round(4),win(a,'hold'),win(a,'rv'))
        print('delay pass',win(np.array(rows['rv+1']),'hold')>=15)

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    other=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            other=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),other)

# Günlük 78 | 77 vade teyidi başarısız, 953be432 ile 2026 eşit düşüşleri düzeltildi.
# 78 gecikme testi 20/20 geçti. İlk başlangıçta 10 azaltmanın 4'ü olumlu.
# En yararlı korumayı tek başına çıkarınca avantaj 0/20. 2020'deki zararlı
# ikinci azaltma hâlâ içeride. Sonraki test 2021'de sıfırdan başlatma.
# 2019-01-02 2025-12-31 1100 BS MCB
# vix 0.118179 0.002887
# rv 0.113914 0.0039
# term 0.118265 0.002777
# credit 0.118272 0.002921
# breadth 0.118662 0.003089
# rv 2020-02-25 2020-03-24 net at return/end 67.26 206.98
# rv 2020-05-07 2020-07-06 net at return/end -40.18 -99.25
# rv 2021-03-11 2021-04-09 net at return/end -25.85 -49.85
# rv 2021-12-16 2022-01-14 net at return/end -3.93 -6.62
# rv 2022-04-12 2022-05-11 net at return/end 47.0 88.77
# rv 2022-08-08 2022-09-06 net at return/end 22.36 41.13
# rv 2022-11-15 2022-12-14 net at return/end -5.08 -9.11
# rv 2022-12-16 2023-01-18 net at return/end -13.94 -25.72
# rv 2023-02-14 2023-03-15 net at return/end 24.04 43.38
# rv 2025-01-21 2025-02-19 net at return/end -17.01 -19.13
# rv+1 2020-02-26 2020-03-25 net at return/end 62.27 192.14
# rv+1 2020-05-08 2020-07-07 net at return/end -30.37 -76.21
# rv+1 2021-03-12 2021-04-12 net at return/end -25.47 -49.35
# rv+1 2021-12-17 2022-01-18 net at return/end -0.24 -0.44
# rv+1 2022-04-13 2022-05-12 net at return/end 53.43 100.5
# rv+1 2022-08-09 2022-09-07 net at return/end 12.3 22.36
# rv+1 2022-11-16 2022-12-15 net at return/end 3.15 5.78
# rv+1 2022-12-19 2023-01-19 net at return/end -14.54 -26.98
# rv+1 2023-02-15 2023-03-16 net at return/end 17.65 31.44
# rv+1 2025-01-22 2025-02-20 net at return/end -9.53 -10.76
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct jointVsHold jointVsRV
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945 -65.8549 44.2951 0 0
# vix 1347.38 15.3379 -20.8906 0.9682 1.0 -10.9911 42.0 83.205 -64.1134 44.5811 0 0
# vix+1 1384.23 15.7873 -21.0613 0.9923 1.0 -9.0834 42.0 83.45 -65.7629 44.6383 0 0
# rv 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045 -73.2056 44.4095 20 0
# rv-best 1407.155 16.062 -33.7173 0.8847 1.0 -11.7131 20.0 39.265 -64.409 44.4095 0 0
# rv+1 1611.825 18.3561 -21.0613 1.0878 1.0 -10.783 22.0 44.1 -73.7672 44.4095 20 0
# rv+1-best 1433.3 16.3704 -33.7173 0.8999 1.0 -10.9291 20.0 39.4 -65.6043 44.4095 0 0
# term 1206.325 13.5141 -24.5631 0.8555 1.0 -16.4948 40.0 77.395 -57.9116 44.5811 0 0
# term+1 1179.77 13.1503 -25.1798 0.8327 1.0 -16.769 40.0 77.305 -57.2273 44.6955 0 0
# credit 1277.83 14.4602 -23.0736 0.9083 1.0 -15.4985 40.0 78.81 -60.8302 44.5811 0 0
# credit+1 1303.935 14.7946 -23.6987 0.9259 1.0 -14.2584 40.0 78.97 -61.9785 44.6383 0 0
# breadth 1226.98 13.7922 -20.8998 0.8825 1.0 -13.7896 42.0 80.885 -57.8219 44.6383 0 0
# breadth+1 1273.43 14.4037 -21.0689 0.9151 1.0 -12.7513 42.0 81.37 -60.209 44.6955 0 0
# delay pass True
# 2026-01-02 2026-12-11 186 BS MCB
# vix 0.134629 0.022702
# rv 0.146319 0.007144
# term 0.130985 0.026119
# credit 0.134165 0.023842
# breadth 0.134912 0.019507
# rv 2026-06-30 2026-07-29 net at return/end 2.78 2.69
# rv+1 2026-07-01 2026-07-30 net at return/end -2.05 -1.95
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct jointVsHold jointVsRV
# hold 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 0 0
# vix 508.84 1.9597 -11.4595 0.2048 0.0 1.768 6.0 11.04 -24.4889 50.6608 0 0
# vix+1 507.605 1.6903 -11.4595 0.1866 0.0 1.521 6.0 11.04 -24.43 51.542 0 0
# rv 512.265 2.7168 -11.4595 0.2482 0.0 2.453 4.0 7.55 -24.6531 50.6608 0 0
# rv-best 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 0 0
# rv+1 507.64 1.6979 -11.4595 0.1852 0.0 1.528 4.0 7.55 -24.4314 50.6608 0 0
# rv+1-best 509.6 2.1274 -11.4595 0.2111 0.0 1.92 2.0 4.01 -24.5255 50.6608 0 0
# term 503.715 0.8309 -11.1188 0.1278 0.0 0.743 10.0 18.13 -18.6861 51.542 0 0
# term+1 501.435 0.3205 -10.6069 0.0877 0.0 0.287 10.0 18.1 -18.6015 50.6608 0 0
# credit 508.84 1.9597 -11.4595 0.2048 0.0 1.768 6.0 11.04 -24.4889 50.6608 0 0
# credit+1 507.605 1.6903 -11.4595 0.1866 0.0 1.521 6.0 11.04 -24.43 51.542 0 0
# breadth 508.84 1.9597 -11.4595 0.2048 0.0 1.768 6.0 11.04 -24.4889 50.6608 0 0
# breadth+1 507.605 1.6903 -11.4595 0.1866 0.0 1.521 6.0 11.04 -24.43 51.542 0 0
# delay pass False
