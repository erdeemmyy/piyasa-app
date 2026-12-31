"""#21 trial 69, 31 Dec 2026. Reused SPY, frozen #67.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bk.py yahoo.csv
Giacomini & White https://escholarship.org/content/qt5jk0j5jh/qt5jk0j5jh.pdf
motivates conditioning on decision-time information. Descriptive only.
Negative variation may flag downside beyond RV before a new hedge.
Require lower Brier AND ECE10 than RV and VIX in both 2019-21
and 2022-25 on common eligible dates, first offset. Same gate for
VIX additions. No conditioning on subsequent outcomes. Secondary pair
diagnostic. Economics unchanged, #67 costs and rules, all dates.
"""
import sys, hashlib
import pandas as pd
import numpy as np
from risk21bi import design, fit, forecast, score, account, ledger, schedule


def available(flags):
    ok=np.ones(len(flags),bool)
    ok[-2:]=False
    starts=schedule(flags,True)[1]
    for i in starts:
        ok[i+1:i+20]=False
    # Independent cooldown counter, current signal cannot affect current eligibility.
    next_date=0
    for i,signal in enumerate(flags):
        assert ok[i]==(next_date<=i<len(flags)-2)
        if ok[i] and signal:
            next_date=i+20
    return ok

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
    pair=clear & ok['rv'] & ok['asym']
    early=z.index.year<=2021
    live=np.arange(len(z))<len(z)-2
    parts=[free,live & clear & ~free,live & ~clear,~live]
    assert (np.sum(parts,axis=0)==1).all()
    gain=((z.prv-z.y)**2-(z.pasym-z.y)**2).to_numpy()
    assert np.isclose(sum(gain[m].sum() for m in parts),gain.sum())
    print('group n events RV-minus-asym Brier contribution x1e6')
    for name,m in zip(['free','locked','breach','tail','pair','all'],parts+[pair,np.ones(len(z),bool)]):
        print(name,m.sum(),z.y[m].sum(),round(gain[m].sum()*1e6/len(z),3))
    for label,m in [('common',free),('pair',pair)]:
        scores=[]
        for mask in [m,m & early,m & ~early]:
            q=z[mask]
            a=np.array([score(q,k)[:2] for k in keys])
            print(label,len(q),q.y.sum(),'Brier ECE10')
            for k,row in zip(keys,a):
                print(k,*row.round(7))
            scores.append(a)
        a=np.array(scores[1:])
        assert keys[:2]==['vix','rv']
        print('pass',np.all(a[:,2:]<a[:,:2].min(axis=1,keepdims=True),axis=(0,2)))
    print('end CAGR DD Sharpe0 lossYears worstYear orders fees')
    for k,p in dict(**prob,hold=np.zeros(len(z))).items():
        print(k,*account(z,p))

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# Günlük 69. #68'de 1509 silmede RV'ye karşı Brier avantajı korundu,
# kalan servette 4 ters dönüş vardı. Claude 17ae07bb blok_silme_kontrol.py
# yeniden çalıştı ve blok_silme.txt ile eşleşti. negatif_pay_kontrol.py
# ile bağımsız kilit kümeleri ve histogramlar iki toplamı da 7 hanede doğruladı.
# Ortak 670 günde RV + negatif pay Brier'da iki dönemde de iyi,
# ilk dönemde ECE10 kötü. İkili 971 günde ilk dönem Brier yön değiştiriyor.
# Vade ECE10 toplamında iyi, ilk dönem Brier RV'den kötü. Kredi ve
# dokuz sektör vekili de geçmedi. #68 ve #69 ayrı ayrı 0/4 geçti,
# bu tur 4 başarısız kıyas, aynı adaylar. Örtüşen etiketler bağımsız değil.
# Sonraki soru: Vade kalibrasyon avantajı sabit kutu sınırlarına mı bağlı?
# 20 başlangıç medyanı, nakit faizsiz, 6 ondalık adet, emir başına
# $1.50 + 10bp, ertesi düzeltilmiş kapanış vekili. Gerçek işlem yok.
# group n events RV-minus-asym Brier contribution x1e6
# free 670 82 186.042
# locked 428 65 -445.706
# breach 660 140 826.747
# tail 2 0 -0.725
# pair 971 94 95.594
# all 1760 287 566.358
# common 670 82 Brier ECE10
# vix 0.1084247 0.0291413
# rv 0.1062715 0.0238655
# term 0.1066397 0.0064768
# credit 0.1084782 0.0281437
# breadth 0.1082683 0.028076
# asym 0.1057828 0.0129443
# common 262 38 Brier ECE10
# vix 0.1276737 0.0253652
# rv 0.1226414 0.0479212
# term 0.1242334 0.0355414
# credit 0.127705 0.0253772
# breadth 0.1271444 0.0326542
# asym 0.1222802 0.0497293
# common 408 44 Brier ECE10
# vix 0.0960638 0.0348903
# rv 0.0957595 0.0300436
# term 0.0953418 0.0139367
# credit 0.0961316 0.0347812
# breadth 0.0961469 0.0322874
# asym 0.0951889 0.0106775
# pass [False False False False]
# pair 971 94 Brier ECE10
# vix 0.0919535 0.0599535
# rv 0.0894269 0.0580814
# term 0.0898522 0.0344619
# credit 0.0918986 0.059742
# breadth 0.0917427 0.0578679
# asym 0.0892536 0.0472274
# pair 459 46 Brier ECE10
# vix 0.0973957 0.0695869
# rv 0.092827 0.074051
# term 0.0929767 0.0403151
# credit 0.0972394 0.0692879
# breadth 0.0967523 0.0677673
# asym 0.0929095 0.0723573
# pair 512 48 Brier ECE10
# vix 0.0870746 0.0513172
# rv 0.0863787 0.043765
# term 0.0870511 0.0361752
# credit 0.0871107 0.0511842
# breadth 0.0872516 0.0489934
# asym 0.0859761 0.0317016
# pass [False False False False]
# end CAGR DD Sharpe0 lossYears worstYear orders fees
# vix 1347.38 15.3379 -20.8906 0.9682 1.0 -10.9911 42.0 83.205
# rv 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045
# term 1206.325 13.5141 -24.5631 0.8555 1.0 -16.4948 40.0 77.395
# credit 1277.83 14.4602 -23.0736 0.9083 1.0 -15.4985 40.0 78.81
# breadth 1226.98 13.7922 -20.8998 0.8825 1.0 -13.7896 42.0 80.885
# asym 1435.245 16.3932 -23.5918 0.9703 1.0 -18.0058 18.0 35.705
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945
