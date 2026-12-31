"""#21 SPY 73 | 31 Dec 2026. Reuse 2019-25. Freeze #72.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bo.py yahoo.csv
Holdings-based attribution inspired by FRB IFDP 817
https://www.federalreserve.gov/pubs/ifdp/2004/817/ifdp817.htm
RV timing beyond average exposure? Require positive paired net log
advantage over static SPY shares + cash on >=15/20 starts both full
and excluding 2020 and 2022 contributions. Match actual mean weight
ex post (also re-match on retained intervals). Diagnostic only.
No refit or splicing. Other models descriptive. Overlapping starts.
"""
import sys, hashlib
import pandas as pd
import numpy as np
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
from risk21bd import ledger, affordable, schedule
from risk21bm import forecast, measure, account

def weights(p,half):
    exposure=np.zeros(len(p))
    cash,q=D(500),D(0)
    def cents(v):
        return v.quantize(D('.01'),rounding=ROUND_HALF_EVEN)
    nav=np.full(len(p),500.)
    fees=D(0)
    changes=np.r_[1,np.flatnonzero(np.diff(half[:-2]))+2,len(p)-1]
    for i,j in zip(changes,np.r_[changes[1:],len(p)]):
        f=D(str(p[i]))
        w=D(0) if i==len(p)-1 else D('.5') if half[i-1] else D(1)
        gap=w*(cash+q*f-D('1.50'))-q*f
        u=(gap/(f*(1+w*D('.001').copy_sign(gap)))).quantize(D('.000001'),rounding=ROUND_DOWN)
        gross=cents(abs(u)*f)
        fee=cents(D('1.50')+gross*D('.001'))
        if u>0 and gross+fee>cash:
            assert w==1 and gross+fee-cash<=D('.01')

            u=affordable(u,f,cash)
            gross=cents(u*f)
            fee=cents(D('1.50')+gross*D('.001'))
        fees+=fee
        cash-=gross.copy_sign(u)+fee
        q+=u
        assert cash>=0 and q>=0 and gross>fee
        nav[i:j]=float(cash)+float(q)*p[i:j]
        exposure[i:j]=float(q)*p[i:j]/nav[i:j]
    assert q==0
    np.testing.assert_allclose(nav,ledger(p,half)[0],rtol=0,atol=1e-10)
    return nav,exposure[1:-1]


def static(p,target,mask):
    # Largest affordable quantity below target mean, within 0.3 bp.
    def buy(units):
        q=D(units)/10**6
        gross=round(q*D(str(p[1])),2)
        cash=D(500)-gross-round(D('1.50')+gross*D('.001'),2)
        return q,cash
    lo,hi=0,int(500e6/p[1])+1
    while hi-lo>1:
        mid=(lo+hi)//2
        q,cash=buy(mid)
        v=float(q)*p[1:-1][mask]
        if cash>=0 and np.mean(v/(v+float(cash)))<=target:
            lo=mid
        else:
            hi=mid
    q,cash=buy(lo)
    assert cash>=0 and q>0
    q2,c2=buy(lo+1)
    v2=float(q2)*p[1:-1][mask]
    assert c2<0 or (v2/(v2+float(c2))).mean()>target
    nav=float(cash)+float(q)*p
    nav[0]=500
    gross=round(q*D(str(p[-1])),2)
    nav[-1]=float(cash+gross-round(D('1.50')+gross*D('.001'),2))
    w=float(q)*p[1:-1]/nav[1:-1]
    assert abs(w[mask].mean()-target)<.00003
    return nav,w

def stats(nav,dates):
    r=np.diff(nav)/nav[:-1]
    a=pd.Series(1+r,index=dates[1:]).groupby(dates[1:].year).prod()-1
    return [nav[-1],100*((nav[-1]/500)**(365.25/(dates[-1]-dates[1]).days)-1),
            100*min(nav/np.maximum.accumulate(nav)-1),np.sqrt(252)*r.mean()/r.std(ddof=1),
            sum(a<0),100*a.min()]

