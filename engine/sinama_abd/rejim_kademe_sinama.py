"""Motor-ABD sınaması 4b: SPY 200 günlük ortalamanın altındayken kademe şartı geri gelsin mi?
kademe_panel.csv.gz (ay sonu, fs2, kademede mi, 12 ay SPY'ye göre fazla getiri) + o ay sonu SPY'nin 200 günlük ortalamaya göre durumu.
Kurallar: A = şartsız (yayındaki), B = her zaman şartlı, C = SPY 200 altındayken şartlı, üstündeyken şartsız.
Ölçüler: ortalama, medyan, SPY'nin gerisinde kalan oran, en kötü %5/%10, yıllara göre; ayrıca yalnız SPY 200 altı aylar.
Çıktı: sinama_abd/sonuc_rejim_kademe.json"""
import os, sys, json, datetime as dt
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__))
import yfinance as yf
X=pd.read_csv(os.path.join(HERE,'kademe_panel.csv.gz'))
s=yf.download('SPY',period='10y',interval='1d',auto_adjust=True,progress=False)['Close'].squeeze()
m=s.rolling(200).mean()
def alti(t):
    i=s.index.searchsorted(pd.Timestamp(t),side='right')-1
    return bool(s.iloc[i]<m.iloc[i])
X['spy_alti']=X.tarih.map({t:alti(t) for t in X.tarih.unique()})
k=X[(X.fs2>=70)&X.trend_ok&~X.ayi].dropna(subset=['r12'])
K={'A_sartsiz':k,'B_hep_sartli':k[k.inzone],'C_ayida_sartli':k[(~k.spy_alti)|k.inzone]}
def oz(Y):
    if not len(Y): return None
    return dict(n=int(len(Y)),ort=round(float(Y.r12.mean())*100,2),medyan=round(float(Y.r12.median())*100,2),geride=round(float((Y.r12<0).mean())*100,1),
                kotu10=round(float(Y.r12.quantile(.1))*100,1),kotu5=round(float(Y.r12.quantile(.05))*100,1),
                d1=round(float(Y[Y.tarih<'2023-01-01'].r12.mean())*100,2),d2=round(float(Y[Y.tarih>='2023-01-01'].r12.mean())*100,2),
                yil={str(a):round(float(b)*100,1) for a,b in Y.groupby(Y.tarih.str[:4]).r12.mean().items()})
S=dict(tarih=str(dt.date.today()),spy_alti_aylar=sorted(X[X.spy_alti].tarih.unique().tolist()),
       tum={n:oz(Y) for n,Y in K.items()},spy_alti={n:oz(Y[Y.spy_alti]) for n,Y in K.items()},spy_ustu={n:oz(Y[~Y.spy_alti]) for n,Y in K.items()})
json.dump(S,open(os.path.join(HERE,'sonuc_rejim_kademe.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
