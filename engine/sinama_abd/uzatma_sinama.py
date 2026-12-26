"""Motor-ABD sınaması 8: süre dolduğunda hedefe gelmemiş ama kârda olan işlemde ne yapmalı?
kisa_sinama.py'nin yeniden oynatması (üç pencere, uygulamadaki filtreler: zayıf/orta bant yok, 1s/4s tetik yok) aynen kullanılır;
izleme süresi iki katına uzatılır, ilk süre sonunda açık ve kârda olan işlem için üç kural karşılaştırılır:
 a) kapat (bugünkü varsayım)
 b) stop'u girişe çek, 2. hedefe, stopa ya da ikinci bir süre bitene kadar tut
 c) kalan pozisyonun yarısını sat, öbür yarıyı iz süren stopla tut (en yüksek − 2 ATR, girişin altına inmez; 2. hedef ya da ikinci süre sonu)
Süre sonunda zararda olan ya da daha önce kapanan işlemler üç kuralda aynıdır. Maliyet %0,2 (bir kez).
Çıktı: sinama_abd/sonuc_uzatma.json, islemler_uzatma.csv.gz"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
for w in K.PEN: K.PEN[w]=dict(K.PEN[w],gun=2*K.PEN[w]['gun'])

def oyna_v(s,fut):
    e,st,t1,t2=s['entry'],s['stop'],s['t1'],s['t2']; risk=abs(e-st) or 1e-9; onceki=s['ref']; g=None; h1=False; a=float(s.get('atr') or 0)
    O,H,L,C=fut.Open.values,fut.High.values,fut.Low.values,fut.Close.values
    gl=pd.DatetimeIndex(fut.index).tz_localize(None).normalize() if getattr(fut.index,'tz',None) is not None else pd.DatetimeIndex(fut.index).normalize()
    gunler=np.unique(gl); sinir=gunler[len(gunler)//2-1]; n1=int((gl<=sinir).sum())
    maliyet=lambda: 0.002*g/risk
    for i in range(n1):
        o,h,l,c=O[i],H[i],L[i],C[i]; tetik=False
        if g is None:
            if onceki<e<o: g=o; tetik=True
            elif l<=e<=h: g=e; tetik=True
            elif l<=st: return None
        if g is not None:
            stopta=l<=st
            if tetik: stopta=stopta and c<g
            if stopta:
                r=((0.5*(t1-g)+0.5*(st-g)) if h1 else (st-g))/risk-maliyet(); return dict(a=r,b=r,c=r,durum='stop',uzadi=False)
            if h>=t2:
                r=(0.5*(t1-g)+0.5*(t2-g))/risk-maliyet(); return dict(a=r,b=r,c=r,durum='h2',uzadi=False)
            if h>=t1: h1=True
        onceki=c
    if g is None: return None
    cb=C[n1-1]; kalan=0.5 if h1 else 1.0; kil=0.5*(t1-g) if h1 else 0.0
    ra=(kil+kalan*(cb-g))/risk-maliyet()
    if cb<=g: return dict(a=ra,b=ra,c=ra,durum='sure_zarar',uzadi=False)
    # b) stop girişe, t2'ye kadar
    sb=max(st,g); hb=h1; kb=kil; kalb=kalan; rb=None
    for i in range(n1,len(C)):
        if L[i]<=sb: rb=(kb+kalb*(sb-g))/risk-maliyet(); break
        if H[i]>=t2: rb=(kb+kalb*(t2-g))/risk-maliyet(); break
        if not hb and H[i]>=t1: hb=True; kb+=0.5*(t1-g); kalb=0.5
    if rb is None: rb=(kb+kalb*(C[-1]-g))/risk-maliyet()
    # c) yarısını sat, kalan iz süren stop
    kc=kil+0.5*kalan*(cb-g); kalc=0.5*kalan; tepe=H[n1-1]; rc=None
    for i in range(n1,len(C)):
        iz=max(g,tepe-2*a)
        if L[i]<=iz: rc=(kc+kalc*(iz-g))/risk-maliyet(); break
        if H[i]>=t2: rc=(kc+kalc*(t2-g))/risk-maliyet(); break
        tepe=max(tepe,H[i])
    if rc is None: rc=(kc+kalc*(C[-1]-g))/risk-maliyet()
    return dict(a=ra,b=rb,c=rc,durum='sure_kar',uzadi=True)

def oyna_kalip(s,fut):
    v=oyna_v(s,fut)
    if v is None: return None
    return (v['a'],json.dumps(v),False,v['durum']=='stop')

K.oyna_d=oyna_kalip

def oz(Y,col):
    if not len(Y): return None
    d1=Y[Y.gun<'2025-07-01'][col]; d2=Y[Y.gun>='2025-07-01'][col]
    return dict(n=int(len(Y)),R=round(float(Y[col].mean()),3),kazan=round(float((Y[col]>0).mean()),3),kotu5=round(float(Y[col].quantile(.05)),2),
                d1=round(float(d1.mean()),3) if len(d1) else None,d2=round(float(d2.mean()),3) if len(d2) else None,
                yil={str(k):round(float(v),3) for k,v in Y.groupby('yil')[col].mean().items()})

if __name__=='__main__':
    t0=time.time(); H,D=K.veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(K.hisse,[(t,H[t],D[t],spy) for t in H if t in D and t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res)
    V=X.h1.apply(json.loads); X['Ra']=V.str['a']; X['Rb']=V.str['b']; X['Rc']=V.str['c']; X['uzadi']=V.str['uzadi']; X['durum']=V.str['durum']
    X=X[~X.bant.isin(['zayıf','orta'])&~((X.tip=='Tetik bekliyor')&(X.w!='aylik'))]
    X.drop(columns=['h1']).to_csv(os.path.join(HERE,'islemler_uzatma.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),sure_sn=round(time.time()-t0),not_='süre 2 katına uzatıldı: günlük 3+3, haftalık 10+10, aylık 40+40 işlem günü')
    for w in ('gunluk','haftalik','aylik'):
        Y=X[X.w==w]; U=Y[Y.uzadi]
        S[w]=dict(sure_sonu_kar_orani=round(float(Y.uzadi.mean()),3),tum={k:oz(Y,'R'+k) for k in 'abc'},yalniz_uzayan={k:oz(U,'R'+k) for k in 'abc'})
    json.dump(S,open(os.path.join(HERE,'sonuc_uzatma.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
