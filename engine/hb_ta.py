"""El kitabı (Technical Analysis Handbook) kuralları: trend yapısı (YT/YD), trend çizgisi + doğrulama, kanal, rol değişimi,
yatay destek/direnç, hacim-trend tablosu, SMA kesişimleri, RSI 30/70 + formasyon, ADX/±DI, teyitli mum formasyonları.
Çıktı: metinler + net grafik çizimleri (çizgiler, temas noktası halkaları, etiketler)."""
import re, numpy as np, pandas as pd
UPC='#2962FF'; DNC='#E53935'; SUPC='#16A34A'; RESC='#DC2626'; CNDC='#F59E0B'

def _atr(df,n=14):
    h,l,c=df.High,df.Low,df.Close; tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/n,adjust=False).mean()
def _rsi(c,n=14):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False).mean()
    return 100-100/(1+u/v.replace(0,np.nan))
def adx(df,n=14):
    h,l,c=df.High,df.Low,df.Close; up=h.diff(); dn=-l.diff()
    pdm=pd.Series(np.where((up>dn)&(up>0),up,0.0),index=df.index); mdm=pd.Series(np.where((dn>up)&(dn>0),dn,0.0),index=df.index)
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1).ewm(alpha=1/n,adjust=False).mean()
    pdi=100*pdm.ewm(alpha=1/n,adjust=False).mean()/tr; mdi=100*mdm.ewm(alpha=1/n,adjust=False).mean()/tr
    dx=100*(pdi-mdi).abs()/(pdi+mdi).replace(0,np.nan); return dx.ewm(alpha=1/n,adjust=False).mean(),pdi,mdi

def pivots(df,k):
    H,L=df.High.values,df.Low.values; n=len(df); ph=[]; pl=[]
    for i in range(k,n-k):
        if H[i]==H[i-k:i+k+1].max(): ph.append(i)
        if L[i]==L[i-k:i+k+1].min(): pl.append(i)
    return ph,pl

def trendline(df,P,kind,atr,look):
    n=len(df); C=df.Close.values; Y=(df.Low if kind=='up' else df.High).values; s0=n-look
    P=[i for i in P if i>=s0]; best=None
    for ai in range(len(P)):
        for bi in range(ai+1,len(P)):
            a,b=P[ai],P[bi]
            if b-a<4: continue
            m=(Y[b]-Y[a])/(b-a)
            if (kind=='up' and m<=0) or (kind=='dn' and m>=0): continue
            ln=Y[a]+m*(np.arange(a,n)-a); tol=0.3*atr
            seg=C[a:n]; viol=(seg<ln-tol) if kind=='up' else (seg>ln+tol)
            # son 8 mumdan önce ihlal yoksa çizgi geçerli (son mumlarda kırılım olabilir)
            if viol[:max(0,len(viol)-8)].any(): continue
            now=ln[-1]
            if abs(now-C[-1])>4*atr: continue
            tch=[i for i in P if i>=a and abs(Y[i]-(Y[a]+m*(i-a)))<=0.5*atr]
            brk=bool(viol[-8:].any() and ((C[-1]<now-0.5*atr) if kind=='up' else (C[-1]>now+0.5*atr)))
            sc=len(tch)*10+b/n*8+(b-a)/look*4-(6 if brk else 0)
            if best is None or sc>best['sc']: best=dict(a=a,b=b,m=m,y0=Y[a],now=float(now),touch=tch,broken=brk,sc=sc,kind=kind)
    return best

def channel(df,tl,atr):
    if not tl: return None
    n=len(df); a=tl['a']; xs=np.arange(a,n); ln=tl['y0']+tl['m']*(xs-a)
    if tl['kind']=='up': off=float((df.High.values[a:]-ln).max())
    else: off=float((df.Low.values[a:]-ln).min())
    Y=(df.High if tl['kind']=='up' else df.Low).values
    tch=[i for i in range(a,n) if abs(Y[i]-(tl['y0']+tl['m']*(i-a)+off))<=0.35*atr]
    t2=[];
    for i in tch:                       # bitişik mumları tek temas say
        if not t2 or i-t2[-1]>3: t2.append(i)
    if len(t2)<2 or abs(off)>8*atr: return None
    return dict(off=off,touch=t2)

