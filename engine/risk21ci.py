"""#21 SPY 93 | 2027-01-02. Historical reuse, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21ci.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Bae, Karolyi & Stulz doi:10.3386/w7913 motivates co-exceedances.
Our proxy: average fraction of sector pairs simultaneously below
own lagged 252-day 5th percentile over 20 days. Broad extreme losses
may flag stress beyond log VIX. Fixed nine ETFs, not index constituents.
2019-22 and 2023-25 must each beat VIX and RV on Brier and CORP MCB
on clear dates. Separate joint higher net end and Sharpe0, no worse
drawdown vs RV and hold on >=15/20 overlapping starts in both eras.
2026 diagnostic. p>=20% when clear, half for 20 sessions, no renewal
during spell. Adjusted next close proxy, $500, 6dp shares, cash 0%,
$1.50+10bp/order scenario. No actual historical quotes or vintage data.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
from risk21ce import predict,measure,ledger,stats,schedule
from risk21bi import fit
def boundary_check(d):
    # Optional Claude 25b28fd9 denetim/ihlal_ortak.py on PYTHONPATH.
    from ihlal_ortak import ilk_ihlal
    p=d.SPY.values
    count=0
    for o in np.flatnonzero(d.index.year>=2019):
        if o+21>=len(p):
            break
        indices=np.flatnonzero(p[o+2:o+22]<=.95*p[o+1])
        hit=int(indices[0])+2 if len(indices) else None
        for n in range(1,23):
            outside=hit is not None and hit>=n
            assert ilk_ihlal(p,o,n,[0])==(None if outside else hit,outside)
            count+=1
    return count

def stress(sectors):
    r=sectors.pct_change(fill_method=None)
    cutoff=r.shift(1).rolling(252).quantile(.05)
    bad=r.lt(cutoff)
    n=bad.sum(axis=1)
    pair=(n*(n-1)/72).where(cutoff.notna().all(axis=1)&r.notna().all(axis=1))
    # Direct enumeration independent of count formula.
    from itertools import combinations
    explicit=sum((bad[i]&bad[j]).astype(int) for i,j in combinations(bad,2))/36
    np.testing.assert_array_equal(pair.dropna(),explicit.loc[pair.dropna().index])
    return pair.rolling(20).mean()

def candidate(d,year):
    b=predict(d,year)
    s=d.SPY
    sectors=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),joint=stress(sectors))).loc['2008-05-08':]
    assert np.isfinite(x.values).all() and x.joint.between(0,1).all()
    end=s.index.to_series().shift(-21)
    label=(s.shift(-21).rolling(20).min()<=.95*s.shift(-1)).astype(float).where(end.notna())
    tr=x.index[end[x.index]<b.index[0]]
    assert end[tr].max()<b.index[0] and label[tr].notna().all()
    np.testing.assert_equal(b.y.values,label[b.index].values)
    b['ppair']=fit(x.loc[tr],label[tr]).predict_proba(x.loc[b.index])[:,1]
    return b

def run(d,mirror):
    demo=pd.DataFrame(np.ones((274,9)))
    demo.iloc[-1,:3]=.8
    assert np.isclose(stress(demo).iloc[-1],3/36/20)
    assert stress(demo).iloc[-2]==0
    assert stress(demo.iloc[:-1]).iloc[:-1].isna().all()
    z=pd.concat([candidate(d,y) for y in range(2019,2027)])
    short=candidate(d.loc[:'2024-06-28'],2024)
    np.testing.assert_allclose(z.loc[short.index,'ppair'],short.ppair,atol=1e-12,rtol=0)
    keys=['vix','rv','term','credit','breadth','pair']
    if mirror:
        X=mirror['X']
        for yr,b in z.groupby(z.index.year):
            dates=b.index[b.y.notna()]
            for k in keys[:-1]:
                other=mirror['tahmin'](X[X.bit<b.index[0]],X.loc[dates],k)
                np.testing.assert_allclose(other,b.loc[dates,'p'+k],rtol=0,atol=1e-8)
    prob=[]
    economic=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        y=q.y.values
        m=measure(q,keys)[:,:2]
        prob.append((m[-1]<m[:2]).all())
        print(a,c,len(q),int(y.sum()),'BS MCB TP FP (days)')
        for k,r in zip(keys,m):
            f=q['p'+k].ge(.2).values
            print(k,*r.round(7),int(y[f].sum()),int((1-y[f]).sum()))
        rows={}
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
        print('median end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        joint=np.ones(20,bool)
        for ref in ['hold','rv','vix']:
            delta=np.array(rows['pair'])-rows[ref]
            good=(delta[:,0]>0)&(delta[:,2]>=-1e-9)&(delta[:,3]>0)
            if ref!='vix':
                joint &= good
            print('pair vs',ref,'end wins',sum(delta[:,0]>0),'joint',sum(good))
        economic.append(sum(joint)>=15)
        print('joint vs hold and RV',sum(joint))
    print('primary',all(prob[:2]),'economic',all(economic[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 93 | 92 göreli genişlik iki dönemde ortak 0/20, Claude teyit etti.
# Negatif kare payı 67 ve 69'da sınandığı için tekrar edilmedi.
# 93 başarısız. 76–93 birincil 14 başarısız, 4 geçti. Aynı geçmiş veri.
# VIX'e göre BS ve MCB iki dönemde düştü, RV'nin BS'si yine düşük.
# 2023–25 dört alarm günü de yanlış. TP/FP bağımsız olay sayısı değildir.
# 2026 11 Aralık'a kadar tanısal. 420 net yol ve beş eski tahmin
# Claude ilk_alarm.py ile aynı. Yeni tahmin için karşı teyit yok.
# boundary_check(d) 43494 eşleşme, d ana işlevdeki veri. Sıfır olay
# içeren dönemlerin başarı ölçümünü bu kontrol kapsamıyor.
# Sonraki soru: Yanlış alarm azalması sadece genel olasılık düşüşü mü?
# Sıralamayı iki dönemde ortalama kesinlik (AP) ile karşılaştır.
# 2019 2022 564 92 BS MCB TP FP (days)
# vix 0.1409076 0.00499 18 105
# rv 0.1336422 0.0080591 22 49
# term 0.1413318 0.005489 10 58
# credit 0.1411384 0.0051797 17 104
# breadth 0.1416794 0.0056444 13 81
# pair 0.1396231 0.004102 11 68
# median end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142
# pair 709.795 9.28671 -24.56136 0.57802 1.0 -18.42924 22.0 41.58 -32.98251 46.01107
# pair vs hold end wins 0 joint 0
# pair vs rv end wins 0 joint 0
# pair vs vix end wins 0 joint 0
# joint vs hold and RV 0
# 2023 2025 536 55 BS MCB TP FP (days)
# vix 0.0942637 0.0026735 0 15
# rv 0.0931548 0.0045814 2 1
# term 0.0939922 0.0035679 1 30
# credit 0.0942116 0.002631 0 15
# breadth 0.0944416 0.002654 0 16
# pair 0.0939322 0.0022082 0 4
# median end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175
# pair 844.575 19.36838 -19.70555 1.25908 0.0 12.29502 8.0 15.77 -39.66684 42.61751
# pair vs hold end wins 0 joint 0
# pair vs rv end wins 0 joint 0
# pair vs vix end wins 20 joint 0
# joint vs hold and RV 0
# 2026 2026 186 32 BS MCB TP FP (days)
# vix 0.1346287 0.0227015 7 6
# rv 0.1463185 0.0071438 0 5
# term 0.1309849 0.0261192 11 10
# credit 0.1341654 0.0238416 7 6
# breadth 0.1349121 0.0195069 7 6
# pair 0.1369174 0.0218139 6 4
# median end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# pair 510.385 2.30053 -11.45953 0.22464 0.0 2.077 4.0 7.49 -24.56301 51.10141
# pair vs hold end wins 20 joint 20
# pair vs rv end wins 0 joint 0
# pair vs vix end wins 20 joint 20
# joint vs hold and RV 0
# primary False economic False
