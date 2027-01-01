"""#21 SPY 80 | 2027-01-01. Reused history, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bv.py yahoo.csv
Optional second argument: Claude ilk_alarm.py with siblings.
Menchero 2004 Multiperiod Arithmetic Attribution motivates a
reconciliation check. We use log wealth ratios for exact linking.
#79 RV edge outside 2022? Require positive net relative growth
vs hold on the SAME >=15/20 starts across all four delays BOTH
excluding calendar 2022 daily contributions and removing entire
half-exposure spells touching 2022 (inclusive of exit), recomputing
fees. Diagnostic only: fixed schedule, no refitting, no price splice.
2023-25 independent account restart descriptive, no fresh holdout.
Adjusted close t+1, 6dp, $500, zero cash yield, $1.50+10bp/order.
"""
import numpy as np
import pandas as pd
import contextlib,io,runpy,hashlib,sys
from risk21bu import forecast,ledger,stats,delay,schedule,spans
from risk21bt import measure

def remove(state,years):
    alt=state.copy()
    for a,b in spans(state):
        if (years[a+1:b+2]==2022).any():
            alt[a:b]=False
    assert not alt[:-2][years[1:-1]==2022].any()
    return alt

def link(nav,hold,years):
    daily=np.diff(np.log(nav/hold))
    annual=[]
    for y in np.unique(years[1:]):
        ix=np.flatnonzero(years[1:]==y)
        i,j=ix[0],ix[-1]+1
        val=np.log((nav[j]/nav[i])/(hold[j]/hold[i]))
        assert abs(val-daily[ix].sum())<1e-10
        annual.append(val)
    assert abs(sum(annual)-np.log(nav[-1]/hold[-1]))<1e-10
    return 100*np.expm1([*annual,daily[years[1:]==2022].sum(),
                         daily[years[1:]!=2022].sum(),daily.sum()])

