"""#21 SPY 81 | 2027-01-01. Same sample. No tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bw.py yahoo.csv
Optional second argument Claude ilk_alarm.py with siblings.
Moskowitz, Ooi and Pedersen 2012 doi:10.1016/j.jfineco.2011.11.003
motivates 12m trend. Our extension: fraction of nine sector ETFs
with positive trailing 252-session returns added to RV. Broad
persistent trends may reduce false alarms. Primary: lower Brier
and CORP MCB vs RV on clear days in BOTH 2019-22 and 2023-25.
Separately require higher end and Sharpe0 with no deeper DD vs
both RV and hold in each era on >=15/20 starts. No selected era.
2026 diagnostic. Next adjusted close, $500, cash 0, 6dp,
$1.50+10bp/order. No history spliced for returns.
"""
import numpy as np
import pandas as pd
import contextlib,io,runpy,hashlib,sys
from risk21br import fit,predict,measure,ledger,stats,schedule
from risk21bb import spans

def run(d,mirror):
    s=d.SPY
    sectors=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    ret=sectors.pct_change(252,fill_method=None)
    width=ret.gt(0).mean(axis=1).where(ret.notna().all(axis=1))
    x=pd.DataFrame(dict(rv=np.log(s.pct_change().rolling(20).std()),
                        trend=width)).loc['2008-05-08':]
    assert np.isfinite(x).all().all()
    np.testing.assert_allclose(width[x.index],(sectors.loc[x.index].values>
        sectors.shift(252).loc[x.index].values).mean(1))
    end=s.index.to_series().shift(-21)
    label=(s.shift(-21).rolling(20).min()<=.95*s.shift(-1)).astype(float).where(end.notna())
    z=pd.concat([predict(d,yr) for yr in range(2019,2027)])
    keys=['vix','rv','term','credit','breadth','trend']
    for yr,b in z.groupby(z.index.year):
        tr=x.index[end[x.index]<b.index[0]]
        assert end[tr].max()<b.index[0] and label[tr].notna().all()
        m=fit(x.loc[tr],label[tr])
        z.loc[b.index,'ptrend']=m.predict_proba(x.loc[b.index])[:,1]
        if mirror:
            X=mirror['X'].copy()
            dates=b.index[b.y.notna()]
            assert dates.isin(X.index).all()
            X['trend']=width
            train=X[X.bit<b.index[0]]
            assert train.index.equals(tr)
            for k in keys:
                if k=='trend':
                    # Claude's two-column routine accepts the names vix,term.
                    tmp=X.assign(vix=x.rv,term=width)
                    p=mirror['tahmin'](tmp.loc[tr],tmp.loc[dates],'term')
                else:
                    p=mirror['tahmin'](train,X.loc[dates],k)
                np.testing.assert_allclose(p,z.loc[dates,'p'+k],rtol=0,atol=1e-8)
    passed=[]
    for a,c in [('2019','2022'),('2023','2025'),('2026','2026')]:
        t=z.loc[a:c]
        q=t[t.clear & t.y.notna()]
        print(a,c,len(q),int(q.y.sum()),'Brier MCB false-positive-days true-positive-days')
        scores=measure(q,keys)[:,:2]
        for k,r in zip(keys,scores):
            flag=q['p'+k].ge(.20)
            print(k,*r.round(6),sum(flag & q.y.eq(0)),sum(flag & q.y.eq(1)))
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
            for k in ['hold']+keys:
                f=np.zeros(len(b),bool) if k=='hold' else (b.clear & b['p'+k].ge(.2)).values
                state=schedule(f,True)[0]
                if mirror:
                    np.testing.assert_array_equal(1-.5*state[:-2],mirror['kural_agirlik'](f[:-2])[0])
                r=account(state)
                rows.setdefault(k,[]).append(r)
                if j==0 and k in ('rv','trend'):
                    for i,h in spans(state):
                        alt=state.copy()
                        alt[i:h]=False
                        print(k,b.index[i+1].date(),b.index[h+1].date(),'end effect',round(r[0]-account(alt)[0],2))
        print('end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct')
        for k,v in rows.items():
            print(k,*np.median(v,axis=0).round(5))
        ok=np.ones(20,bool)
        for k in ('rv','hold'):
            delta=np.array(rows['trend'])-np.array(rows[k])
            good=(delta[:,0]>1e-9)&(delta[:,2]>=-1e-9)&(delta[:,3]>1e-9)
            ok &= good
            print('wins vs',k,good.sum())
        passed.append([(scores[-1]<scores[1]).all(),ok.sum()>=15])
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

