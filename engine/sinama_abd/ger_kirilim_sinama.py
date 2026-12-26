"""Motor-ABD sınaması 26 (erdem 19 Ara: "Geri çekilimden sonra kırılım yaparsa orda aldır işte · Yine kırılım ·
Yükselme trendine girdiyse boşluk doldurup kırılım yapıp yine yükselir").
Geri çekilme kurulumu tek başına AL olmazsa ve AL yalnız kırılımda verilirse? Tetik seçenekleri:
  K20  : 20 günlük zirve kırılımı (yayındaki 'Kırılım' kurulumu)
  TP   : geri çekilmenin kısa vadeli tepesinin kırılımı (son 10 mumda EMA20/50'ye değen geri çekilme; tepe = dipten önceki 10 mumun en yükseği;
         bugün kapanış tepenin üstüne ilk kez çıktı); stop geri çekilme dibinin 0,2 ATR altı
  GC   : yayındaki 'Geri çekilme' kurulumu (karşılaştırma için)
Her aday için bayraklar: hacimli (hacim > 1,3 × 20 g ort.), pb15 (son 15 mumda yükselen trendde EMA20/50'ye geri çekilme oldu),
bosluk (son 40 mumda en az 0,5 ATR'lik yukarı boşluk açıldı ve sonra dolduruldu). Tarama 3 işlem gününde bir, filtreler topn_sinama ile aynı.
Çıkış: R10 = kirilim_sinama.oyna (2 hafta), R60 = odak_sinama.oyna_o (2 ay). Çıktı: sinama_abd/islemler_gerkirilim.csv.gz (analiz yerelde)."""
import os, sys, time, inspect, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from tarihsel_sinama import veri
import kisa_sinama as K
from kirilim_sinama import oyna, ozellik
from odak_sinama import oyna_o
TE=K.TE
_src=inspect.getsource(TE.setup).replace('def setup(','def _hepsi(').replace('    best={}\n','    return out\n    best={}\n')
_ns=dict(TE.__dict__); exec(_src,_ns); hepsi=_ns['_hepsi']      # TE.setup ile aynı, ama en iyisi değil tüm kurulumlar

def _hedef(df,entry,stop):
    """TE.setup içindeki mk ile aynı hedefler (LONG)."""
    a=df.ATR.iloc[-1]; R=abs(entry-stop)
    if R<0.6*a: stop=entry-0.6*a; R=entry-stop
    piv=TE._pivots(df); res=sorted([y for i,k,y in piv if k=='H' and y>df.Close.iloc[-1]*1.003])
    t1=next((y for y in res if y>entry+0.8*R),entry+1.5*R); t2=max(entry+2.5*R,next((y for y in res if y>t1*1.002),entry+2.5*R))
    return stop,t1,t2

def bayrak(df):
    L,H,A=df.Low.values,df.High.values,df.ATR.values; E20,E50=df.EMA20.values,df.EMA50.values; n=len(df)
    up=E50[-1]>E50[-11]
    dok=[j for j in range(n-15,n-1) if L[j]<=max(E20[j],E50[j])*1.004]
    pb15=bool(up and dok)
    bos=False
    for j in range(n-40,n-1):
        if L[j]>H[j-1]+0.5*A[j-1] and L[j+1:n-1].size and L[j+1:n-1].min()<=H[j-1]: bos=True; break
    return pb15,bos

def tepe_kirilim(df):
    L,H,C=df.Low.values,df.High.values,df.Close.values; E20,E50=df.EMA20.values,df.EMA50.values; n=len(df)
    if not (E50[-1]>E50[-11] and TE.trend(df.iloc[:-1])>0): return None
    dok=[j for j in range(n-10,n-1) if L[j]<=max(E20[j],E50[j])*1.004]
    if not dok: return None
    p=min(dok,key=lambda j:L[j]); h=H[max(0,p-10):p].max() if p>0 else None
    if h is None or not (C[-1]>h and C[-2]<=h): return None
    a=df.ATR.iloc[-1]; e=C[-1]; st,t1,t2=_hedef(df,e,L[p]-0.2*a)
    return dict(side='LONG',type='Tepe kırılımı',entry=float(e),stop=float(st),t1=float(t1),t2=float(t2),rr=float((t2-e)/(e-st)),why=' · hacimli' if df.Volume.iloc[-1]>1.3*df.VMA.iloc[-1] else '')

def hisse(args):
    t,d,spy,gunler=args; out=[]
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        sp=spy.Close; x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        for j in range(260,len(dd)-41):
            g=dd.index[j]
            if g not in gunler: continue
            dprev=dd.iloc[:j+1]; atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            w_=wk[wk.index<g]; f=dprev.iloc[-300:]
            S=[s for s in hepsi(f,TE.trend(w_) if len(w_)>=60 else 0,2.0,'g') if s['side']=='LONG' and s['type'] in ('Kırılım','Geri çekilme')]
            tp=tepe_kirilim(f)
            if tp and tp['rr']>=2.0: S.append(tp)
            if not S: continue
            pb15,bos=bayrak(f); oz=ozellik(dprev,S[0])
            for s in S:
                if s['t2']<s['t1']: continue
                e,b=K.beklenti(s,dprev,dprev,atrp,True)
                if b in ('zayıf','orta') or abs(s['t2']/s['entry']-1)<0.10: continue
                k=dict(t=t,gun=str(g.date()),typ=s['type'],entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],ref=float(dprev.Close.iloc[-1]),
                       hacim=oz['hacim'],hacimli=bool(oz['hacim'] and oz['hacim']>1.3),pb15=pb15,bosluk=bos,sp=abs(s['entry']-s['stop'])/s['entry'])
                k['R10']=oyna(dict(k),dd,10,True,False)[0]
                o=oyna_o(dict(k),dd); k['R60'],k['rp60'],k['c60']=o if o else (np.nan,np.nan,None)
                out.append(k)
    except Exception as ex: print('hata',t,ex)
    return out

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index[::3]); sp=spy.Close; ust=(sp>sp.rolling(200).mean())
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res); X['ust200']=pd.to_datetime(X.gun).map(ust); X.to_csv(os.path.join(HERE,'islemler_gerkirilim.csv.gz'),index=False)
    print(X.groupby('typ').agg(n=('R10','size'),R10=('R10','mean'),R60=('R60','mean')).round(3))
    print('süre sn',round(time.time()-t0))
