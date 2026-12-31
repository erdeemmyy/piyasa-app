"""#21 trial 67, 31 Dec 2026. Reused sample. No tuning.
git show 87303024e7ffe597c7cbd422845124eae07e3c7d:engine/piyasa_yonu/data/yahoo.csv > yahoo.csv
OPENBLAS_NUM_THREADS=1 python engine/risk21bi.py yahoo.csv
Patton & Sheppard (2015) public.econ.duke.edu/~ap172/Patton_Sheppard_REStat_2015.pdf
motivate separating negative variation. Daily proxy, not intraday replication.
At fixed log RV, negative share of squared returns may identify downside risk.
Candidate RV + share. Require strictly lower Brier AND ECE10 than RV and VIX
in BOTH 2019-21 and 2022-25, all dates. Same gate on three VIX additions.
Separate #65 simulation on eligible starts, 20 offset medians, $500,
$1.50 +10bp/order, 6dp, zero cash yield, next adjusted close proxy.
"""
import sys
import hashlib
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from risk21be import forecast, score, account, schedule, ledger

def design(s):
    r=s.pct_change(fill_method=None)
    sq=r.pow(2)
    return pd.DataFrame(dict(rv=np.log(r.rolling(20).std()),
        neg=sq.where(r<0,0).rolling(20).sum()/sq.rolling(20).sum())).loc['2008-05-08':]

def fit(x,y):
    return make_pipeline(StandardScaler(),LogisticRegression()).fit(x,y)

def verify_correction(x,y,clear,trial):
    a=fit(x[['rv']],y)
    b=fit(x.loc[clear,['rv']],y[clear])
    def params(m):
        return [m[0].mean_[0],m[0].scale_[0],m[1].intercept_[0],m[1].coef_[0,0]]
    old,new=params(a),params(b)
    def prob(mu,sd,c,w):
        return expit(c+w*(trial-mu)/sd)
    vals=[prob(*(new[:i]+old[i:])) for i in range(5)]
    print('Claude correction',np.round(vals,5))
    np.testing.assert_allclose(vals,[.2072,.2739,.3635,.3132,.1902],atol=.00006)

def run(d):
    z,keys=forecast(d)
    z=z.loc['2019':].copy()
    s=d.SPY
    x=design(s)
    end=s.index.to_series().shift(-21)
    label=s.iloc[::-1].rolling(20).min().iloc[::-1].shift(-2).le(.95*s.shift(-1))
    clear=(s>.95*s.shift().rolling(20).max()).rolling(20).min().eq(1)
    assert (label[z.index]==z.y).all() and (clear[z.index]==z.clear).all()
    assert x.loc[:z.index[-1]].neg.between(0,1).all()
    for year,b in z.groupby(z.index.year):
        tr=x.index[end[x.index]<b.index[0]]
        assert end[tr].max()<b.index[0]
        if year==2020:
            verify_correction(x.loc[tr],label[tr],clear[tr],x.loc['2020-02-24','rv'])
        z.loc[b.index,'pasym']=fit(x.loc[tr],label[tr]).predict_proba(x.loc[b.index])[:,1]
        r=s.loc[:b.index[0]].iloc[-21:].to_numpy()
        q=np.diff(r)/r[:-1]
        np.testing.assert_allclose(x.loc[b.index[0],'neg'],(q[q<0]**2).sum()/(q**2).sum())
    parts=[z.loc[:'2021'],z.loc['2022':],z]
    print('n/events',[(len(b),int(b.y.sum())) for b in parts])
    scores={}
    for k in keys+['asym']:
        scores[k]=np.array([score(b,k)[:2] for b in parts])
        print(k,'Brier ECE',scores[k].flatten().round(6))
    for k in keys[2:]+['asym']:
        print('pass',k,all((scores[k][:2]<scores[j][:2]).all() for j in ['rv','vix']))
    print('end CAGR DD Sharpe0 lossYears worstYear orders fees')
    for k in keys+['asym','hold','ungated']:
        p=np.zeros(len(z)) if k=='hold' else z.pvix.values if k=='ungated' else np.where(z.clear,z['p'+k],0.)
        print(k,*account(z,p))
    print('asym annual Brier wins vs RV',sum(score(b,'asym')[0]<score(b,'rv')[0] for _,b in z.groupby(z.index.year)))
    a=np.where(z.clear,z.pasym,0)>=.2
    b=np.where(z.clear,z.prv,0)>=.2
    print('different eligible flags',sum(a!=b))
    for v in (a,b):
        nav=ledger(z.price.values,schedule(v,True)[0])[0]
        print('offset0 DD trough',z.index[np.argmin(nav/np.maximum.accumulate(nav))])
