"""Motor-ABD sınaması 25 (erdem 19 Ara: "Al olsun sadece koruma amaçlı 200 günlük altındayken stoplar daha yakın olabilir · Daha az zarar için").
SPY 200 günlük ortalamanın ALTINDA iken kurulumlar yakın stopla alınırsa? Kurulumlar topn_sinama ile aynı (günlük mum, 3 işlem gününde bir tarama,
uygulamadaki filtreler). Her kurulum için stop seçenekleri: mevcut; mesafe ×0,75 / ×0,5; girişin 1 / 1,5 / 2 ATR altı (mevcuttan yakınsa).
Hedef fiyatları aynı kalır. Çıkış: 2 hafta = kirilim_sinama.oyna (10 gün, H1'de yarı, devam, süre sonu uzatma);
2 ay = odak_sinama.oyna_o (60 gün, hedef ×1,5, yarı satış yok). SPY 200 üstündeki kurulumlar yalnız mevcut stopla (portföy birleşimi için).
Çıktı: sinama_abd/islemler_yakinstop.csv.gz (analiz yerelde, portföy odak_sinama.portfoy ile)."""
import os, sys, time, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from tarihsel_sinama import veri
import topn_sinama as T
from kirilim_sinama import oyna
from odak_sinama import oyna_o
TE=T.TE
SECENEK={'mev':('x',1.0),'x075':('x',0.75),'x05':('x',0.5),'atr1':('a',1.0),'atr15':('a',1.5),'atr2':('a',2.0)}

def hisse(args):
    t,d,spy,gunler,ust=args; out=[]
    try:
        L=T.hisse((t,d,spy,gunler)); dd=TE.ind(d)
        for k in L:
            g=pd.Timestamp(k['gun']); u=bool(ust.asof(g)); a=float(dd.ATR.asof(g)); ref=k['ref']
            r=dict(t=t,gun=k['gun'],ust200=u,hacim=k.get('hacim'),pay=k.get('pay'),atrp_g=a/ref)
            for ad,(tip,m) in SECENEK.items():
                if u and ad!='mev': continue
                st=ref-m*(ref-k['stop']) if tip=='x' else max(k['stop'],ref-m*a)
                if st>=ref: continue
                k2=dict(k); k2['stop']=st
                r[f'R10_{ad}']=oyna(dict(k2),dd,10,True,False)[0]; r[f'sp_{ad}']=(ref-st)/ref
                o=oyna_o(dict(k2),dd)
                r[f'R60_{ad}'],r[f'rp60_{ad}'],r[f'c60_{ad}']=o if o else (np.nan,np.nan,None)
            out.append(r)
    except Exception as ex: print('hata',t,ex)
    return out

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index[::3]); sp=spy.Close; ust=(sp>sp.rolling(200).mean())
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler,ust) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_yakinstop.csv.gz'),index=False)
    A=X[X.ust200==False]
    for ad in SECENEK: print(ad,'SPY<200 işlem',int(A[f'R10_{ad}'].notna().sum()),'R10 %.3f'%A[f'R10_{ad}'].mean(),'R60 %.3f'%A[f'R60_{ad}'].mean())
    print('süre sn',round(time.time()-t0))
