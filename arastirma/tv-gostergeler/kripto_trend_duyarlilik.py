import sys; sys.path.insert(0,'.'); import tv_gosterge as TV, pandas as pd, numpy as np
V=pd.read_pickle('../kripto/data/gunluk.pkl'); V={k:d[d.Volume>0] for k,d in V.items()}
def sis(posf):
    rows=[]
    for k,d in V.items():
        r=d.Close.pct_change().fillna(0); pos=posf(d).astype(float).shift(1).fillna(0); net=pos*r-pos.diff().abs().fillna(0)*0.0015
        rows.append(pd.DataFrame({'t':d.index,'s':net.values,'b':r.values}))
    S=pd.concat(rows); out={}
    for per,(a,b) in {'2017-21':('2017','2021-12-31'),'2022-26':('2022','2026-12-31'),'hepsi':('2017','2026-12-31')}.items():
        p=S[(S.t>=a)&(S.t<=b)].groupby('t').s.mean(); eq=(1+p).cumprod()
        out[per]=f"{p.mean()/p.std()*np.sqrt(365):.2f} / {100*(eq/eq.cummax()-1).min():.0f}%"
    return out
cfg={'al_tut':lambda d: pd.Series(True,d.index)}
for n,m in [(10,2),(10,3),(10,4),(20,3),(14,2.5)]: cfg[f'ST {n}x{m}']=lambda d,n=n,m=m: TV.supertrend(d.High,d.Low,d.Close,n,m)['yon']==1
for n in (20,50,100,200): cfg[f'kapanis>SMA{n}']=lambda d,n=n: d.Close>d.Close.rolling(n).mean()
cfg['UT 1x10']=lambda d: TV.ut_bot(d.High,d.Low,d.Close)['yon']==1
cfg['UT 2x10']=lambda d: TV.ut_bot(d.High,d.Low,d.Close,2)['yon']==1
print(pd.DataFrame({k:sis(f) for k,f in cfg.items()}).T.to_string())
