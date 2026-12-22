import sys,os,time,json,random
sys.path[:0]=['/tmp/ma/engine/sinama_abd','/tmp/ma/engine']
import pandas as pd, yfinance as yf
os.chdir('/tmp/ma/engine')
from wl_list import WL,SCAN
import kisa_sinama as K
def indir(T,start='1989-01-01'):
    D={}
    for i in range(0,len(T),50):
        p=T[i:i+50]
        for k in range(3):
            try: x=yf.download([t.replace('.','-') for t in p],start=start,end='2026-12-19',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True); break
            except Exception as e: print(type(e).__name__); time.sleep(5); x=None
        if x is None: continue
        for t in p:
            try:
                d=x[t.replace('.','-')][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d)>300: D[t]=d
            except Exception: pass
        print(i,len(D),flush=True)
    return D
w=sys.argv[1]
T0=[t for t in dict.fromkeys(WL+SCAN+['SPY']) if t not in K.ETF]
if w=='u0': T=T0+['QQQ']
elif w=='u2':
    DU=pd.read_csv('sinama_abd/sp500_fiyat_durum.csv.gz'); T=sorted(DU[DU.fiyatli].t.unique())
else:
    c=[v['ticker'] for v in json.load(open('cik_all.json')).values()]; DU=pd.read_csv('sinama_abd/sp500_fiyat_durum.csv.gz')
    c=sorted({t for t in c if t.isalpha() and len(t)<=4}-set(T0)-set(DU.t)); random.Random(20261222).shuffle(c); T=c[:2400]
print(w,len(T)); pd.to_pickle(indir(T),f'/tmp/sd/{w}.pkl')
