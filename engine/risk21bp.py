"""#21 SPY 74 | 1 Jan 2027. Historical reuse, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bp.py yahoo.csv
Cederburg et al doi:10.1016/j.jfineco.2020.04.015 motivates a
feasible comparison instead of #73 ex post matching. RV should
protect against losses beyond cash. Freeze #73 median mean exposure
(2019-25) as initial buy-and-hold allocation. Require strictly
shallower drawdown AND higher net Sharpe0 on >=15/20 paired starts.
Other models and endpoint wealth descriptive. No year-end extrapolation
except explicitly annualized CAGR. Score only mature forecasts.
"""
import sys, hashlib
import pandas as pd
import numpy as np
from decimal import Decimal as D, ROUND_DOWN
from risk21bo import ledger, weights, stats, forecast, schedule, measure
from risk21bi import fit, score


def predict(d,year):
    s=d.SPY
    sectors=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    x=pd.DataFrame(dict(vix=np.log(d['^VIX']),rv=np.log(s.pct_change().rolling(20).std()),
        term=np.log(d['^VIX']/d['^VIX3M']),credit=np.log(d.HYG/d.IEF).diff(20),
        breadth=sectors.gt(sectors.rolling(50).mean()).mean(axis=1))).loc['2008-05-08':]
    assert x.notna().all().all() and sectors.loc[x.index].notna().all().all()
    breach=s<=.95*s.shift().rolling(20).max()
    end=s.index.to_series().shift(-21)
    label=(s.shift(-21).rolling(20).min()<=.95*s.shift(-1)).astype(float).where(end.notna())
    te=x.index[x.index.year==year]
    tr=x.index[end[x.index]<te[0]]
    assert end[tr].max()<te[0] and label[tr].notna().all()
    z=pd.DataFrame(dict(price=s,clear=breach.rolling(20).sum().eq(0),y=label)).loc[te]
    for k in x:
        cols=[k] if k in ['vix','rv'] else ['vix',k]
        z['p'+k]=fit(x.loc[tr,cols],label[tr]).predict_proba(x.loc[te,cols])[:,1]
    return z


def passive(p,w):
    entry=D(str(p[1]))
    q=(D(str(w))*D('498.50')/(entry*(1+D(str(w))*D('.001')))).quantize(D('.000001'),rounding=ROUND_DOWN)
    gross=round(q*entry,2)
    fee=round(D('1.50')+gross*D('.001'),2)
    cash=D(500)-gross-fee
    assert cash>=0 and q>0
    nav=float(cash)+float(q)*p
    nav[0]=500
    gross=round(q*D(str(p[-1])),2)
    nav[-1]=float(cash+gross-round(D('1.50')+gross*D('.001'),2))
    assert abs(float(q)*p[1]/nav[1]-w)<.00003
    return nav,float(fee+round(D("1.50")+gross*D(".001"),2))


def run(d):
    if len(sys.argv)>2:
        # Optional cross-check with kol/algoritma 9172ec42 denetim/ilk_alarm.py
        import runpy,contextlib,io
        script=sys.argv.pop()
        with contextlib.redirect_stdout(io.StringIO()):
            other=runpy.run_path(script)
    else:
        other=None
    old,keys=forecast(d)
    prior=predict(d,2025)
    np.testing.assert_allclose(prior.astype(float),old.loc[prior.index,prior.columns].astype(float))
    hist=old.loc['2019':'2025']
    target=np.median([weights(hist.price.values[j:],schedule(
        (hist.clear & hist.prv.ge(.2)).values[j:],True)[0])[1].mean() for j in range(20)])
    assert round(target,7)==.9369301
    z=predict(d,2026)
    q=z.dropna()
    assert len(z)==238 and len(q)==217
    np.testing.assert_array_equal(q.y,[min(z.price.iloc[i+2:i+22])<=.95*z.price.iloc[i+1]
                                       for i in range(len(q))])
    # Prove predictions do not change if unscored tail prices disappear.
    cut=predict(d.loc[:q.index[-1]],2026)
    pd.testing.assert_frame_equal(cut.drop(columns='y'),q.drop(columns='y'))
    print(z.index[0],z.index[-1],len(q),q.index[-1],q.y.sum(),target)
    print('BS MCB ECE10 mean probability')
    for k,a in zip(keys,measure(q,keys)):
        print(k,*a[:2].round(7),round(score(q,k)[1],7),round(q['p'+k].mean(),7))
    print('end CAGR DD Sharpe0 lossPeriod worstPeriod orders fees worstDayUSD lossDayPct')
    results={}
    for k in keys+['hold','prior']:
        rows=[]
        for j in range(20):
            b=z.iloc[j:]
            p=b.price.values
            if k=='prior':
                nav,fees=passive(p,round(target,7))
                count=2
            else:
                flags=np.zeros(len(b),bool) if k=='hold' else (b.clear & b['p'+k].ge(.2)).values
                nav,count,fees=ledger(p,schedule(flags,True)[0])
            if other:
                w=np.full(len(p)-2,round(target,7)) if k=='prior' else other['kural_agirlik'](flags[:-2])[0]
                v,n,f=other['defter2'](p[1:],w)
                np.testing.assert_allclose(v,nav,atol=1e-9,rtol=0)
                assert n==count and abs(float(f)-fees)<1e-9
            rows.append(stats(nav,b.index)+[count,fees,np.diff(nav).min(),100*np.mean(np.diff(nav)<0)])
        results[k]=np.array(rows)
        print(k,*np.median(rows,axis=0).round(5),'negative starts',sum(results[k][:,0]<500))
    for k in ['prior','hold']:
        delta=results['rv']-results[k]
        print('RV vs',k,'wins end DD Sharpe jointDDSharpe',*(delta[:,[0,2,3]]>0).sum(axis=0),
              (delta[:,2:4]>0).all(axis=1).sum())
    print('pass',sum((results['rv'][:,2:4]>results['prior'][:,2:4]).all(axis=1))>=15)

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))


