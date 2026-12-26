"""Motor-ABD sınaması 27 (erdem 19 Ara: "200 günlük ortalamanın altında ne kazansak kârdır, biraz short ve stop seviyesini yakın tutarak kırılımları
deneyerek para kazanmak lazım"). Yalnız SPY 200 günlük ortalamanın ALTINDAKİ tarama günleri (3 işlem gününde bir, 1990-2026).
Önceki short sınamasından (short_sinama.py, 15 Ara) farkı: yalnız HACİMLİ aşağı kırılımlar (hacim > 1,3 × 20 g ort.), yeni kurulumlar
(tepki sonrası dip kırılımı, yükselen kama / yükselen üçgen aşağı kırılımı, SPY'nin kendisi), yakın stop seçenekleri, sonuç portföyde yarım riskle.
Kurulumlar:
  S20  : TE.setup SHORT 'Kırılım' (20 gün dibi kırıldı, kapanış EMA20 altında) + hacimli
  STP  : düşen trendde son 10 mumda EMA20/50'ye tepki; tepkinin dibi (tepeden önceki 10 mumun en düşüğü) bugün ilk kez aşağı kırıldı + hacimli
  SKAMA: ts_formasyon yükselen kama / yükselen üçgen, son 3 mumda aşağı kırılım (hacim şartsız ve hacimli ayrı)
  SPY  : SPY 20 gün dibi kırıldı (ters ETF yerine; 1x ters ETF ≈ SPY short)
Stop seçenekleri: mev (kurulumun stopu), x075, x05, atr1, atr15 (girişin 1 / 1,5 ATR üstü, mevcuttan yakınsa). Hedefler: kurulumunki.
Çıkış: short_sinama.oyna_k aynası (10 gün / 40 gün; ödünç maliyeti dahil). Ölçüler: hacim, rs3 (3 ay SPY'ye göre güç; en zayıf öncelik fikri).
Çıktı: sinama_abd/islemler_shortalt.csv.gz (analiz yerelde)."""
import os, sys, time, concurrent.futures as cf
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(HERE)); sys.path.insert(0,HERE)
import kisa_sinama as K
from tarihsel_sinama import veri
from short_sinama import oyna_k
TE=K.TE
SEC={'mev':('x',1.0),'x075':('x',0.75),'x05':('x',0.5),'atr1':('a',1.0),'atr15':('a',1.5)}

def _hedef_s(df,entry,stop):
    a=df.ATR.iloc[-1]; R=abs(stop-entry)
    if R<0.6*a: stop=entry+0.6*a; R=stop-entry
    piv=TE._pivots(df); sup=sorted([y for i,k,y in piv if k=='L' and y<df.Close.iloc[-1]*0.997],reverse=True)
    t1=next((y for y in sup if y<entry-0.8*R),entry-1.5*R); t2=min(entry-2.5*R,next((y for y in sup if y<t1*0.998),entry-2.5*R))
    return stop,t1,t2

def tepki_dip(df):
    L,H,C=df.Low.values,df.High.values,df.Close.values; E20,E50=df.EMA20.values,df.EMA50.values; n=len(df)
    if not (E50[-1]<E50[-11] and TE.trend(df.iloc[:-1])<0): return None
    dok=[j for j in range(n-10,n-1) if H[j]>=min(E20[j],E50[j])*0.996]
    if not dok: return None
    p=max(dok,key=lambda j:H[j])
    if p<1: return None
    lo=float(L[max(0,p-10):p].min())
    if not (C[-1]<lo and C[-2]>=lo): return None
    a=float(df.ATR.iloc[-1]); e=float(C[-1]); st,t1,t2=_hedef_s(df,e,float(H[p])+0.2*a)
    if t2<=0: return None
    return dict(type='STP',entry=e,stop=st,t1=t1,t2=t2)

