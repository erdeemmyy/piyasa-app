"""TrendSpider tarzı ek grafik yöntemleri (Murphy kurallarıyla uyumlu):
 1) Çoklu zaman dilimi (MTF) uyumu: günlük / haftalık / aylık trend
 2) Otomatik çapalı VWAP: son ana dipten ve son ana tepeden (ZigZag pivotları)
 3) Hacim profili: son ~6 ayın en çok işlem gören fiyatı (POC) ve değer alanı (%70)
 4) Mum formasyonu tanıma (son 3 mum, destek/direnç bağlamında): yutan, çekiç, kayan yıldız, sabah/akşam yıldızı, doji
 5) Mevsimsellik: bu ay ve gelecek ay için son ~10 yılın kazanma oranı ve ortalama getirisi
 6) Yakınlık alarmı: fiyat kilit seviyeye %1,5 içinde"""
import numpy as np, pandas as pd
def mtf(df,r):
    c=df.Close; s50=c.rolling(50).mean()
    d_up=c.iloc[-1]>s50.iloc[-1] and s50.iloc[-1]>s50.iloc[-10]; d_dn=c.iloc[-1]<s50.iloc[-1] and s50.iloc[-1]<s50.iloc[-10]
    w={'↑':1,'↓':-1}.get(r.get('wtrend'),0)
    m=df.Close.resample('ME').last().dropna(); m10=m.rolling(10,min_periods=8).mean()
    mo=(1 if m.iloc[-1]>m10.iloc[-1] else -1) if len(m)>=8 and pd.notna(m10.iloc[-1]) else 0
    d=1 if d_up else -1 if d_dn else 0
    sc=d+w+mo; arrow=lambda v:'↑' if v>0 else '↓' if v<0 else '→'
    txt=f"G{arrow(d)} H{arrow(w)} A{arrow(mo)}"
    lab='3/3 yükseliş uyumu' if sc==3 else '3/3 düşüş uyumu' if sc==-3 else 'çoğunluk yükseliş' if sc>0 else 'çoğunluk düşüş' if sc<0 else 'karışık'
    return dict(d=d,w=w,m=mo,score=sc,txt=txt,lab=lab)
def avwap(df,i0):
    tp=(df.High+df.Low+df.Close)/3; v=df.Volume.replace(0,np.nan).fillna(1)
    seg=slice(i0,len(df)); cum=(tp.iloc[seg]*v.iloc[seg]).cumsum()/v.iloc[seg].cumsum()
    return cum
def anchors(df,piv):
    n=len(df); lows=[p for p in piv if p[1]=='L' and p[0]>=n-260]; highs=[p for p in piv if p[1]=='H' and p[0]>=n-260]
    lo=min(lows,key=lambda p:p[2]) if lows else None; hi=max(highs,key=lambda p:p[2]) if highs else None
    # son ana dip/tepe: en düşük/yüksek pivot sonrası oluşan son pivot daha yeniyse onu da kullan
    return lo,hi
def vprofile(df,bars=126,bins=40):
    d=df.iloc[-bars:]; tp=(d.High+d.Low+d.Close)/3
    h,e=np.histogram(tp,bins=bins,weights=d.Volume)
    if h.sum()<=0: return None
    i=int(np.argmax(h)); poc=(e[i]+e[i+1])/2
    order=np.argsort(h)[::-1]; acc=0; sel=[]
    for k in order:
        sel.append(k); acc+=h[k]
        if acc>=0.7*h.sum(): break
    return dict(poc=float(poc),val=float(e[min(sel)]),vah=float(e[max(sel)+1]))
