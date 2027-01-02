"""#21 SPY 87 | 2027-01-02. Historical reuse, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21cc.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Williamson et al doi:10.1111/1541-0420.00005 motivates inverse
cluster size. Long selloffs can dominate daily RV fitting. Merge
connected overlapping positive 20-session outcome windows in each
purged training fold. Preserve total positive weight and all negatives.
Primary: beat both RV and VIX on ordinary daily Brier AND CORP MCB
in both 2019-22 and 2023-25. Cluster score only ex post sensitivity.
Economic screen: higher net end and Sharpe0, no worse DD vs RV and
hold on >=15/20 starts both eras. Overlapping starts. 2026 diagnostic.
SPY t+1 adjusted close proxy, $500, 6dp shares, cash 0%, $1.50+10bp
per order assumed. No historical spread or opening data.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.isotonic import IsotonicRegression
from risk21ca import predict,measure,ledger,stats,schedule,friday

def groups(pos,y):
    ix=np.flatnonzero(y==1)
    assert len(ix) and np.all(np.diff(pos)>0)
    chunks=np.split(ix,1+np.flatnonzero(np.diff(pos[ix])>=20))
    w=np.ones(len(y))
    for g in chunks:
        w[g]=len(ix)/(len(chunks)*len(g))
    np.testing.assert_allclose(w@y,y.sum())
    np.testing.assert_allclose([w[g].sum() for g in chunks],len(ix)/len(chunks))
    return w,chunks

def candidate(d,year):
    b=predict(d,year)
    s=d.SPY
    x=np.log(s.pct_change().rolling(20).std()).to_frame()
    start=s.index.get_loc(b.index[0])
    tr=np.arange(s.index.get_loc('2008-05-08'),start-21)
    assert tr[-1]+21<start
    path=np.lib.stride_tricks.sliding_window_view(s.values[:start],20)
    y=(path[tr+2].min(axis=1)<=.95*s.values[tr+1]).astype(float)
    w,g=groups(tr,y)
    scaler=StandardScaler().fit(x.iloc[tr])
    X=scaler.transform(x.iloc[tr])
    test=scaler.transform(x.loc[b.index])
    def fit(weight):
        return LogisticRegression().fit(X,y,sample_weight=weight).predict_proba(test)[:,1]
    np.testing.assert_allclose(fit(None),b.prv,atol=1e-9)
    b['pevent']=fit(w)
    print(year,'train positives clusters max',int(y.sum()),len(g),max(map(len,g)))
    return b

def run(d,mirror):
    w,g=groups(np.array([0,19,39,40]),np.array([1.,1.,1.,0.]))
    np.testing.assert_allclose(w,[.75,.75,1.5,1])
    z=pd.concat([candidate(d,y) for y in range(2019,2027)])
    keys=['vix','rv','term','credit','breadth','event']
    if mirror:
        X=mirror['X']
        for yr,b in z.groupby(z.index.year):
            dates=b.index[b.y.notna()]
            for k in keys[:-1]:
                other=mirror['tahmin'](X[X.bit<b.index[0]],X.loc[dates],k)
                np.testing.assert_allclose(other,b.loc[dates,'p'+k],rtol=0,atol=1e-8)
    prob=[]
    trade=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        eligible=t.loc[t.clear,"pevent"]
        print(a,"eligible max and flags",round(eligible.max(),7),int(eligible.ge(.2).sum()))
        y=q.y.values
        w,g=groups(t.index.get_indexer(q.index),y)
        print(a,c,len(q),'positive windows per cluster',list(map(len,g)))
        daily=measure(q,keys)[:,:2]
        print('daily BS MCB then descriptive equal-cluster BS MCB')
        for k,r in zip(keys,daily):
            p=q['p'+k].values
            iso=IsotonicRegression().fit_transform(p,y,sample_weight=w)
            bs=np.average((p-y)**2,weights=w)
            check=((p[y==0]**2).sum()+y.sum()*np.mean([np.mean((1-p[h])**2) for h in g]))/len(y)
            np.testing.assert_allclose(check,bs)
            print(k,*np.round([*r,bs,bs-np.average((iso-y)**2,weights=w)],7))
        prob.append(np.all(daily[-1]<daily[:2]))
        rows={}
        old=[]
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
                if k=='rv':
                    f=friday(st,b.index)
                    loc=np.flatnonzero(f[:-2])
                    f[loc[np.argmin((p[2:]/p[1:-1])[loc])]]=False
                    old.append(ledger(p,f)[0][-1])
                rows.setdefault(k,[]).append(stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
        print('86 corrected net median',np.median(old))
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        ok=np.ones(20,bool)
        for k in ['rv','hold']:
            delta=np.array(rows['event'])-rows[k]
            ok &= (delta[:,0]>1e-8)&(delta[:,2]>=-1e-8)&(delta[:,3]>1e-8)
            print('higher end vs',k,sum(delta[:,0]>1e-8))
        trade.append(ok.sum()>=15)
        print('joint',ok.sum())
    print('primary',all(prob[:2]),'economic',all(trade[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 87 | 86 brüt geçti, net 0/20. Claude 4ce9af33 rapor
# düzeltmesindeki üç son değeri yeniden hesapladım.
# 87 iki ölçütte de başarısız. 76–87 birincil 9 başarısız, 3 geçti.
# Claude ilk_alarm.py ile 420 defter yolu eşleşti. Yeni eğitim
# ağırlıklarının bağımsız teyidi yok. Kümeler bağımsızlık kanıtı değil.
# Sonraki soru: RV'nin düşük Brier skoru düşüşleri yakalamaktan mı
# yoksa sakin günlerde yanlış alarmları azaltmaktan mı kaynaklanıyor?
# Eşik ayarlamadan sınıf bazlı Brier katkısını ayrıştır.
# 2019 train positives clusters max 463 20 120
# 2020 train positives clusters max 491 22 120
# 2021 train positives clusters max 551 26 120
# 2022 train positives clusters max 553 27 120
# 2023 train positives clusters max 674 31 120
# 2024 train positives clusters max 702 33 120
# 2025 train positives clusters max 720 35 120
# 2026 train positives clusters max 763 37 120
# 2019 eligible max and flags 0.1990582 0
# 2019 2022 564 positive windows per cluster [4, 11, 19, 4, 9, 2, 18, 1, 15, 9]
# daily BS MCB then descriptive equal-cluster BS MCB
# vix 0.1409076 0.00499 0.1382673 0.0040284
# rv 0.1336422 0.0080591 0.1349762 0.0091484
# term 0.1413318 0.005489 0.1391399 0.0045294
# credit 0.1411384 0.0051797 0.1386538 0.0038204
# breadth 0.1416794 0.0056444 0.1390255 0.0054661
# event 0.1362763 0.002446 0.1368152 0.0024112
# 86 corrected net median 674.11
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142
# event 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# higher end vs rv 0
# higher end vs hold 0
# joint 0
# 2023 eligible max and flags 0.1954733 0
# 2023 2025 536 positive windows per cluster [7, 10, 4, 14, 18, 2]
# daily BS MCB then descriptive equal-cluster BS MCB
# vix 0.0942637 0.0026735 0.0943915 0.0028397
# rv 0.0931548 0.0045814 0.0918164 0.0055676
# term 0.0939922 0.0035679 0.0947605 0.0040969
# credit 0.0942116 0.002631 0.094341 0.0027925
# breadth 0.0944416 0.002654 0.0945578 0.0028757
# event 0.0965544 0.0103661 0.0961113 0.0128594
# 86 corrected net median 854.56
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175
# event 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# higher end vs rv 0
# higher end vs hold 0
# joint 0
# 2026 eligible max and flags 0.1850492 0
# 2026 2026 186 positive windows per cluster [15, 17]
# daily BS MCB then descriptive equal-cluster BS MCB
# vix 0.1346287 0.0227015 0.1341025 0.0241324
# rv 0.1463185 0.0071438 0.1460712 0.0071315
# term 0.1309849 0.0261192 0.130389 0.0273645
# credit 0.1341654 0.0238416 0.1336458 0.0253222
# breadth 0.1349121 0.0195069 0.1343939 0.021025
# event 0.1428637 0.0036889 0.1427955 0.0038557
# 86 corrected net median 503.215
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# event 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# higher end vs rv 0
# higher end vs hold 0
# joint 0
# primary False economic False