# Günlük 74. #73 yeniden eşleme 1/20 başarısız, Claude 49770a0c
# agirlik_esleme_kontrol.py çıktısı eşleşti. Bu tur 1 hipotez, 1 başarısız.
# 2026 verisi eski araştırmalarda kısmen kullanıldı. 11 Aralık sonrası yok.
# Test 2 Ocak–11 Aralık, ilk 20 seans farklı başlangıç, 500 USD, nakit %0.
# T+1 düzeltilmiş kapanış vekili, 6 ondalık adet, 1.50 USD + 10bp varsayımı.
# Gerçek makas ve geçmiş yayın sürümleri doğrulanamadı. Temiz günlerde
# p>=.20 ise 20 seans yarı pozisyon. Hedef t+1'e göre t+2..21 en az %5 kayıp.
# Son 21 etiket eksik, tahmin skorundan çıkarıldı. Örtüşen başlangıçlar.
# 140 hesap yolu Claude defter2 ile aynı. #74 karşı teyidi henüz yok.
# RV Sharpe 20/20 önde ancak düşüş 0/20. Vade Brier iyi, MCB ve net
# sonuç VIX'ten kötü. Sonraki soru: düşüşün ne kadarı ilk yarım pozisyon
# öncesinde oluştu? Pozisyon değişimlerinin gün bazlı katkısını ayır.
# 2026-01-02 00:00:00 2026-12-11 00:00:00 217 2026-11-11 00:00:00 37.0 0.9369300509356029
# BS MCB ECE10 mean probability
# vix 0.1354468 0.0118289 0.0214667 0.1546633
# rv 0.1435013 0.0158836 0.0428772 0.1420744
# term 0.1318173 0.0145342 0.035926 0.1521023
# credit 0.1348751 0.0142171 0.0185271 0.154769
# breadth 0.1363063 0.0107158 0.0199941 0.1563496
# end CAGR DD Sharpe0 lossPeriod worstPeriod orders fees worstDayUSD lossDayPct
# vix 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 negative starts 0
# rv 512.265 2.71683 -11.45953 0.24823 0.0 2.453 4.0 7.55 -24.65308 50.66084 negative starts 0
# term 503.715 0.83094 -11.1188 0.12779 0.0 0.743 10.0 18.13 -18.68614 51.54197 negative starts 0
# credit 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 negative starts 0
# breadth 508.84 1.95972 -11.45953 0.20482 0.0 1.768 6.0 11.04 -24.48894 50.66084 negative starts 0
# hold 509.6 2.12738 -11.45953 0.21108 0.0 1.92 2.0 4.01 -24.5255 50.66084 negative starts 0
# prior 508.805 1.95096 -10.81785 0.20327 0.0 1.761 2.0 3.95 -22.98013 50.66084 negative starts 0
# RV vs prior wins end DD Sharpe jointDDSharpe 20 0 20 0
# RV vs hold wins end DD Sharpe jointDDSharpe 20 5 20 5
# pass False
