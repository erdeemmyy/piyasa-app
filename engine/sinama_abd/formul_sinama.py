"""Motor-ABD sınaması 21 (Portföy/Koordinatör, 16 Ara; erdem kartı "Kurulum formülüyle hesapla", 158 · Kurulum Formülü):
Portföydeki kurulumsuz pozisyonlara verilen seviyeler (app.js pfFormulHesap = trade_engine.setup/mk: stop = min(son 3 gün dibi, EMA20) − 0,2 ATR,
risk en az 0,6 ATR; H1 = giriş+0,8R üstündeki ilk pivot direnç yoksa +1,5R; H2 = max(+2,5R, sonraki direnç)) KURULUMSUZ rastgele girişlerde ne verir?
1990-2026, günlük mum, uygulamadaki oynaklık/beta filtresi, 3 işlem gününde bir; o gün hiç long kurulumu olmayan günlerin rastgele 1/4'ü = 'rast'.
Karşılaştırma: aynı günlerde 'seviyesiz tut' (10/40 gün sonra kapanış), ve kurulumlu girişler ('kur', listedeki filtrelerle) formül + tut.
Takip kuralı: kapanışta AL, H1'de yarı sat (stop yerinde), H2'de ivme sürüyorsa devam, süre sonunda kârdaysa stop girişe + uzatma, gerçekçi stop, %0,2 maliyet.
Çıktı: sinama_abd/sonuc_formul.json"""
import os, sys, json, time, random, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from tarihsel_sinama import veri
from kirilim_sinama import oyna, MAL
TE=K.TE

def formul(df):
    c=float(df.Close.iloc[-1]); a=float(df.ATR.iloc[-1]); L=df.Low.values; e=float(df.EMA20.iloc[-1])
    res=sorted([y for i,k,y in TE._pivots(df) if k=='H' and y>c*1.003])
    stop=min(L[-3:].min(),e)-0.2*a; R=c-stop
    if R<0.6*a: stop=c-0.6*a; R=0.6*a
    t1=next((y for y in res if y>c+0.8*R),c+1.5*R); t2=max(c+2.5*R,next((y for y in res if y>t1*1.002),c+2.5*R))
    return float(stop),float(t1),float(t2)

def hisse(args):
    t,d,spy,gunler=args; out=[]; rnd=random.Random(t)
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        sp=spy.Close; x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']; C=dd.Close.values
        for j in range(260,len(dd)-41):
            g=dd.index[j]
            if g not in gunler: continue
            dprev=dd.iloc[:j+1]; atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            w_=wk[wk.index<g]; df=dprev.iloc[-300:]
            S=[s for s in TE.setup(df,TE.trend(w_) if len(w_)>=60 else 0,2.0,'g') if s['side']=='LONG']
            c=float(C[j]); k=None
            if not S:
                if rnd.random()>=0.25: continue
                st,t1,t2=formul(df); k=dict(t=t,gun=str(g.date()),grup='rast',stop=st,t1=t1,t2=t2,ref=c)
            else:
                s=next((s for s in S if s['type']!='Tetik bekliyor' and s['t2']>s['t1']),None)
                if s is None: continue
                e,b=K.beklenti(s,dprev,dprev,atrp,True)
                if b in ('zayıf','orta') or abs(s['t2']/s['entry']-1)<0.10: continue
                k=dict(t=t,gun=str(g.date()),grup='kur',stop=s['stop'],t1=s['t1'],t2=s['t2'],ref=c)
            risk=c-k['stop']; k['riskp']=risk/c
            for n in (10,40):
                r=oyna(dict(k),dd,n,True,False)[0]
                k[f'F_{n}']=r; k[f'Fp_{n}']=None if r is None else r*risk/c          # formül: R ve % (maliyet dahil)
                k[f'T_{n}']=C[j+n]/c-1-MAL                                           # seviyesiz tut: n gün sonra kapanış
                k[f'TR_{n}']=k[f'T_{n}']*c/risk
            out.append(k)
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(Y,c,p=False):
    Y=Y[c].dropna()
    if len(Y)<30: return None
    return dict(ort=round(float(Y.mean())*(100 if p else 1),2 if p else 3),kazan=round(float((Y>0).mean()),3),n=int(len(Y)))

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index[::3])
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_formul.csv.gz'),index=False)
    X['on']=X.gun.str[:3]+'0lar'; X['yari']=np.where(X.gun<'2008-01-01','1990-2007','2008-2026')
    S=dict(tarih=str(dt.date.today()),n=X.grup.value_counts().to_dict(),risk_medyan={g:round(float(Y.riskp.median()),4) for g,Y in X.groupby('grup')})
    for g,Y in X.groupby('grup'):
        S[g]={}
        for n in (10,40):
            for ad,c,p in (('formul_R',f'F_{n}',False),('formul_%',f'Fp_{n}',True),('tut_R',f'TR_{n}',False),('tut_%',f'T_{n}',True)):
                S[g][f'{ad}_{n}']=dict(hepsi=oz(Y,c,p),**{on:(oz(Y[Y.on==on],c,p) or {}).get('ort') for on in sorted(X.on.unique())},
                                      **{yr:(oz(Y[Y.yari==yr],c,p) or {}).get('ort') for yr in ('1990-2007','2008-2026')})
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_formul.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps(S,ensure_ascii=False)[:6000])