def run(d):
    z,keys=forecast(d)
    z=z.loc['2019':].copy()
    assert len(z)==1760 and z.y.sum()==287
    print('hold',account(z,np.zeros(len(z))))
    for k,sc in zip(keys,measure(z,keys)):
        rows=[]
        ref=[]
        gaps=[]
        years=[]
        prob=np.where(z.clear,z['p'+k],0)
        checks=[]
        for j in range(20):
            b=z.iloc[j:]
            p=b.price.values
            nav,w=weights(p,schedule(prob[j:]>=.2,True)[0])
            yr=b.index[1:].year.to_numpy()
            keep=~np.isin(yr,[2020,2022])
            base,v=static(p,w.mean(),np.ones(len(w),bool))
            alt,_=static(p,w[keep[1:]].mean(),keep[1:])
            def compound(a):
                return np.prod((a[1:]/a[:-1])[keep])
            checks.append([compound(nav)/compound(alt)-1,w[keep[1:]].mean(),v[keep[1:]].mean()])
            rows.append(stats(nav,b.index))
            ref.append(stats(base,b.index))
            diff=np.diff(np.log(nav/base))
            np.testing.assert_allclose(diff.sum(),np.log(nav[-1]/base[-1]))
            years.append([diff[yr==i].sum() for i in range(2019,2026)])
            # Pre-return exposure times subsequent close return (gross).
            r=p[2:]/p[1:-1]-1
            timing=np.mean((w-v)*r)
            assert np.isclose(timing,np.cov(w-v,r,ddof=0)[0,1]+np.mean(w-v)*r.mean())
            gaps.append([diff.sum(),diff[keep].sum(),np.diff(np.log(nav/alt))[keep].sum(),
                         w.mean(),timing*252,abs(w.mean()-v.mean())])
        g=np.array(gaps)
        checks=np.array(checks)
        np.testing.assert_allclose(checks[:,0],np.expm1(g[:,2]),atol=1e-12)
        print(k,'rematched relative return, retained mean weights rule/original static',
              np.median(checks,axis=0).round(7))
        joint=(g[:,:3]>0).all(axis=1)
        np.testing.assert_allclose(np.median(rows,axis=0),account(z,prob)[:6],atol=.000051)
        print(k,'BS MCB',sc[:2].round(8),'end CAGR DD Sharpe lossYears worstYear')
        print('rule',np.median(rows,axis=0).round(5),'static',np.median(ref,axis=0).round(5))
        print('median log full retained rematched, exposure, timing',np.median(g[:,:5],axis=0).round(7))
        print('wins', (g[:,:3]>0).sum(axis=0),'joint',joint.sum(),'max mismatch',g[:,5].max())
        print('annual log gaps',np.median(years,axis=0).round(6))
        if k=='rv':
            print('RV pass',joint.sum()>=15)

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))