def candles(df,r):
    o,h,l,c=df.Open.values,df.High.values,df.Low.values,df.Close.values; n=len(df); atr=df.ATR.values[-1]; out=[]
    sup=[x for x,_ in r.get('buys',[])]; res=[x for x,_ in r.get('sells',[])]
    near=lambda y,L: any(abs(y/x-1)<=max(0.02,0.8*atr/y) for x in L)
    for i in range(max(2,n-3),n):
        body=abs(c[i]-o[i]); rng=h[i]-l[i]+1e-9; lw=min(o[i],c[i])-l[i]; uw=h[i]-max(o[i],c[i])
        pb=abs(c[i-1]-o[i-1])
        downtrend=c[i-1]<c[max(0,i-6)]; uptrend=c[i-1]>c[max(0,i-6)]
        if c[i]>o[i] and c[i-1]<o[i-1] and c[i]>=o[i-1] and o[i]<=c[i-1] and body>pb and downtrend: out.append((i,'Yutan boğa',True))
        elif c[i]<o[i] and c[i-1]>o[i-1] and o[i]>=c[i-1] and c[i]<=o[i-1] and body>pb and uptrend: out.append((i,'Yutan ayı',False))
        elif lw>=2*body and uw<=0.35*body+0.1*rng and downtrend and body>0.05*rng: out.append((i,'Çekiç',True))
        elif uw>=2*body and lw<=0.35*body+0.1*rng and uptrend and body>0.05*rng: out.append((i,'Kayan yıldız',False))
        elif i>=2 and c[i-2]<o[i-2] and abs(c[i-1]-o[i-1])<0.3*abs(c[i-2]-o[i-2]) and c[i]>o[i] and c[i]>(o[i-2]+c[i-2])/2 and downtrend: out.append((i,'Sabah yıldızı',True))
        elif i>=2 and c[i-2]>o[i-2] and abs(c[i-1]-o[i-1])<0.3*abs(c[i-2]-o[i-2]) and c[i]<o[i] and c[i]<(o[i-2]+c[i-2])/2 and uptrend: out.append((i,'Akşam yıldızı',False))
        elif body<=0.08*rng and rng>0.6*atr: out.append((i,'Doji',None))
    res_=[]
    for i,name,bull in out:
        ctx=('destekte' if bull and near(l[i],sup) else 'dirençte' if bull is False and near(h[i],res) else '')
        res_.append(dict(i=i,name=name,bull=bull,ctx=ctx,strong=bool(ctx)))
    return res_
def seasonality(mclose):
    """mclose: aylık kapanış serisi (uzun dönem)"""
    if mclose is None or len(mclose)<36: return None
    ret=mclose.pct_change().dropna()*100; df=pd.DataFrame({'r':ret,'m':ret.index.month})
    g=df.groupby('m').r.agg(['mean','count',lambda x:(x>0).mean()*100]); g.columns=['avg','n','win']
    return g
def features(df,r,piv=None):
    from wl_engine import zigzag
    if piv is None:
        atrp=df.ATR.iloc[-1]/df.Close.iloc[-1]; d=df.iloc[-300:]; piv=zigzag(d,max(0.05,2.2*atrp)); off=len(df)-len(d); piv=[(i+off,k,y) for i,k,y in piv]
    f=dict(mtf=mtf(df,r),vp=vprofile(df),candles=candles(df,r))
    lo,hi=anchors(df,piv); f['av']={}
    if lo: s=avwap(df,lo[0]); f['av']['low']=dict(i0=lo[0],last=float(s.iloc[-1]),series=s)
    if hi: s=avwap(df,hi[0]); f['av']['high']=dict(i0=hi[0],last=float(s.iloc[-1]),series=s)
    return f
def texts(f,price,seas=None,month=None,num=lambda v:f'{v:,.2f}'):
    L=[]; m=f['mtf']; L.append(f"Çoklu zaman dilimi: {m['txt']} → {m['lab']}.")
    av=f['av']; parts=[]
    if 'low' in av: parts.append(f"dipten {num(av['low']['last'])} ({'üstünde – alıcılar kontrolde' if price>av['low']['last'] else 'altında – dip alıcıları zararda'})")
    if 'high' in av: parts.append(f"tepeden {num(av['high']['last'])} ({'üstünde – satıcı baskısı kırıldı' if price>av['high']['last'] else 'altında – tepe alıcıları zararda, direnç'})")
    if parts: L.append('Çapalı VWAP: '+'; '.join(parts)+'.')
    if f['vp']:
        v=f['vp']; pos='POC üstünde' if price>v['poc'] else 'POC altında'
        L.append(f"Hacim profili (6 ay): POC {num(v['poc'])}, değer alanı {num(v['val'])}–{num(v['vah'])} → {pos}.")
    cs=[c for c in f['candles'] if c['bull'] is not None]
    if cs:
        c=cs[-1]; L.append(f"Mum formasyonu: {c['name']}"+(f" ({c['ctx']} – güçlü sinyal)" if c['ctx'] else ' (bağlam zayıf)')+'.')
    if seas is not None and month in seas.index:
        a=seas.loc[month]; nm=['','Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'][month]
        L.append(f"Mevsimsellik: {nm} ayı son {int(a.n)} yılda %{a.win:.0f} pozitif, ortalama getiri %"+f"{a.avg:+.1f}".replace('.',',')+'.')
    return L
