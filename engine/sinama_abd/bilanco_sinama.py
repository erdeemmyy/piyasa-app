"""Motor-ABD sınaması 1: bilanço tarihi elde tutma süresine denk gelen aylık kurulumlar daha mı kötü?
Aylık pencere (günlük mum, yön haftalık, 40 işlem günü) app_build.py'deki filtrelerle yeniden oynatılır:
yalnız LONG, 'zayıf' bant yok, H2 ≥ %10, oynaklık/beta filtresi. Bilanço tarihleri: SEC 8-K madde 2.02 (sonuç açıklaması) dosyalama günleri.
Takip kuralları takip.py ile aynı: giriş dokunuşla (boşlukta açılıştan), giriş öncesi stop = iptal, aynı mumda stop önce,
H1'de yarısı kapanır, süre sonunda kapanıştan çıkılır; işlem başına %0,2 maliyet.
Çalıştırma (engine/ içinde): python sinama_abd/bilanco_sinama.py  -> sinama_abd/sonuc_bilanco.json"""
import os, sys, json, time, pickle, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd, requests
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); os.chdir(ENG)
import trade_engine as TE
from wl_list import WL, SCAN
ETF={'DRAM','NASA','ARKK','ARKG','GLD'}
# app_build.py ile aynı sabitler (9 Ara 2026)
BEKLENTI0=0.18; ETKEN=dict(hacim=0.056,rsi65=0.067,m6neg=0.12,m6yuk=-0.078,stopgenis=0.062,atr23=-0.074)
BANT=[(0.28,'güçlü'),(0.20,'iyi'),(0.12,'orta'),(-9,'zayıf')]
TUT=40; MALIYET=0.002; ADIM=int(os.environ.get('ADIM','3')); SURE_BIL=30   # swing_kural.SURE['aylik']
UA={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)','Accept-Encoding':'gzip, deflate'}

def veri():
    fn=os.path.join(HERE,'gunluk_5y.pkl')
    if os.path.exists(fn): return pd.read_pickle(fn)
    import yfinance as yf
    T=[t for t in dict.fromkeys(WL+SCAN+['SPY']) if t not in ETF]; D={}
    for i in range(0,len(T),50):
        x=yf.download(T[i:i+50],period='5y',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        for t in T[i:i+50]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d)>300: D[t]=d
            except Exception: pass
    pd.to_pickle(D,fn); return D

def bilanco_gunleri(T):
    fn=os.path.join(HERE,'bilanco_8k.json')
    C=json.load(open(fn)) if os.path.exists(fn) else {}
    CIK={l.split()[0]:int(l.split()[1]) for l in open('cik_map.txt') if l.strip()}
    try:
        for v in json.load(open('cik_all.json')).values(): CIK.setdefault(v['ticker'].upper().replace('.','-'),int(v['cik_str']))
    except Exception: pass
    for t in T:
        if t in C or t not in CIK: continue
        try:
            r=requests.get(f'https://data.sec.gov/submissions/CIK{CIK[t]:010d}.json',headers=UA,timeout=30); time.sleep(0.12)
            if r.status_code!=200: C[t]=None; continue
            f=r.json()['filings']['recent']
            C[t]=sorted({d for fo,d,it in zip(f['form'],f['filingDate'],f.get('items',['']*len(f['form']))) if fo in ('8-K','6-K') and ('2.02' in (it or '') or fo=='6-K')})
        except Exception: C[t]=None
    json.dump(C,open(fn,'w')); return C

def beklenti(s,dd,atrp):
    e=BEKLENTI0
    if 'hacimli' in s['why']: e+=ETKEN['hacim']
    if float(dd.RSI.iloc[-1])>65: e+=ETKEN['rsi65']
    m6=float(dd.Close.iloc[-1]/dd.Close.iloc[-127]-1) if len(dd)>127 else None
    if m6 is not None and m6<0: e+=ETKEN['m6neg']
    elif m6 is not None and m6>0.2: e+=ETKEN['m6yuk']
    if abs(s['entry']-s['stop'])/s['entry']>=0.07: e+=ETKEN['stopgenis']   # app_build: aylık pencerede 'geniş stop' etkeni
    if 2<atrp<=3: e+=ETKEN['atr23']
    return e,next(b[1] for b in BANT if e>=b[0])

