"""#21 SPY 84 | 2027-01-02. Reused data, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bz.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Can short carry pay extra friction during RV half-weight spells?
Pass if sum of unchanged-ledger gaps >0 on >=15/20 overlapping
starts per era 2019-22 AND 2023-25. 2026 diagnostic. No BIL/SGOV
prices or distributions. No ETF fills. Continuous hurdle only.
91d discount rate proxy ^IRX as of prior session before signal,
constant through spell. No repricing shocks, fund expenses or tax.
https://www.treasurydirect.gov/instit/annceresult/press/preanre/2004/ofcalc6decbill.pdf
SPY simulation adjusted close t+1 proxy, 6dp shares, $500,
zero cash yield, $1.50+10bp/order assumed. No historical spreads.
"""
import numpy as np
import pandas as pd
import contextlib,io,runpy,hashlib,sys
from risk21br import predict,measure,ledger,stats,schedule
from risk21bb import spans
from risk21bo import weights

def hurdle(cash,days,r):
    assert cash>3 and 0<days<=91 and np.isfinite(r)
    carry=days*r/(360-91*r)
    assert abs(carry-((360-(91-days)*r)/(360-91*r)-1))<1e-12
    amount=(cash-1.5)/1.001
    need=(cash+1.5)/(.999*amount)-1
    gap=amount*(1+carry)*.999-1.5-cash
    assert abs(gap-amount*.999*(carry-need))<1e-10
    return 100*carry,100*need,gap,(cash-1.5)*carry-3

def run(d,mirror):
    assert hurdle(250,28,0)[3]==-3
    assert 1.4<hurdle(250,28,.05)[1]<1.42
    rates=d['^IRX'].shift(1)/100
    z=pd.concat([predict(d,yr) for yr in range(2019,2027)])
    keys=['vix','rv','term','credit','breadth']
    for yr,b in z.groupby(z.index.year):
        if mirror:
            X=mirror['X']
            train=X[X.bit<b.index[0]]
            dates=b.index[b.y.notna()]
            for k in keys:
                other=mirror['tahmin'](train,X.loc[dates],k)
                np.testing.assert_allclose(other,z.loc[dates,'p'+k],rtol=0,atol=1e-8)
    passed=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        print(a,c,len(q),int(q.y.sum()),'probability BS MCB')
        for k,r in zip(keys,measure(q,keys)):
            print(k,*r[:2].round(6))
        rows={}
        sums=[]
        for j in range(20):
            b=t.iloc[j:]
            p=b.price.values
            for k in ['hold']+keys:
                flags=np.zeros(len(b),bool) if k=='hold' else (b.clear & b['p'+k].ge(.2)).values
                st=schedule(flags,True)[0]
                nav,n,fees=ledger(p,st)
                if mirror:
                    w=mirror['kural_agirlik'](flags[:-2])[0]
                    np.testing.assert_array_equal(w,1-.5*st[:-2])
                    alt,count,cost=mirror['defter2'](p[1:],w)
                    np.testing.assert_allclose(nav,alt,rtol=0,atol=1e-8)
                    assert count==n and abs(cost-fees)<1e-8
                rows.setdefault(k,[]).append(stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
                if k!='rv':
                    continue
                _,exposure=weights(p,st)
                gaps=np.zeros(2)
                for i,h in spans(st):
                    cash=np.round(nav[i+1]*(1-exposure[i]),2)
                    np.testing.assert_allclose(nav[i+1:h+1]*(1-exposure[i:h]),cash,atol=1e-8,rtol=0)
                    days=(b.index[h+1]-b.index[i+1]).days
                    v=hurdle(cash,days,rates.at[b.index[i]])
                    gaps+=v[2:]
                    if j==0:
                        print('start days cash carry% need% gap$ noSpread$',b.index[i+1].date(),days,cash,*np.round(v,5))
                sums.append(gaps)
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        wins=(np.array(sums)>0).sum(axis=0)
        print('gap and zero-spread gap medians',*np.median(sums,axis=0).round(5),'wins',*wins)
        passed.append(wins[0]>=15)
    print('primary',all(passed[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 84 | 83 kademeli dönüş iki dönemde 0/20, Claude teyit etti.
# 84 başarısız, 76–84 birincil hipotezlerin 7'si başarısız, 2'si geçti.
# Claude ffeaefe5 ilk_alarm.py ile 360 SPY yolu ve olasılıklar doğrulandı.
# Yeni taşıma hesabı bağımsız, ETF getirisi veya portföye eklenen tutar değil.
# Sonraki soru: savunma süresince SPY'nin gecelik ve seans içi kayıpları
# farklı mı? Ham açılış ve bölünme/temettü uyumu kontrol edilmeli.
# 2019 2022 564 92 probability BS MCB
# vix 0.140908 0.00499
# rv 0.133642 0.008059
# term 0.141332 0.005489
# credit 0.141138 0.00518
# breadth 0.141679 0.005644
# start days cash carry% need% gap$ noSpread$ 2020-02-25 28 323.9 0.11852 1.13258 -3.26281 -2.61789
# start days cash carry% need% gap$ noSpread$ 2020-05-07 60 339.51 0.01834 1.08952 -3.61348 -2.93801
# start days cash carry% need% gap$ noSpread$ 2021-03-11 29 445.49 0.00282 0.87724 -3.8746 -2.98748
# start days cash carry% need% gap$ noSpread$ 2021-12-16 29 518.62 0.00387 0.7815 -4.01325 -2.98
# start days cash carry% need% gap$ noSpread$ 2022-04-12 29 488.64 0.0539 0.81727 -3.71125 -2.73742
# start days cash carry% need% gap$ noSpread$ 2022-08-08 29 487.19 0.19272 0.81911 -3.03626 -2.06398
# start days cash carry% need% gap$ noSpread$ 2022-11-15 29 483.43 0.33069 0.82394 -2.37237 -1.40629
# start days cash carry% need% gap$ noSpread$ 2022-12-16 14 464.63 0.16588 0.84926 -3.15863 -2.23176
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142
# gap and zero-spread gap medians -26.83415 -20.24225 wins 0 0
# 2023 2025 536 55 probability BS MCB
# vix 0.094264 0.002674
# rv 0.093155 0.004581
# term 0.093992 0.003568
# credit 0.094212 0.002631
# breadth 0.094442 0.002654
# start days cash carry% need% gap$ noSpread$ 2023-02-14 29 266.85 0.3778 1.33305 -2.52968 -1.9975
# start days cash carry% need% gap$ noSpread$ 2025-01-21 29 410.67 0.34155 0.93486 -2.42278 -1.60247
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175
# gap and zero-spread gap medians -4.98868 -3.68296 wins 0 0
# 2026 2026 186 32 probability BS MCB
# vix 0.134629 0.022702
# rv 0.146319 0.007144
# term 0.130985 0.026119
# credit 0.134165 0.023842
# breadth 0.134912 0.019507
# start days cash carry% need% gap$ noSpread$ 2026-06-30 29 270.93 0.29783 1.31589 -2.73747 -2.19755
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# gap and zero-spread gap medians -2.73907 -2.20242 wins 0 0
# primary False
