import ortak as o,time
D=o.yukle('u0'); s=D['SPY']; f=set(s.index[0::3])
for t in ('AAPL','AMD','RKLB'):
    a=time.time(); r=o.kur((t,D[t],s,f,'2009-12-01')); print(t,len(r),time.time()-a)
import pandas as pd
CH=pd.read_csv(o.HER+'canli_havuz.csv.gz',parse_dates=['gun']); print(((CH.t=='AMD')&(CH.gun>='2009-12-01')).sum())
