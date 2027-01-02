"""#21 SPY 85 | 2027-01-02. Reused data, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21ca.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
French (1980) doi:10.1016/0304-405X(80)90021-5 motivates testing
whether exposure reduction can concentrate on weekends during RV alerts.
No SPY opens in frozen panel, cannot separate overnight from intraday.
Use only scheduled Friday closes during #84 RV defense, through next
session close (including Monday holidays). Skip closed Fridays.
Pass if higher end and Sharpe0 and no worse drawdown than BOTH hold
and RV on >=15/20 overlapping starts per era 2019-22 AND 2023-25.
2026 diagnostic. No changes to forecasts. Gross shadow descriptive.
SPY simulation adjusted close t+1 proxy, 6dp shares, $500,
zero cash yield, $1.50+10bp/order assumed. No historical spreads.
"""
import numpy as np
import pandas as pd
import contextlib,io,runpy,hashlib,sys
from risk21br import predict,measure,ledger,stats,schedule

def friday(state,index):
    # state[t] decided at close t, fill t+1, earn t+1 to t+2.
    return state & np.r_[index[1:].weekday==4,False]

def run(d,mirror):
    ix=pd.to_datetime(['2024-05-23','2024-05-24','2024-05-28','2024-05-29'])
    np.testing.assert_array_equal(friday(np.ones(4,bool),ix),[1,0,0,0])
    assert not friday(np.zeros(4,bool),ix).any()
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
        for j in range(20):
            b=t.iloc[j:]
            p=b.price.values
            for k in ['hold']+keys+['fri']:
                name='rv' if k=='fri' else k
                flags=np.zeros(len(b),bool) if k=='hold' else (b.clear & b['p'+name].ge(.2)).values
                st=schedule(flags,True)[0]
                if k=='fri':
                    st=friday(st,b.index)
                nav,n,fees=ledger(p,st)
                if mirror:
                    w=mirror['kural_agirlik'](flags[:-2])[0].copy()
                    if k=='fri':
                        for i,date in enumerate(b.index[1:-1]):
                            if date.day_name()!='Friday':
                                w[i]=1.
                    np.testing.assert_array_equal(w,1-.5*st[:-2])
                    alt,count,cost=mirror['defter2'](p[1:],w)
                    np.testing.assert_allclose(nav,alt,rtol=0,atol=1e-8)
                    assert count==n and abs(cost-fees)<1e-8
                returns=p[2:]/p[1:-1]-1
                gross=500*np.prod(1+returns*(1-.5*st[:-2]))
                if k=='hold':
                    np.testing.assert_allclose(gross,500*p[-1]/p[1])
                if k=='fri':
                    loc=np.flatnonzero(st[:-2])+1
                    check=500*p[-1]/p[1]*np.prod(.5+.5*p[loc]/p[loc+1])
                    np.testing.assert_allclose(gross,check)
                    if j==0:
                        print('Friday intervals and losses',len(loc),sum(p[loc+1]<p[loc]))
                rows.setdefault(k,[]).append(stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0),gross])
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct dailyTargetGross')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        ok=np.ones(20,bool)
        for k in ('hold','rv'):
            diff=np.array(rows['fri'])-np.array(rows[k])
            good=(diff[:,0]>1e-8)&(diff[:,2]>=-1e-8)&(diff[:,3]>1e-8)
            ok &= good
            print('wins vs',k,good.sum(),'median paired net delta',round(np.median(diff[:,0]),3))
            if k=='hold':
                print('gross wins',sum(diff[:,-1]>1e-8),'gross delta',round(np.median(diff[:,-1]),3))
        print('joint',ok.sum())
        passed.append(ok.sum()>=15)
    print('primary',all(passed[:2]))
if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 85 | 84 nakit maliyeti iki dönemde 0/20, Claude abcc7bd6 teyidi.
# 85 başarısız. 76–85 birincil hipotezlerin 8'i başarısız, 2'si geçti.
# İlk başlangıçta 31 ve 8 cuma aralığı. 20 başlangıç bağımsız değil.
# Claude ilk_alarm.py ile olasılıklar ve 420 SPY hesap yolu eşleşti.
# Yeni kuralın Claude tarafından bağımsız tekrarı henüz yok.
# Sonraki soru: Masrafsız cuma farkı tek bir uç hafta sonuna mı bağlı?
# En olumlu tek aralığı dışarıda bırakarak ölç. Kuralı yeniden ayarlama.
# 2019 2022 564 92 probability BS MCB
# vix 0.140908 0.00499
# rv 0.133642 0.008059
# term 0.141332 0.005489
# credit 0.141138 0.00518
# breadth 0.141679 0.005644
# Friday intervals and losses 31 15
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct dailyTargetGross
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966 780.33523
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072 847.41083
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001 899.63218
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072 765.98614
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072 801.36595
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142 773.0679
# fri 715.58 9.51175 -29.18238 0.52878 1.0 -20.90142 64.0 118.965 -51.25654 46.11142 851.91961
# wins vs hold 0 median paired net delta -59.365
# gross wins 20 gross delta 71.584
# wins vs rv 0 median paired net delta -146.315
# joint 0
# 2023 2025 536 55 probability BS MCB
# vix 0.094264 0.002674
# rv 0.093155 0.004581
# term 0.093992 0.003568
# credit 0.094212 0.002631
# breadth 0.094442 0.002654
# Friday intervals and losses 8 4
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct dailyTargetGross
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751 892.62896
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598 843.48138
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175 911.93022
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175 853.26264
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598 843.48138
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175 849.09693
# fri 857.435 19.97916 -19.47239 1.26855 0.0 15.75561 18.0 33.395 -39.2739 43.02085 905.70225
# wins vs hold 0 median paired net delta -29.24
# gross wins 20 gross delta 13.073
# wins vs rv 0 median paired net delta -37.97
# joint 0
# 2026 2026 186 32 probability BS MCB
# vix 0.134629 0.022702
# rv 0.146319 0.007144
# term 0.130985 0.026119
# credit 0.134165 0.023842
# breadth 0.134912 0.019507
# Friday intervals and losses 3 2
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct dailyTargetGross
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084 513.66457
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 520.13045
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084 519.78133
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197 521.91172
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 520.13045
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 520.13045
# fri 501.86 0.41567 -11.45953 0.10506 0.0 0.372 8.0 14.61 -24.15395 51.54197 516.0071
# wins vs hold 0 median paired net delta -7.74
# gross wins 20 gross delta 2.343
# wins vs rv 0 median paired net delta -10.4
# joint 0
# primary False