def kama_asagi(df):
    try:
        import ts_formasyon as F
        g=df.iloc[-430:]; A=F.diziler(g); R=F.kama_ucgen(A); n=len(g)
    except Exception: return None
    for r in R:
        if r['ad'] in ('Yükselen kama','Yükselen üçgen') and r['durum']=='kırılım' and r['yon']<0 and r['gun']>=n-3:
            a=float(A['ATR'][-1]); e=float(g.Close.iloc[-1])
            if not a>0: continue
            risk=min(max((float(r['alt'])+0.1*a)-e,1.0*a),3.5*a) if r.get('alt') else 1.5*a
            st=e+risk; t2=e-max(float(r.get('yuk') or 0),2*risk); t1=e-0.5*(e-t2)
            if t2<=0: continue
            return dict(type='SKAMA',entry=e,stop=st,t1=t1,t2=t2,ad=r['ad'])
    return None

def satir(t,g,s,dd,dprev,hacim,rs3,a):
    ref=float(dprev.Close.iloc[-1]); r=dict(t=t,gun=str(g.date()),typ=s['type'],ad=s.get('ad',''),hacim=hacim,hacimli=bool(hacim and hacim>1.3),rs3=rs3,atrp_g=a/ref)
    for ad,(tip,m) in SEC.items():
        st=ref+m*(s['stop']-ref) if tip=='x' else min(s['stop'],ref+m*a)
        if st<=ref: continue
        k=dict(gun=r['gun'],ref=ref,stop=st,t1=s['t1'],t2=s['t2'])
        r[f'R10_{ad}']=oyna_k(dict(k),dd,10); r[f'R40_{ad}']=oyna_k(dict(k),dd,40); r[f'sp_{ad}']=(st-ref)/ref
    return r

def hisse(args):
    t,d,spy,gunler,ust=args; out=[]
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        sp=spy.Close; x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        for j in range(260,len(dd)-41):
            g=dd.index[j]
            if g not in gunler or bool(ust.asof(g)): continue
            dprev=dd.iloc[:j+1]; a=float(dprev.ATR.iloc[-1]); atrp=a/float(dprev.Close.iloc[-1])*100
            hacim=float(dprev.Volume.iloc[-1]/dprev.VMA.iloc[-1]) if dprev.VMA.iloc[-1]>0 else None
            c=dprev.Close; spi=sp.asof(g); sp63=sp.asof(dd.index[j-63]); rs3=float((c.iloc[-1]/c.iloc[-64])/(spi/sp63)-1)
            if t=='SPY':
                lo20=dprev.Low.iloc[-21:-1].min()
                if c.iloc[-1]<lo20:
                    e=float(c.iloc[-1]); st,t1,t2=_hedef_s(dprev.iloc[-300:],e,float(dprev.High.iloc[-3:].max())+0.2*a)
                    out.append(satir(t,g,dict(type='SPY',entry=e,stop=st,t1=t1,t2=t2),dd,dprev,hacim,0.0,a))
                continue
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            f=dprev.iloc[-300:]; w_=wk[wk.index<g]; S=[]
            for s in TE.setup(f,TE.trend(w_) if len(w_)>=60 else 0,2.0,'g'):
                if s['side']=='SHORT' and s['type']=='Kırılım' and s['t2']>0: S.append(dict(type='S20',entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2']))
            for fn in (tepki_dip,kama_asagi):
                s=fn(f if fn is tepki_dip else dprev)
                if s: S.append(s)
            for s in S:
                if abs(s['t2']/s['entry']-1)<0.10: continue
                out.append(satir(t,g,s,dd,dprev,hacim,rs3,a))
    except Exception as ex: print('hata',t,ex)
    return out

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index[::3]); sp=spy.Close; ust=(sp>sp.rolling(200).mean())
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler,ust) for t in D],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_shortalt.csv.gz'),index=False)
    print(X.groupby(['typ','hacimli']).agg(n=('R10_mev','size'),R10=('R10_mev','mean'),R40=('R40_mev','mean'),R10_atr1=('R10_atr1','mean')).round(3))
    print('süre sn',round(time.time()-t0))