def hlevels(df,PH,PL,atr,look=250):
    n=len(df); s0=max(0,n-look); pts=[(i,df.High.values[i],'h') for i in PH if i>=s0]+[(i,df.Low.values[i],'l') for i in PL if i>=s0]
    pts.sort(key=lambda x:x[1]); cl=[]
    for p in pts:
        if cl and abs(p[1]-np.mean([q[1] for q in cl[-1]]))<=0.8*atr: cl[-1].append(p)
        else: cl.append([p])
    lv=[]
    for g in cl:
        if len(g)<2: continue
        y=float(np.mean([q[1] for q in g])); kinds={q[2] for q in g}
        lv.append(dict(y=y,n=len(g),first=min(q[0] for q in g),last=max(q[0] for q in g),flip=len(kinds)==2))
    c=df.Close.values[-1]
    sup=sorted([x for x in lv if x['y']<c],key=lambda x:-x['y'])[:2]; res=sorted([x for x in lv if x['y']>c],key=lambda x:x['y'])[:2]
    return sup,res

def structure(df,PH,PL):
    H,L=df.High.values,df.Low.values
    if len(PH)<2 or len(PL)<2: return None,[]
    h1,h2=PH[-2],PH[-1]; l1,l2=PL[-2],PL[-1]
    hh=H[h2]>H[h1]; hl=L[l2]>L[l1]
    lab=[(h2,'YT' if hh else 'AT',True),(l2,'YD' if hl else 'AD',False)]
    st='up' if hh and hl else 'dn' if (not hh and not hl) else 'mix'
    return st,lab

def candles_hb(df,trend_n=8):
    o,h,l,c=df.Open.values,df.High.values,df.Low.values,df.Close.values; n=len(df); out=[]
    for i in range(max(trend_n+1,n-7),n):
        body=abs(c[i]-o[i]); rng=h[i]-l[i]+1e-12; lw=min(o[i],c[i])-l[i]; uw=h[i]-max(o[i],c[i])
        dnt=c[i-1]<c[i-1-trend_n]; upt=c[i-1]>c[i-1-trend_n]; pb=abs(c[i-1]-o[i-1]); mid=(o[i-1]+c[i-1])/2
        name=None; bull=None; hi=h[i]; lo=l[i]
        if c[i]>o[i] and c[i-1]<o[i-1] and o[i]<=c[i-1] and c[i]>=o[i-1] and body>pb and dnt: name,bull='Yutan boğa',True
        elif c[i]<o[i] and c[i-1]>o[i-1] and o[i]>=c[i-1] and c[i]<=o[i-1] and body>pb and upt: name,bull='Yutan ayı',False
        elif c[i-1]<o[i-1] and c[i]>o[i] and o[i]<c[i-1] and mid<c[i]<o[i-1] and dnt: name,bull='Delen formasyon',True
        elif c[i-1]>o[i-1] and c[i]<o[i] and o[i]>c[i-1] and o[i-1]<c[i]<mid and upt: name,bull='Kara bulut örtüsü',False
        elif body>0.03*rng and lw>=2*body and uw<=0.3*body+0.05*rng:
            if dnt: name,bull='Çekiç',True
            elif upt: name,bull='Asılı adam',False
        elif body>0.03*rng and uw>=2*body and lw<=0.3*body+0.05*rng:
            if dnt: name,bull='Ters çekiç',True
            elif upt: name,bull='Kayan yıldız',False
        elif body<=0.07*rng and (dnt or upt): name,bull='Doji',None
        if not name: continue
        if name in ('Yutan boğa','Yutan ayı','Delen formasyon','Kara bulut örtüsü'): hi=max(h[i],h[i-1]); lo=min(l[i],l[i-1])
        conf=None; status='teyit bekliyor'
        for j in range(i+1,min(n,i+4)):
            if bull and c[j]>hi: conf=j; break
            if bull is False and c[j]<lo: conf=j; break
        if conf is not None: status='teyitli'
        elif n-1-i>=3: status='teyitsiz'
        if bull is None: status='uyarı'
        out.append(dict(i=i,name=name,bull=bull,status=status,conf=conf,hi=float(hi),lo=float(lo)))
    return [x for x in out if x['status']!='teyitsiz']

