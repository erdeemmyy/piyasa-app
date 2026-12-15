"""Motor-ABD sınaması 12: günlük pencere (1 saatlik kurulumlar) neden kazandırmıyor, hangi kural düzeltir? (kullanıcı, 14 Ara: "önce günlük pencereyi düzelt")
Kurulumlar kisa_sinama.py ile aynı (TE.setup 1s, yön 4s, R/Ö 1,5, uygulamadaki filtreler, 'Tetik bekliyor' yok, orta/zayıf bant yok).
İzleme 1 saatlik mumlarla, %0,2 maliyet, stop boşlukla geçilirse açılıştan (gerçekçi). Seçenekler önceden tanımlı (veri madenciliği olmasın):
 giriş: dokun (sonraki mumlar girişe değince; yayındaki) · hemen (sinyal kapanışında)
 süre: 3 / 5 / 10 işlem günü
 çıkış: yarı H1 + H2 (yayındaki) · tamamı H1 · H1 sonrası stop girişe
 ayrıca: yalnız günün son saati (gün sonu taraması) ve SPY 200 günlük altı/üstü kırılımı.
Çıktı: sinama_abd/sonuc_gunluk.json"""
import os, sys, json, time, datetime as dt, itertools, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
TE=K.TE; MAL=0.002

def oyna(s,fut,gunler_idx,n,giris,cikis,durum=None):
    """fut: sinyalden sonraki 1s mumlar; gunler_idx: her mumun gün sırası (0..). n gün."""
    e,st,t1,t2=s['entry'],s['stop'],s['t1'],s['t2']; risk=abs(e-st) or 1e-9
    m=fut[gunler_idx<n]; O,H,L,C=m.Open.values,m.High.values,m.Low.values,m.Close.values
    g=float(s['ref']) if giris=='hemen' else None; onceki=s['ref']; h1=False; stp=st
    R=lambda x:(((0.5*(t1-g)+0.5*(x-g)) if h1 else (x-g))/risk)-MAL*g/risk
    for i in range(len(m)):
        o,h,l,c=O[i],H[i],L[i],C[i]
        if g is None:
            if onceki<e<o: g=o
            elif l<=e<=h: g=e
            elif l<=st: return None
            if g is not None:
                if l<=stp and c<g: return R(stp)
                onceki=c; continue
            onceki=c; continue
        if o<=stp or l<=stp:
            if durum is not None: durum.update(stop=True,h1=h1)
            return R(o) if o<=stp else R(stp)
        if cikis=='h1' and h>=t1: h1=False; return (t1-g)/risk-MAL*g/risk
        if h>=t2:
            h1=True
            if durum is not None: durum.update(h2=True,h1=True)
            return R(t2)
        if h>=t1 and not h1:
            h1=True
            if cikis=='basabas': stp=max(stp,g)
        onceki=c
    if g is None: return None
    if durum is not None: durum.update(h1=h1)
    return R(C[-1])

SEC=list(itertools.product(('dokun','hemen'),(3,5,10),('yarim','h1','basabas')))

def hisse(args):
    t,h,d,spy=args; out=[]
    try:
        h=h.copy()
        if h.index.tz is not None: h.index=h.index.tz_convert('America/New_York')
        h1=TE.ind(h); h4=TE.ind(TE.to4h(h)); dd=TE.ind(d)
        sp=spy.Close; sp200=sp.rolling(200).mean()
        x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        gl=h1.index.tz_localize(None).normalize(); son=None; P=K.PEN['gunluk']
        for i in range(120,len(h1),K.ADIM):
            g=gl[i]; ts=h1.index[i]
            if son is not None and (g-son).days<1: continue
            dprev=dd[dd.index<g]
            if len(dprev)<200: continue
            hh=h4[h4.index<=ts]; htf=TE.trend(hh) if len(hh)>=60 else 0
            sub=h1.iloc[:i+1]
            for s in TE.setup(sub,htf,P['min_rr'],'gunluk'):
                if s['side']!='LONG' or s['t2']<s['t1'] or s['type']=='Tetik bekliyor': continue
                atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
                e,b=K.beklenti(s,sub,dprev,atrp,False)
                if b in ('zayıf','orta'): continue
                if abs(s['entry']-s['stop'])/s['entry']<0.027 or abs(s['t2']/s['entry']-1)<P['min_h']: continue
                y=x[x.index<g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
                if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
                fut=h1.iloc[i+1:]; gf=gl[i+1:]; ug=np.unique(gf)
                if len(ug)<11: continue
                gi=np.searchsorted(ug,gf)
                s['ref']=float(sub.Close.iloc[-1]); spg=sp[sp.index<g]
                k=dict(t=t,gun=str(g.date()),saat=int(ts.hour),son_saat=bool(i+1<len(h1) and gl[i+1]!=g),tip=s['type'],
                       spy200=bool(spg.iloc[-1]>sp200[sp200.index<g].iloc[-1]))
                for gs,n,c in SEC: k[f'{gs}_{n}_{c}']=oyna(s,fut,gi,n,gs,c)
                du={}; oyna(s,fut,gi,10,'hemen','yarim',du); k.update(sec_stop=bool(du.get('stop')),sec_h1=bool(du.get('h1')),sec_h2=bool(du.get('h2')))   # seçilen kural (14 Ara): kart oranları
                out.append(k); son=g
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(Y,c):
    s=Y[c].dropna()
    if not len(s): return None
    p=Y.loc[s.index,'gun']>='2025-07-01'
    return dict(n=int(len(s)),R=round(float(s.mean()),3),d1=round(float(s[~p].mean()),3),d2=round(float(s[p].mean()),3),kazan=round(float((s>0).mean()),3))

if __name__=='__main__':
    t0=time.time(); H,D=K.veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,H[t],D[t],spy) for t in H if t in D and t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_gunluk.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),n=int(len(X)))
    for ad,Y in dict(hepsi=X,son_saat=X[X.son_saat],spy200_ustu=X[X.spy200],spy200_alti=X[~X.spy200],kirilim=X[X.tip=='Kırılım'],geri_cekilme=X[X.tip=='Geri çekilme']).items():
        S[ad]={f'{a}_{n}_{c}':oz(Y,f'{a}_{n}_{c}') for a,n,c in SEC}
    Y=X[~X.spy200]; S['secilen']=dict(kural='SPY<200, hemen, 10 gün, yarı H1',n=int(Y.hemen_10_yarim.notna().sum()),hisse=int(Y.t.nunique()),donem=f'{Y.gun.min()} – {Y.gun.max()}',
        R=round(float(Y.hemen_10_yarim.mean()),3),kazan=round(float((Y.hemen_10_yarim>0).mean()),3),h1=round(float(Y.sec_h1.mean()),3),h2=round(float(Y.sec_h2.mean()),3),stop=round(float(Y.sec_stop.mean()),3),
        yil={str(a):round(float(b),3) for a,b in Y.groupby(Y.gun.str[:4]).hemen_10_yarim.mean().items()})
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_gunluk.json'),'w'),ensure_ascii=False,indent=1,default=str); print(json.dumps(S['hepsi'],ensure_ascii=False,indent=1))
