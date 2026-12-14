"""Motor-ABD sınaması 2+5: günlük (1 saatlik) ve haftalık (4 saatlik) pencerelerin yeniden oynatılması ve sıkılaştırma seçenekleri.
app_build.py'deki yol: günlük = TE.setup(1s, yön 4s, R/Ö 1,5), haftalık = TE.setup(4s, yön günlük, 1,8). Yalnız LONG, 'zayıf' bant yok,
günlükte stop ≥ %2,7, H2 ≥ %5 (günlük) / %10 (haftalık), oynaklık ≥ %2 ve (beta ≥ 1 ya da ATR ≥ %3,5).
Elde tutma: günlük 3 işlem günü, haftalık 10 işlem günü (1 saatlik mumlarla izlenir). Takip kuralları ve %0,2 maliyet takip.py ile aynı.
Her işlem için özellikler kaydedilir; seçenekler (günlük trend uyumu, yalnız güçlü bant, SPY rejimi …) sonradan iki dönemde karşılaştırılır.
Çıktı: sinama_abd/sonuc_kisa.json, islemler_kisa.csv"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); sys.path.insert(0,HERE); os.chdir(ENG)
import trade_engine as TE
from wl_list import WL, SCAN
from bilanco_sinama import beklenti as _bk0, BANT, ETKEN, oyna, ETF
MALIYET=0.002; ADIM=int(os.environ.get('ADIM','3'))
PEN=dict(gunluk=dict(min_rr=1.5,gun=3,min_h=0.05),haftalik=dict(min_rr=1.8,gun=10,min_h=0.10),aylik=dict(min_rr=2.0,gun=40,min_h=0.10))

def oyna_d(s,fut):
    """oyna() ile aynı kurallar; (R, h1 görüldü mü, h2, stop) döner, tetiklenmediyse None."""
    e,st,t1,t2=s['entry'],s['stop'],s['t1'],s['t2']; risk=abs(e-st) or 1e-9; onceki=s['ref']; g=None; h1=False
    O,H,L,C=fut.Open.values,fut.High.values,fut.Low.values,fut.Close.values; m=lambda g_:MALIYET*g_/risk
    for i in range(len(fut)):
        o,h,l,c=O[i],H[i],L[i],C[i]; tetik=False
        if g is None:
            if onceki<e<o: g=o; tetik=True
            elif l<=e<=h: g=e; tetik=True
            elif l<=st: return None
        if g is not None:
            stopta=l<=st
            if tetik: stopta=stopta and c<g
            if stopta: return (((0.5*(t1-g)+0.5*(st-g)) if h1 else (st-g))/risk-m(g),h1,False,True)
            if h>=t2: return ((0.5*(t1-g)+0.5*(t2-g))/risk-m(g),True,True,False)
            if h>=t1: h1=True
        onceki=c
    if g is None: return None
    return (((0.5*(t1-g)+0.5*(C[-1]-g)) if h1 else (C[-1]-g))/risk-m(g),h1,False,False)

def veri():
    fn=os.path.join(HERE,'saatlik_2y.pkl'); fd=os.path.join(HERE,'gunluk_5y.pkl')
    import yfinance as yf
    T=[t for t in dict.fromkeys(WL+SCAN+['SPY']) if t not in ETF]
    if os.path.exists(fn): H=pd.read_pickle(fn)
    else:
        H={}
        for i in range(0,len(T),40):
            try: x=yf.download(T[i:i+40],period='730d',interval='60m',auto_adjust=True,group_by='ticker',progress=False,threads=True,prepost=False)
            except Exception as e: print('hata',e); continue
            for t in T[i:i+40]:
                try:
                    d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                    if len(d)>500: H[t]=d
                except Exception: pass
        pd.to_pickle(H,fn)
    if os.path.exists(fd): D=pd.read_pickle(fd)
    else:
        D={}
        for i in range(0,len(T),50):
            x=yf.download(T[i:i+50],period='5y',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
            for t in T[i:i+50]:
                try:
                    d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                    if len(d)>300: D[t]=d
                except Exception: pass
        pd.to_pickle(D,fd)
    return H,D

def beklenti(s,df,dd,atrp,gunluk):
    """app_build._beklenti: RSI pencere mumundan, 6 aylık momentum günlükten."""
    e=0.18
    if 'hacimli' in s['why']: e+=ETKEN['hacim']
    if float(df.RSI.iloc[-1])>65: e+=ETKEN['rsi65']
    m6=float(dd.Close.iloc[-1]/dd.Close.iloc[-127]-1) if len(dd)>127 else None
    if m6 is not None and m6<0: e+=ETKEN['m6neg']
    elif m6 is not None and m6>0.2: e+=ETKEN['m6yuk']
    if gunluk and abs(s['entry']-s['stop'])/s['entry']>=0.07: e+=ETKEN['stopgenis']
    if 2<atrp<=3: e+=ETKEN['atr23']
    return e,next(b[1] for b in BANT if e>=b[0])

def hisse(args):
    t,h,d,spy=args; out=[]
    try:
        h=h.copy()
        if h.index.tz is not None: h.index=h.index.tz_convert('America/New_York')
        h1=TE.ind(h); h4=TE.ind(TE.to4h(h)); dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        sp=spy.Close; sp200=sp.rolling(200).mean()
        x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        gun_h1=h1.index.tz_localize(None).normalize()
        for win,df,htf_df in (('gunluk',h1,h4),('haftalik',h4,None),('aylik',None,None)):
            P=PEN[win]
            if win=='aylik': df=dd; idx=df.index; gl=idx                 # aylık: 5 yıllık günlük verinin tamamı
            else: idx=df.index; gl=idx.tz_localize(None).normalize()
            son=None
            for i in range(120 if win!='aylik' else 260,len(df),1 if win=='haftalik' else ADIM):
                g=gl[i]; ts=idx[i]
                if son is not None and (g-son).days<(7 if win=='aylik' else 1): continue
                dprev=dd[dd.index<g]                                    # yalnız kapanmış günlük mumlar
                if len(dprev)<200: continue
                sub=df.iloc[:i+1]
                if win=='aylik':
                    dprev=dd[dd.index<=g]; w_=wk[wk.index<g]
                    if len(w_)<60: continue
                    htf=TE.trend(w_)
                elif win=='gunluk':
                    hh=htf_df[htf_df.index<=ts]; htf=TE.trend(hh) if len(hh)>=60 else 0
                else: htf=TE.trend(dprev)
                for s in TE.setup(sub,htf,P['min_rr'],win):
                    if s['side']!='LONG' or s['t2']<s['t1']: continue
                    atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
                    e,b=beklenti(s,sub,dprev,atrp,win=='aylik')   # app_build ile aynı: 'geniş stop' etkeni aylık pencerede
                    if b=='zayıf': continue
                    stp=abs(s['entry']-s['stop'])/s['entry']
                    if win=='gunluk' and stp<0.027: continue
                    if abs(s['t2']/s['entry']-1)<P['min_h']: continue
                    y=x[x.index<g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
                    if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
                    # izleme: 1 saatlik mumlarla, sinyalden sonraki P['gun'] işlem günü
                    if win=='aylik':
                        fut=dd.iloc[i+1:i+1+P['gun']]
                        if len(fut)<P['gun']: continue
                    else:
                        j=int(np.searchsorted(h1.index,ts,side='right')); gunler=np.unique(gun_h1[j:])[:P['gun']]
                        if len(gunler)<P['gun']: continue
                        fut=h1.iloc[j:][gun_h1[j:]<=gunler[-1]]
                    s['ref']=float(sub.Close.iloc[-1]); rr_=oyna_d(s,fut)
                    if rr_ is None: continue
                    r,o_h1,o_h2,o_st=rr_
                    spg=sp[sp.index<g]
                    out.append(dict(w=win,t=t,ts=str(ts),gun=str(g.date()),yil=g.year,R=float(r),entry=float(s['entry']),stop_px=float(s['stop']),t1=float(s['t1']),t2=float(s['t2']),ref=float(s['ref']),h1=o_h1,h2=o_h2,stop_oldu=o_st,bant=b,e=round(e,3),tip=s['type'],
                        d_tr=TE.trend(dprev),w_tr=TE.trend(wk[wk.index<g]) if (wk.index<g).sum()>=60 else 0,htf=htf,
                        spy200=bool(spg.iloc[-1]>sp200[sp200.index<g].iloc[-1]),stop=round(stp,4),tp=round(abs(s['t2']/s['entry']-1),4),rr=round(s['rr'],2),
                        saat=int(ts.hour),rsi=round(float(sub.RSI.iloc[-1]),1),drsi=round(float(dprev.RSI.iloc[-1]),1),atrp=round(atrp,2),beta=bt))
                    son=g
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(X):
    if not len(X): return None
    a=X.R; d1=X[X.gun<'2025-07-01'].R; d2=X[X.gun>='2025-07-01'].R
    return dict(n=int(len(X)),R=round(float(a.mean()),3),se=round(float(a.std()/np.sqrt(len(a))),3),kazan=round(float((a>0).mean()),3),
                d1=round(float(d1.mean()),3) if len(d1) else None,d2=round(float(d2.mean()),3) if len(d2) else None,yil={str(k):round(float(v),3) for k,v in X.groupby('yil').R.mean().items()})

SECENEK={
 'mevcut':lambda X:X,
 'gunluk_trend_yukari':lambda X:X[X.d_tr>0],
 'haftalik_trend_yukari':lambda X:X[X.w_tr>0],
 'gun+hafta_yukari':lambda X:X[(X.d_tr>0)&(X.w_tr>0)],
 'spy_200_ustu':lambda X:X[X.spy200],
 'spy_200_alti':lambda X:X[~X.spy200],
 'yalniz_guclu':lambda X:X[X.bant=='güçlü'],
 'guclu+iyi':lambda X:X[X.bant.isin(['güçlü','iyi'])],
 'stop_4+':lambda X:X[X.stop>=0.04],
 'kirilim':lambda X:X[X.tip=='Kırılım'],'geri_cekilme':lambda X:X[X.tip=='Geri çekilme'],'tetik':lambda X:X[X.tip=='Tetik bekliyor'],
 'acilis_saati_disi':lambda X:X[X.saat>9],
 'gunluk_rsi_50_70':lambda X:X[(X.drsi>=50)&(X.drsi<=70)],
}

if __name__=='__main__':
    t0=time.time(); H,D=veri(); spy=D['SPY']
    print(len(H),'hisse 1s,',len(D),'günlük',round(time.time()-t0),'sn')
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,H[t],D[t],spy) for t in H if t in D and t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_kisa.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),adim=ADIM,donem_ayrimi='2025-07-01',hisse=int(X.t.nunique()),sure_sn=round(time.time()-t0))
    for w in ('gunluk','haftalik','aylik'):
        Xw=X[X.w==w]; S[w]={k:oz(f(Xw)) for k,f in SECENEK.items()}
    # uygulamadaki "Geçmiş sınamada başarı" kartı için: eski ve yeni (orta bant yok; günlük/haftalıkta 'Tetik bekliyor' yok) filtre
    AY={'01':'Oca','02':'Şub','03':'Mar','04':'Nis','05':'May','06':'Haz','07':'Tem','08':'Ağu','09':'Eyl','10':'Eki','11':'Kas','12':'Ara'}
    def pen(Y):
        g0,g1=Y.gun.min(),Y.gun.max()
        return dict(n=int(len(Y)),hisse=int(Y.t.nunique()),donem=f"{AY[g0[5:7]]} {g0[:4]} – {AY[g1[5:7]]} {g1[:4]}",R=round(float(Y.R.mean()),3),kazan=round(float((Y.R>0).mean()),3),
                    h1=round(float(Y.h1.mean()),3),h2=round(float(Y.h2.mean()),3),stop=round(float(Y.stop_oldu.mean()),3),yil={str(k):round(float(v),3) for k,v in Y.groupby('yil').R.mean().items()})
    yeni=lambda Y,w:Y[(Y.bant!='orta')&~((Y.tip=='Tetik bekliyor')&(w!='aylik'))]
    S['pencere_eski']={w:pen(X[X.w==w]) for w in ('gunluk','haftalik','aylik')}
    S['pencere_yeni']={w:pen(yeni(X[X.w==w],w)) for w in ('gunluk','haftalik','aylik')}
    json.dump(S,open(os.path.join(HERE,'sonuc_kisa.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
