import json,subprocess,sys,concurrent.futures as cf,pandas as pd,time,os
D=pd.read_csv('/home/user/piyasa-app/arastirma/bosluk-doldurma/sp500_fiyat_durum.csv.gz')
T=sorted(D[D.fiyatli].t.unique())+['SPY','BTC=F']
def f(t):
    fn=f'/tmp/px/{t}.json'
    for k in range(4):
        subprocess.run(['curl','-s','-m','40','-A','Mozilla/5.0','-o',fn,f"https://query1.finance.yahoo.com/v8/finance/chart/{t.replace('.','-')}?period1=850000000&period2=1798000000&interval=1d&events=split,div"])
        try:
            if json.load(open(fn))['chart']['result'][0]['timestamp']: return
        except Exception: time.sleep(2+3*k)
    return t
with cf.ThreadPoolExecutor(5) as e: print(len(T),[x for x in e.map(f,T) if x])
