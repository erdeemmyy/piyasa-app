"""#21 trial 70. SPY 2019-25 reused, #69 forecasts, eligibility and costs.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bl.py yahoo.csv
Dimitriadis, Gneiting & Jordan doi:10.1073/pnas.2016191118.
Does term structure distinguish short shocks from persistent stress
and reduce calibration loss without arbitrary bins? Require CORP MCB
below both VIX and RV in BOTH eras. Separately require Brier too for
promotion. Same for other additions. Secondary all dates and leave
one decision year out. Overlapping outcomes, descriptive only.
Isotonic fit uses evaluation outcomes ONLY to decompose scores.
No fitted probability reaches forecast, selection or account.
"""
from risk21bk import available, design, fit, forecast, score, account
from sklearn.isotonic import IsotonicRegression
import numpy as np
import pandas as pd
import sys
import hashlib


def corp(p,y):
    # Pool ties first. Independent check against sklearn.
    vals,idx,n=np.unique(p,return_inverse=True,return_counts=True)
    sums=np.bincount(idx,weights=y)
    stack=[]
    for a,b in zip(sums,n):
        while stack and stack[-1][0]*b>a*stack[-1][1]:
            x,w=stack.pop()
            a,b=a+x,b+w
        stack.append((a,b))
    iso=np.repeat([a/b for a,b in stack],[b for a,b in stack])[np.argsort(np.argsort(p))]
    np.testing.assert_allclose(iso,IsotonicRegression().fit_transform(p,y),atol=1e-12)
    bs=np.mean((p-y)**2)
    ref=np.mean((iso-y)**2)
    unc=y.var()
    assert ref<=min(bs,unc)+1e-12
    np.testing.assert_allclose(unc-ref,iso.var(),atol=1e-12)
    return np.array([bs,bs-ref,unc-ref,unc])


def measure(q,keys):
    a=np.stack([corp(q['p'+k].values,q.y.values) for k in keys])
    np.testing.assert_allclose(a[:,0],[score(q,k)[0] for k in keys])
    np.testing.assert_allclose(a[:,0],a[:,1]-a[:,2]+a[:,3])
    return a


