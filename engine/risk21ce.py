"""#21 SPY 89 | 2027-01-02. Frozen #88 historical reuse.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21ce.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Tatbul et al NeurIPS 2018 Precision and Recall for Time Series
motivates timing-sensitive coverage. Our criterion: first close
crossing -5% from any eligible t+1 anchor in an #88 positive cluster.
Actual equity fraction at prior close must be <60% (50% target
with drift). RV must cover >=half and >=VIX in each era, on >=15/20
overlapping starts. 2026 diagnostic. No tuning. A flag can arrive
late or expire. Coverage does not imply the entire loss was avoided.
$500, cash 0%, 6dp shares, adjusted close t+1 proxy, $1.50+10bp
per order scenario. Historical intraday prices and spreads missing.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
from risk21cc import predict,measure,ledger,stats,schedule,groups
from risk21bo import weights

def first(p,origins):
    p=np.asarray(p)
    hits=[]
    for i in origins:
        window=p[i+2:i+22]
        ix=np.flatnonzero(window<=.95*p[i+1])
        if len(ix):
            hits.append(i+2+ix[0])
    if not hits:
        return None
    h=min(hits)
    # Independent calendar scan, only active anchors.
    for j in range(min(origins)+2,h+1):
        active=[p[i+1] for i in origins if i+2<=j<=i+21]
        if active and p[j]<=.95*max(active):
            assert j==h
            return h
    raise AssertionError

def run(d,mirror):
    assert first([110,100,98,95],[0])==3
    assert first([100]*22+[94],[0]) is None
    assert first([100]*21+[95],[0])==21
    z=pd.concat([predict(d,y) for y in range(2019,2027)])
    keys=['vix','rv','term','credit','breadth']
    if mirror:
        X=mirror['X']
        for yr,b in z.groupby(z.index.year):
            dates=b.index[b.y.notna()]
            for k in keys:
                other=mirror['tahmin'](X[X.bit<b.index[0]],X.loc[dates],k)
                np.testing.assert_allclose(other,b.loc[dates,'p'+k],rtol=0,atol=1e-8)
    prob=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        y=q.y.values
        _,g=groups(t.index.get_indexer(q.index),y)
        daily=measure(q,keys)[:,:2]
        pos=t.index.get_indexer(q.index)
        hits=[first(t.price.values,pos[h]) for h in g]
        assert all(i is not None and i>=21 for i in hits)
        print(a,c,len(q),'clusters',len(hits),'BS MCB raw')
        for k,r in zip(keys,daily):
            print(k,*r.round(7),sum(q['p'+k].iloc[h].ge(.2).any() for h in g))
        rows={}
        masks={k:[] for k in keys}
        for j in range(20):
            b=t.iloc[j:]
            p=b.price.values
            for k in ['hold']+keys:
                flags=np.zeros(len(b),bool) if k=='hold' else (b.clear & b['p'+k].ge(.2)).values
                st=schedule(flags,True)[0]
                nav,n,fees=ledger(p,st)
                if mirror:
                    target=mirror['kural_agirlik'](flags[:-2])[0]
                    np.testing.assert_array_equal(target,1-.5*st[:-2])
                    alt,count,cost=mirror['defter2'](p[1:],target)
                    np.testing.assert_allclose(nav,alt,rtol=0,atol=1e-8)
                    assert count==n and abs(cost-fees)<1e-8
                rows.setdefault(k,[]).append(stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
                if k=='hold':
                    continue
                _,exposure=weights(p,st)
                ix=np.array(hits)-j-2
                assert min(ix)>=0
                protected=exposure[ix]<.6
                starts=schedule(flags,True)[1]
                np.testing.assert_array_equal(st[ix],[any(0<=i-s<20 for s in starts) for i in ix])
                masks[k].append(protected)
                if j==0 and k=='rv':
                    for h,i,r in zip(g,hits,ix):
                        raw=flags[pos[h]].any()
                        print('RV',b.index[i].date(),'raw',int(raw),'prior %',round(100*exposure[r],2),
                              'breach day SPY %',round(100*(p[i]/p[i-1]-1),2))
        counts={k:np.sum(v,axis=1) for k,v in masks.items()}
        for k,v in counts.items():
            print(k,'protected min max',min(v),max(v),'first start',np.array(masks[k][0],int))
        ok=(counts['rv']>=counts['vix'])&(2*counts['rv']>=len(hits))
        prob.append(ok.sum()>=15)
        print('coverage pass count',sum(ok))
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        for k in keys:
            delta=np.array(rows[k])-rows['hold']
            print(k,'joint vs passive',sum((delta[:,0]>0)&(delta[:,2]>=-1e-9)&(delta[:,3]>0)))
    print('primary',all(prob[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 89 | 88 dar olasılık ölçütü geçti. Claude 23c6cbee.
# 88 DD toleransı b4a2ccbb, yalnız 2026 RV 12 -> 20. 
# 89 başarısız, 76–89 ölçütleri 10 başarısız ve 4 geçti.
# 16 kümede RV 7 ham alarm kümesine karşı 4 önceden azaltılmış
# pozisyon. VIX 7, VIX+vade 8. Önceki başka pencereden devreden
# pozisyon olabilir. Azaltılmış ağırlık finansal kazanç garantisi vermez.
# Claude ilk_alarm.py ile 360 yol eşleşti. Yeni ölçüm bağımsız.
# Sonraki soru: Vade modelinin kapsaması aynı sayıda savunma günü
# olan takvimlere kıyasla yüksek mi? Süreleri koruyarak sınanmalı.
# 2019 2022 564 clusters 10 BS MCB raw
# vix 0.1409076 0.00499 6
# rv 0.1336422 0.0080591 6
# term 0.1413318 0.005489 4
# credit 0.1411384 0.0051797 5
# breadth 0.1416794 0.0056444 4
# RV 2019-05-29 raw 0 prior % 100.0 breach day SPY % -0.67
# RV 2019-08-05 raw 0 prior % 100.0 breach day SPY % -3.01
# RV 2020-02-25 raw 1 prior % 100.0 breach day SPY % -3.03
# RV 2020-06-11 raw 1 prior % 52.58 breach day SPY % -5.76
# RV 2020-09-08 raw 0 prior % 100.0 breach day SPY % -2.73
# RV 2021-09-30 raw 0 prior % 100.0 breach day SPY % -1.22
# RV 2022-01-19 raw 1 prior % 100.0 breach day SPY % -1.04
# RV 2022-04-26 raw 1 prior % 49.44 breach day SPY % -2.9
# RV 2022-08-26 raw 1 prior % 50.39 breach day SPY % -3.38
# RV 2022-12-16 raw 1 prior % 100.0 breach day SPY % -1.18
# vix protected min max 5 5 first start [0 0 0 1 1 1 0 1 1 0]
# rv protected min max 3 3 first start [0 0 0 1 0 0 0 1 1 0]
# term protected min max 5 5 first start [1 0 0 1 1 1 0 0 0 1]
# credit protected min max 4 4 first start [0 0 0 1 1 1 0 0 1 0]
# breadth protected min max 5 5 first start [1 0 0 1 1 1 0 1 0 0]
# coverage pass count 0
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142
# vix joint vs passive 20
# rv joint vs passive 20
# term joint vs passive 0
# credit joint vs passive 0
# breadth joint vs passive 0
# 2023 2025 536 clusters 6 BS MCB raw
# vix 0.0942637 0.0026735 0
# rv 0.0931548 0.0045814 1
# term 0.0939922 0.0035679 1
# credit 0.0942116 0.002631 0
# breadth 0.0944416 0.002654 0
# RV 2023-03-09 raw 1 prior % 49.16 breach day SPY % -1.84
# RV 2023-09-26 raw 0 prior % 100.0 breach day SPY % -1.47
# RV 2024-04-19 raw 0 prior % 100.0 breach day SPY % -0.87
# RV 2024-08-02 raw 0 prior % 100.0 breach day SPY % -1.86
# RV 2025-03-04 raw 0 prior % 100.0 breach day SPY % -1.18
# RV 2025-11-20 raw 0 prior % 100.0 breach day SPY % -1.52
# vix protected min max 2 2 first start [1 0 0 0 0 1]
# rv protected min max 1 1 first start [1 0 0 0 0 0]
# term protected min max 3 3 first start [1 0 0 0 1 1]
# credit protected min max 2 2 first start [1 0 0 0 0 1]
# breadth protected min max 2 2 first start [1 0 0 0 0 1]
# coverage pass count 0
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175
# vix joint vs passive 0
# rv joint vs passive 0
# term joint vs passive 0
# credit joint vs passive 0
# breadth joint vs passive 0
# 2026 2026 186 clusters 2 BS MCB raw
# vix 0.1346287 0.0227015 1
# rv 0.1463185 0.0071438 0
# term 0.1309849 0.0261192 2
# credit 0.1341654 0.0238416 1
# breadth 0.1349121 0.0195069 1
# RV 2026-03-20 raw 0 prior % 100.0 breach day SPY % -1.43
# RV 2026-11-05 raw 0 prior % 100.0 breach day SPY % -4.41
# vix protected min max 1 1 first start [1 0]
# rv protected min max 0 0 first start [0 0]
# term protected min max 2 2 first start [1 1]
# credit protected min max 1 1 first start [1 0]
# breadth protected min max 1 1 first start [1 0]
# coverage pass count 0
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# vix joint vs passive 0
# rv joint vs passive 20
# term joint vs passive 0
# credit joint vs passive 0
# breadth joint vs passive 0
# primary False
