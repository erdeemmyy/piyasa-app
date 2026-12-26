"""Portföy düzeyinde kripto kuralları: eşit ağırlık al-tut, trend filtresi, BTC rejimi, kesitsel momentum, oynaklık hedefi."""
import numpy as np, pandas as pd
import os; K=os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(K,'veri'),exist_ok=True); os.makedirs(os.path.join(K,'sonuclar'),exist_ok=True)
D=pd.read_pickle(os.path.join(K,'veri','gunluk.pkl'))
CL=pd.DataFrame({c:d.Close for c,d in D.items()}).loc['2017-06':]
VO=pd.DataFrame({c:d.Volume for c,d in D.items()}).reindex(CL.index).rolling(20).mean()
R=CL.pct_change().clip(-0.9,3)          # Yahoo veri hatalarına karşı uç kırpma
UYG=(VO>=1e6)&(CL.notna().cumsum()>=200)  # likit ve en az 200 gün geçmişi olan
BTC=CL.BTC; BG=(BTC>BTC.rolling(200).mean())
MAL=0.0015
def calis(W):
    W=W.fillna(0); r=(W.shift(1)*R.fillna(0)).sum(axis=1)-W.diff().abs().sum(axis=1).shift(1).fillna(0)*MAL
    return r.loc['2018-01-01':]
def ew(mask):
    m=mask&UYG; return m.div(UYG.sum(axis=1),axis=0)       # her coin 1/N(uygun evren); sinyal yoksa nakit
def topn(score,n,mask=None):
    s=score.where(UYG); 
    if mask is not None: s=s.where(mask)
    rk=s.rank(axis=1,ascending=False); W=(rk<=n).astype(float)
    W=W.div(W.sum(axis=1).replace(0,np.nan),axis=0).fillna(0)
    # haftalık yeniden dengeleme
    wk=W.index.dayofweek==0; W=W.where(pd.Series(wk,index=W.index),np.nan).ffill().fillna(0)
    return W
def voltgt(W,hedef=0.5):
    r=calis(W).reindex(W.index).fillna(0); v=r.rolling(30).std()*np.sqrt(365)
    k=(hedef/v).clip(upper=1).shift(0).fillna(0); return W.mul(k,axis=0)
S={}
S['BTC al-tut']=pd.DataFrame({'BTC':1.0},index=CL.index).reindex(columns=CL.columns).fillna(0)
S['EW al-tut (likit evren)']=ew(pd.DataFrame(True,index=CL.index,columns=CL.columns))
SMA50=CL.rolling(50).mean(); SMA20=CL.rolling(20).mean(); SMA100=CL.rolling(100).mean()
S['Trend: coin>SMA50']=ew(CL>SMA50)
S['Trend: coin>SMA20']=ew(CL>SMA20)
S['Trend: coin>SMA100']=ew(CL>SMA100)
S['Rejim: BTC>SMA200 iken EW']=ew(pd.DataFrame(True,index=CL.index,columns=CL.columns)).mul(BG,axis=0)
S['Trend SMA50 + BTC rejimi']=ew(CL>SMA50).mul(BG,axis=0)
M28=CL/CL.shift(28)-1; M7=CL/CL.shift(7)-1; M90=CL/CL.shift(90)-1
S['Momentum ilk10 (28g)']=topn(M28,10)
S['Momentum ilk10 (28g) + BTC rejimi']=topn(M28,10).mul(BG,axis=0)
S['Momentum ilk10 (28g) + coin>SMA50 + rejim']=topn(M28,10,CL>SMA50).mul(BG,axis=0)
S['Momentum ilk10 (90g) + rejim']=topn(M90,10).mul(BG,axis=0)
S['Momentum ilk10 (7g) + rejim']=topn(M7,10).mul(BG,axis=0)
S['Trend SMA50 + oynaklık hedefi %50']=voltgt(ew(CL>SMA50))
S['Mom28+SMA50+rejim + oynaklık %50']=voltgt(topn(M28,10,CL>SMA50).mul(BG,axis=0))
def met(r):
    if len(r)<60: return [np.nan]*4
    eq=(1+r).cumprod(); y=len(r)/365
    return [100*(eq.iloc[-1]**(1/y)-1), r.mean()/r.std()*np.sqrt(365) if r.std()>0 else np.nan, 100*(eq/eq.cummax()-1).min(), 100*(eq.iloc[-1]-1)]