def run(d):
    z,keys=forecast(d)
    z=z.loc['2019':].copy()
    s=d.SPY
    x=design(s)
    end=s.index.to_series().shift(-21)
    label=s.shift(-21).rolling(20).min().le(.95*s.shift(-1))
    for _,b in z.groupby(z.index.year):
        tr=x.index[end[x.index]<b.index[0]]
        assert end[tr].max()<b.index[0]
        z.loc[b.index,'pasym']=fit(x.loc[tr],label[tr]).predict_proba(x.loc[b.index])[:,1]
    assert len(z)==1760 and z.y.sum()==287
    assert (z.index==s.loc[z.index[0]:z.index[-1]].index).all()
    assert ((z.pasym.ge(.2)!=z.prv.ge(.2))&z.clear).sum()==14
    keys=keys+['asym']
    clear=z.clear.to_numpy()
    prob={k:np.where(clear,z['p'+k],0) for k in keys}
    ok={k:available(prob[k]>=.2) for k in keys}
    free=clear & np.logical_and.reduce(list(ok.values()))
    assert free.sum()==670 and z.y[free].sum()==82
    assert keys==['vix','rv','term','credit','breadth','asym']
    for group,m in [('common',free),('all',np.ones(len(z),bool))]:
        tests=[]
        for era,b in [('pooled',m),('2019-21',m & (z.index.year<=2021)),
                      ('2022-25',m & (z.index.year>=2022))]:
            q=z[b]
            a=measure(q,keys)
            print(group,era,len(q),q.y.sum(),'BS MCB DSC UNC')
            for k,r in zip(keys,a):
                print(k,*r.round(8))
            tests.append(a[2:,:2]<a[:2,:2].min(axis=0))
        gate=tests[1]&tests[2]
        print('MCB',gate[:,1],'both',gate.all(axis=1))
    for yr in range(2019,2026):
        a=measure(z[free & (z.index.year!=yr)],keys)
        print('omit decision year',yr,'term MCB minus VIX RV',*(a[2,1]-a[:2,1]).round(8))
    print('end CAGR DD Sharpe0 lossYears worstYear orders fees')
    for k,p in dict(**prob,hold=np.zeros(len(z))).items():
        print(k,*account(z,p))

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# Günlük 70 · 31 Aralık 2026
# #69 ECE10 vade 0.00648, VIX 0.02914. Claude 4ce8400b uygun_gun_kontrol.py
# çıktısı uygun_gun.txt ile aynı. 11 gruplamanın 5'inde iki dönem birlikte iyi.
# #70 sabit kutusuz CORP. Ortak karar günlerinde yalnız genişlik (9 sektör
# ETF'sinin 50 günlük ortalama üzerindeki oranı) MCB şartını geçti.
# Her iki dönemde DSC VIX'ten düşük. Vade son dönemde VIX'e göre MCB'de
# geriledi. Tüm tarihlerde dönemler ayrı puanlanınca vade MCB şartını geçiyor.
# #69 ve #70 birleşik ölçütte ayrı ayrı 0/4. Bu tur 4 başarısız, aynı adaylar.
# Sonraki soru: Sektörlerin eşzamanlı hareketi genişliğin ayırt etme kaybını
# açıklıyor mu? Yeni veri yok. Kapanış sonrası girdiler, tarihsel yayın
# sürümleri doğrulanamadı. SPY t+1 kapanışına göre t+2..21 en az %5 düşüş.
# 500 USD, ertesi düzeltilmiş kapanış vekili, 6 ondalık adet, nakit faizsiz,
# emir başına 1.50 USD + 10bp. 20 başlangıç medyanı, tüm hesap yolu.
# common pooled 670 82 BS MCB DSC UNC
# vix 0.10842466 0.00242757 0.00141214 0.10740922
# rv 0.10627153 0.00751508 0.00865277 0.10740922
# term 0.10663974 0.00152885 0.00229834 0.10740922
# credit 0.10847822 0.00224552 0.00117652 0.10740922
# breadth 0.1082683 0.00192108 0.001062 0.10740922
# asym 0.10578282 0.0097455 0.0113719 0.10740922
# common 2019-21 262 38 BS MCB DSC UNC
# vix 0.12767366 0.00549018 0.00181862 0.1240021
# rv 0.12264144 0.02739213 0.02875279 0.1240021
# term 0.12423343 0.00339354 0.00316221 0.1240021
# credit 0.12770501 0.00528439 0.00158148 0.1240021
# breadth 0.12714437 0.00397292 0.00083065 0.1240021
# asym 0.12228017 0.02835561 0.03007753 0.1240021
# common 2022-25 408 44 BS MCB DSC UNC
# vix 0.09606377 0.00407632 0.00422555 0.096213
# rv 0.09575948 0.00824557 0.00869909 0.096213
# term 0.09534183 0.00458819 0.00545936 0.096213
# credit 0.09613161 0.00422502 0.0043064 0.096213
# breadth 0.0961469 0.00221247 0.00227856 0.096213
# asym 0.09518893 0.0106121 0.01163616 0.096213
# MCB [False False  True False] both [False False False False]
# all pooled 1760 287 BS MCB DSC UNC
# vix 0.1365644 0.00489516 0.00480771 0.13647695
# rv 0.13751035 0.00791482 0.00688142 0.13647695
# term 0.13712316 0.00510634 0.00446013 0.13647695
# credit 0.136719 0.00482905 0.004587 0.13647695
# breadth 0.136813 0.00452407 0.00418802 0.13647695
# asym 0.13694399 0.00688146 0.00641442 0.13647695
# all 2019-21 757 85 BS MCB DSC UNC
# vix 0.10804236 0.01576089 0.00739587 0.09967734
# rv 0.11110318 0.01491422 0.00348839 0.09967734
# term 0.10308459 0.01328222 0.00987497 0.09967734
# credit 0.10795982 0.01572932 0.00744684 0.09967734
# breadth 0.10683833 0.01452614 0.00736515 0.09967734
# asym 0.11100852 0.01492959 0.00359841 0.09967734
# all 2022-25 1003 202 BS MCB DSC UNC
# vix 0.15809102 0.00738249 0.01012701 0.16083554
# rv 0.15744078 0.00983833 0.01323309 0.16083554
# term 0.16281328 0.00591885 0.00394111 0.16083554
# credit 0.15842459 0.00697169 0.00938265 0.16083554
# breadth 0.15943595 0.00561046 0.00701005 0.16083554
# asym 0.15651841 0.0081696 0.01248672 0.16083554
# MCB [ True False  True False] both [False False False False]
# omit decision year 2019 term MCB minus VIX RV 0.00015859 -0.00550912
# omit decision year 2020 term MCB minus VIX RV -0.00038081 -0.00394377
# omit decision year 2021 term MCB minus VIX RV -0.0009612 -0.00621569
# omit decision year 2022 term MCB minus VIX RV -0.00068256 -0.00467895
# omit decision year 2023 term MCB minus VIX RV -0.00113161 -0.00566232
# omit decision year 2024 term MCB minus VIX RV -0.00039316 -0.00843711
# omit decision year 2025 term MCB minus VIX RV -0.00129759 -0.00801748
# end CAGR DD Sharpe0 lossYears worstYear orders fees
# vix 1347.38 15.3379 -20.8906 0.9682 1.0 -10.9911 42.0 83.205
# rv 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045
# term 1206.325 13.5141 -24.5631 0.8555 1.0 -16.4948 40.0 77.395
# credit 1277.83 14.4602 -23.0736 0.9083 1.0 -15.4985 40.0 78.81
# breadth 1226.98 13.7922 -20.8998 0.8825 1.0 -13.7896 42.0 80.885
# asym 1435.245 16.3932 -23.5918 0.9703 1.0 -18.0058 18.0 35.705
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945
