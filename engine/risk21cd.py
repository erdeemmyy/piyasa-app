"""#21 SPY 88 | 2027-01-02. Historical reuse, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21cd.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Lerch et al arxiv 1512.09244. Outcome contributions diagnose the
full Brier difference, never rank forecasts on positive cases alone.
Primary RV detection claim vs VIX requires lower overall BS, lower
positive squared loss and no fewer positive clusters with any >=20%
flag in BOTH 2019-22 and 2023-25. 2026 diagnostic only. Clusters
from #87 are overlapping positive forecast windows, not independent.
Raw flags before cooldown. Separate net simulation with 20-session
half exposure from next adjusted close proxy, $500, 6dp shares,
cash 0%, $1.50+10bp/order scenario. No historical spreads.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
from risk21cc import predict,measure,ledger,stats,schedule,groups

def attribution(y,p,ref,g):
    event=y==1
    gain=(ref-y)**2-(p-y)**2
    flag=p>=.2
    pos=gain[event].sum()/len(y)
    neg=gain[~event].sum()/len(y)
    tp=sum(flag & event)
    fp=sum(flag & ~event)
    hits=sum(flag[h].any() for h in g)
    # Discordant flag dates relative to VIX. Fixed threshold implies
    # FP weight 0.20/(1-0.20) for this descriptive decision score.
    score=(tp-.25*fp)/len(y)
    np.testing.assert_allclose(score,np.mean(flag*(y-.2)/.8),atol=1e-12)
    return pos,neg,tp,fp,hits,score

def run(d,mirror):
    y=np.array([1.,1.,0.])
    toy=attribution(y,np.array([.2,.1,.3]),np.array([.1,.1,.2]),[np.array([0,1])])
    np.testing.assert_allclose(toy,[.17/3,-.05/3,1,1,1,.25])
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
        print(a,c,len(q),int(y.sum()),len(g),'BS MCB eventGain nonEventGain TP FP hits score')
        out={}
        for k,r in zip(keys,daily):
            p=q['p'+k].values
            u=attribution(y,p,q.pvix.values,g)
            np.testing.assert_allclose(sum(u[:2]),daily[0,0]-r[0],atol=1e-12)
            out[k]=u
            print(k,*np.round([*r,*u],8))
        prob.append(daily[1,0]<daily[0,0] and out['rv'][0]>0 and out['rv'][4]>=out['vix'][4])
        for h in g:
            print(q.index[h[0]].date(),len(h),'flag counts',*[int(q['p'+k].iloc[h].ge(.2).sum()) for k in keys])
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

# Günlük 88 | 87 küme ağırlıklı eğitim sıfır alarm, Claude 79dc47ec teyidi.
# 88 dar ölçüt geçti. 76–88 kapsamında 9 başarısız, 4 geçti.
# RV'nin VIX'e göre Brier kazancında düşüş olmayan pencerelerin
# payı %97,6 ve %38,9. MCB iki dönemde de kötü. Alarm günleri
# bağımsız değil. 2026 tanısında RV iki kümeyi de kaçırdı.
# Claude ilk_alarm.py ile olasılıklar ve 360 yol eşleşti.
# Sonraki soru: 20 seanslık savunma başladıktan sonra kaç kümenin
# ilk gerçek %5 ihlal gününde pozisyon fiilen azaltılmıştı?
# 2019 2022 564 92 10 BS MCB eventGain nonEventGain TP FP hits score
# vix 0.14090764 0.00499004 0.0 0.0 18.0 105.0 6.0 -0.01462766
# rv 0.13364219 0.00805913 0.0001772 0.00708825 22.0 49.0 6.0 0.01728723
# term 0.14133182 0.00548899 -0.00607012 0.00564593 10.0 58.0 4.0 -0.00797872
# credit 0.14113843 0.00517973 -0.00038364 0.00015285 17.0 104.0 5.0 -0.01595745
# breadth 0.1416794 0.00564443 -0.00306157 0.00228981 13.0 81.0 4.0 -0.01285461
# 2019-04-29 4 flag counts 0 0 0 0 0
# 2019-07-10 11 flag counts 0 0 0 0 0
# 2020-01-28 19 flag counts 1 1 1 1 1
# 2020-06-04 4 flag counts 4 4 4 4 4
# 2020-08-24 9 flag counts 9 0 4 9 7
# 2021-09-01 2 flag counts 0 0 0 0 0
# 2021-12-21 18 flag counts 0 5 0 0 0
# 2022-04-11 1 flag counts 1 1 0 0 1
# 2022-08-05 15 flag counts 2 5 0 2 0
# 2022-11-22 9 flag counts 1 6 1 1 0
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
# 2023 2025 536 55 6 BS MCB eventGain nonEventGain TP FP hits score
# vix 0.09426369 0.00267355 0.0 0.0 0.0 15.0 0.0 -0.00699627
# rv 0.09315477 0.00458136 0.00067751 0.00043142 2.0 1.0 1.0 0.00326493
# term 0.09399222 0.00356791 0.00090595 -0.00063448 1.0 30.0 1.0 -0.01212687
# credit 0.09421164 0.00263104 4.83e-05 3.76e-06 0.0 15.0 0.0 -0.00699627
# breadth 0.09444155 0.00265403 7.176e-05 -0.00024962 0.0 16.0 0.0 -0.00746269
# 2023-02-08 7 flag counts 0 2 0 0 0
# 2023-08-29 10 flag counts 0 0 0 0 0
# 2024-03-20 4 flag counts 0 0 0 0 0
# 2024-07-05 14 flag counts 0 0 0 0 0
# 2025-02-04 18 flag counts 0 0 1 0 0
# 2025-10-27 2 flag counts 0 0 0 0 0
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
# 2026 2026 186 32 2 BS MCB eventGain nonEventGain TP FP hits score
# vix 0.13462867 0.02270151 0.0 0.0 7.0 6.0 1.0 0.02956989
# rv 0.14631854 0.00714378 -0.01325 0.00156014 0.0 5.0 0.0 -0.00672043
# term 0.13098492 0.02611917 0.00235652 0.00128724 11.0 10.0 2.0 0.04569892
# credit 0.13416536 0.02384164 0.00047326 -9.94e-06 7.0 6.0 1.0 0.02956989
# breadth 0.13491213 0.01950692 8.892e-05 -0.00037237 7.0 6.0 1.0 0.02956989
# 2026-02-19 15 flag counts 7 0 9 7 7
# 2026-10-07 17 flag counts 0 0 2 0 0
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
# primary True
