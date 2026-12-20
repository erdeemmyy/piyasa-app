"""Motor-ABD sınaması 33c yardımcı (denetim yorumu 7873205067, istek 2): canlı havuzun tarama başlangıç fazı.
canli_havuz.csv.gz SPY işlem günlerinin 0., 3., 6. … günlerinde taranmıştı (faz 0). Bu betik aynı tanımlarla faz 1 ve faz 2 havuzlarını kurar
(ts_aday_sinama.hisse, YALNIZ_CANLI=1): hk = kırılım günü hacmi / 20g ortalama (yoksa 0), dur = SPY 200g/50g (normal / acik / kapali),
score = mtf_ek tanımıyla G+H+A (tamamlanmış hafta/ay). Çıktı: canli_havuz_f1.csv.gz, canli_havuz_f2.csv.gz"""
import os, sys, time, concurrent.futures as cf
os.environ['YALNIZ_CANLI']='1'
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.dirname(HERE))
import ts_aday_sinama as TS
from tarihsel_sinama import veri

def mtf(c,gunler):
    c=c.dropna(); s50=c.rolling(50).mean()
    d=pd.Series(np.where((c>s50)&(s50>s50.shift(9)),1,np.where((c<s50)&(s50<s50.shift(9)),-1,0)),index=c.index)
    w=c.resample('W-FRI').last().dropna(); w40=w.rolling(40).mean()
    ws=pd.Series(np.where((w>w40)&(w40>=w40.shift(4)),1,np.where((w<w40)&(w40<w40.shift(4)),-1,0)),index=w.index).shift(1)
    m=c.resample('ME').last().dropna(); m10=m.rolling(10,min_periods=8).mean()
    ms=pd.Series(np.where(m10.isna(),0,np.where(m>m10,1,-1)),index=m.index).shift(1)
    out={}
    for g in gunler:
        a=ws.asof(g); b=ms.asof(g); out[g]=int(d.asof(g))+int(a if pd.notna(a) else 0)+int(b if pd.notna(b) else 0)
    return out

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; sp=spy.Close
    dur=pd.Series(np.where(sp>sp.rolling(200).mean(),'normal',np.where(sp>sp.rolling(50).mean(),'acik','kapali')),index=sp.index)
    for faz in (1,2):
        gunler=set(spy.index[faz::3])
        with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(TS.hisse,[(t,D[t],spy,gunler) for t in D if t!='SPY'],chunksize=2) for r in L]
        X=pd.DataFrame(res); X=X[X.grup=='canli'].copy(); X['gun']=pd.to_datetime(X.gun); X=X[X.gun>='1993-01-01']
        X['hk']=X.hacim.fillna(0); X['dur']=X.gun.map(dur)
        sc={}
        for t,g in X.groupby('t'): sc.update({(t,k):v for k,v in mtf(D[t].Close,sorted(set(g.gun))).items()})
        X['score']=[sc[(t,g)] for t,g in zip(X.t,X.gun)]
        tpi={g:i for i,g in enumerate(spy.index)}; X['tp']=X.gun.map(tpi)
        X[['t','gun','kaynak','entry','stop','t1','t2','ref','h2p','hk','dur','score','tp']].to_csv(os.path.join(HERE,f'canli_havuz_f{faz}.csv.gz'),index=False)
        print('faz',faz,len(X),X.kaynak.value_counts().to_dict(),'sn',round(time.time()-t0))
