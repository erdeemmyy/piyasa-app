"""Genişlik için bugünkü S&P 500 üyelerinin ve endeksin kapanışları (bu klasörde çalıştır). Çıktı: sp.pkl, endeks.pkl (dala yazılmaz)."""
import yfinance as yf, pandas as pd
T=open('sp500_bugun.txt').read().split(); L=[]
for i in range(0,len(T),80):
    L.append(yf.download(T[i:i+80],start='1989-01-01',auto_adjust=True,progress=False,threads=True)['Close'])
C=pd.concat(L,axis=1).dropna(axis=1,how='all'); C.to_pickle('sp.pkl')
E_=yf.download(['^GSPC','^VIX','SPY'],start='1989-01-01',auto_adjust=True,progress=False)['Close']; E_.to_pickle('endeks.pkl')
S=E_['^GSPC'].dropna().index; C=C[C.index.isin(S)]
m=C.rolling(50).mean(); n=m.notna().sum(axis=1); b=((C>m)&m.notna()).sum(axis=1)/n.where(n>0)*100
print(C.shape); print(b.tail(45).round(2).to_string()); print(n[::800])
