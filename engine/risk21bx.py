"""#21 SPY 82 | 2027-01-01. Reused data, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bx.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
BIS Basel CRE35 probability x severity analogy, NOT credit estimation.
Target: worst closing loss vs next close over 20 sessions if >=5%,
zero otherwise. Preserve RV probabilities. Estimate severity by OLS
on past breaches using log VIX + log VIX/VIX3M (near term stress).
Require lower expected-loss MSE vs constant training severity AND
VIX alone in both eras. Other features descriptive. Require higher
end and Sharpe0 with no deeper DD vs hold and RV on >=15/20 starts
in each era. Half position for 20 sessions when expected loss >=
.20 x training mean severity on clear days. 2026 diagnostic only.
Next adjusted close proxy, six decimals, $500, zero cash interest,
$1.50 + 10bp/order. No historical quotes for actual spreads.
"""
import numpy as np
import pandas as pd
import contextlib,io,runpy,hashlib,sys
from sklearn.linear_model import LinearRegression
from risk21br import predict,measure,ledger,stats,schedule
from risk21bb import spans

def run(d,mirror):
    s=d.SPY
    sectors=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rv=np.log(s.pct_change().rolling(20).std()),
        term=np.log(d['^VIX']/d['^VIX3M']),credit=np.log(d.HYG/d.IEF).diff(20),
        breadth=sectors.gt(sectors.rolling(50).mean()).mean(axis=1))).loc['2008-05-08':]
    assert np.isfinite(x).all().all() and sectors.loc[x.index].notna().all().all()
    end=s.index.to_series().shift(-21)
    low=s.shift(-21).rolling(20).min()
    loss=(1-low/s.shift(-1)).where(low<=.95*s.shift(-1),0).where(end.notna())
    p=s.values
    direct=[max(0,1-min(p[i+2:i+22])/p[i+1]) for i in range(len(p)-21)]
    np.testing.assert_allclose(loss.iloc[:-21],np.where(np.array(direct)>=.05,direct,0))
    z=pd.concat([predict(d,yr) for yr in range(2019,2027)])
    z['loss']=loss
    keys=list(x)
    assert z.y.isna().equals(z.loss.isna())
    assert z.y.fillna(0).eq(z.loss.gt(0)).all()
    for yr,b in z.groupby(z.index.year):
        tr=x.index[end[x.index]<b.index[0]]
        assert end[tr].max()<b.index[0] and loss[tr].notna().all()
        pos=tr[loss[tr]>0]
        avg=loss[pos].mean()
        z.loc[b.index,'constant']=avg*b.prv
        z.loc[b.index,'threshold']=.2*avg
        for k in keys:
            cols=[k] if k in ('vix','rv') else ['vix',k]
            a=x.loc[pos,cols].values
            u=x.loc[b.index,cols].values
            y=loss[pos].values
            severity=LinearRegression().fit(a,y).predict(u)
            beta=np.linalg.lstsq(np.c_[np.ones(len(a)),a],y,rcond=None)[0]
            np.testing.assert_allclose(severity,beta[0]+u@beta[1:],rtol=0,atol=1e-10)
            z.loc[b.index,'el_'+k]=b.prv*severity.clip(.05,1)
        if mirror:
            X=mirror['X']
            train=X[X.bit<b.index[0]]
            dates=b.index[b.y.notna()]
            assert train.index.equals(tr)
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
        err={}
        print('expected loss MSE in squared percentage points, mean bias pp')
        for k in ['constant']+['el_'+k for k in keys]:
            delta=100*(q[k]-q.loss)
            err[k]=(delta**2).mean()
            print(k,round(err[k],6),round(delta.mean(),6))
        t=t.copy()
        t['trigger']=t.el_term.ge(t.threshold)
        print('changed candidate days',sum(t.clear & (t.prv.ge(.2)!=t.trigger)))
        rows={}
        for j in range(20):
            b=t.iloc[j:]
            def account(st):
                nav,n,fees=ledger(b.price.values,st)
                if mirror:
                    alt,count,cost=mirror['defter2'](b.price.values[1:],1-.5*st[:-2])
                    np.testing.assert_allclose(nav,alt,rtol=0,atol=1e-8)
                    assert count==n and abs(cost-fees)<1e-8
                return stats(nav,b.index)+[n,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)]
            for k in ['hold','rv','severity']:
                f=np.zeros(len(b),bool) if k=='hold' else (b.clear & (b.trigger if k=='severity' else b.prv.ge(.2))).values
                state=schedule(f,True)[0]
                if mirror:
                    np.testing.assert_array_equal(1-.5*state[:-2],mirror['kural_agirlik'](f[:-2])[0])
                r=account(state)
                rows.setdefault(k,[]).append(r)
                if j==0 and k in ('rv','severity'):
                    for i,h in spans(state):
                        alt=state.copy()
                        alt[i:h]=False
                        print(k,b.index[i+1].date(),b.index[h+1].date(),'end effect',round(r[0]-account(alt)[0],2))
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        ok=np.ones(20,bool)
        for k in ('rv','hold'):
            delta=np.array(rows['severity'])-np.array(rows[k])
            good=(delta[:,0]>1e-9)&(delta[:,2]>=-1e-9)&(delta[:,3]>1e-9)
            ok &= good
            print('wins vs',k,good.sum())
        passed.append([err['el_term']<min(err['constant'],err['el_vix']),ok.sum()>=15])
        print('joint',ok.sum())
    print('primary and economic',np.all(passed[:2],axis=0))

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    mirror=None
    if len(sys.argv)>2:
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            mirror=runpy.run_path(sys.argv.pop())
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6),mirror)

