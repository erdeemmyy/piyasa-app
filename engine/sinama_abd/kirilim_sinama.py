"""Motor-ABD sınaması 17 (kullanıcı, 15 Ara): (a) sahte kırılımdan kaçmak için hacim ve başka ölçüler; (b) hedefe gelince kapatmak yerine
ivme sürüyorsa devam; (c) süre dolduğunda stop olmamış (zararda) işlemi yeniden tarayıp karar vermek.
Kurulumlar tf_sinama gibi gün sonu taramasıyla (2 işlem gününde bir), uygulamadaki filtreler; mumlar 1s (son 2 yıl) ve günlük (5 yıl).
(a) Ölçüler sinyal mumunda: hacim oranı (mum hacmi / 20 mum ortalaması), kapanış konumu ((k−d)/(y−d)), kırılım payı ((k − önceki 20 mum zirvesi)/ATR),
    mum gövdesi/ATR. Sonuç: 10 gün tutma (kapanışta AL), sahte kırılım = ertesi gün kapanış girişin altında. Eşikler önceden belirlendi.
(b)(c) yalnız günlük mum kurulumları, 10 ve 40 gün: V0 yayındaki (yarı H1, H2'de kapat, süre sonunda kârda stop girişe uzat, zararda kapat);
    V1 = V0 + H2'de kapat yerine kapanış EMA20 üstündeyse devam: stop H1'e, sonra izleyen stop (kapanış − 2 ATR), en çok bir süre daha;
    V2 = V0 + süre sonunda zararda ama stop olmamışsa o gün yeniden tara: yeni LONG kurulum varsa yeni stop/hedefle bir süre daha, yoksa kapat;
    V3 = V1 + V2. Çıktı: sinama_abd/sonuc_kirilim.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
TE=K.TE; MAL=0.002

def ozellik(df,s):
    c=df.Close.iloc[-1]; h=df.High.iloc[-1]; l=df.Low.iloc[-1]; o=df.Open.iloc[-1]; a=df.ATR.iloc[-1]
    hi20=df.High.iloc[-21:-1].max()
    return dict(hacim=float(df.Volume.iloc[-1]/df.VMA.iloc[-1]) if df.VMA.iloc[-1]>0 else None,konum=float((c-l)/(h-l)) if h>l else 0.5,
                pay=float((c-hi20)/a) if a>0 else None,govde=float(abs(c-o)/a) if a>0 else None)

def oyna(k,dd,n,devam,tara,ilk=None):
    """dd: TE.ind günlük; k: entry/stop/t1/t2; sinyal günü k['gun'] kapanışında AL."""
    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right'); g=k['ref']; st=k['stop']; t1=k['t1']; t2=k['t2']; risk=abs(g-st) or 1e-9
    O,H,L,C=dd.Open.values,dd.High.values,dd.Low.values,dd.Close.values; E20=dd.EMA20.values; A=dd.ATR.values
    h1=False; son=i0+n; iz=False; uz=False; yeni=False; i=i0
    R=lambda x:(((0.5*(t1-g)+0.5*(x-g)) if h1 else (x-g))/risk)-MAL*g/risk
    while i<min(son,len(C)):
        o,h,l,c=O[i],H[i],L[i],C[i]
        if o<=st: return R(o),'stop'
        if l<=st: return R(st),'stop'
        if not iz and h>=t2:
            if devam and c>E20[i]: iz=True; h1=True; st=max(st,t1); son=max(son,i+1+n)          # ivme sürüyor: kapatma, stop H1'e, izle
            else: h1=True; return R(t2),'h2'
        elif not h1 and h>=t1: h1=True
        if iz: st=max(st,c-2*A[i])
        i+=1
        if i==son and i<len(C):
            cb=C[i-1]
            if iz: return R(cb),'iz_sure'
            if cb>g and not uz: uz=True; st=max(st,g); son=i+n; continue                       # yayındaki uzatma
            if tara and cb<=g and not yeni:
                S=[s for s in TE.setup(dd.iloc[max(0,i-300):i],0,2.0,'g') if s['side']=='LONG' and s['t2']>s['t1']]
                if S:
                    yeni=True; s=S[0]; st=max(min(st,s['stop']),0); t2=max(t2,s['t2']); son=i+n; continue
            return R(cb),'sure'
    return None,None

def hisse(args):
    t,h,d,spy=args; out=[]
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        if h is not None and len(h):
            h=h.copy()
            if h.index.tz is not None: h.index=h.index.tz_convert('America/New_York').tz_localize(None)
            h1=TE.ind(h); h4=TE.ind(TE.to4h(h)); h1g=h1.index.normalize(); h4g=h4.index.normalize()
        else: h1=None
        sp=spy.Close; x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        for j in range(260,len(dd)-1,2):
            g=dd.index[j]; dprev=dd.iloc[:j+1]; atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            ad=[]
            if h1 is not None and h1g[0]<g:
                s1=h1[h1g<=g]; s4=h4[h4g<=g]
                if len(s1)>=120 and s1.index[-1].normalize()==g: ad.append(('1s',s1,TE.trend(s4) if len(s4)>=60 else 0))
            w_=wk[wk.index<g]; ad.append(('gunluk',dprev,TE.trend(w_) if len(w_)>=60 else 0))
            for mum,df,htf in ad:
                for s in TE.setup(df.iloc[-300:],htf,1.5 if mum=='1s' else 2.0,mum):
                    if s['side']!='LONG' or s['type']=='Tetik bekliyor' or s['t2']<s['t1']: continue
                    e,b=K.beklenti(s,df,dprev,atrp,mum=='gunluk')
                    stp=abs(s['entry']-s['stop'])/s['entry']
                    if b in ('zayıf','orta') or abs(s['t2']/s['entry']-1)<(0.05 if mum=='1s' else 0.10) or (mum=='1s' and stp<0.027): continue
                    k=dict(t=t,mum=mum,gun=str(g.date()),tip=s['type'],entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],ref=float(df.Close.iloc[-1]),stopp=stp,**ozellik(df,s))
                    i1=j+1
                    if i1>=len(dd): continue
                    k['sahte']=bool(dd.Close.iloc[i1]<k['ref'])
                    for n in ((10,) if mum=='1s' else (10,40)):
                        for v,(dv,tr) in dict(V0=(False,False),V1=(True,False),V2=(False,True),V3=(True,True)).items():
                            if mum=='1s' and v!='V0': continue
                            r,_=oyna(k,dd,n,dv,tr); k[f'{v}_{n}']=r
                    out.append(k)
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(Y,c):
    Y=Y.dropna(subset=[c])
    if len(Y)<30: return dict(n=int(len(Y)))
    hy=Y.gun.str[:4]+np.where(Y.gun.str[5:7]<'07','a','b'); yy=Y.groupby(hy)[c].mean()
    return dict(n=int(len(Y)),R=round(float(Y[c].mean()),3),ret=round(float((Y[c]*Y.stopp*100).mean()),2),kazan=round(float((Y[c]>0).mean()),3),
                sahte=round(float(Y.sahte.mean()),3),kotu5=round(float(Y[c].quantile(.05)),2),yariyil={a:round(float(b),3) for a,b in yy.items()})

FILTRE={'hepsi':lambda Y:Y,'hacim>=1,3':lambda Y:Y[Y.hacim>=1.3],'hacim>=1,5':lambda Y:Y[Y.hacim>=1.5],'hacim>=2':lambda Y:Y[Y.hacim>=2],'hacim<1':lambda Y:Y[Y.hacim<1],
        'konum>=0,75':lambda Y:Y[Y.konum>=0.75],'konum<0,5':lambda Y:Y[Y.konum<0.5],'pay>=0,25ATR':lambda Y:Y[(Y.tip!='Kırılım')|(Y.pay>=0.25)],
        'govde>=0,5ATR':lambda Y:Y[Y.govde>=0.5],'hacim>=1,3+konum>=0,75':lambda Y:Y[(Y.hacim>=1.3)&(Y.konum>=0.75)]}

if __name__=='__main__':
    t0=time.time(); H,D=K.veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,H.get(t),D[t],spy) for t in D if t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_kirilim.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()))
    for mum in ('1s','gunluk'):
        Y=X[X.mum==mum]
        S[mum]=dict(filtre={f:oz(fn(Y),'V0_10') for f,fn in FILTRE.items()},
                    kirilim_filtre={f:oz(fn(Y[Y.tip=='Kırılım']),'V0_10') for f,fn in FILTRE.items()})
        if mum=='gunluk': S[mum]['cikis']={f'{v}_{n}':oz(Y,f'{v}_{n}') for n in (10,40) for v in ('V0','V1','V2','V3')}
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_kirilim.json'),'w'),ensure_ascii=False,indent=1,default=str); print(json.dumps(S['gunluk']['cikis'],ensure_ascii=False,indent=1))
