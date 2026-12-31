"""#21 SPY 72, 31 Dec 2026. Reuse 2019-25. Freeze #71 signals and trade dates.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bn.py yahoo.csv
Barber & Odean (2000) Trading Is Hazardous to Your Wealth motivates
gross vs net. Hypothesis: extra turnover costs explain >half the
breadth minus sync ending gap in >=15/20 starts (net gap must be positive).
Two-factor attribution averages both cost insertion orders, includes
compounding and rounding. Zero-cost legs are diagnostic only.
"""
import sys, hashlib
import numpy as np
import pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_UP
from risk21bm import sector_features, fit, forecast, account, measure
from risk21bd import ledger, schedule

def replay(prices,state,fixed,rate):
    cash,shares=D(500),D(0)
    fee,spread=D(fixed),D(rate)
    last=None
    count=0
    for i in range(1,len(prices)):
        target=0 if i==len(prices)-1 else 1 if state[i-1] else 2
        if target==last:
            continue
        last=target
        count+=1
        px=D(str(prices[i]))
        w=D(target)/2
        value=shares*px
        gap=w*(cash+value-fee)-value
        qty=(gap/px/(1+w*spread.copy_sign(gap))).quantize(D('0.000001'),rounding=ROUND_DOWN)
        def debit(q):
            notional=round(q*px,2)
            return notional+round(fee+abs(notional)*spread,2)
        if debit(qty)>cash:
            assert target==2 and debit(qty)-cash==D('.01')
            qty-=(D('.01')/px).quantize(D('.000001'),rounding=ROUND_UP)
        cash-=debit(qty)
        shares+=qty
        assert cash>=0 and shares>=0 and qty!=0
    assert shares==0
    return float(cash),count

def paths(z,p):
    rows=[]
    for j in range(20):
        prices=z.price.values[j:]
        state=schedule(p[j:]>=.2,True)[0]
        nav,n,_=ledger(prices,state)
        legs=[replay(prices,state,f,r) for f in ('0','1.50') for r in ('0','.001')]
        assert all(num==n for _,num in legs)
        assert legs[-1][0]==nav[-1]
        # Independent frictionless buy-and-hold between weight changes
        switches=np.r_[1,np.flatnonzero(np.diff(state[:-2]))+2,len(prices)-1]
        w=np.where(state[switches[:-1]-1],.5,1.)
        ideal=500*np.prod(1+w*(prices[switches[1:]]/prices[switches[:-1]]-1))
        assert abs(ideal-legs[0][0])<1
        rows.append([v for v,_ in legs])
    return np.array(rows)