# Günlük 82 | 81 sektör trendi 0/20, Claude 8b67d451 teyidi.
# 76–82 birincil hipotezler 5 başarısız, 2 geçti. 82 iki ölçütte başarısız.
# 2019–22 MSE 20,066→20,188, 2023–25 4,581→4,414. Ekonomik 0/20 iki kez.
# 2023–25 ilk başlangıçta üç koruma da net son değeri düşürdü.
# Olasılık sabit RV, diğer Brier ve MCB ayrı karşılaştırma modelleridir.
# Doğrulama: doğrudan 20 kapanış, lstsq, Claude tahmin ve defter2.
# Yalnız olgun sonuçlar. Başlangıçlar bağımlı. 2026 11 Aralık'a kadar.
# Sonraki soru, koruma sırasında erken toparlanma maliyeti ne kadar?
# 2019 2022 564 92 probability BS MCB
# vix 0.140908 0.00499
# rv 0.133642 0.008059
# term 0.141332 0.005489
# credit 0.141138 0.00518
# breadth 0.141679 0.005644
# expected loss MSE in squared percentage points, mean bias pp
# constant 20.066074 -0.267384
# el_vix 20.376258 -0.365862
# el_rv 20.181384 -0.399136
# el_term 20.188418 -0.596725
# el_credit 20.334762 -0.386483
# el_breadth 20.415225 -0.432605
# changed candidate days 34
# rv 2020-02-25 2020-03-24 end effect 110.8
# rv 2020-05-07 2020-07-06 end effect -53.15
# rv 2021-03-11 2021-04-09 end effect -26.7
# rv 2021-12-16 2022-01-14 end effect -3.55
# rv 2022-04-12 2022-05-11 end effect 47.52
# rv 2022-08-08 2022-09-06 end effect 22.02
# rv 2022-11-15 2022-12-14 end effect -4.88
# rv 2022-12-16 2022-12-30 end effect -0.48
# severity 2020-02-25 2020-03-24 end effect 105.67
# severity 2020-05-07 2020-06-05 end effect -51.94
# severity 2020-06-08 2020-07-07 end effect 6.69
# severity 2022-11-15 2022-12-14 end effect -4.8
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# severity 830.49 13.72895 -24.49638 0.77456 1.0 -18.86005 10.0 19.11 -38.79582 45.60966
# wins vs rv 0
# wins vs hold 20
# joint 0
# 2023 2025 536 55 probability BS MCB
# vix 0.094264 0.002674
# rv 0.093155 0.004581
# term 0.093992 0.003568
# credit 0.094212 0.002631
# breadth 0.094442 0.002654
# expected loss MSE in squared percentage points, mean bias pp
# constant 4.580859 0.529907
# el_vix 4.435488 0.367101
# el_rv 4.449875 0.366599
# el_term 4.414395 0.376031
# el_credit 4.414506 0.374807
# el_breadth 4.460302 0.373541
# changed candidate days 11
# rv 2023-02-14 2023-03-15 end effect 21.06
# rv 2025-01-21 2025-02-19 end effect -11.89
# severity 2023-02-22 2023-03-22 end effect -0.53
# severity 2024-08-02 2024-08-30 end effect -29.14
# severity 2024-12-19 2025-01-22 end effect -20.67
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# severity 837.075 19.00933 -19.71634 1.25396 0.0 15.13279 8.0 15.245 -38.343 42.61751
# wins vs rv 0
# wins vs hold 0
# joint 0
# 2026 2026 186 32 probability BS MCB
# vix 0.134629 0.022702
# rv 0.146319 0.007144
# term 0.130985 0.026119
# credit 0.134165 0.023842
# breadth 0.134912 0.019507
# expected loss MSE in squared percentage points, mean bias pp
# constant 7.877788 0.011985
# el_vix 7.739358 -0.107612
# el_rv 7.951224 -0.140047
# el_term 7.463623 -0.185913
# el_credit 7.677525 -0.099482
# el_breadth 7.761729 -0.102913
# changed candidate days 5
# rv 2026-06-30 2026-07-29 end effect 2.69
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# severity 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# wins vs rv 0
# wins vs hold 0
# joint 0
# primary and economic [False False]
