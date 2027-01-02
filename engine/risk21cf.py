"""#21 SPY 90 | 2027-01-02. Historical reuse, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21cf.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Yuan & Shou doi:10.1371/journal.pbio.3002758 motivate preserving
serial structure. Not TTS or a p-value. Ex post matched calendars:
within each fill year keep endpoint states and ordered lengths of
all defensive runs. Uniform positive compositions of full-risk gaps.
Term timing beyond time spent defensive? Strictly more #89 clusters
protected than >95% of 999 draws for >=15/20 starts in each era.
Secondary net end and Sharpe0 ranks. 2026 diagnostic. No eligibility
constraint on placebos. Same #89 adjusted t+1 proxy, 6dp shares,
$500 cash yield 0, $1.50+10bp/order. No historical spreads.
"""
import contextlib,io,runpy,hashlib,sys
import numpy as np
import pandas as pd
from risk21ce import first,predict,measure,ledger,stats,schedule,groups,weights

def blocks(x):
    return np.diff(np.flatnonzero(np.diff(np.r_[False,x,False])).reshape(-1,2),axis=1).ravel()

def plans(x,years,rng,n):
    out=np.zeros((n,len(x)+2),bool)
    for year in np.unique(years):
        loc=np.flatnonzero(years==year)
        v=x[loc]
        sizes=blocks(v)
        gaps=len(sizes)+1-int(v[0])-int(v[-1])
        if gaps<=1:
            out[:,loc]=v
            continue
        full=len(v)-int(v.sum())
        cuts=np.array([np.sort(rng.choice(full-1,gaps-1,replace=False))+1 for _ in range(n)])
        if v[0]:
            cuts=np.column_stack([np.zeros(n,int),cuts])
        if v[-1]:
            cuts=np.column_stack([cuts,np.full(n,full)])
        offset=loc[0]
        for j,size in enumerate(sizes):
            starts=offset+cuts[:,j]
            out[np.arange(n)[:,None],starts[:,None]+np.arange(size)]=True
            offset+=size
        assert np.all(out[:,loc].sum(axis=1)==v.sum())
        assert np.all(out[:,loc[0]]==v[0]) and np.all(out[:,loc[-1]]==v[-1])
    assert np.all(np.diff(out[:,:-2],axis=1).sum(axis=1)==np.diff(x).sum())
    for row in out[:3]:
        np.testing.assert_array_equal(blocks(row[:-2]),blocks(x))
    return out

def evaluate(p,state,ix):
    nav,exposure=weights(p,state)
    ret=np.diff(nav)/nav[:-1]
    return [sum(exposure[ix]<.6),nav[-1],ret.mean()/ret.std(ddof=1)*np.sqrt(252),
            100*min(nav/np.maximum.accumulate(nav)-1)]

def run(d,mirror):
    for bits in range(64):
        v=np.array(list(map(int,format(bits,'06b'))),bool)
        plans(v,np.ones(6),np.random.default_rng(90),7)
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
        comparisons=[]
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
                if k!='term':
                    continue
                ix=np.array(hits)-j-2
                obs=np.array(evaluate(p,st,ix))
                np.testing.assert_allclose(obs[1:],np.array(rows[k][-1])[[0,3,2]])
                alt=plans(st[:-2],b.index[1:-1].year.values,np.random.default_rng([90,int(a),j]),999)
                sim=np.array([evaluate(p,u,ix) for u in alt])
                ranks=(sim<obs-1e-9).mean(axis=0)*100
                ties=sum(sim[:,0]==obs[0])
                comparisons.append([sum(st[:-2]),obs[0],sim[:,0].mean(),ties,*ranks,*np.median(sim,axis=0)])
        data=np.array(comparisons)
        print('median days hits expected ties strictRanks(hits,end,Sharpe,DD) placeboMedians')
        print(*np.median(data,axis=0).round(5))
        print('min max coverage rank',data[:,4].min(),data[:,4].max())
        print('starts above 95% by metric',*(data[:,4:8]>95).sum(axis=0))
        prob.append(sum(data[:,4]>95)>=15)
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

# Günlük 90 | 89 RV koruma testi 0/20, Claude 802223e1.
# 90 başarısız, 76–90 birincil ölçütlerde 11 başarısız ve 4 geçti.
# Yıl içi alternatifler tekrar edebilir. Sıralama bağları başarı saymaz.
# 39.960 ana + 19.980 tanı takvimi. Bağımsızlık veya p değeri iddiası yok.
# Claude 89 tekrarında 40/40 satır, 90'da 360 temel yol ve ayrıca
# örnek 180 alternatifte günlük pay ve değerler eşleşti.
# Sonraki soru: Vade ile yakalanan ek düşüşler, savunma boyunca
# kaçırılan toparlanma ve ücretlerden önce bile avantaj sağlıyor mu?
# Ek çapraz kontrol kodu (Claude 802223e1 denetim betikleriyle aynı dizinde)
# import sys,contextlib,io,runpy
# from risk21cf import *
# with contextlib.redirect_stdout(io.StringIO()):
#     m=runpy.run_path('ilk_ihlal_pay_kontrol.py')
# for year,end in [(2019,2022),(2023,2025),(2026,2026)]:
#     t=m['T'].loc[str(year):str(end)]
#     for j in range(20):
#         b=t.iloc[j:]
#         p=b.fiyat.values
#         state=m['kural_agirlik']((b.temiz & b.pterm.ge(.2)).values[:-2])[0]==.5
#         sims=plans(state,b.index[1:-1].year.values,np.random.default_rng([90,year,j]),999)
#         for ix in [0,499,998]:
#             u=sims[ix]
#             nav,frac=weights(p,u)
#             a,w=m['DP'](p[1:],1-.5*u[:-2])
#             np.testing.assert_allclose(nav,a,atol=1e-8,rtol=0)
#             np.testing.assert_allclose(frac,w,atol=1e-8,rtol=0)
# print('180 OK')
# 
# 2019 2022 564 clusters 10 BS MCB raw
# vix 0.1409076 0.00499 6
# rv 0.1336422 0.0080591 6
# term 0.1413318 0.005489 4
# credit 0.1411384 0.0051797 5
# breadth 0.1416794 0.0056444 4
# median days hits expected ties strictRanks(hits,end,Sharpe,DD) placeboMedians
# 272.0 5.0 3.03554 75.0 91.34134 83.73373 84.98498 68.01802 3.0 648.045 0.42733 -29.40409
# min max coverage rank 88.78878878878879 92.7927927927928
# starts above 95% by metric 0 0 0 0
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
# median days hits expected ties strictRanks(hits,end,Sharpe,DD) placeboMedians
# 160.0 3.0 1.33083 88.0 90.44044 69.76977 55.65566 50.25025 1.0 798.715 1.21757 -17.50462
# min max coverage rank 89.08908908908909 91.69169169169169
# starts above 95% by metric 0 0 0 0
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
# median days hits expected ties strictRanks(hits,end,Sharpe,DD) placeboMedians
# 100.0 2.0 1.19319 317.5 68.21822 77.72773 77.97798 43.94394 1.0 489.985 -0.10497 -10.60421
# min max coverage rank 65.56556556556556 77.07707707707708
# starts above 95% by metric 0 0 0 0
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
