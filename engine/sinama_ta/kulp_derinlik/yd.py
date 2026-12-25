import requests,pandas as pd,pickle,time
from concurrent.futures import ThreadPoolExecutor
T=list(pickle.load(open('all.pkl','rb')))+['SPY']
S=requests.Session(); S.headers['User-Agent']='Mozilla/5.0'
def get(t):
    for k in range(4):
        try:
            r=S.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{t}',params=dict(interval='1d',period1=0,period2=int(time.time()),events='split'),timeout=40)
            if r.status_code==429: time.sleep(5*(k+1)); continue
            r=r.json()['chart']['result'][0]; q=r['indicators']['quote'][0]
            return t,pd.DataFrame(dict(Open=q['open'],High=q['high'],Low=q['low'],Close=q['close'],Volume=q['volume']),index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna(subset=['Close'])
        except Exception: time.sleep(2)
    return t,None
D={}
with ThreadPoolExecutor(6) as ex:
    for t,d in ex.map(get,T):
        if d is not None and len(d): D[t]=d[~d.index.duplicated(keep='last')]
print(len(T),len(D)); pickle.dump(D,open('dmax.pkl','wb'))
