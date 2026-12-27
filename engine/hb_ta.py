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

def _pv2(df,ks):
    """Birden çok ölçekte pivotlar: {indeks: en büyük ölçek}."""
    H,L=df.High.values,df.Low.values; n=len(df); ph={}; pl={}
    for k in ks:
        for i in range(k,n-k):
            if H[i]==H[i-k:i+k+1].max(): ph[i]=k
            if L[i]==L[i-k:i+k+1].min(): pl[i]=k
    return ph,pl

def hlevels2(df,atr,look=None,ks=(5,10)):
    """Yatay destek / direnç (2. sürüm): seviyeler mumların gerçekten tepki verdiği fiyatlara oturtulur ve puanlanır.
    - Pivotlar iki ölçekte (5 ve 10 mum) ve tüm pencerede aranır; 0,6 ATR içindeki pivotlar aynı bölge sayılır.
    - Seviye fiyatı: bölgedeki pivot fiyatlarından, 0,3 ATR içinde en çok teması olan fiyat.
    - Puan: her temas için yakınlık (yeni temas daha değerli) × tepkinin büyüklüğü (sonraki 10 mumda kaç ATR uzaklaştı, en çok 3)
      × büyük pivot ise 1,3; hem tepe hem dip olarak çalışmışsa (rol değişimi) ×1,4; kapanışların seviyeyi sık sık delmesi cezalandırılır.
    - En az 2 temas (aralarında en az 5 mum). Fiyatın altında ve üstünde en güçlü iki seviye döner (yakından uzağa)."""
    n=len(df); look=look or n; s0=max(0,n-look); H,L,C=df.High.values,df.Low.values,df.Close.values
    ph,pl=_pv2(df,ks); pts=[(i,float(H[i]),'h',k) for i,k in ph.items() if i>=s0]+[(i,float(L[i]),'l',k) for i,k in pl.items() if i>=s0]
    if not pts: return [],[]
    pts.sort(key=lambda x:x[1]); cl=[[pts[0]]]
    for q in pts[1:]:
        if q[1]-cl[-1][0][1]<=0.9*atr and q[1]-cl[-1][-1][1]<=0.6*atr: cl[-1].append(q)
        else: cl.append([q])
    c=float(C[-1]); out=[]
    for g in cl:
        best=None
        for q in g:
            tc=[x for x in g if abs(x[1]-q[1])<=0.3*atr]
            if best is None or len(tc)>len(best[1]): best=(q[1],tc)
        y=float(np.median([x[1] for x in best[1]])); tch=sorted([x for x in g if abs(x[1]-y)<=0.45*atr],key=lambda x:x[0]); t2=[]
        for x in tch:
            if not t2 or x[0]-t2[-1][0]>=5: t2.append(x)
        if len(t2)<2: continue
        sc=0.0
        for i,py,kd,k in t2:
            j=min(n-1,i+10); seg=(py-L[i:j+1].min()) if kd=='h' else (H[i:j+1].max()-py)
            sc+=(0.5+0.5*(i-s0)/max(1,n-1-s0))*min(3.0,max(0.3,seg/atr))*(1.3 if k>=max(ks) else 1.0)
        kinds={x[2] for x in t2}; flip=len(kinds)==2
        if flip: sc*=1.4
        cr=int((np.diff(np.sign(C[s0:]-y))!=0).sum())
        if cr>2*len(t2)+2: sc*=0.6
        out.append(dict(y=y,n=len(t2),first=t2[0][0],last=t2[-1][0],flip=flip,sc=sc,idx=[x[0] for x in t2]))
    def sec(L_,asc):
        L_=sorted(L_,key=lambda x:-x['sc'])[:2]
        if len(L_)==2 and abs(L_[0]['y']-L_[1]['y'])<1.2*atr: L_=L_[:1]
        return sorted(L_,key=lambda x:x['y'] if asc else -x['y'])
    return sec([x for x in out if x['y']<c and c-x['y']<=15*atr],False),sec([x for x in out if x['y']>c and x['y']-c<=15*atr],True)

