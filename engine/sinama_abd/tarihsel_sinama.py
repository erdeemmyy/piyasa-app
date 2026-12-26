"""Motor-ABD sınaması 16: eski zayıf ve güçlü piyasa dönemleri (kullanıcı, 15 Ara: "daha önceki zayıf ve güçlü dönemleri de test eder misin").
Yahoo saatlik veriyi yalnız son 2 yıl verir; 1s/4s kurulumlar eskiye gidemez. Bu yüzden günlük mum kurulumları (tf_sinama'da 1s'den iyi çıkan)
mümkün olan en eski tarihten (2000+) sınanır: TE.setup(günlük, yön haftalık, R/Ö 2), yalnız LONG, 'Tetik bekliyor' yok, orta/zayıf bant yok,
oynaklık/beta filtresi; 3 işlem gününde bir tarama; 10 ve 40 işlem günü tutma (kapanışta AL, gerçekçi stop, yarı H1, %0,2 maliyet).
Hedefte devam (V1, kirilim_sinama) ve hacim oranı da uzun dönemde sınanır. Uyarı: evren bugünkü izleme+tarama listesi (hayatta kalma yanlılığı: batan şirketler yok; eski dönemlerde sonuçlar iyimser olabilir).
Dönemler: SPY 200 üstü/altı ve adlandırılmış zayıf/güçlü dönemler. Çıktı: sinama_abd/sonuc_tarihsel.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from takip2_sinama import izle
from kirilim_sinama import oyna, ozellik
TE=K.TE
DONEM=[('2000-03 → 2002-10 dot-com çöküşü','zayıf','2000-03-24','2002-10-09'),('2003-03 → 2007-10 yükseliş','güçlü','2003-03-11','2007-10-09'),
       ('2007-10 → 2009-03 finans krizi','zayıf','2007-10-10','2009-03-09'),('2009-03 → 2011-04 toparlanma','güçlü','2009-03-10','2011-04-29'),
       ('2011-05 → 2011-10 borç krizi','zayıf','2011-05-02','2011-10-03'),('2012 → 2015-05 yükseliş','güçlü','2012-01-01','2015-05-21'),
       ('2015-08 → 2016-02 testere/düşüş','zayıf','2015-08-01','2016-02-11'),('2016-03 → 2018-01 yükseliş','güçlü','2016-03-01','2018-01-26'),
       ('2018-10 → 2018-12 düşüş','zayıf','2018-10-01','2018-12-24'),('2019 yükseliş','güçlü','2019-01-01','2019-12-31'),
       ('2020-02 → 2020-03 korona çöküşü','zayıf','2020-02-19','2020-03-23'),('2020-04 → 2021-12 yükseliş','güçlü','2020-04-01','2021-12-31'),
       ('2022 ayı piyasası','zayıf','2022-01-03','2022-10-12'),('2023 → 2024 yükseliş','güçlü','2023-01-01','2024-12-31'),
       ('2025-02 → 2025-04 gümrük düşüşü','zayıf','2025-02-19','2025-04-08'),('2025-04 → 2026-02 yükseliş','güçlü','2025-04-09','2026-02-28'),
       ('2026-03 → 2026-12','karışık','2026-03-01','2026-12-31')]

def veri():
    fn=os.path.join(HERE,'gunluk_1989.pkl')
    if os.path.exists(fn): return pd.read_pickle(fn)
    import yfinance as yf
    from wl_list import WL, SCAN
    T=[t for t in dict.fromkeys(WL+SCAN+['SPY']) if t not in K.ETF]; D={}
    for i in range(0,len(T),50):
        try: x=yf.download(T[i:i+50],start='1989-01-01',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        except Exception as e: print('hata',e); continue
        for t in T[i:i+50]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d)>300: D[t]=d
            except Exception: pass
    pd.to_pickle(D,fn); return D

def hisse(args):
    t,d,spy=args; out=[]
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        sp=spy.Close; sp200=sp.rolling(200).mean(); x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        for j in range(260,len(dd)-41,3):
            g=dd.index[j]; dprev=dd.iloc[:j+1]; atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            w_=wk[wk.index<g]
            for s in TE.setup(dprev.iloc[-300:],TE.trend(w_) if len(w_)>=60 else 0,2.0,'g'):
                if s['side']!='LONG' or s['type']=='Tetik bekliyor' or s['t2']<s['t1']: continue
                e,b=K.beklenti(s,dprev,dprev,atrp,True)
                if b in ('zayıf','orta') or abs(s['t2']/s['entry']-1)<0.10: continue
                k=dict(t=t,gun=str(g.date()),tip=s['type'],entry=s['entry'],stop_px=s['stop'],t1=s['t1'],t2=s['t2'],ref=float(dprev.Close.iloc[-1]),
                       stopp=abs(s['entry']-s['stop'])/s['entry'],spy_alti=bool(sp.asof(g)<=sp200.asof(g)))
                for w,n in (('haftalik',10),('aylik',40)):
                    v=izle(dict(k,w=w),d,'hemen'); k[f'R{n}']=None if v is None else v['R']
                    kk=dict(k,stop=s['stop']); k[f'V1_{n}']=oyna(kk,dd,n,True,False)[0]; k[f'V0_{n}']=oyna(kk,dd,n,False,False)[0]   # hedefte devam (V1) / yayındaki (V0)
                k.update(ozellik(dprev,s))
                out.append(k)
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(Y,c):
    Y=Y.dropna(subset=[c])
    if len(Y)<20: return dict(n=int(len(Y)))
    return dict(n=int(len(Y)),hisse=int(Y.t.nunique()),R=round(float(Y[c].mean()),3),ret=round(float((Y[c]*Y.stopp*100).mean()),2),kazan=round(float((Y[c]>0).mean()),3),kotu5=round(float(Y[c].quantile(.05)),2))

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_tarihsel.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),n=int(len(X)),ilk=X.gun.min())
    S['spy']={ad:{c:oz(Y,c) for c in ('R10','R40')} for ad,Y in (('ustu',X[~X.spy_alti]),('alti',X[X.spy_alti]),('hepsi',X))}
    S['donem']=[dict(ad=a,tur=tr,**{c:oz(X[(X.gun>=b)&(X.gun<=e)],c) for c in ('R10','R40')}) for a,tr,b,e in DONEM]
    for c in ('V0_10','V1_10','V0_40','V1_40'): S.setdefault('devam',{})[c]=oz(X,c)
    S['devam_on_yil']={str(y)[:3]+'0lar':{c:oz(g,c).get('R') for c in ('V0_10','V1_10','V0_40','V1_40')} for y,g in X.groupby(X.gun.str[:3])}
    S['hacim']={f:{c:oz(fn,c) for c in ('R10','R40')} for f,fn in (('hacim>=1,5',X[X.hacim>=1.5]),('hacim<1,5',X[X.hacim<1.5]),('hacim>=2',X[X.hacim>=2]))}
    S['hacim_on_yil']={str(y)+'0lar':{f:oz(g[m(g)],'R10').get('R') for f,m in (('>=1,5',lambda g:g.hacim>=1.5),('<1,5',lambda g:g.hacim<1.5))} for y,g in X.groupby(X.gun.str[:3])}
    S['yil']={str(y):{c:oz(g,c).get('R') for c in ('R10','R40')} for y,g in X.groupby(X.gun.str[:4])}
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_tarihsel.json'),'w'),ensure_ascii=False,indent=1,default=str); print(json.dumps(S,ensure_ascii=False,indent=1,default=str)[:6000])