# Günlük 73. #72 RV net 20/20 pasifin önünde. Claude e4490b8f
# maliyet_ayristirma_kontrol.py çıktısı maliyet_ayristirma.txt ile aynı.
# Bu tur tek sağlamlık hipotezi. Tam dönem ve orijinal kıyasla katkı
# silme 20/20. Kalan günlerde de ağırlığı eşitleme 1/20, birleşik 1/20.
# Bu sıkı koşulda 1 başarısız, yeni tahmin modeli yok. Kalan günlerde
# eski kıyas %94.06, RV %96.74 SPY. Eşitleyince göreli fark −%0.40.
# 2019–25 aynı veri. t+1 düzeltilmiş kapanış vekili. Etiket t+2..21
# en az %5 kayıp, yıllık eğitim bitişi testten önce. Yayın sürümleri
# doğrulanamadı. Emir 1.50 USD + 10bp, 6 ondalık adet, faizsiz nakit.
# Kriz yılları yalnız getiri katkısından çıkarıldı. Model geçmişi ve
# işlem yolu değişmedi. Statik adet sonradan eşlendi, yatırım kuralı değil.
# Sonraki soru: Önceden belirlenmiş geçmiş dönem ağırlığıyla yeni
# dönemlerde risk azaltımı sürüyor mu? Yeni dönem verisi gerekiyor.
# hold [ 1.43877e+03  1.64352e+01 -3.37173e+01  8.70100e-01  1.00000e+00
#  -1.81754e+01  2.00000e+00  4.94500e+00]
# vix rematched relative return, retained mean weights rule/original static [-0.06848    0.8856782  0.8760675]
# vix BS MCB [0.1365644  0.00489516] end CAGR DD Sharpe lossYears worstYear
# rule [ 1.347380e+03  1.533787e+01 -2.089063e+01  9.681900e-01  1.000000e+00
#  -1.099110e+01] static [ 1.250985e+03  1.411035e+01 -2.835267e+01  8.707800e-01  1.000000e+00
#  -1.607625e+01]
# median log full retained rematched, exposure, timing [ 0.0742489 -0.0603571 -0.0709378  0.8688578  0.0224225]
# wins [20  0  0] joint 0 max mismatch 1.0352026125537428e-05
# annual log gaps [ 0.040816  0.075864 -0.084304  0.058826  0.030549 -0.012979 -0.034448]
# rv rematched relative return, retained mean weights rule/original static [-0.0039955  0.9674235  0.9406128]
# rv BS MCB [0.13751035 0.00791482] end CAGR DD Sharpe lossYears worstYear
# rule [ 1.599540e+03  1.822537e+01 -2.089063e+01  1.079320e+00  1.000000e+00
#  -1.155533e+01] static [ 1.345095e+03  1.531013e+01 -3.110619e+01  8.705800e-01  1.000000e+00
#  -1.718017e+01]
# median log full retained rematched, exposure, timing [ 0.173251   0.0260782 -0.0040035  0.9369301  0.028925 ]
# wins [20 20  1] joint 1 max mismatch 1.1434324278303265e-05
# annual log gaps [ 0.020148  0.081518 -0.025389  0.065707  0.025194  0.010643 -0.004563]
# RV pass False
# term rematched relative return, retained mean weights rule/original static [-0.0826431  0.8736284  0.8813788]
# term BS MCB [0.13712316 0.00510634] end CAGR DD Sharpe lossYears worstYear
# rule [ 1.206325e+03  1.351414e+01 -2.456310e+01  8.555100e-01  1.000000e+00
#  -1.649476e+01] static [ 1.258475e+03  1.420853e+01 -2.857586e+01  8.708000e-01  1.000000e+00
#  -1.616791e+01]
# median log full retained rematched, exposure, timing [-0.0423167 -0.0951654 -0.0862588  0.874444   0.0064033]
# wins [0 0 0] joint 0 max mismatch 1.1131313459533665e-05
# annual log gaps [ 0.009613  0.056831 -0.073291 -0.003907  0.007409 -0.014454 -0.024416]
# credit rematched relative return, retained mean weights rule/original static [-0.0694403  0.8856781  0.8815936]
# credit BS MCB [0.136719   0.00482905] end CAGR DD Sharpe lossYears worstYear
# rule [ 1.277830e+03  1.446021e+01 -2.307359e+01  9.082900e-01  1.000000e+00
#  -1.549851e+01] static [ 1.258775e+03  1.421246e+01 -2.858490e+01  8.707900e-01  1.000000e+00
#  -1.617162e+01]
# median log full retained rematched, exposure, timing [ 0.0150378 -0.0676    -0.0719691  0.8746682  0.013615 ]
# wins [20  0  0] joint 0 max mismatch 1.0870903209614369e-05
# annual log gaps [ 0.039076  0.074729 -0.085769  0.007998  0.029056 -0.014218 -0.03576 ]
# breadth rematched relative return, retained mean weights rule/original static [-0.0944495  0.8692545  0.8707801]
# breadth BS MCB [0.136813   0.00452407] end CAGR DD Sharpe lossYears worstYear
# rule [ 1.226980e+03  1.379218e+01 -2.089977e+01  8.824900e-01  1.000000e+00
#  -1.378959e+01] static [ 1.243645e+03  1.401357e+01 -2.813109e+01  8.708000e-01  1.000000e+00
#  -1.598485e+01]
# median log full retained rematched, exposure, timing [-0.0134856 -0.1011383 -0.0992123  0.8633126  0.0114115]
# wins [1 0 0] joint 0 max mismatch 1.0466307721945789e-05
# annual log gaps [-0.000684  0.061946 -0.094908  0.02579   0.031406 -0.012379 -0.024562]