def trendline2(df,kind,atr,look=None,ks=(5,10)):
    """Trend çizgisi (2. sürüm): tüm pencereden, uzun ve çok temaslı çizgiyi seçer.
    - Aday çapalar iki ölçekli pivotlardır; çizgi pencerenin en az %20'sini (ve 20 mumu) kapsamalıdır.
    - Geçerlilik: son 8 mum hariç, çizgiyi 0,5 ATR'den fazla aşan kapanış en çok 2 olabilir (fitil delmesi serbest).
    - Temas: çizgiye 0,4 ATR içinde gelen pivotlar (aralarında en az 5 mum).
    - Puan: temas sayısı ×10 (+8, üç ve üstü temasta) + kapsadığı süre ×24 + son temasın yakınlığı ×6 + büyük pivot çapası ×3 − kırıldıysa 6."""
    n=len(df); look=look or n; s0=max(0,n-look); C=df.Close.values; Y=(df.Low if kind=='up' else df.High).values
    ph,pl=_pv2(df,ks); PV=pl if kind=='up' else ph; P=sorted(i for i in PV if i>=s0); best=None; W=max(1,n-1-s0); xs_all=np.arange(n)
    for ai in range(len(P)):
        a=P[ai]
        if (n-1-a)<max(20,0.2*W): break
        for bi in range(ai+1,len(P)):
            b=P[bi]
            if b-a<8: continue
            m=(Y[b]-Y[a])/(b-a)
            if (kind=='up' and m<=0) or (kind=='dn' and m>=0): continue
            ln=Y[a]+m*(xs_all[a:]-a); seg=C[a:]; viol=(seg<ln-0.5*atr) if kind=='up' else (seg>ln+0.5*atr)
            if viol[:max(0,len(viol)-8)].sum()>2: continue
            ic=(C[a+1:b]<ln[1:b-a]-0.1*atr) if kind=='up' else (C[a+1:b]>ln[1:b-a]+0.1*atr)   # iki çapa arasında hiçbir kapanış çizginin öbür yanında olmasın (çizgi mumları kesmesin; 18 Ara)
            if ic.any(): continue
            now=float(ln[-1])
            if abs(now-C[-1])>6*atr: continue
            tch=[]
            for i in P:
                if i<a: continue
                if abs(Y[i]-(Y[a]+m*(i-a)))<=0.4*atr and (not tch or i-tch[-1]>=5): tch.append(i)
            if len(tch)<2: continue
            brk=bool(viol[-8:].any() and ((C[-1]<now-0.5*atr) if kind=='up' else (C[-1]>now+0.5*atr)))
            sc=len(tch)*10+(8 if len(tch)>=3 else 0)+24*(n-1-a)/W+6*(tch[-1]-s0)/W+(3 if PV[a]>=max(ks) else 0)-(6 if brk else 0)
            if best is None or sc>best['sc']: best=dict(a=a,b=b,m=m,y0=float(Y[a]),now=now,touch=tch,broken=brk,sc=sc,kind=kind)
    return best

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
    up=trendline2(df,'up',atr); dn=trendline2(df,'dn',atr)   # tüm pencereden, uzun ve çok temaslı çizgi
    main=max([x for x in (up,dn) if x and not x['broken']],key=lambda x:x['b'],default=None)
    for tl in [x for x in (up,dn) if x]:
        U=tl['kind']=='up'; col=UPC if U else DNC; a=tl['a']
        lines.append(dict(p1=(d(a),float(tl['y0'])),p2=(d(n-1),tl['now']),color=col,width=2.5))
        nt=len(tl['touch'])
        for j,i in enumerate(tl['touch']):
            y=float((df.Low if U else df.High).values[i])
            mk.append(dict(time=d(i),position='atPriceMiddle',price=y,shape='circle',color=col,text='',size=0.9))
        nm='Yükselen trend çizgisi' if U else 'Alçalan trend çizgisi'
        if tl['broken']:
            T.append(f"{nm} kırıldı ({tl['now']:.2f}): rol değişimi — eski {'destek artık direnç' if U else 'direnç artık destek'}. Trend dönebilir, yavaşlayabilir ya da yatay gidebilir.")
        else:
            dist=(c/tl['now']-1)*100
            v='doğrulanmış' if nt>=3 else 'doğrulama için 3. temas bekleniyor'
            if U and dist<0: T.append(f"{nm} {tl['now']:.2f} ({nt} temas, {v}). Fiyat çizginin %{abs(dist):.1f} altında kapandı: çizgi aşağı kırılıyor (teyit için kapanışların altında kalması gerekir).")
            elif U: T.append(f"{nm} {tl['now']:.2f} ({nt} temas, {v}). Fiyat çizginin %{dist:.1f} üstünde. El kitabına göre çizgiye geri çekilme alım yeri sayılır; bizim sınamamızda (124 hisse, 2016-2026, 10 gün) bu temasın üstünlüğü çıkmadı.")
            elif dist>0: T.append(f"{nm} {tl['now']:.2f} ({nt} temas, {v}). Fiyat çizginin %{dist:.1f} üstünde kapandı: çizgi yukarı kırılıyor (teyit için kapanışların üstünde kalması gerekir).")   # Motor-ABD 17 Ara: fiyat çizginin üstündeyken "açığa satış fırsatı" demesin (IRDM çelişkisi)
            else: T.append(f"{nm} {tl['now']:.2f} ({nt} temas, {v}). Çizgi direnç; fiyat altında kaldıkça alım yok. Fiyat çizginin %{abs(dist):.1f} altında.")
            if U and c>=tl['now'] and abs(c-tl['now'])<=0.8*atr:   # ok metinle aynı tarafta (17/18 Ara çelişki düzeltmesi)
                mk.append(dict(time=d(n-1),position='belowBar',shape='arrowUp',color=col,text=''))   # 26 Ara: yalnız ok (son mumdaki yazı sağ kenarda kesiliyordu); 25 Ara: 'Alım fırsatı' yazısı kaldırıldı (18 Ara sınaması: avantaj yok)
                # 25 Ara: 'Stop (çizgi altı)' seviyesi kaldırıldı (app.js zaten hiç göstermiyordu; yeni adla Detaylı'da görünmeye başlayacaktı)
            # 19 Ara (erdem): 'Satış fırsatı' oku kaldırıldı (sınamada avantaj yok, açığa satış yok)
        ch=channel(df,tl,atr) if tl is main else None
        if ch and not tl['broken']:
            lines.append(dict(p1=(d(a),float(tl['y0']+ch['off'])),p2=(d(n-1),float(tl['now']+ch['off'])),color=col,width=1.6,dashed=True))
            T.append(f"Kanal: {'yükselen' if U else 'alçalan'} paralel kanal, karşı sınır {tl['now']+ch['off']:.2f}. Kanal sınırları küçük stoplu dönüş işlemleri için uygun; kanal dışına çıkış trendi bozar.")
    # 3) yatay destek / direnç ve rol değişimi
    sup,res=hlevels2(df,atr)   # mumların tepki verdiği fiyata oturtulmuş, puanlanmış seviyeler
    for x,isS in [(x,True) for x in sup[:2]]+[(x,False) for x in res[:2]]:
        lines.append(dict(p1=(d(x['first']),x['y']),p2=(d(n-1),x['y']),color=SUPC if isS else RESC,width=1.8))
        for i in x['idx']: mk.append(dict(time=d(i),position='atPriceMiddle',price=x['y'],shape='circle',color=SUPC if isS else RESC,text='',size=0.7))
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
        else: T.append(f"{x_['name']} ({str(df.index[i])[:10]}) {x_['status']}: {x_['lo']:.2f} altına inerse düşüş sürebilir; alım yok.")
    r_=R.iloc[-6:]
    if (r_.shift(1)<30).any() and r_.iloc[-1]>30 and any(x_['bull'] for x_ in cd): T.append('RSI 30’u aşağıdan yukarı kesti + teyitli boğa mum formasyonu (el kitabı kuralı; mum formasyonlarında sınamamızda üstünlük çıkmadı).')
    if (r_.shift(1)>70).any() and r_.iloc[-1]<70 and any(x_['bull'] is False for x_ in cd): T.append('RSI 70’i yukarıdan aşağı kesti + teyitli ayı mum formasyonu (el kitabı kuralı; mum formasyonlarında sınamamızda üstünlük çıkmadı).')
    score=(10 if st=='up' else -10 if st=='dn' else 0)+(5 if up and not up['broken'] else 0)-(5 if dn and not dn['broken'] else 0)+(5 if a_>=25 and p_>m_ else -5 if a_>=25 and m_>p_ else 0)
    info=dict(adx=round(a_,1),pdi=round(p_,1),mdi=round(m_,1),struct=st,
              tl_up=dict(now=up['now'],touch=len(up['touch']),broken=up['broken']) if up else None,
              tl_dn=dict(now=dn['now'],touch=len(dn['touch']),broken=dn['broken']) if dn else None,
              candles=[dict(name=x_['name'],bull=x_['bull'],status=x_['status']) for x_ in cd[-3:]],score=score)
    mk.sort(key=lambda m:m['time']); T=[re.sub(r'(\d)\.(\d)',r'\1,\2',x) for x in T]
    return dict(texts=T,lines=lines,markers=mk,levels=levels,info=info)

