"""1 saatlik veri (60 gün) -> wl_1h.pkl ; 4 saatlik mumlar seans başına hizalı (09:30-13:30, 13:30-16:00 ET)"""
import yfinance as yf, pandas as pd, pickle, warnings, sys; warnings.filterwarnings('ignore')
R=pickle.load(open('wl_res.pkl','rb'))
T=sorted(set(R)|{'QQQ','SPY'}); D={}
for i in range(0,len(T),60):
    try: x=yf.download(T[i:i+60],period='60d',interval='60m',auto_adjust=True,group_by='ticker',progress=False,threads=True,prepost=False)
    except Exception as e: print('hata',e); continue
    for t in T[i:i+60]:
        try:
            d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
            if len(d)>60: D[t]=d
        except Exception: pass
pd.to_pickle(D,'wl_1h.pkl'); print(len(D),'sembol 1s')