def run(d,mirror):
    h,keys=forecast(d)
    toy=np.array([1,1,0,0,1,0,0],bool)
    np.testing.assert_array_equal(remove(toy,np.array([2021]*3+[2022]+[2023]*3)),
                                  [0,0,0,0,1,0,0])
    for start in ['2021','2023']:
        t=h.loc[start:'2025']
        assert t.index.equals(d.loc[start:'2025'].index)
        q=t[t.clear & t.y.notna()]
        print(start,'to 2025 eligible',len(q),'BS MCB')
        for k,r in zip(keys,measure(q,keys)):
            print(k,*r[:2].round(6))
        rows={}
        for j in range(20):
            b=t.iloc[j:]
            years=b.index.year.to_numpy()
            p=b.price.to_numpy()
            assert np.all(np.isfinite(p)&(p>0))
            def value(state):
                nav,n,fees=ledger(p,state)
                if mirror:
                    alt,count,cost=mirror['defter2'](p[1:],1-.5*state[:-2])
                    np.testing.assert_allclose(nav,alt,atol=1e-8,rtol=0)
                    assert n==count and abs(cost-fees)<1e-8
                return nav,stats(nav,b.index)+[fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)]
            hold,row=value(np.zeros(len(b),bool))
            rows.setdefault('hold',[]).append(row)
            for k in keys:
                flags=(b.clear & b['p'+k].ge(.20)).to_numpy()
                st=schedule(flags,True)[0]
                if mirror:
                    np.testing.assert_array_equal(1-.5*st[:-2],mirror['kural_agirlik'](flags[:-2])[0])
                for a,c in ([(0,0),(1,0),(0,1),(1,1)] if k=='rv' else [(0,0)]):
                    name=k+str(a)+str(c)
                    state=delay(st,a,c)
                    nav,r=value(state)
                    stripped=remove(state,years)
                    alt,s=value(stripped)
                    if start=='2023':
                        np.testing.assert_array_equal(alt,nav)
                    rows.setdefault(name,[]).append(r+list(link(nav,hold,years))+[100*(alt[-1]/hold[-1]-1)])
                    if k=='rv' and start=='2021':
                        rows.setdefault('omit'+name,[]).append(s)
        print('end CAGR DD Sharpe lossYears worstYear fees worstDayUSD lossDayPct | annual relative % by year, 2022, rest, full, omit')
        ok=np.ones(20,bool)
        for k,v in rows.items():
            arr=np.array(v)
            print(k,*np.median(arr,axis=0).round(5))
            if k.startswith('rv'):
                ok &= (arr[:,[-3,-1]]>1e-9).all(axis=1)
        if start=='2021':
            print('same starts',ok.sum(),'pass',ok.sum()>=15)
        else:
            print('restart all timing wins',ok.sum())

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 80 | 78–79 gecikme sonuçları 9ad21ed1 ile teyit edildi.
# 76–80 birincil hipotezler 3 başarısız, 2 geçti. 80 ortak 0/20.
# 2022 takvim katkısı +%7,20, diğer yıllar birlikte -%4,73 göreli.
# Tam koruma dönemleri çıkarılınca 938,95 USD, pasif 958,115 USD.
# 2023 yeniden başlangıç 895,40 ve 886,675 USD, düşüş avantajı yok.
# Claude defter2 ile günlük NAV, ücretler ve adet olarak emirler eşleşti.
# Gerçek makas yok. Başlangıçlar bağımlı. Dönemler geçmişten seçildi.
# Sonraki soru 2023-25 farkı kaç azaltmadan geliyor ve masrafa dayanıyor mu?
# 2021 to 2025 eligible 816 BS MCB
# vix 0.109902 0.003209
# rv 0.103725 0.005596
# term 0.110409 0.003234
# credit 0.110019 0.003177
# breadth 0.110703 0.003526
# end CAGR DD Sharpe lossYears worstYear fees worstDayUSD lossDayPct | annual relative % by year, 2022, rest, full, omit
# hold 958.115 13.9911 -24.49638 0.85185 1.0 -18.17537 4.46 -43.87721 45.31188
# vix00 837.135 10.99325 -19.25775 0.75692 1.0 -11.57212 59.46 -40.02952 45.56809 -11.11557 8.07001 -0.05885 -3.71067 -5.36576 8.07001 -19.04922 -12.5126 -19.25391
# rv00 978.54 14.4752 -18.83878 0.91976 1.0 -12.28369 33.24 -44.81102 45.47282 -4.31775 7.20038 0.82361 0.0 -1.24305 7.20038 -4.729 2.13179 -2.00028
# omitrv00 938.95 13.52441 -24.49638 0.83515 1.0 -18.17537 15.33 -43.00096 45.39237
# rv10 974.19 14.37215 -18.83977 0.91302 1.0 -12.65319 33.21 -44.61259 45.5533 -4.76123 6.7488 0.99111 0.0 -0.96904 6.7488 -4.74929 1.6785 -1.4928
# omitrv10 943.815 13.64288 -24.49638 0.84115 1.0 -18.17537 15.35 -43.22344 45.55288
# rv01 988.08 14.70066 -18.76602 0.93592 1.0 -11.14125 33.28 -45.24723 45.39237 -4.33504 8.59659 0.30454 0.0 -1.03463 8.59659 -5.03673 3.12749 -2.68653
# omitrv01 932.375 13.36386 -24.49638 0.82736 1.0 -18.17537 15.31 -42.70001 45.39237
# rv11 983.615 14.59508 -18.76653 0.92897 1.0 -11.52109 33.25 -45.04338 45.47282 -4.77802 8.13237 0.46788 0.0 -0.76064 8.13237 -5.06013 2.66082 -2.18386
# omitrv11 937.195 13.48158 -24.49638 0.83337 1.0 -18.17537 15.33 -42.9208 45.5533
# term00 791.625 9.67918 -24.62929 0.65996 1.0 -16.58171 47.81 -38.18152 45.5569 -9.70509 1.94766 -2.31969 -3.74949 -4.32234 1.94766 -18.80366 -17.2235 -16.9446
# credit00 795.03 9.83945 -23.14838 0.67548 1.0 -15.88276 55.58 -38.04232 45.56403 -11.11557 2.80186 -0.08922 -3.74 -5.46163 2.80186 -19.17865 -16.91248 -19.25391
# breadth00 809.325 10.21792 -20.90604 0.70453 1.0 -14.12656 51.2 -38.25984 45.59713 -12.68035 4.94816 -0.08468 -3.7371 -4.3066 4.94816 -19.66333 -15.6973 -19.77739
# same starts 0 pass False
# 2023 to 2025 eligible 536 BS MCB
# vix 0.094264 0.002674
# rv 0.093155 0.004581
# term 0.093992 0.003568
# credit 0.094212 0.002631
# breadth 0.094442 0.002654
# end CAGR DD Sharpe lossYears worstYear fees worstDayUSD lossDayPct | annual relative % by year, 2022, rest, full, omit
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 4.39 -40.61063 42.61751
# vix00 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 30.275 -38.59041 42.88598 -0.07957 -3.73187 -5.42337 0.0 -9.0253 -9.0253 -9.0253
# rv00 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 11.715 -41.0099 42.75175 2.29035 0.0 -1.27709 0.0 0.98401 0.98401 0.98401
# rv10 899.45 21.94459 -18.85126 1.39531 0.0 16.23188 11.72 -41.19462 42.88598 2.46289 0.0 -0.99754 0.0 1.44077 1.44077 1.44077
# rv01 889.285 21.47386 -18.78166 1.37249 0.0 16.13912 11.695 -40.73004 42.61751 1.38582 0.0 -1.07663 0.0 0.29436 0.29436 0.29436
# rv11 893.285 21.65959 -18.78058 1.38254 0.0 16.46677 11.705 -40.91296 42.75175 1.55535 0.0 -0.79766 0.0 0.74548 0.74548 0.74548
# term00 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 30.355 -39.37206 42.75175 -0.07957 -3.73187 -4.25091 0.0 -7.89749 -7.89749 -7.89749
# credit00 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 30.275 -38.59041 42.88598 -0.07957 -3.73187 -5.42337 0.0 -9.0253 -9.0253 -9.0253
# breadth00 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 26.595 -38.59041 42.75175 -0.07957 -3.73187 -4.28373 0.0 -7.92906 -7.92906 -7.92906
# restart all timing wins 20