def oyna(s,fut):
    """takip.py kuralları; R döner (None = tetiklenmedi/iptal)."""
    e,st,t1,t2=s['entry'],s['stop'],s['t1'],s['t2']; risk=abs(e-st) or 1e-9; onceki=s['ref']; g=None; h1=False
    O,H,L,C=fut.Open.values,fut.High.values,fut.Low.values,fut.Close.values
    for i in range(len(fut)):
        o,h,l,c=O[i],H[i],L[i],C[i]; tetik=False
        if g is None:
            if onceki<e<o: g=o; tetik=True
            elif l<=e<=h: g=e; tetik=True
            elif l<=st: return None
        if g is not None:
            stopta=l<=st
            if tetik: stopta=stopta and c<g
            if stopta: cik=st; break
            if h>=t2: return (0.5*(t1-g)+0.5*(t2-g))/risk-MALIYET*g/risk
            if h>=t1: h1=True
        onceki=c
    else:
        if g is None: return None
        cik=C[-1]
    return ((0.5*(t1-g)+0.5*(cik-g)) if h1 else (cik-g))/risk-MALIYET*g/risk

def hisse(args):
    t,d,spy,bil=args; out=[]
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        x=pd.concat([d.Close.pct_change(),spy],axis=1).dropna(); x.columns=['h','m']
        bd=np.array(sorted(pd.to_datetime(bil)),dtype='datetime64[D]') if bil else None
        son=None
        for i in range(260,len(dd)-TUT,ADIM):
            gun=dd.index[i]
            if son is not None and i-son<5: continue           # takip.py: aynı hisse aynı pencerede tekrar kaydedilmez
            sub=dd.iloc[:i+1]; w=wk[wk.index<gun]
            if len(w)<60: continue
            for s in TE.setup(sub,TE.trend(w),2.0,'günlük'):
                if s['side']!='LONG': continue
                atrp=float(sub.ATR.iloc[-1]/sub.Close.iloc[-1]*100)
                e,b=beklenti(s,sub,atrp)
                if b=='zayıf' or s['t2']<s['t1']: continue
                if abs(s['t2']/s['entry']-1)<0.10: continue
                y=x[x.index<=gun].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
                if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
                s['ref']=float(sub.Close.iloc[-1]); r=oyna(s,dd.iloc[i+1:i+1+TUT])
                if r is None: continue
                bil_ic=None
                if bd is not None and len(bd):
                    g0=np.datetime64(gun.date(),'D'); son_g=np.busday_offset(g0,SURE_BIL,roll='forward')
                    bil_ic=bool(((bd>g0)&(bd<=son_g)).any())
                out.append(dict(t=t,gun=str(gun.date()),yil=gun.year,R=float(r),bant=b,bil=bil_ic,tip=s['type']))
                son=i
    except Exception as ex: print('hata',t,ex)
    return out

def ozet(X):
    if not len(X): return None
    return dict(n=int(len(X)),R=round(float(X.R.mean()),3),kazan=round(float((X.R>0).mean()),3),medyan=round(float(X.R.median()),3),
                kotu=round(float((X.R<-1.2).mean()),3),yil={str(k):round(float(v),3) for k,v in X.groupby('yil').R.mean().items()})

if __name__=='__main__':
    t0=time.time(); D=veri(); B=bilanco_gunleri(list(D)); spy=D['SPY'].Close.pct_change()
    print(len(D),'hisse,',sum(1 for v in B.values() if v),'bilanço listesi',round(time.time()-t0),'sn')
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,d,spy,B.get(t)) for t,d in D.items() if t!='SPY'],chunksize=4) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_bilanco.csv.gz'),index=False)
    k=X[X.bil.notna()]; ilk=k[k.gun<'2025-01-01']; ikinci=k[k.gun>='2025-01-01']
    S=dict(tarih=str(dt.date.today()),adim=ADIM,tut=TUT,tum=ozet(X),bilanco_var=ozet(k[k.bil==True]),bilanco_yok=ozet(k[k.bil==False]),
           donem1=dict(var=ozet(ilk[ilk.bil==True]),yok=ozet(ilk[ilk.bil==False])),donem2=dict(var=ozet(ikinci[ikinci.bil==True]),yok=ozet(ikinci[ikinci.bil==False])),
           bant={b:dict(var=ozet(k[(k.bant==b)&(k.bil==True)]),yok=ozet(k[(k.bant==b)&(k.bil==False)])) for b in ('güçlü','iyi','orta')},sure_sn=round(time.time()-t0))
    json.dump(S,open(os.path.join(HERE,'sonuc_bilanco.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
