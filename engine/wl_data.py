import yfinance as yf, pandas as pd, warnings; warnings.filterwarnings('ignore')
from wl_list import WL, SCAN, MACRO
from etf_map import ETF_UNIV
T=list(dict.fromkeys(WL+SCAN+MACRO+['QQQ','SPY']+list(ETF_UNIV))); D={}
for i in range(0,len(T),50):
    x=yf.download(T[i:i+50],period='2y',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
    for t in T[i:i+50]:
        try:
            d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
            if len(d)>60: D[t]=d
        except Exception: print('miss',t)
pd.to_pickle(D,'wl_daily.pkl'); print(len(D),'symbols')
