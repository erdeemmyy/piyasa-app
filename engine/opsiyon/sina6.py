# Goyal-Saretto gerçek bid/ask ile (egim2.csv.gz ay başı ATM straddle); çalıştır: engine/opsiyon içinde python sina6.py (close.pkl: Yahoo düzeltilmiş kapanış)
import pandas as pd,numpy as np
E=pd.read_csv('veri/egim2.csv.gz',parse_dates=['date','exp']).dropna()
C=pd.read_pickle('/tmp/opsdata/close.pkl');C.index=pd.to_datetime(C.index).tz_localize(None)
lr=np.log(C).diff();HV=lr.rolling(252).std()*np.sqrt(252)
R=[]
for _,x in E.iterrows():
    if x.t not in C: continue
    i=C.index.searchsorted(x.date);j=C.index.searchsorted(x.exp,side='right')-1
    if j>=len(C) or x.exp>C.index[-1] or i>=len(C): continue
    S0=C[x.t].iloc[i];ST=C[x.t].iloc[j];hv=HV[x.t].iloc[i-1] if i>0 else np.nan
    if not np.isfinite(ST*hv*S0): continue
    # ölçek: Yahoo düzeltilmiş kapanış vs işlem günü strike — oran ile düzelt
    K=x.K; iv=(x.catm+x.patm)/2; pay=abs(ST/S0*1.0-K/S0)  # birim S0
    # strike ATM varsayımı kontrol
    pay=abs(ST/S0-1); S0=K
    if min(x.cb,x.pb)<=0: continue
    mid=((x.cb+x.ca)/2+(x.pb+x.pa)/2)/S0; ask=(x.ca+x.pa)/S0; bid=(x.cb+x.pb)/S0
    R.append(dict(d=x.date,t=x.t,f=np.log(hv/iv),uzun_ask=pay/ask-1,kisa_bid=1-pay/bid,uzun_mid=pay/mid-1,spr=(ask-bid)/mid))
R=pd.DataFrame(R);print(len(R),R.d.nunique(),'ort spread',R.spr.median().round(3))
rows=[]
for d,g in R.groupby('d'):
    if len(g)<30: continue
    q=pd.qcut(g.f.rank(method='first'),5,labels=False)
    u=g[q==4];a=g[q==0]
    rows.append(dict(d=d,mid=u.uzun_mid.mean()-a.uzun_mid.mean(),gercek=(u.uzun_ask.mean()+a.kisa_bid.mean())/2,uzun=u.uzun_ask.mean(),kisa=a.kisa_bid.mean(),hep_mid=g.uzun_mid.mean()))
D=pd.DataFrame(rows).set_index('d')
for k in D:
    for nm,z in (('hepsi',D[k]),('2019-21',D[k][:'2021']),('2022-23',D[k]['2022':])):
        print(k,nm,len(z),'ort %',round(z.mean()*100,1),'t',round(z.mean()/z.std()*np.sqrt(len(z)),2))