def run(d):
    z,keys=forecast(d)
    z=z.loc['2019':].copy()
    f=sector_features(d).loc['2008-05-08':]
    s=d.SPY
    end=s.index.to_series().shift(-21)
    label=s.shift(-21).rolling(20).min().le(.95*s.shift(-1))
    for _,b in z.groupby(z.index.year):
        tr=f.index[end[f.index]<b.index[0]]
        assert end[tr].max()<b.index[0]
        z.loc[b.index,'psync']=fit(f.loc[tr],label[tr]).predict_proba(f.loc[b.index])[:,1]
    keys=keys+['sync']
    scores=measure(z,keys)
    assert len(z)==1760 and z.y.sum()==287
    np.testing.assert_allclose(scores[-1,:2],[.13886638,.00688208],atol=5e-9)
    if len(sys.argv)>2:
        # Optional independent cross-check. Claude kol/algoritma cb862dee,
        # pass absolute path to denetim/sektor_korelasyon_kontrol.py.
        import runpy, io, contextlib
        script=sys.argv.pop()
        with contextlib.redirect_stdout(io.StringIO()):
            other=runpy.run_path(script)
        assert other['Z'].index.equals(z.index)
    else:
        other=None
    results={}
    print('BS MCB | gross spreadOnly fixedOnly net | net CAGR DD Sharpe0 lossYears worstYear orders fees')
    for i,k in enumerate(keys+['hold']):
        p=np.zeros(len(z)) if k=='hold' else np.where(z.clear,z['p'+k],0)
        a=paths(z,p)
        if other:
            cp=np.zeros(len(z)) if k=='hold' else np.where(other['T'],other['P'][k],0)
            np.testing.assert_allclose(cp,p,atol=1e-10)
            for j in range(20):
                px=other['spy'].loc[z.index[j+1:]].to_numpy()
                w=other['kural_agirlik'](cp[j:-2]>=.2)[0]
                ends=[other['defter2'](px,w,D(f),D(r))[0][-1]
                      for f in ('0','1.50') for r in ('0','.001')]
                np.testing.assert_array_equal(ends,a[j])
        results[k]=a
        stats=account(z,p)
        assert np.isclose(stats[0],np.median(a[:,-1]))
        print(k,*(scores[i,:2].round(8) if k!='hold' else ['-','-']),
              *np.median(a,axis=0).round(3),*stats[1:])
    for k,base in [('sync','breadth'),('term','vix'),('credit','vix'),('breadth','vix'),('vix','hold'),('rv','hold')]:
        g,spr,fix,net=(results[base]-results[k]).T
        commission=((fix-g)+(net-spr))/2
        friction=((spr-g)+(net-fix))/2
        np.testing.assert_allclose(g+commission+friction,net,atol=1e-10)
        hit=(net>0)&((net-g)>net/2)
        print(base,'minus',k,'means gross fixed spread net',*np.mean([g,commission,friction,net],axis=1).round(4),
              'positive gross/net',sum(g>0),sum(net>0),'cost majority',sum(hit))
        if k=='sync':
            print('pass',sum(hit)>=15,'median paired gap gross/net',np.median(g),np.median(net))
            print('range gross net',g.min(),g.max(),net.min(),net.max())

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# Günlük 72. #71 korelasyon 1/1 başarısız. Claude cb862dee
# sektor_korelasyon_kontrol.py çıktısı birebir eşleşti. Bu tur 1 maliyet
# hipotezi geçti, 0 başarısız. Yeni tahmin modeli yok. 7 kural x 20 başlangıç
# x 4 senaryo = 560 son değer Claude defter2 ile aynı. Claude karşı teyidi ayrı.
# Aynı SPY dönemi, örtüşen başlangıçlar. Ertesi düzeltilmiş kapanış vekili,
# 6 ondalık adet, faizsiz nakit, 1.50 USD + 10bp varsayımı. Gerçek makas
# ve tarihsel yayın sürümleri doğrulanamadı. Emir tarihleri sabit, adetler
# bakiyeye uyarlanır. BS ve MCB tüm 1760 günde değişmedi.
# Genişlik eksi korelasyon ortalama net 70.74 USD, brüt 29.97 USD.
# Farkın %57.6'sı bileşik maliyet etkisi. 20/20 brütte de geride.
# VIX brütte pasifi 20/20 geçti, nette 0/20. RV iki durumda 20/20 önde.
# Vade, kredi ve genişlik maliyetsiz de VIX gerisinde. Kazanan seçilmedi.
# Sonraki soru: RV'nin pasife göre avantajı, aynı ortalama SPY ağırlığına
# sahip sabit bir portföy karşısında ve kriz yılları dışında korunuyor mu?
# BS MCB | gross spreadOnly fixedOnly net | net CAGR DD Sharpe0 lossYears worstYear orders fees
# vix 0.1365644 0.00489516 1482.095 1449.83 1378.33 1347.38 15.3379 -20.8906 0.9682 1.0 -10.9911 42.0 83.205
# rv 0.13751035 0.00791482 1684.115 1663.9 1619.285 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045
# term 0.13712316 0.00510634 1331.26 1303.65 1232.76 1206.325 13.5141 -24.5631 0.8555 1.0 -16.4948 40.0 77.395
# credit 0.136719 0.00482905 1400.885 1371.8 1305.765 1277.83 14.4602 -23.0736 0.9083 1.0 -15.4985 40.0 78.81
# breadth 0.136813 0.00452407 1362.58 1332.965 1255.23 1226.98 13.7922 -20.8998 0.8825 1.0 -13.7896 42.0 80.885
# sync 0.13886638 0.00688208 1332.79 1293.465 1193.415 1156.455 12.8253 -20.8997 0.8539 1.0 -13.0242 58.0 111.635
# hold - - 1447.505 1444.615 1441.66 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945
# breadth minus sync means gross fixed spread net 29.9715 31.5037 9.2653 70.7405 positive gross/net 20 20 cost majority 20
# pass True median paired gap gross/net 29.805000000000064 70.53500000000008
# range gross net 28.960000000000036 31.980000000000018 69.39999999999986 73.42999999999984
# vix minus term means gross fixed spread net 151.6735 -5.1945 -4.6265 141.8525 positive gross/net 20 20 cost majority 0
# vix minus credit means gross fixed spread net 81.665 -8.574 -3.1115 69.9795 positive gross/net 20 20 cost majority 0
# vix minus breadth means gross fixed spread net 120.1495 3.585 -2.6915 121.043 positive gross/net 20 20 cost majority 0
# hold minus vix means gross fixed spread net -34.771 97.2695 28.874 91.3725 positive gross/net 0 20 cost majority 20
# hold minus rv means gross fixed spread net -237.917 58.7687 17.1768 -161.9715 positive gross/net 0 0 cost majority 0
