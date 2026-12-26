"""Motor-ABD sınaması 22 (erdem kartı "Hemen uygulamaya al", 18 Ara): Algoritma sınama kolunun "odaklı kural"ı canlıdaki gibi HER GÜN taranırsa?
Kolun sınaması 3 işlem gününde bir taramayla yapıldı (islemler_topn.csv.gz); uygulama her gün tarar. Kurulumlar topn_sinama ile aynı (günlük mum).
Odaklı kural: SPY 200 altında yeni AL yok; günün hacim sırasında 1. kurulum; 60 gün, hedefler girişten 1,5 kat uzak, 1. hedefte yarı satış yok,
hedefte EMA20 üstü devam + 2 ATR izleyen stop, süre sonunda kârdaysa stop girişe + uzatma; %0,2 maliyet. Portföy: işlem başına %2 risk, tek işlem en çok %50, nakit yetmezse atla.
Seçenekler: tarama 3 günde bir / her gün; her gün + açık pozisyondaki hisse tekrar alınmaz. Çıktı: sinama_abd/sonuc_odak.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from tarihsel_sinama import veri
import topn_sinama as T
TE=T.TE

def oyna_o(k,dd,n=60,tk=1.5,mal=0.002):
    g=k['ref']; st=k['stop']; t1=g+tk*(k['t1']-g); t2=g+tk*(k['t2']-g); risk=abs(g-st) or 1e-9
    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right'); O,H,L,C=dd.Open.values,dd.High.values,dd.Low.values,dd.Close.values; E20=dd.EMA20.values; A=dd.ATR.values
    son=i0+n; iz=False; uz=False; i=i0
    f=lambda x,j:((x-g)/risk-mal*g/risk, risk/g, dd.index[min(j,len(C)-1)])
    while i<min(son,len(C)):
        o,h,l,c=O[i],H[i],L[i],C[i]
        if o<=st: return f(o,i)
        if l<=st: return f(st,i)
        if not iz and h>=t2:
            if c>E20[i]: iz=True; st=max(st,t1); son=max(son,i+1+n)
            else: return f(t2,i)
        if iz: st=max(st,c-2*A[i])
        i+=1
        if i==son and i<len(C):
            cb=C[i-1]
            if iz: return f(cb,i-1)
            if cb>g and not uz: uz=True; st=max(st,g); son=i+n; continue
            return f(cb,i-1)
    return None

def hisse(args):
    t,d,spy,gunler=args
    try:
        out=T.hisse((t,d,spy,gunler)); dd=TE.ind(d)
        for k in out:
            r=oyna_o(k,dd); k['R'],k['riskp'],k['cikis_t']=(r if r else (np.nan,np.nan,None))
            for c in [c for c in k if c.startswith('V1_')]: k.pop(c)
        return out
    except Exception as ex: print('hata',t,ex); return []

def portfoy(T_,risk=0.02,maxpay=0.5,tekrar=True):
    eq=1.0; cash=1.0; acik=[]; curve=[]; al=0; at=0
    for k in T_.itertuples():
        for p in [p for p in acik if p[0]<=k.gun]: cash+=p[1]+p[2]; eq+=p[2]; acik.remove(p); curve.append((p[0],eq))
        if not tekrar and any(p[3]==k.t for p in acik): continue
        pos=min(risk*eq/k.riskp,maxpay*eq)
        if pos>cash: at+=1; continue
        cash-=pos; acik.append((k.cikis_t,pos,k.R*pos*k.riskp,k.t)); al+=1
    for p in sorted(acik,key=lambda p:p[0]): eq+=p[2]; curve.append((p[0],eq))
    cv=pd.Series([e for _,e in curve],index=pd.to_datetime([d for d,_ in curve])).groupby(level=0).last()
    return cv,al,at
def istat(cv,a=None,b=None):
    if a: cv=cv[(cv.index>=a)&(cv.index<=b)]; cv=cv/cv.iloc[0]
    y=(cv.index[-1]-cv.index[0]).days/365.25; return round(100*(cv.iloc[-1]**(1/y)-1),1), round(100*(cv/cv.cummax()-1).min(),1)

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index)
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res).dropna(subset=['R']); X['gun']=pd.to_datetime(X.gun); X['cikis_t']=pd.to_datetime(X.cikis_t)
    X.to_csv(os.path.join(HERE,'islemler_odak.csv.gz'),index=False)
    sp=spy.Close; ust=(sp>sp.rolling(200).mean()); X['ust200']=X.gun.map(ust)
    X=X[X.gun>='1993-01-01']; X['sira']=X.groupby('gun').hacim.rank(ascending=False,method='first')
    g3=set(spy.index[::3]); S=dict(tarih=str(dt.date.today()),n=int(len(X)))
    for ad,Y,tek in (('3_gunde_bir',X[X.gun.isin(g3)],True),('her_gun',X,True),('her_gun_tekrar_yok',X,False),('her_gun_filtresiz',X,True)):
        Z=Y[(Y.sira==1)&((Y.ust200==True) if ad!='her_gun_filtresiz' else True)].sort_values('gun')
        cv,al,at=portfoy(Z,tekrar=tek)
        S[ad]=dict(islem=int(len(Z)),alinan=al,atlanan=at,ortR=round(float(Z.R.mean()),3),kazan=round(float((Z.R>0).mean()),3),
                   tumu=istat(cv),y1993_2009=istat(cv,'1993-01-01','2009-12-31'),y2010_2026=istat(cv,'2010-01-01','2026-12-31'))
        print(ad,S[ad])
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_odak.json'),'w'),ensure_ascii=False,indent=1,default=str)
