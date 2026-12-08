"""Kısa vadeli işlem kurulumları (Murphy: üst zaman dilimi yönü belirler, alt zaman dilimi zamanlar).
 Günlük trade: 1 saatlik mum, yön filtresi 4 saatlik
 Haftalık trade: 4 saatlik mum, yön filtresi günlük
 Aylık trade: günlük mum (+ 4 saatlik zamanlama), yön filtresi haftalık
Kurulumlar: kırılım (20 mum zirvesi/dibi + hacim), trende geri çekilme (EMA20/EMA50 + RSI + MACD dönüşü),
tetik bekleyen sıkışma (zirveye %1 yakın, daralan ATR), mum formasyonu teyidi. Hedefler: sonraki pivot direnci/desteği ve R katları."""
import numpy as np, pandas as pd
from wl_engine import zigzag
def to4h(d1h):
    if d1h.index.tz is not None and str(d1h.index.tz)=='America/New_York':
        d=d1h.copy(); hm=d.index.hour+d.index.minute/60
        key=pd.Series(np.where(hm<13.5,0,1),index=d.index); day=d.index.normalize()
        g=d.groupby([day,key.values])
        out=g.agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'})
        out.index=[grp.index[0] for _,grp in g]; out.index=pd.DatetimeIndex(out.index)
        return out.sort_index()
    return d1h.resample('4h').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna()
