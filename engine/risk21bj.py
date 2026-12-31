"""#21 trial 68. Reuse 2019-25. Freeze #67 forecasts and trades.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bj.py yahoo.csv
Giacomini & Rossi doi:10.1002/jae.1177 motivate local comparisons.
Our deletion stress, not their statistical test. Omit every rolling
252-session block plus decisions up to 21 sessions before it whose
outcome touches it. No retraining or market path stitching.
Require negative Brier and ECE10 differences after every deletion
versus parent (RV for asym, VIX otherwise) and both single models.
Separately: is #67 RV wealth lead robust? Remove log NAV contributions
in each block, require positive median RV-minus-asym on the remainder.
Attribution only, not a tradable strategy. Same $500 simulation as #67.
"""
import sys, hashlib
import pandas as pd
import numpy as np
from risk21bi import design, fit, forecast, score, account, ledger, schedule

def remainder(a,left,right):
    c=np.vstack([np.zeros(a.shape[1]),a.cumsum(axis=0)])
    return c[-1]-(c[right]-c[left])

def stress(z,k,left,right):
    p=z['p'+k].to_numpy()
    e=p-z.y.to_numpy()
    bins=np.eye(10)[np.floor(10*p).astype(int)]
    raw=remainder(np.column_stack([e**2,e[:,None]*bins]),left,right)
    n=len(z)-right+left
    out=np.column_stack([raw[:,0],abs(raw[:,1:]).sum(axis=1)])/n[:,None]
    for i in [0,len(left)//2,len(left)-1]:
        b=pd.concat([z.iloc[:left[i]],z.iloc[right[i]:]])
        np.testing.assert_allclose(out[i],score(b,k)[:2],atol=1e-12)
    return out

def contributions(z,p):
    logs=np.zeros((len(z),20))
    for j in range(20):
        nav=ledger(z.price.values[j:],schedule(p[j:]>=.2,True)[0])[0]
        logs[j+1:,j]=np.diff(np.log(nav))
        assert np.isclose(500*np.exp(logs[:,j].sum()),nav[-1])
    return logs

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
    lo=np.arange(len(z)-251)
    hi=lo+252
    left=np.maximum(0,lo-21)
    assert (end[z.index[left[lo>21]-1]].values<z.index[lo[lo>21]].values).all()
    def dates(i):
        return str(z.index[lo[i]].date())+'..'+str(z.index[hi[i]-1].date())
    metrics={k:stress(z,k,left,hi) for k in keys+['asym']}
    print('windows',len(lo),'end CAGR DD Sharpe0 lossYears worstYear orders fees')
    logs={}
    for k in keys+['asym','hold']:
        p=np.where(z.clear,z['p'+k],0) if k!='hold' else np.zeros(len(z))
        print(k,*account(z,p))
        logs[k]=contributions(z,p)
    for k in keys[2:]+['asym']:
        for ref in ('vix','rv'):
            m=metrics[k]-metrics[ref]
            delta=logs[k]-logs[ref]
            gap=np.median(remainder(delta,lo,hi),axis=1)
            assert np.isclose(gap[0],np.median(delta[252:].sum(axis=0)))
            if (k,ref)==('asym','rv'):
                # Independent complement and wealth-ratio identity.
                relative=np.exp(delta.cumsum(0))
                direct=[]
                for l,h in zip(lo,hi):
                    ratio=relative[-1]/relative[h-1]*(relative[l-1] if l else 1)
                    direct.append(np.median(np.log(ratio)))
                    q=z.iloc[np.r_[0:max(0,l-21),h:len(z)]]
                    assert ((q.pasym-q.y)**2).mean()<((q.prv-q.y)**2).mean()
                np.testing.assert_allclose(direct,gap,atol=1e-12)
                print('reversals',[dates(i) for i in np.flatnonzero(gap>0)])
            print(k,ref,'better Brier ECE both',*(m<0).sum(axis=0),sum((m<0).all(axis=1)),
                  'Brier range',*np.round([m[:,0].min(),m[:,0].max()],7),
                  'worst removal',dates(m[:,0].argmax()),
                  'remaining log lead',sum(gap>0),'range',*np.round([gap.min(),gap.max()],6),
                  'max after',dates(gap.argmax()))
    for y in range(2019,2026):
        idx=np.flatnonzero(z.index.year==y)
        keep=(np.arange(len(z))<idx[0]-21)|(np.arange(len(z))>idx[-1])
        q=z.iloc[keep]
        print('omit',y,'asym-rv',*(score(q,'asym')-score(q,'rv'))[:2].round(7),
              'log gap',round(np.median((logs['asym']-logs['rv'])[z.index.year!=y].sum(0)),6))

if __name__=='__main__':
    with open(sys.argv[1],'rb') as f:
        assert hashlib.sha256(f.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# 31 Aralık 2026. #67 4/4 başarısız, Claude negatif_pay_kontrol.py
# tekrarı negatif_pay.txt ile birebir eşleşti. #68'de de 4/4 tahmin
# adayı ortak koşulu geçmedi. RV getiri üstünlüğü dört örtüşen
# pencerede tersine döndü. Bu bir getiri katkısı tanısı, yeni test
# dönemi veya bağımsız tekrarlar değil. #65 gibi sakin günlerde
# p>=.20 ise ertesi düzeltilmiş kapanıştan 20 seans yarım hedef.
# İşlem başına 1,50 USD + 10 bp, 6 ondalık adet, faiz yok.
# Sonraki soru: Negatif payın Brier farkı yalnız pozisyon
# değiştirilemeyen tarihlerden mi geliyor?
# windows 1509 end CAGR DD Sharpe0 lossYears worstYear orders fees
# vix 1347.38 15.3379 -20.8906 0.9682 1.0 -10.9911 42.0 83.205
# rv 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045
# term 1206.325 13.5141 -24.5631 0.8555 1.0 -16.4948 40.0 77.395
# credit 1277.83 14.4602 -23.0736 0.9083 1.0 -15.4985 40.0 78.81
# breadth 1226.98 13.7922 -20.8998 0.8825 1.0 -13.7896 42.0 80.885
# asym 1435.245 16.3932 -23.5918 0.9703 1.0 -18.0058 18.0 35.705
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945
# term vix better Brier ECE both 325 677 315 Brier range -0.0032241 0.0030736 worst removal 2020-02-27..2021-02-25 remaining log lead 0 range -0.139283 -0.014896 max after 2022-04-20..2023-04-20
# term rv better Brier ECE both 822 1281 687 Brier range -0.0077357 0.0041527 worst removal 2019-09-06..2020-09-03 remaining log lead 0 range -0.288169 -0.164186 max after 2021-10-05..2022-10-04
# credit vix better Brier ECE both 264 1409 225 Brier range -0.0001833 0.0002818 worst removal 2022-10-20..2023-10-20 remaining log lead 7 range -0.062941 0.009111 max after 2022-04-20..2023-04-20
# credit rv better Brier ECE both 1005 1411 907 Brier range -0.004793 0.002189 worst removal 2019-05-02..2020-04-30 remaining log lead 0 range -0.254126 -0.093477 max after 2021-05-13..2022-05-11
# breadth vix better Brier ECE both 324 553 233 Brier range -0.0009912 0.0011576 worst removal 2020-05-21..2021-05-20 remaining log lead 0 range -0.111166 -0.037476 max after 2019-06-04..2020-06-02
# breadth rv better Brier ECE both 968 1369 828 Brier range -0.0051226 0.0027489 worst removal 2019-09-06..2020-09-03 remaining log lead 0 range -0.271226 -0.157699 max after 2020-12-11..2021-12-10
# asym vix better Brier ECE both 657 277 21 Brier range -0.0025396 0.0041328 worst removal 2021-06-11..2022-06-09 remaining log lead 1390 range -0.030558 0.184808 max after 2022-04-20..2023-04-20
# reversals ['2022-04-13..2023-04-14', '2022-04-14..2023-04-17', '2022-04-20..2023-04-20', '2022-04-21..2023-04-21']
# asym rv better Brier ECE both 1509 1398 1398 Brier range -0.0009199 -0.0001034 worst removal 2024-09-20..2025-09-23 remaining log lead 4 range -0.122808 0.007701 max after 2022-04-20..2023-04-20
# omit 2019 asym-rv -0.0006901 -0.0065484 log gap -0.10838
# omit 2020 asym-rv -0.0005175 -0.0090098 log gap -0.10838
# omit 2021 asym-rv -0.0007338 0.0029418 log gap -0.113268
# omit 2022 asym-rv -0.0006574 -0.0033011 log gap -0.032645
# omit 2023 asym-rv -0.0006587 -0.0044686 log gap -0.078038
# omit 2024 asym-rv -0.0007032 -0.0052893 log gap -0.108381
# omit 2025 asym-rv -0.0001575 -0.0081929 log gap -0.101189
