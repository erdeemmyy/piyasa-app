"""Motor-ABD sınaması 20 (kullanıcı, 15 Ara): "Böyle durumlarda (temiz long yokken) shortlar da verilebilir, kırılım yaptıysa."
Günlük mum, 1990-2026, 3 işlem gününde bir tarama, uygulamadaki oynaklık/beta filtresi, en az %10 hedef, 'Tetik bekliyor' yok.
Aşağı kurulumlar (TE.setup SHORT: 20 gün dibi kırılımı, düşen trendde EMA'ya tepki vb.) yayındaki long kuralının aynası ile oynanır:
kapanışta açığa sat, yarı H1, H2'de düşüş sürüyorsa (kapanış < EMA20) devam + 2 ATR izleyen stop, süre sonunda kârdaysa stop girişe + uzatma,
gerçekçi stop (açılış stopun üstünde açılırsa açılıştan). Maliyet %0,2 + ödünç alma %0,1 (10 gün) / %0,3 (40 gün).
Kırılımlar: piyasa durumu (SPY 200/50 günlük ortalamaya göre), hacim, hisse 200 günlük altında mı. Ters ETF 1990 verisinde yok (etf_sinama: aylıkta zarar).
Çıktı: sinama_abd/sonuc_short.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from tarihsel_sinama import veri
from kirilim_sinama import MAL
TE=K.TE
ODUNC={10:0.001,40:0.003}

def oyna_k(k,dd,n):
    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right'); g=k['ref']; st=k['stop']; t1=k['t1']; t2=k['t2']; risk=abs(st-g) or 1e-9
    O,H,L,C=dd.Open.values,dd.High.values,dd.Low.values,dd.Close.values; E20=dd.EMA20.values; A=dd.ATR.values
    h1=False; son=i0+n; iz=False; uz=False; i=i0
    R=lambda x:(((0.5*(g-t1)+0.5*(g-x)) if h1 else (g-x))/risk)-(MAL+ODUNC[n])*g/risk
    while i<min(son,len(C)):
        o,h,l,c=O[i],H[i],L[i],C[i]
        if o>=st: return R(o)
        if h>=st: return R(st)
        if not iz and l<=t2:
            if c<E20[i]: iz=True; h1=True; st=min(st,t1); son=max(son,i+1+n)
            else: h1=True; return R(t2)
        elif not h1 and l<=t1: h1=True
        if iz: st=min(st,c+2*A[i])
        i+=1
        if i==son and i<len(C):
            cb=C[i-1]
            if iz: return R(cb)
            if cb<g and not uz: uz=True; st=min(st,g); son=i+n; continue
            return R(cb)
    return None

def hisse(args):
    t,d,spy,gunler=args; out=[]
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        sp=spy.Close; s200=sp.rolling(200).mean(); s50=sp.rolling(50).mean()
        x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']
        for j in range(260,len(dd)-41):
            g=dd.index[j]
            if g not in gunler: continue
            dprev=dd.iloc[:j+1]; atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            w_=wk[wk.index<g]
            for s in TE.setup(dprev.iloc[-300:],TE.trend(w_) if len(w_)>=60 else 0,2.0,'g'):
                if s['side']!='SHORT' or s['type']=='Tetik bekliyor' or s['t2']>s['t1']: continue
                if abs(s['t2']/s['entry']-1)<0.10: continue
                c=float(dprev.Close.iloc[-1]); v=dprev.Volume.iloc[-1]; vm=dprev.VMA.iloc[-1]
                k=dict(t=t,gun=str(g.date()),tip=s['type'],stop=s['stop'],t1=s['t1'],t2=s['t2'],ref=c,hacim=float(v/vm) if vm>0 else None,
                       spy200=float(sp.asof(g)/s200.asof(g)-1),spy50=float(sp.asof(g)/s50.asof(g)-1),h200=float(c/dprev.Close.iloc[-200:].mean()-1),stopp=abs(s['stop']/c-1))
                for n in (10,40): k[f'S_{n}']=oyna_k(k,dd,n)
                out.append(k); break
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(Y,c):
    Y=Y[c].dropna(); return dict(R=round(float(Y.mean()),3),kazan=round(float((Y>0).mean()),3),n=int(len(Y))) if len(Y)>=30 else None

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index[::3])
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_short.csv.gz'),index=False)
    X['on']=X.gun.str[:3]+'0lar'; X['yari']=np.where(X.gun<'2008-01-01','1990-2007','2008-2026')
    G={'hepsi':X,'kirilim':X[X.tip=='Kırılım'],'diger_tip':X[X.tip!='Kırılım'],
       'spy200_alti':X[X.spy200<0],'spy200_ustu':X[X.spy200>=0],'spy200_50_alti':X[(X.spy200<0)&(X.spy50<0)],
       'hacim15':X[X.hacim>=1.5],'hacim15_alti':X[X.hacim<1.5],'spy200_alti_hacim15':X[(X.spy200<0)&(X.hacim>=1.5)],
       'kirilim_spy200_alti':X[(X.tip=='Kırılım')&(X.spy200<0)],'kirilim_spy200_alti_hacim15':X[(X.tip=='Kırılım')&(X.spy200<0)&(X.hacim>=1.5)],
       'hisse200_alti_spy200_alti':X[(X.h200<0)&(X.spy200<0)]}
    S=dict(tarih=str(dt.date.today()),n=int(len(X)),tipler=X.tip.value_counts().to_dict())
    for ad,Y in G.items():
        S[ad]={str(n):dict(hepsi=oz(Y,f'S_{n}'),**{on:(oz(Y[Y.on==on],f'S_{n}') or {}).get('R') for on in sorted(X.on.unique())},
                         **{yr:(oz(Y[Y.yari==yr],f'S_{n}') or {}).get('R') for yr in ('1990-2007','2008-2026')}) for n in (10,40)}
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_short.json'),'w'),ensure_ascii=False,indent=1,default=str)
    for ad in G: print(ad,json.dumps(S[ad],ensure_ascii=False))