def ind(df):
    df=df.dropna(subset=['Close']).copy(); c=df.Close
    df['EMA20']=c.ewm(span=20,adjust=False).mean(); df['EMA50']=c.ewm(span=50,adjust=False).mean(); df['SMA200']=c.rolling(200,min_periods=100).mean()
    dl=c.diff(); up=dl.clip(lower=0).ewm(alpha=1/14,adjust=False).mean(); dn=(-dl.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean(); df['RSI']=100-100/(1+up/dn)
    m=c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean(); s=m.ewm(span=9,adjust=False).mean(); df['MACD']=m; df['SIG']=s; df['HIST']=m-s
    tr=pd.concat([df.High-df.Low,(df.High-c.shift()).abs(),(df.Low-c.shift()).abs()],axis=1).max(axis=1)
    df['ATR']=tr.ewm(alpha=1/14,adjust=False).mean(); df['VMA']=df.Volume.rolling(20).mean()
    return df
def trend(df):
    if len(df)<60: return 0
    c=df.Close.iloc[-1]; e20=df.EMA20.iloc[-1]; e50=df.EMA50.iloc[-1]; sl=df.EMA50.iloc[-1]-df.EMA50.iloc[-10]
    if c>e50 and e20>e50 and sl>0: return 1
    if c<e50 and e20<e50 and sl<0: return -1
    return 0
def _pivots(df):
    atrp=df.ATR.iloc[-1]/df.Close.iloc[-1]; d=df.iloc[-200:]; off=len(df)-len(d)
    return [(i+off,k,y) for i,k,y in zigzag(d,max(0.006,2.0*atrp))]
def _candle(df,bull):
    o,h,l,c=df.Open.values[-2:],df.High.values[-2:],df.Low.values[-2:],df.Close.values[-2:]
    b=abs(c[1]-o[1]); rng=h[1]-l[1]+1e-9
    if bull: return (c[1]>o[1] and c[0]<o[0] and c[1]>=o[0] and o[1]<=c[0]) or ((min(o[1],c[1])-l[1])>=2*b and b>0.05*rng)
    return (c[1]<o[1] and c[0]>o[0] and c[1]<=o[0] and o[1]>=c[0]) or ((h[1]-max(o[1],c[1]))>=2*b and b>0.05*rng)
def setup(df,htf,min_rr=1.5,label=''):
    """en iyi LONG ve SHORT kurulumu (veya None)"""
    if len(df)<80: return []
    piv=_pivots(df); n=len(df); C=df.Close.values; H=df.High.values; L=df.Low.values
    a=df.ATR.iloc[-1]; c=C[-1]; rsi=df.RSI.iloc[-1]; hist=df.HIST.values; tr=trend(df)
    vol_ok=df.Volume.iloc[-1]>1.3*df.VMA.iloc[-1] if df.VMA.iloc[-1]>0 else False
    hi20=H[-21:-1].max(); lo20=L[-21:-1].min()
    res=sorted([y for i,k,y in piv if k=='H' and y>c*1.003]); sup=sorted([y for i,k,y in piv if k=='L' and y<c*0.997],reverse=True)
    out=[]
    def mk(side,typ,entry,stop,why,pending=False):
        R=abs(entry-stop)
        if R<0.6*a: stop=entry-0.6*a if side=='LONG' else entry+0.6*a; R=abs(entry-stop)
        if side=='LONG':
            t1=next((y for y in res if y>entry+0.8*R),entry+1.5*R); t2=max(entry+2.5*R,next((y for y in res if y>t1*1.002),entry+2.5*R))
        else:
            t1=next((y for y in sup if y<entry-0.8*R),entry-1.5*R); t2=min(entry-2.5*R,next((y for y in sup if y<t1*0.998),entry-2.5*R))
        rr=abs(t2-entry)/R
        if rr<min_rr or (side=='SHORT' and t2<=0): return
        align=(1 if (side=='LONG' and htf>0) or (side=='SHORT' and htf<0) else 0.4 if htf==0 else 0)
        own=(1 if (side=='LONG' and tr>0) or (side=='SHORT' and tr<0) else 0.5 if tr==0 else 0)
        cnd=_candle(df,side=='LONG')
        rsi_ok=(40<=rsi<=68) if side=='LONG' else (32<=rsi<=60)
        score=30*align+20*own+20*min(rr/3,1)+10*(1 if vol_ok else 0)+10*(1 if rsi_ok else 0)+10*(1 if cnd else 0)
        if align==0: return   # üst zaman dilimine karşı işlem yok (Murphy)
        out.append(dict(side=side,type=typ,entry=float(entry),stop=float(stop),t1=float(t1),t2=float(t2),rr=float(rr),score=float(score),why=why+(' · mum teyidi' if cnd else '')+(' · hacimli' if vol_ok else ''),pending=pending,atr=float(a),label=label))
    # 1) kırılım
    if c>hi20 and c>df.EMA20.iloc[-1]: mk('LONG','Kırılım',c,min(L[-3:].min(),df.EMA20.iloc[-1])-0.2*a,f'20 mum zirvesi ({hi20:,.2f}) kırıldı')
    if c<lo20 and c<df.EMA20.iloc[-1]: mk('SHORT','Kırılım',c,max(H[-3:].max(),df.EMA20.iloc[-1])+0.2*a,f'20 mum dibi ({lo20:,.2f}) kırıldı')
    # 2) trende geri çekilme
    e20,e50=df.EMA20.iloc[-1],df.EMA50.iloc[-1]
    if tr>0 and min(L[-3:])<=max(e20,e50)*1.004 and c>e20*0.998 and hist[-1]>hist[-2] and 38<=rsi<=62:
        mk('LONG','Geri çekilme',c,min(L[-6:].min(),e50)-0.3*a,'yükselen trendde EMA20/50 desteğine geri çekilme, MACD dönüyor')
    if tr<0 and max(H[-3:])>=min(e20,e50)*0.996 and c<e20*1.002 and hist[-1]<hist[-2] and 38<=rsi<=62:
        mk('SHORT','Tepki satışı',c,max(H[-6:].max(),e50)+0.3*a,'düşen trendde EMA20/50 direncine tepki, MACD aşağı dönüyor')
    # 3) tetik bekleyen sıkışma
    atr_fall=df.ATR.iloc[-1]<df.ATR.iloc[-10]
    if tr>0 and hi20*0.99<=c<hi20 and atr_fall: mk('LONG','Tetik bekliyor',hi20*1.002,L[-8:].min()-0.2*a,f'zirveye sıkışma: {hi20*1.002:,.2f} üstü mum kapanışında al',pending=True)
    if tr<0 and lo20<c<=lo20*1.01 and atr_fall: mk('SHORT','Tetik bekliyor',lo20*0.998,H[-8:].max()+0.2*a,f'dibe sıkışma: {lo20*0.998:,.2f} altı mum kapanışında short',pending=True)
    best={}
    for s in out:
        if s['side'] not in best or s['score']>best[s['side']]['score']: best[s['side']]=s
    return list(best.values())
