import sys,os,time,warnings; warnings.filterwarnings('ignore')
W=os.path.dirname(os.path.abspath(__file__))+'/'; VK=os.environ.get('LK_VERI','/tmp/lk'); os.makedirs(VK,exist_ok=True); sys.path[:0]=[W,os.path.dirname(W[:-1])]
import pandas as pd, yfinance as yf
part=sys.argv[1]
DU=pd.read_csv(W+'sp500_fiyat_durum.csv.gz')
if part=='u0':
    import kisa_sinama as K
    from wl_list import WL,SCAN
    T=[t for t in dict.fromkeys(WL+SCAN+['SPY']) if t not in K.ETF]+['QQQ']
else: T=sorted(DU[DU.fiyatli].t.unique())
D={}
def al(L):
    x=yf.download([t.replace('.','-') for t in L],start='1995-01-01',end='2026-12-19',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=8)
    for t in L:
        try:
            d=x[t.replace('.','-')][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
            if len(d)>60: D[t]=d
        except Exception: pass
for i in range(0,len(T),50): al(T[i:i+50])
m=[t for t in T if t not in D]
for i in range(0,len(m),20): al(m[i:i+20])
pd.to_pickle(D,f'{VK}/{part}.pkl'); print(part,len(T),len(D),[t for t in T if t not in D][:20])