def uzun(full,v,tfmt,label='günlük',pencere=250):
    """Analizi grafikte gösterilenden daha uzun geçmişle (en çok `pencere` mum) yapar; çizgiler grafiğin başladığı muma kırpılır.
    Böylece trend çizgisi ve seviyeler uzun dönemden bulunur ama grafikteki mumlara oturur."""
    full=full.dropna(subset=['Close'])
    if len(full)<=len(v)+5 or not len(v): return analyze(v,tfmt,label)
    big=full.iloc[-pencere:]; r=analyze(big,tfmt,label)
    if not r: return analyze(v,tfmt,label)
    pos={tfmt(i):k for k,i in enumerate(big.index)}; k0=pos.get(tfmt(v.index[0]))
    if k0 is None: return analyze(v,tfmt,label)
    t0=tfmt(v.index[0]); L=[]
    for l in r['lines']:
        a=pos.get(l['p1'][0]); b=pos.get(l['p2'][0])
        if a is None or b is None or b<=k0: continue
        if a<k0:
            y=l['p1'][1]+(l['p2'][1]-l['p1'][1])*(k0-a)/(b-a); l=dict(l,p1=(t0,float(y)))
        L.append(l)
    r['lines']=L; r['markers']=[m for m in r['markers'] if pos.get(m['time'],-1)>=k0]
    return r
