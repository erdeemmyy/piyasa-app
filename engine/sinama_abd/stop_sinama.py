"""Motor-ABD sınaması 19 (kullanıcı, 15 Ara): "Artan hisselerde stopu yukarı çekebilirsin, nasıl karar vereceğini sana bırakıyorum."
Kurulumlar topn_sinama ile aynı (günlük mum, 1990-2026, uygulamadaki filtreler, 3 işlem gününde bir tarama, hisse başına günde bir kurulum).
Temel = yayındaki kural (kapanışta AL, yarı H1, hedefte ivme sürüyorsa devam, süre sonunda kârdaysa stop girişe + uzatma, gerçekçi stop).
Seçenekler yalnız gün sonu kapanışta karar verir, stop yalnız yukarı gider, ertesi günden geçerli:
 yok, h1bb (1. hedef görülünce stop girişe), r1bb (+1R görülünce stop girişe), kademe (kapanış +2R üstündeyse stop bir R aşağısına),
 atr2/atr3 (baştan kapanış−2/3 ATR), atr3r1 (+1R sonrası kapanış−3 ATR), ema20r1 (+1R sonrası EMA20), dip10r1 (+1R sonrası 10 gün dibi),
 h1atr2 (1. hedef sonrası kapanış−2 ATR).
Ölçü: R (risk birimi), ayrıca en hacimli 3 (yayındaki sıra) alt kümesi. Çıktı: sinama_abd/sonuc_stop.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from tarihsel_sinama import veri
from kirilim_sinama import ozellik, MAL
TE=K.TE
MOD=['yok','h1bb','r1bb','kademe','atr2','atr3','atr3r1','ema20r1','dip10r1','h1atr2']

def oyna_s(k,dd,n,mod):
    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right'); g=k['ref']; st=k['stop']; t1=k['t1']; t2=k['t2']; risk=abs(g-st) or 1e-9
    O,H,L,C=dd.Open.values,dd.High.values,dd.Low.values,dd.Close.values; E20=dd.EMA20.values; A=dd.ATR.values
    h1=False; son=i0+n; iz=False; uz=False; i=i0; tepe=g
    R=lambda x:(((0.5*(t1-g)+0.5*(x-g)) if h1 else (x-g))/risk)-MAL*g/risk
    while i<min(son,len(C)):
        o,h,l,c=O[i],H[i],L[i],C[i]
        if o<=st: return R(o)
        if l<=st: return R(st)
        if not iz and h>=t2:
            if c>E20[i]: iz=True; h1=True; st=max(st,t1); son=max(son,i+1+n)
            else: h1=True; return R(t2)
        elif not h1 and h>=t1: h1=True
        tepe=max(tepe,h); r1=tepe>=g+risk
        if iz: st=max(st,c-2*A[i])
        if mod=='h1bb' and h1: st=max(st,g)
        elif mod=='r1bb' and r1: st=max(st,g)
        elif mod=='kademe':
            rn=(c-g)/risk
            if rn>=2: st=max(st,g+(np.floor(rn)-1)*risk)
        elif mod=='atr2': st=max(st,c-2*A[i])
        elif mod=='atr3': st=max(st,c-3*A[i])
        elif mod=='atr3r1' and r1: st=max(st,c-3*A[i])
        elif mod=='ema20r1' and r1 and E20[i]<c: st=max(st,E20[i])
        elif mod=='dip10r1' and r1: st=max(st,L[max(i0,i-9):i+1].min())
        elif mod=='h1atr2' and h1: st=max(st,c-2*A[i])
        i+=1
        if i==son and i<len(C):
            cb=C[i-1]
            if iz: return R(cb)
            if cb>g and not uz: uz=True; st=max(st,g); son=i+n; continue
            return R(cb)
    return None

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
            w_=wk[wk.index<g]
            for s in TE.setup(dprev.iloc[-300:],TE.trend(w_) if len(w_)>=60 else 0,2.0,'g'):
                if s['side']!='LONG' or s['type']=='Tetik bekliyor' or s['t2']<s['t1']: continue
                e,b=K.beklenti(s,dprev,dprev,atrp,True)
                if b in ('zayıf','orta') or abs(s['t2']/s['entry']-1)<0.10: continue
                k=dict(t=t,gun=str(g.date()),stop=s['stop'],t1=s['t1'],t2=s['t2'],ref=float(dprev.Close.iloc[-1]),hacim=ozellik(dprev,s)['hacim'])
                for n in (10,40):
                    for m in MOD: k[f'{m}_{n}']=oyna_s(k,dd,n,m)
                out.append(k); break
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def oz(Y,c): Y=Y[c].dropna(); return dict(R=round(float(Y.mean()),3),kazan=round(float((Y>0).mean()),3),n=int(len(Y))) if len(Y) else None

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index[::3])
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_stop.csv.gz'),index=False)
    X['on']=X.gun.str[:3]+'0lar'; X['yari']=np.where(X.gun<'2008-01-01','1990-2007','2008-2026')
    r=X.groupby('gun').hacim.rank(ascending=False,method='first'); T3=X[(r<=3)&(X.groupby('gun').t.transform('size')>=5)]
    S=dict(tarih=str(dt.date.today()),n=int(len(X)),n_en3=int(len(T3)))
    for n in (10,40):
        S[str(n)]={m:dict(hepsi=oz(X,f'{m}_{n}'),**{on:oz(X[X.on==on],f'{m}_{n}')['R'] for on in sorted(X.on.unique())},
                         **{yr:oz(X[X.yari==yr],f'{m}_{n}')['R'] for yr in ('1990-2007','2008-2026')},
                         en3=oz(T3,f'{m}_{n}'),**{'en3_'+yr:oz(T3[T3.yari==yr],f'{m}_{n}')['R'] for yr in ('1990-2007','2008-2026')}) for m in MOD}
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_stop.json'),'w'),ensure_ascii=False,indent=1,default=str)
    for n in ('10','40'):
        for m,v in S[n].items(): print(n,m,v['hepsi'],{k:v[k] for k in v if k not in ('hepsi','en3')},v['en3'])