rows=[];yil=[]
for k,W in S.items():
    r=calis(W); row={'strateji':k}
    for p,(a,b) in {'2018-21':('2018','2021-12-31'),'2022-26':('2022','2026-12-31'),'2025-26':('2025','2026-12-31')}.items():
        m=met(r.loc[a:b]); row.update({f'{p} yıllık%':m[0],f'{p} Sharpe':m[1],f'{p} düşüş%':m[2]})
    row['ort. maruziyet']=W.loc['2018':].sum(axis=1).mean()
    rows.append(row); yil.append(pd.Series({y:100*((1+g).prod()-1) for y,g in r.groupby(r.index.year)},name=k))
T=pd.DataFrame(rows).round(2); Y=pd.DataFrame(yil).round(0)
pd.set_option('display.width',250); pd.set_option('display.max_columns',30)
print(T.to_string(index=False)); print(); print(Y.to_string())
T.to_csv(os.path.join(K,'sonuclar','portfoy.csv'),index=False); Y.to_csv(os.path.join(K,'sonuclar','portfoy_yillik.csv'))
print('\n--- ek ---')
S2={}
S2['BTC trend (BTC>SMA50)']=S['BTC al-tut'].mul(BTC>BTC.rolling(50).mean(),axis=0)
S2['BTC+ETH trend SMA50']=(pd.DataFrame({'BTC':0.5*(CL.BTC>SMA50.BTC),'ETH':0.5*(CL.ETH>SMA50.ETH)},index=CL.index).reindex(columns=CL.columns).fillna(0))
HV=VO.where(UYG).rank(axis=1,ascending=False)<=10
def ewm(mask,base):
    m=mask&base; return m.div(base.sum(axis=1).replace(0,np.nan),axis=0).fillna(0)
S2['Hacimde ilk10, SMA50 + rejim']=ewm(CL>SMA50,HV).mul(BG,axis=0)
S2['Hacimde ilk10, al-tut']=ewm(pd.DataFrame(True,index=CL.index,columns=CL.columns),HV)
RB=CL.div(CL.BTC,axis=0); S2['Göreli güç (coin/BTC>SMA50) + SMA50 + rejim']=ew((CL>SMA50)&(RB>RB.rolling(50).mean())).mul(BG,axis=0)
S2['Hacimde ilk10, göreli güç + SMA50 + rejim']=ewm((CL>SMA50)&(RB>RB.rolling(50).mean()),HV).mul(BG,axis=0)
rows=[];yil=[]
for k,W in S2.items():
    r=calis(W); row={'strateji':k}
    for p,(a,b) in {'2018-21':('2018','2021-12-31'),'2022-26':('2022','2026-12-31'),'2025-26':('2025','2026-12-31')}.items():
        m=met(r.loc[a:b]); row.update({f'{p} yıllık%':m[0],f'{p} Sharpe':m[1],f'{p} düşüş%':m[2]})
    row['ort. maruziyet']=W.loc['2018':].sum(axis=1).mean(); rows.append(row); yil.append(pd.Series({y:100*((1+g).prod()-1) for y,g in r.groupby(r.index.year)},name=k))
T2=pd.DataFrame(rows).round(2); Y2=pd.DataFrame(yil).round(0); print(T2.to_string(index=False)); print(Y2.to_string())
pd.concat([T,T2]).to_csv(os.path.join(K,'sonuclar','portfoy.csv'),index=False); pd.concat([Y,Y2]).to_csv(os.path.join(K,'sonuclar','portfoy_yillik.csv'))