# Günlük 81 | 80'de 2022 dışı ortak 0/20, Claude cd8463dd ile teyit.
# 76–81 birincil hipotezler 4 başarısız, 2 geçti. 81 iki kapıda başarısız.
# 2019–22 yanlış alarm günleri 49→36, Şubat 2020 koruması kayıp.
# 2023–25 her iki kuralda da iki koruma dönemi. İlk başlangıçta RV'nin
# Şubat 2023 katkısı +21,06 USD ve Ocak 2025 katkısı −11,89 USD.
# Bunlar tek tek çıkarma etkileridir, toplanmaz. 2026 son 21 etiket eksik.
# Ortak olgun günlerde Claude tahmin, tüm hesaplarda defter2 kontrolü.
# Başlangıçlar bağımlı. Gerçek makas yok. Sektörler hisse sayısı vekili değil.
# Sonraki soru, koruma kararında kayıp şiddeti de dikkate alınmalı mı?
# 2019 2022 564 92 Brier MCB false-positive-days true-positive-days
# vix 0.140908 0.00499 105 18
# rv 0.133642 0.008059 49 22
# term 0.141332 0.005489 58 10
# credit 0.141138 0.00518 104 17
# breadth 0.141679 0.005644 81 13
# trend 0.133407 0.01142 36 28
# rv 2020-02-25 2020-03-24 end effect 110.8
# rv 2020-05-07 2020-07-06 end effect -53.15
# rv 2021-03-11 2021-04-09 end effect -26.7
# rv 2021-12-16 2022-01-14 end effect -3.55
# rv 2022-04-12 2022-05-11 end effect 47.52
# rv 2022-08-08 2022-09-06 end effect 22.02
# rv 2022-11-15 2022-12-14 end effect -4.88
# rv 2022-12-16 2022-12-30 end effect -0.48
# trend 2020-05-07 2020-07-06 end effect -47.75
# trend 2021-12-21 2022-01-20 end effect 11.49
# trend 2022-08-08 2022-09-06 end effect 19.33
# trend 2022-11-15 2022-12-30 end effect 13.76
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 774.945 11.74681 -33.71727 0.60505 1.0 -18.41465 2.0 4.275 -57.09442 45.60966
# vix 788.18 12.22726 -20.89063 0.75064 1.0 -11.24921 28.0 53.385 -32.50657 45.91072
# rv 861.895 14.8064 -20.89063 0.85068 1.0 -11.75271 17.0 32.61 -40.28063 45.71001
# term 714.205 9.45842 -24.5631 0.59285 1.0 -16.71048 25.0 46.28 -32.50239 45.91072
# credit 748.195 10.75599 -23.07359 0.66249 1.0 -15.7516 26.0 49.445 -30.87265 45.91072
# breadth 711.555 9.35533 -20.89977 0.60114 1.0 -14.05723 30.0 55.985 -33.06436 46.11142
# trend 773.13 11.68019 -33.71727 0.61681 1.0 -12.65739 9.0 17.01 -57.09442 45.60966
# wins vs rv 0
# wins vs hold 0
# joint 0
# 2023 2025 536 55 Brier MCB false-positive-days true-positive-days
# vix 0.094264 0.002674 15 0
# rv 0.093155 0.004581 1 2
# term 0.093992 0.003568 30 1
# credit 0.094212 0.002631 15 0
# breadth 0.094442 0.002654 16 0
# trend 0.09331 0.006628 3 4
# rv 2023-02-14 2023-03-15 end effect 21.06
# rv 2025-01-21 2025-02-19 end effect -11.89
# trend 2023-02-06 2023-03-07 end effect 7.04
# trend 2025-01-21 2025-02-19 end effect -11.77
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 886.675 21.35412 -18.75524 1.34285 0.0 17.40302 2.0 4.39 -40.61063 42.61751
# vix 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# rv 895.4 21.75761 -18.8517 1.38524 0.0 15.90368 6.0 11.715 -41.0099 42.75175
# term 816.65 18.02058 -17.49628 1.23839 0.0 12.41233 16.0 30.355 -39.37206 42.75175
# credit 806.65 17.53051 -19.13422 1.20579 0.0 11.03582 16.0 30.275 -38.59041 42.88598
# breadth 816.37 18.00691 -19.13422 1.22758 0.0 12.37379 14.0 26.595 -38.59041 42.75175
# trend 881.87 21.128 -18.85403 1.34737 0.0 15.8953 6.0 11.675 -40.39105 42.75175
# wins vs rv 0
# wins vs hold 0
# joint 0
# 2026 2026 186 32 Brier MCB false-positive-days true-positive-days
# vix 0.134629 0.022702 6 7
# rv 0.146319 0.007144 5 0
# term 0.130985 0.026119 10 11
# credit 0.134165 0.023842 6 7
# breadth 0.134912 0.019507 6 7
# trend 0.14654 0.007181 5 0
# rv 2026-06-30 2026-07-29 end effect 2.69
# trend 2026-06-30 2026-07-29 end effect 2.69
# end CAGR DD Sharpe lossYears worstYear orders fees worstDayUSD lossDayPct
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084
# trend 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084
# wins vs rv 0
# wins vs hold 20
# joint 0
# primary and economic [False False]