def analyze(df,tfmt,label='günlük',k=None,look=None):
    """df: OHLCV (en az ~120 mum). tfmt: indeks -> grafik zaman damgası."""
    df=df.dropna(subset=['Close']).copy()
    n=len(df)
    if n<80: return None
    k=k or (5 if label in ('günlük','haftalık') else 4); look=look or min(150,n-5)
    atr=float(_atr(df).iloc[-1]); C=df.Close; c=float(C.iloc[-1]); d=lambda i:tfmt(df.index[i])
    PH,PL=pivots(df,k); T=[]; lines=[]; mk=[]; levels=[]
    # 1) trend yapısı
    st,lab=structure(df,PH,PL)
    if st=='up': T.append('Trend yapısı: yükselen tepe + yükselen dip (YT/YD) → yükseliş trendi sürüyor.')
    elif st=='dn': T.append('Trend yapısı: alçalan tepe + alçalan dip (AT/AD) → düşüş trendi sürüyor.')
    elif st=='mix': T.append('Trend yapısı karışık (YT/YD dizisi bozuldu): trend dönüşü ya da yatay seyir olabilir.')
    for i,t,top in []: mk.append(dict(time=d(i),position='aboveBar' if top else 'belowBar',shape='circle',color='#8E8E93',text=t,size=0.6))
    rng20=(df.High.iloc[-20:].max()-df.Low.iloc[-20:].min())/atr
    if rng20<4.5: T.append(f'Son 20 mumda dar bant konsolidasyon ({rng20:.1f} ATR): hacimli kırılım yön belirler.'.replace('.',',',1))
    # 2) trend çizgileri + kanal
    up=trendline(df,PL,'up',atr,look); dn=trendline(df,PH,'dn',atr,look)
    main=max([x for x in (up,dn) if x and not x['broken']],key=lambda x:x['b'],default=None)
    for tl in [x for x in (up,dn) if x]:
        U=tl['kind']=='up'; col=UPC if U else DNC; a=tl['a']
        lines.append(dict(p1=(d(a),float(tl['y0'])),p2=(d(n-1),tl['now']),color=col,width=2.5))
        nt=len(tl['touch'])
        for j,i in enumerate(tl['touch']):
            y=float((df.Low if U else df.High).values[i])
            mk.append(dict(time=d(i),position='atPriceMiddle',price=y,shape='circle',color=col,text='Doğrulama' if j==2 else '',size=0.9))
        nm='Yükselen trend çizgisi' if U else 'Alçalan trend çizgisi'
        if tl['broken']:
            T.append(f"{nm} kırıldı ({tl['now']:.2f}): rol değişimi — eski {'destek artık direnç' if U else 'direnç artık destek'}. Trend dönebilir, yavaşlayabilir ya da yatay gidebilir.")
        else:
            dist=(c/tl['now']-1)*100
            v='doğrulanmış' if nt>=3 else 'doğrulama için 3. temas bekleniyor'
            if U: T.append(f"{nm} {tl['now']:.2f} ({nt} temas, {v}). Çizgiye geri çekilme alım fırsatı; stop çizginin biraz altı. Fiyat çizginin %{dist:.1f} üstünde.")
            else: T.append(f"{nm} {tl['now']:.2f} ({nt} temas, {v}). Çizgiye tepki yükselişi açığa satış fırsatı; stop çizginin biraz üstü. Fiyat çizginin %{abs(dist):.1f} altında.")
            if U and abs(c-tl['now'])<=0.8*atr:
                mk.append(dict(time=d(n-1),position='belowBar',shape='arrowUp',color=col,text='Alım fırsatı'))
                levels.append(dict(price=float(tl['now']-0.5*atr),color=RESC,title='Stop (çizgi altı)'))
            if not U and abs(c-tl['now'])<=0.8*atr:
                mk.append(dict(time=d(n-1),position='aboveBar',shape='arrowDown',color=col,text='Satış fırsatı'))
        ch=channel(df,tl,atr) if tl is main else None
        if ch and not tl['broken']:
            lines.append(dict(p1=(d(a),float(tl['y0']+ch['off'])),p2=(d(n-1),float(tl['now']+ch['off'])),color=col,width=1.6,dashed=True))
            T.append(f"Kanal: {'yükselen' if U else 'alçalan'} paralel kanal, karşı sınır {tl['now']+ch['off']:.2f}. Kanal sınırları küçük stoplu dönüş işlemleri için uygun; kanal dışına çıkış trendi bozar.")
    # 3) yatay destek / direnç ve rol değişimi
    sup,res=hlevels(df,PH,PL,atr)
    for x,isS in [(x,True) for x in sup[:1]]+[(x,False) for x in res[:1]]:
        lines.append(dict(p1=(d(x['first']),x['y']),p2=(d(n-1),x['y']),color=SUPC if isS else RESC,width=1.8))
        T.append(f"{'Destek' if isS else 'Direnç'} {x['y']:.2f} ({x['n']} temas)"+(f" — rol değişimi: eski {'direnç artık destek' if isS else 'destek artık direnç'}." if x['flip'] else '.'))
    # 4) hacim – trend tablosu
    if 'Volume' in df and df.Volume.iloc[-60:].sum()>0 and n>=61:
        ch10=C.iloc[-1]/C.iloc[-11]-1; vr=df.Volume.iloc[-10:].mean()/max(1,df.Volume.iloc[-60:-10].mean())
        hi=vr>=1.15; lo=vr<=0.85
        if ch10>0: T.append('Hacim: yükselişte hacim yüksek → yükseliş daha uzun sürebilir.' if hi else 'Hacim: yükselişte hacim düşük → katılım zayıf, geri çekilme olası.' if lo else 'Hacim: yükselişte hacim ortalama.')
        else: T.append('Hacim: düşüşte hacim yüksek → düşüş daha uzun sürebilir.' if hi else 'Hacim: düşüşte hacim düşük → düşüşe inanç zayıf, dönüş olabilir.' if lo else 'Hacim: düşüşte hacim ortalama.')
    # 5) hareketli ortalamalar
    s20,s50=C.rolling(20).mean(),C.rolling(50).mean()
    x=(s20>s50).astype(int).diff().iloc[-10:]
    if (x>0).any(): T.append('SMA20, SMA50’yi aşağıdan kesti (boğa kesişimi) → kısa-orta vade olumlu.')
    elif (x<0).any(): T.append('SMA20, SMA50’yi yukarıdan kesti (ayı kesişimi) → kısa-orta vade olumsuz.')
    sl=s50.iloc[-1]/s50.iloc[-11]-1
    T.append(f"SMA50 eğimi {'pozitif' if sl>0 else 'negatif'} → orta vade trend {'yukarı' if sl>0 else 'aşağı'}; fiyat SMA50’nin {'üstünde' if c>s50.iloc[-1] else 'altında'}.")
    # 6) ADX / ±DI
    A,P,M=adx(df); a_=float(A.iloc[-1]); p_=float(P.iloc[-1]); m_=float(M.iloc[-1])
    dc=((P>M).astype(int).diff().iloc[-5:])
    T.append(f"ADX {a_:.0f}: {'trend güçlü' if a_>=25 else 'trend zayıf / yatay piyasa' if a_<20 else 'trend oluşuyor'}; +DI {p_:.0f} / −DI {m_:.0f}"+(' · +DI, −DI’yi yukarı kesti (yükseliş sinyali)' if (dc>0).any() else ' · −DI, +DI’yi yukarı kesti (düşüş sinyali)' if (dc<0).any() else '')+'.')
    # 7) mum formasyonları (teyitli) + RSI 30/70
    R=_rsi(C); cd=candles_hb(df)
    # sade grafik: mum formasyonu adları (kayan yıldız, asılı adam vb.) grafiğe ve metne yazılmaz; yalnızca trend, formasyon, destek–direnç
    for x_ in []:
        i=x_['i']; b=x_['bull']
        mk.append(dict(time=d(i),position='belowBar' if b else 'aboveBar',shape='arrowUp' if b else 'arrowDown' if b is False else 'circle',color=CNDC if b is None else (SUPC if b else RESC),text=x_['name']+('' if b is None else ' ✓' if x_['status']=='teyitli' else ' ?')))
        if b is None: T.append(f"{x_['name']} ({str(df.index[i])[:10]}): kararsızlık, trend sonuna yaklaşıyor olabilir — dikkat.")
        elif b: T.append(f"{x_['name']} ({str(df.index[i])[:10]}) {x_['status']}: giriş {x_['hi']:.2f} üstü, stop {x_['lo']:.2f} altı.")
        else: T.append(f"{x_['name']} ({str(df.index[i])[:10]}) {x_['status']}: açığa satış {x_['lo']:.2f} altı, stop {x_['hi']:.2f} üstü.")
    r_=R.iloc[-6:]
    if (r_.shift(1)<30).any() and r_.iloc[-1]>30 and any(x_['bull'] for x_ in cd): T.append('RSI 30’u aşağıdan yukarı kesti + boğa formasyonu → stoplu alım fırsatı.')
    if (r_.shift(1)>70).any() and r_.iloc[-1]<70 and any(x_['bull'] is False for x_ in cd): T.append('RSI 70’i yukarıdan aşağı kesti + ayı formasyonu → stoplu açığa satış fırsatı.')
    score=(10 if st=='up' else -10 if st=='dn' else 0)+(5 if up and not up['broken'] else 0)-(5 if dn and not dn['broken'] else 0)+(5 if a_>=25 and p_>m_ else -5 if a_>=25 and m_>p_ else 0)
    info=dict(adx=round(a_,1),pdi=round(p_,1),mdi=round(m_,1),struct=st,
              tl_up=dict(now=up['now'],touch=len(up['touch']),broken=up['broken']) if up else None,
              tl_dn=dict(now=dn['now'],touch=len(dn['touch']),broken=dn['broken']) if dn else None,
              candles=[dict(name=x_['name'],bull=x_['bull'],status=x_['status']) for x_ in cd[-3:]],score=score)
    mk.sort(key=lambda m:m['time']); T=[re.sub(r'(\d)\.(\d)',r'\1,\2',x) for x in T]
    return dict(texts=T,lines=lines,markers=mk,levels=levels,info=info)
