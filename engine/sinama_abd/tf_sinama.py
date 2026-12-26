"""Motor-ABD sınaması 14: kurulum hangi mumla aranmalı? (kullanıcı, 15 Ara: "bu mumlarla mı bakmak gerekiyor")
Bugün (app_build.py): günlük pencere = 1 saatlik mum (yön 4s), haftalık = 4 saatlik (yön günlük), aylık = günlük mum (yön haftalık).
Burada aynı kurulum motoru (TE.setup, yalnız LONG, 'Tetik bekliyor' yok, orta/zayıf bant yok, oynaklık/beta filtresi) dört mumla çalıştırılır:
 1s (yön 4s) · 4s (yön günlük) · günlük (yön haftalık) · haftalık (yön aylık, yalnız cuma kapanışı).
Tarama gün sonunda (2 işlem gününde bir), sonuç her mum için iki elde tutmayla ölçülür: 10 ve 40 işlem günü
(takip2_sinama.izle: günlük mumlarla, gerçekçi stop, kapanışta AL; ayrıca 'dokun' girişi). Aynı dönem (saatlik verinin olduğu son ~2 yıl) karşılaştırılır;
günlük ve haftalık ayrıca 5 yıl. Yarıyıl bazında hangisinin önde olduğu sayılır (yürüyen tutarlılık), düşük taraf: en kötü %5, stop oranı.
Çıktı: sinama_abd/sonuc_tf.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from takip2_sinama import izle
TE=K.TE
MUM={'1s':dict(min_rr=1.5,min_h=0.05),'4s':dict(min_rr=1.8,min_h=0.10),'gunluk':dict(min_rr=2.0,min_h=0.10),'haftalik':dict(min_rr=2.0,min_h=0.10)}
RS=lambda d,f: TE.ind(d.resample(f).agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())

def hisse(args):
    t,h,d,spy=args; out=[]
    try:
        dd=TE.ind(d); wk=RS(d,'W-FRI'); mo=RS(d,'ME')
        if h is not None and len(h):
            h=h.copy()
            if h.index.tz is not None: h.index=h.index.tz_convert('America/New_York').tz_localize(None)
            h1=TE.ind(h); h4=TE.ind(TE.to4h(h)); h1g=h1.index.normalize(); h4g=h4.index.normalize()
        else: h1=h4=None
        sp=spy.Close; x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        sp200=sp.rolling(200).mean()
        gunler=dd.index[260:]
        for j,g in enumerate(gunler):
            if j%2: continue
            dprev=dd[dd.index<=g]; atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            spy_alti=bool(sp.loc[:g].iloc[-1]<=sp200.loc[:g].iloc[-1])
            adaylar=[]
            if h1 is not None and h1g[0]<g:
                s1=h1[h1g<=g]; s4=h4[h4g<=g]
                if len(s1)>=120 and str(s1.index[-1].date())==str(g.date()):
                    adaylar.append(('1s',s1,TE.trend(s4) if len(s4)>=60 else 0))
                    if len(s4)>=80: adaylar.append(('4s',s4,TE.trend(dprev)))
            w_=wk[wk.index<g]; adaylar.append(('gunluk',dprev,TE.trend(w_) if len(w_)>=60 else 0))
            if g.weekday()==4:
                wk_=wk[wk.index<=g]; m_=mo[mo.index<g]
                if len(wk_)>=80: adaylar.append(('haftalik',wk_,TE.trend(m_) if len(m_)>=60 else 0))
            for mum,df,htf in adaylar:
                P=MUM[mum]
                for s in TE.setup(df.iloc[-300:],htf,P['min_rr'],mum):
                    if s['side']!='LONG' or s['type']=='Tetik bekliyor' or s['t2']<s['t1']: continue
                    e,b=K.beklenti(s,df,dprev,atrp,mum=='gunluk')
                    if b in ('zayıf','orta') or abs(s['t2']/s['entry']-1)<P['min_h']: continue
                    stp=abs(s['entry']-s['stop'])/s['entry']
                    if mum=='1s' and stp<0.027: continue
                    k=dict(t=t,mum=mum,gun=str(g.date()),tip=s['type'],entry=s['entry'],stop_px=s['stop'],t1=s['t1'],t2=s['t2'],ref=float(df.Close.iloc[-1]),stopp=stp,spy_alti=spy_alti)
                    for w,n in (('haftalik',10),('aylik',40)):
                        for gs in ('hemen','dokun'):
                            v=izle(dict(k,w=w),d,gs); k[f'R{n}_{gs}']=None if v is None else v['R']
                    out.append(k)
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(Y,c,bas):
    Y=Y.dropna(subset=[c])
    if not len(Y): return None
    hy=Y.gun.str[:4]+np.where(Y.gun.str[5:7]<'07','a','b')
    return dict(n=int(len(Y)),R=round(float(Y[c].mean()),3),ret=round(float((Y[c]*Y.stopp*100).mean()),2),kazan=round(float((Y[c]>0).mean()),3),
                kotu5=round(float(Y[c].quantile(.05)),2),yariyil={k:round(float(v),3) for k,v in Y.groupby(hy)[c].mean().items()})

if __name__=='__main__':
    t0=time.time(); H,D=K.veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,H.get(t),D[t],spy) for t in D if t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_tf.csv.gz'),index=False)
    bas=X[X.mum=='1s'].gun.min(); S=dict(tarih=str(dt.date.today()),ortak_baslangic=bas)
    for ad,Y in dict(ortak=X[X.gun>=bas],bes_yil=X[X.mum.isin(['gunluk','haftalik'])],ortak_spy_alti=X[(X.gun>=bas)&X.spy_alti],ortak_spy_ustu=X[(X.gun>=bas)&~X.spy_alti]).items():
        S[ad]={m:{c:oz(Y[Y.mum==m],c,bas) for c in ('R10_hemen','R10_dokun','R40_hemen','R40_dokun')} for m in MUM}
    for c in ('R10_hemen','R10_dokun','R40_hemen','R40_dokun'):   # her yarıyılda hangi mum önde (ortak dönem)
        Y=X[X.gun>=bas].dropna(subset=[c]); hy=Y.gun.str[:4]+np.where(Y.gun.str[5:7]<'07','a','b')
        tb=Y.groupby([hy,'mum'])[c].mean().unstack(); S.setdefault('yariyil_birinci',{})[c]={k:str(v) for k,v in tb.idxmax(axis=1).items()}
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_tf.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps({k:S[k] for k in ('ortak_baslangic','yariyil_birinci','sure_sn')},ensure_ascii=False,indent=1))
