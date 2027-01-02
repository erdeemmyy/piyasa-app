"""#21 SPY 94 | 2027-01-02. Frozen #93, historical reuse.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21cj.py yahoo.csv
Optional second arg: Claude 6c953d64 denetim/sektor_cift_stres_kontrol.py with siblings.
Saito & Rehmsmeier doi:10.1371/journal.pone.0118432 motivates precision-recall.
Does sector stress rank positives higher beyond a shift of probabilities?
Require strictly higher average precision vs VIX and RV in BOTH periods.
Delete each cluster of overlapping positive windows separately for sensitivity,
without refitting. Also compare within years to check cross-fold effects.
2026 diagnostic. No trading change. #93 ledger, $500, t+1 adjusted close
proxy, 6dp shares, cash 0%, $1.50+10bp/order scenario. No historical quotes.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score
from risk21ci import candidate,measure,ledger,stats,schedule
from risk21cc import groups

def ap(y,p):
    if not 0<sum(y)<len(y):
        return np.nan
    # Precision at each positive with the complete tied score group.
    result=np.mean([y[p>=v].mean() for v in p[y==1]])
    np.testing.assert_allclose(result,average_precision_score(y,p),atol=1e-12,rtol=0)
    return result

def run(d,mirror):
    assert np.isnan(ap(np.zeros(3),np.ones(3)))
    np.testing.assert_allclose(ap(np.array([1,0,1]),np.array([2,2,1])),7/12)
    z=pd.concat([candidate(d,y) for y in range(2019,2027)])
    keys=['vix','rv','term','credit','breadth','pair']
    if mirror:
        for k in keys:
            other=mirror['T']['pcift' if k=='pair' else 'p'+k]
            dates=z.index[z.y.notna()]
            np.testing.assert_allclose(other.loc[dates],z.loc[dates,'p'+k],atol=1e-8,rtol=0)
    prob=[]
    economic=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        y=q.y.values
        m=measure(q,keys)[:,:2]
        _,clusters=groups(t.index.get_indexer(q.index),y)
        def scores(b):
            return np.array([ap(b.y.values,b['p'+k].values) for k in keys])
        base=scores(q)
        prob.append((base[-1]>base[:2]).all())
        print(a,c,len(q),int(y.sum()),'clusters',len(clusters),'AP BS MCB meanP')
        for k,v,r in zip(keys,base,m):
            print(k,round(v,7),*r.round(7),round(q['p'+k].mean(),7))
        deleted=np.stack([scores(q.drop(q.index[g])) for g in clusters])
        years=np.stack([scores(b) for _,b in q.groupby(q.index.year)])
        for label,arr in [('delete',deleted),('year',years)]:
            for j in [0,1]:
                gap=arr[:,-1]-arr[:,j]
                print(label,'pair vs',keys[j],sum(gap>0),'of',sum(np.isfinite(gap)),gap.round(5))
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

# Günlük 94 | 93 Brier ve MCB iki dönemde VIX'ten iyi ama net koşul
# 0/20. Claude 3dc559d4 açık teyit verdi. 94 sıralama başarısız.
# 76–94 toplam 15 başarısız, 4 geçti. Aynı geçmiş veri, 2026 11 Aralık'a
# kadar yalnız tanı. AP kıyası eşik ayarından bağımsız, çıkarma testleri
# bağımsız örneklem veya anlamlılık testi değildir. Yıllar kronolojik.
# 2023–25 VIX'e göre MCB kazancı 0.0004653, Brier kazancı 0.0003315.
# CORP ayrıştırmasında ayırt etme kaybı yaklaşık 0.0001338.
# 6 modelin olgun tahminleri ve 420 yol Claude tekrarıyla aynı.
# Sonraki soru: RV'nin sıralama üstünlüğü yıllar arasında farklı
# olasılık düzeylerinden mi geliyor? Yıl içi eşleştirilmiş sıralama
# ile yıllar arası karşılaştırmaların katkısını ayır.
# 2019 2022 564 92 clusters 10 AP BS MCB meanP
# vix 0.1600887 0.1409076 0.00499 0.1591734
# rv 0.2449394 0.1336422 0.0080591 0.1369184
# term 0.1579302 0.1413318 0.005489 0.1381957
# credit 0.1578043 0.1411384 0.0051797 0.1586293
# breadth 0.1507394 0.1416794 0.0056444 0.1510504
# pair 0.1602345 0.1396231 0.004102 0.150348
# delete pair vs vix 8 of 10 [ 0.00018  0.00019 -0.00501  0.00066  0.00161  0.00016 -0.00258  0.00046
#   0.00259  0.00171]
# delete pair vs rv 0 of 10 [-0.08947 -0.09515 -0.0829  -0.07942 -0.11614 -0.08718 -0.05095 -0.08317
#  -0.05614 -0.05699]
# year pair vs vix 2 of 4 [-0.00047  0.00166  0.00443 -0.02327]
# year pair vs rv 2 of 4 [ 2.3000e-04 -4.1370e-02 -5.1971e-01  3.8040e-02]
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
# 2023 2025 536 55 clusters 6 AP BS MCB meanP
# vix 0.1018132 0.0942637 0.0026735 0.1293634
# rv 0.1527347 0.0931548 0.0045814 0.1280585
# term 0.1105393 0.0939922 0.0035679 0.130639
# credit 0.1026774 0.0942116 0.002631 0.1294214
# breadth 0.0994763 0.0944416 0.002654 0.130045
# pair 0.0994977 0.0939322 0.0022082 0.1269346
# delete pair vs vix 0 of 6 [-0.00052 -0.0025  -0.00233 -0.00254 -0.00228 -0.00279]
# delete pair vs rv 0 of 6 [-0.00955 -0.04846 -0.05484 -0.07187 -0.08498 -0.05251]
# year pair vs vix 0 of 3 [-0.00068 -0.0029  -0.00119]
# year pair vs rv 1 of 3 [-0.22489  0.00323 -0.01303]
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
# 2026 2026 186 32 clusters 2 AP BS MCB meanP
# vix 0.4494847 0.1346287 0.0227015 0.1464619
# rv 0.1517198 0.1463185 0.0071438 0.132353
# term 0.4881846 0.1309849 0.0261192 0.1416939
# credit 0.4623874 0.1341654 0.0238416 0.1468087
# breadth 0.4265904 0.1349121 0.0195069 0.1476216
# pair 0.4340288 0.1369174 0.0218139 0.1407867
# delete pair vs vix 0 of 2 [-0.01005 -0.01253]
# delete pair vs rv 2 of 2 [0.0577  0.42958]
# year pair vs vix 0 of 1 [-0.01546]
# year pair vs rv 1 of 1 [0.28231]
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