if __name__=='__main__':
    with open(sys.argv[1],'rb') as src:
        assert hashlib.sha256(src.read()).hexdigest()=='d4a44131124efe2fd40ca47460f8962af5cbb5bbcbed84e942219204cdf67856'
    run(pd.read_csv(sys.argv[1],index_col=0,parse_dates=True).sort_index().dropna(subset=['SPY']).round(6))

# Günlük 31 Aralık 2026. #65 temiz eğitim 5/5 elendi.
# #66 telafi çalışması Erdem'in kararıyla kapalı. Claude 02b6d05e
# düzeltmesindeki beş adım bağımsız doğrulandı (sıraya bağlı).
# #67 yeni aday 1/1 başarısız, üç ek kıyas da geçmedi (4/4).
# Negatif pay 4/7 yılda RV Brier değerini iyileştirdi, ikinci dönemde
# ECE kötüleşti. 14 uygun günün bayrağı değişti. Son değer farkı
# -164.295 USD. Sonraki soru: fark tek bir takvim yılına mı bağlı?
# Yahoo düzeltilmiş kapanışlar gerçekleşme vekili. Sinyal kapanış
# sonrası, gerçek kotasyon ve dağıtım zaman damgası yok. Örtüşen
# etiketler ve başlangıçlar bağımsız değil. sklearn 1.8.0.
# Claude correction [0.20717 0.27385 0.36348 0.31317 0.19025]
# n/events [(757, 85), (1003, 202), (1760, 287)]
# vix Brier ECE [0.108042 0.096004 0.158091 0.05187  0.136564 0.024844]
# rv Brier ECE [0.111103 0.0995   0.157441 0.04481  0.13751  0.044594]
# term Brier ECE [0.103085 0.086985 0.162813 0.056512 0.137123 0.030873]
# credit Brier ECE [0.10796  0.096023 0.158425 0.04891  0.136719 0.023675]
# breadth Brier ECE [0.106838 0.091586 0.159436 0.060631 0.136813 0.026117]
# asym Brier ECE [0.111009 0.098312 0.156518 0.046902 0.136944 0.038046]
# pass term False
# pass credit False
# pass breadth False
# pass asym False
# end CAGR DD Sharpe0 lossYears worstYear orders fees
# vix 1347.38 15.3379 -20.8906 0.9682 1.0 -10.9911 42.0 83.205
# rv 1599.54 18.2254 -20.8906 1.0793 1.0 -11.5553 22.0 44.045
# term 1206.325 13.5141 -24.5631 0.8555 1.0 -16.4948 40.0 77.395
# credit 1277.83 14.4602 -23.0736 0.9083 1.0 -15.4985 40.0 78.81
# breadth 1226.98 13.7922 -20.8998 0.8825 1.0 -13.7896 42.0 80.885
# asym 1435.245 16.3932 -23.5918 0.9703 1.0 -18.0058 18.0 35.705
# hold 1438.77 16.4352 -33.7173 0.8701 1.0 -18.1754 2.0 4.945
# ungated 862.49 8.1564 -20.8955 0.7091 1.0 -16.7684 48.0 89.365
# asym annual Brier wins vs RV 4
# different eligible flags 14
# offset0 DD trough 2022-10-12 00:00:00
# offset0 DD trough 2020-03-23 00:00:00
