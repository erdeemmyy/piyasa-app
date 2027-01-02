"""#21 SPY 92 | 2027-01-02. Historical reuse, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21ch.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Moskowitz & Grinblatt doi:10.1111/0022-1082.00146 motivates sector
momentum. Our hypothesis: relative participation adds information
about narrow rallies beyond VIX. Fixed nine sector ETFs, not stocks.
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
from risk21ce import first,groups
from risk21bb import spans

def candidate(d,year):
    b=predict(d,year)
    s=d.SPY
    sectors=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    rs=sectors.pct_change(20,fill_method=None).gt(s.pct_change(20,fill_method=None),axis=0).mean(axis=1)
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rs=rs)).loc['2008-05-08':]
    assert sectors.rolling(21).count().loc[x.index].eq(21).all().all()
    ratio=sectors.div(s,axis=0)
    np.testing.assert_array_equal(x.rs,ratio.gt(ratio.shift(20)).mean(axis=1).loc[x.index])
    end=s.index.to_series().shift(-21)
    label=(s.shift(-21).rolling(20).min()<=.95*s.shift(-1)).astype(float).where(end.notna())
    tr=x.index[end[x.index]<b.index[0]]
    assert end[tr].max()<b.index[0] and label[tr].notna().all()
    np.testing.assert_equal(b.y.values,label[b.index].values)
    b['rs']=rs.loc[b.index]
    b['prel']=fit(x.loc[tr],label[tr]).predict_proba(x.loc[b.index])[:,1]
    return b

def within(prices,clusters,n):
    hits=[first(prices,g) for g in clusters]
    assert None not in hits
    return np.array([h for h in hits if h<n],int)

def run(d,mirror):
    assert within([100]*5+[94]+[100]*18+[94],[[0],[20]],24).tolist()==[5]
    assert within([100]*5+[94]+[100]*18+[94],[[0,20]],24).tolist()==[5]
    z=pd.concat([candidate(d,y) for y in range(2019,2027)])
    short=candidate(d.loc[:'2024-06-28'],2024)
    np.testing.assert_allclose(z.loc[short.index,'prel'],short.prel,atol=1e-12,rtol=0)
    keys=['vix','rv','term','credit','breadth','rel']
    if mirror:
        X=mirror['X']
        for yr,b in z.groupby(z.index.year):
            dates=b.index[b.y.notna()]
            for k in keys[:-1]:
                other=mirror['tahmin'](X[X.bit<b.index[0]],X.loc[dates],k)
                np.testing.assert_allclose(other,b.loc[dates,'p'+k],rtol=0,atol=1e-8)
    prob=[]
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
        # Exploratory #91 question, unshifted start, cluster definition #89.
        pos=t.index.get_indexer(q.index)
        _,clusters=groups(pos,y)
        hits=within(d.SPY.loc[t.index[0]:].values,[pos[g] for g in clusters],len(t))
        intervals=spans(schedule((t.clear & t.pterm.ge(.2)).values,True)[0])
        for covered in [False,True]:
            starts=[i for i,j in intervals if np.any((hits>i+1)&(hits<=j+1))==covered]
            print('term first hit',covered,'majority at signal',sum(t.rs.iloc[starts]>.5),'of',len(starts))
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
            delta=np.array(rows['rel'])-rows[ref]
            good=(delta[:,0]>0)&(delta[:,2]>=-1e-9)&(delta[:,3]>0)
            if ref!='vix':
                joint &= good
            print('rel vs',ref,'end wins',sum(delta[:,0]>0),'joint',sum(good))
        print('joint vs hold and RV',sum(joint))
    print('primary',all(prob[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 92 | 91 vade brüt 0/20 iki dönemde, Claude a9a805f2 ile teyit.
# 92 başarısız. 76–92 birincil 13 başarısız, 4 geçti. Yeni örneklem yok.
# 2019–22 her iki skor VIX'ten kötü, 2023–25 ikisi de daha iyi.
# Net ortak koşul iki dönemde 0/20. 2026 veri sonu 11 Aralık.
# İlk başlangıçta ilk ihlali kapsamayan vade savunmalarının yalnız
# 3/11'inde sektör çoğunluğu SPY'yi geçti. Kapsayanlarda 3/8.
# 420 yol ve beş eski model Claude ilk_alarm.py ile eşleşti.
# Yeni rel tahmini için karşı teyit yok. sklearn 1.8.0 numpy 2.3.5 pandas 2.2.3
# Sonraki soru: Aynı toplam dalgalanmada negatif getiri karelerinin
# payı RV'nin tahminine yön bilgisi katıyor mu?
# 2019 2022 564 92 BS MCB TP FP (days)
# vix 0.1409076 0.00499 18 105
# rv 0.1336422 0.0080591 22 49
# term 0.1413318 0.005489 10 58
# credit 0.1411384 0.0051797 17 104
# breadth 0.1416794 0.0056444 13 81
# rel 0.1410075 0.0053895 17 99
# term first hit False majority at signal 2 of 7
# term first hit True majority at signal 1 of 5
# median end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142
# rel 792.59 12.38617 -20.89063 0.76293 1.0 -9.25088 29.0 54.645 -31.96655 45.81036
# rel vs hold end wins 20 joint 20
# rel vs rv end wins 0 joint 0
# rel vs vix end wins 20 joint 20
# joint vs hold and RV 0
# 2023 2025 536 55 BS MCB TP FP (days)
# vix 0.0942637 0.0026735 0 15
# rv 0.0931548 0.0045814 2 1
# term 0.0939922 0.0035679 1 30
# credit 0.0942116 0.002631 0 15
# breadth 0.0944416 0.002654 0 16
# rel 0.0924873 0.0022216 3 13
# term first hit False majority at signal 1 of 4
# term first hit True majority at signal 2 of 3
# median end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175
# rel 810.915 17.74001 -19.01676 1.23145 0.0 14.93827 16.0 29.865 -37.534 42.61751
# rel vs hold end wins 0 joint 0
# rel vs rv end wins 0 joint 0
# rel vs vix end wins 20 joint 20
# joint vs hold and RV 0
# 2026 2026 186 32 BS MCB TP FP (days)
# vix 0.1346287 0.0227015 7 6
# rv 0.1463185 0.0071438 0 5
# term 0.1309849 0.0261192 11 10
# credit 0.1341654 0.0238416 7 6
# breadth 0.1349121 0.0195069 7 6
# rel 0.1249836 0.0392171 24 23
# term first hit False majority at signal 1 of 2
# term first hit True majority at signal 2 of 2
# median end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rel 491.025 -1.99991 -12.52523 -0.09137 1.0 -1.795 10.0 18.04 -18.21649 51.54197
# rel vs hold end wins 0 joint 0
# rel vs rv end wins 0 joint 0
# rel vs vix end wins 0 joint 0
# joint vs hold and RV 0
# primary False
