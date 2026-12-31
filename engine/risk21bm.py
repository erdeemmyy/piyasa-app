"""#21 SPY 71, 31 Dec 2026. Reuse 2019-25, no tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bm.py yahoo.csv
Preis et al doi:10.1038/srep00752 report concurrent equity stress and
correlation. Test predictive extension: synchronous sector returns may
expose common risk missed by the count above moving averages.
One addition to VIX + breadth: 20-day mean of 36 Pearson correlations.
Require lower Brier AND CORP MCB than parent, VIX and RV in both eras
on all days and #70 frozen subset (eligibility of six prior rules only).
Separately compare end, Sharpe0 and drawdown with parent, RV and hold.
"""
import sys, hashlib
import numpy as np
import pandas as pd
from risk21bl import available, design, fit, forecast, score, account, measure

def sector_features(d):
    etf=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()]
    ret=etf.pct_change(fill_method=None)
    pairs=[ret[a].rolling(20).corr(ret[b])
           for i,a in enumerate(ret) for b in etf.columns[:i]]
    rho=pd.concat(pairs,axis=1).mean(axis=1,skipna=False)
    ma=etf.rolling(50).mean()
    width=etf.gt(ma).mean(axis=1).where(ma.notna().all(axis=1))
    return pd.DataFrame(dict(vix=np.log(d['^VIX']),breadth=width,rho=rho))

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
    f=sector_features(d).loc[x.index]
    assert np.isfinite(f.loc[:z.index[-1]]).all().all()
    # Full matrix cross-check of each test-day pair average
    r=d['XLK XLF XLE XLV XLI XLY XLP XLU XLB'.split()].pct_change(fill_method=None)
    direct=[np.corrcoef(r.iloc[i-19:i+1].values.T)[np.triu_indices(9,1)].mean()
            for i in r.index.get_indexer(z.index)]
    np.testing.assert_allclose(direct,f.rho[z.index],atol=1e-10)
    for yr,b in z.groupby(z.index.year):
        tr=f.index[end[f.index]<b.index[0]]
        assert end[tr].max()<b.index[0]
        for k,cols in [('breadth',['vix','breadth']),('sync',list(f))]:
            model=fit(f.loc[tr,cols],label[tr])
            p=model.predict_proba(f.loc[b.index,cols])[:,1]
            if k=='breadth':
                np.testing.assert_allclose(p,b.pbreadth,atol=1e-10)
            else:
                z.loc[b.index,'psync']=p
                print(yr,'rho slope',round(model[1].coef_[0,-1],5),
                      'delta BS',round(np.mean((p-b.y)**2-(b.pbreadth-b.y)**2),7))
    keys.append('sync')
    prob['sync']=np.where(clear,z.psync,0)
    print('eligible threshold changes',sum((prob['sync']>=.2)!=(prob['breadth']>=.2)))
    passes=[]
    for group,m in [('all',np.ones(len(z),bool)),('frozen',free)]:
        for era,b in [('pooled',m),('2019-21',m & (z.index.year<=2021)),
                      ('2022-25',m & (z.index.year>=2022))]:
            q=z[b]
            a=measure(q,keys)
            print(group,era,len(q),q.y.sum(),'BS MCB DSC ECE10')
            for k,row in zip(keys,a):
                print(k,*row[:3].round(8),round(score(q,k)[1],8))
            if era!='pooled':
                passes.append((a[-1,:2]<a[[0,1,4],:2]).all())
    print('joint pass',all(passes))
    print('end CAGR DD Sharpe0 lossYears worstYear orders fees')
    stats={k:account(z,p) for k,p in dict(**prob,hold=np.zeros(len(z))).items()}
    for k,row in stats.items():
        print(k,*row)
    print('economic dominance',all(np.all(stats['sync'][[0,2,3]]>stats[k][[0,2,3]])
                                    for k in ['breadth','rv','hold']))

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# Günlük 71. #70 0/4 geçti. Claude e75dc72c corp_kontrol.py çıktısı
# corp.txt ile aynı. Genişlik kalibrasyon kazancına karşın DSC kaybetmişti.
# #71 tek yeni aday başarısız (1/1). Genişliğe karşı 3/7 yıl Brier iyi,
# sabit 670 günde iki kesitte de DSC arttı fakat MCB ve BS kötüleşti.
# 164 eşik değişimi emir sayısı değildir. Hesap tüm yolu kullanır.
# Yıllık ileri eğitim, t+1 kapanışa göre t+2..21 en az %5 kayıp.
# Veri tekrar kullanıldı. Örtüşen etiketler, tarihsel veri sürümleri
# doğrulanamadı. 9 ETF evreni, kapanış sonrası sinyal, sonraki
# düzeltilmiş kapanış vekili. p>=.20 ve temizse 20 seans yarı pozisyon.
# 500 USD, 6 ondalık adet, nakit faizsiz, emir başına 1.50 USD + 10bp,
# 20 başlangıç medyanı. Sonraki soru: zamanlama etkisini ayırmak için
# aynı pozisyon yolunda maliyet öncesi fark ile net fark nasıl değişiyor?
# 2019 rho slope -0.3335 delta BS -0.0004676
# 2020 rho slope -0.36164 delta BS 0.0029126
# 2021 rho slope -0.33221 delta BS 0.0169763
# 2022 rho slope -0.18662 delta BS -0.0062442
# 2023 rho slope -0.25758 delta BS 0.0034391
# 2024 rho slope -0.22156 delta BS 0.0019784
# 2025 rho slope -0.22196 delta BS -0.0042967
# eligible threshold changes 164
# all pooled 1760 287 BS MCB DSC ECE10
# vix 0.1365644 0.00489516 0.00480771 0.02484355
# rv 0.13751035 0.00791482 0.00688142 0.04459364
# term 0.13712316 0.00510634 0.00446013 0.03087287
# credit 0.136719 0.00482905 0.004587 0.02367468
# breadth 0.136813 0.00452407 0.00418802 0.02611666
# asym 0.13694399 0.00688146 0.00641442 0.0380462
# sync 0.13886638 0.00688208 0.00449265 0.03852724
# all 2019-21 757 85 BS MCB DSC ECE10
# vix 0.10804236 0.01576089 0.00739587 0.09600408
# rv 0.11110318 0.01491422 0.00348839 0.09950018
# term 0.10308459 0.01328222 0.00987497 0.08698504
# credit 0.10795982 0.01572932 0.00744684 0.09602349
# breadth 0.10683833 0.01452614 0.00736515 0.09158577
# asym 0.11100852 0.01492959 0.00359841 0.09831232
# sync 0.1133074 0.02141454 0.00778448 0.1056716
# all 2022-25 1003 202 BS MCB DSC ECE10
# vix 0.15809102 0.00738249 0.01012701 0.05186966
# rv 0.15744078 0.00983833 0.01323309 0.04481026
# term 0.16281328 0.00591885 0.00394111 0.05651245
# credit 0.15842459 0.00697169 0.00938265 0.04890956
# breadth 0.15943595 0.00561046 0.00701005 0.06063071
# asym 0.15651841 0.0081696 0.01248672 0.04690233
# sync 0.15815666 0.00609648 0.00877535 0.0512103
# frozen pooled 670 82 BS MCB DSC ECE10
# vix 0.10842466 0.00242757 0.00141214 0.02914126
# rv 0.10627153 0.00751508 0.00865277 0.02386554
# term 0.10663974 0.00152885 0.00229834 0.00647681
# credit 0.10847822 0.00224552 0.00117652 0.02814369
# breadth 0.1082683 0.00192108 0.001062 0.02807601
# asym 0.10578282 0.0097455 0.0113719 0.01294428
# sync 0.11117645 0.0048401 0.00107287 0.02681307
# frozen 2019-21 262 38 BS MCB DSC ECE10
# vix 0.12767366 0.00549018 0.00181862 0.0253652
# rv 0.12264144 0.02739213 0.02875279 0.04792122
# term 0.12423343 0.00339354 0.00316221 0.03554137
# credit 0.12770501 0.00528439 0.00158148 0.02537725
# breadth 0.12714437 0.00397292 0.00083065 0.03265416
# asym 0.12228017 0.02835561 0.03007753 0.04972927
# sync 0.13405561 0.01163528 0.00158177 0.07969175
# frozen 2022-25 408 44 BS MCB DSC ECE10
# vix 0.09606377 0.00407632 0.00422555 0.03489026
# rv 0.09575948 0.00824557 0.00869909 0.03004361
# term 0.09534183 0.00458819 0.00545936 0.01393675
# credit 0.09613161 0.00422502 0.0043064 0.03478122
# breadth 0.0961469 0.00221247 0.00227856 0.0322874
# asym 0.09518893 0.0106121 0.01163616 0.01067746
# sync 0.09648444 0.00301794 0.0027465 0.03513659
# joint pass False
# end CAGR DD Sharpe0 lossYears worstYear orders fees
# vix 1347.38 15.3379 -20.8906 0.9682 1.0 -10.9911 42.0 83.205
# rv 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045
# term 1206.325 13.5141 -24.5631 0.8555 1.0 -16.4948 40.0 77.395
# credit 1277.83 14.4602 -23.0736 0.9083 1.0 -15.4985 40.0 78.81
# breadth 1226.98 13.7922 -20.8998 0.8825 1.0 -13.7896 42.0 80.885
# asym 1435.245 16.3932 -23.5918 0.9703 1.0 -18.0058 18.0 35.705
# sync 1156.455 12.8253 -20.8997 0.8539 1.0 -13.0242 58.0 111.635
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945
# economic dominance False
