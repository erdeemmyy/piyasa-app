"""Formasyon tespiti ve çizimi – 'Formasyon Çizimi: Eğitim ve Algoritmik Parametreler' dokümanına göre.
Tek pivot listesi (fraktal N=5 ve N=13), yüzde/ATR toleransları, durum (oluşuyor / teyitli / başarısız),
kapanış + tampon ile kırılım, hacim teyidi (≥1,5×SMA20), Bulkowski hedef oranları (aralık olarak)."""
import numpy as np, pandas as pd
P=dict(N1=5,N2=13,hs_tol=0.015,neck_tol=0.03,dt_tol=0.03,dt_min=22,dt_depth=0.10,rect_tol=0.0075*2,
       touch=0.25,flat=0.10,min_len=15,buf_atr=0.5,buf_pct=0.01,vol_mult=1.5,fail_closes=2,track=40,
       hmax=0.45,tmin=0.4,tmax=2.0,conv_len=90,recent=60,minbars=80)
# Zaman dilimine göre ayar: haftalık / aylık mumlarda salınımlar yüzde olarak daha büyük, formasyonlar mum sayısı olarak daha kısadır.
# Günlük için yazılmış toleranslar (omuz farkı %1,5, ikili tepe en az 22 mum, yükseklik en çok fiyatın %45'i…) bu mumlarda neredeyse hiçbir şeyi kabul etmiyordu.
TFP=dict(
    w =dict(bayrak=dict(geri=40,direk=0.20,min_mum=5),N1=4,N2=9,hs_tol=0.03,neck_tol=0.05,dt_tol=0.04,dt_min=10,dt_depth=0.12,min_len=10,hmax=0.65,tmin=0.3,tmax=2.6,conv_len=70,recent=40,track=26,minbars=60),
    mo=dict(bayrak=dict(geri=14,direk=0.30,min_mum=4),N1=3,N2=6,hs_tol=0.05,neck_tol=0.08,dt_tol=0.06,dt_min=6,dt_depth=0.15,min_len=7,hmax=0.9,tmin=0.2,tmax=3.5,conv_len=48,recent=30,track=18,minbars=36))
P0=dict(P)
_TF=None; _TAM=None
GRAY='#9CA3AF'; UP='#16A34A'; DN='#DC2626'; FAIL='#6B7280'

def _atr(df,n=14):
    h,l,c=df.High,df.Low,df.Close; tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    return tr.ewm(alpha=1/n,adjust=False).mean()

def pivots(df,N):
    H,L=df.High.values,df.Low.values; n=len(df); raw=[]
    for i in range(N,n-N):
        if H[i]==H[i-N:i+N+1].max(): raw.append((i,'H',float(H[i])))
        if L[i]==L[i-N:i+N+1].min(): raw.append((i,'L',float(L[i])))
    raw.sort(); out=[]
    for p in raw:                       # tepe/dip sırası değişmeli: ardışık aynı türden en uç olanı tut
        if out and out[-1][1]==p[1]:
            if (p[1]=='H' and p[2]>out[-1][2]) or (p[1]=='L' and p[2]<out[-1][2]): out[-1]=p
        else: out.append(p)
    return out

def _state(df,i0,level_fn,up,atr,inval=None):
    """i0'dan sonra kapanışla kırılım (+tampon) var mı; sonra başarısızlık?"""
    C=df.Close.values; V=df.Volume.values if 'Volume' in df else None; n=len(df)
    vs=pd.Series(V).rolling(20).mean().values if V is not None else None
    for j in range(i0+1,n):
        lv=level_fn(j); buf=max(P['buf_atr']*atr,P['buf_pct']*lv)
        if (up and C[j]>lv+buf) or (not up and C[j]<lv-buf):
            vol_ok=bool(vs is not None and vs[j]>0 and V[j]>=P['vol_mult']*vs[j])
            inside=0; st='teyitli'
            for k in range(j+1,n):
                lk=level_fn(k)
                inside=inside+1 if ((up and C[k]<lk) or (not up and C[k]>lk)) else 0
                if inside>=P['fail_closes'] or (inval is not None and ((up and C[k]<inval) or (not up and C[k]>inval))): st='başarısız'; break
            if n-1-j>P['track']: st='arşiv'
            return st,j,vol_ok
    return 'oluşuyor',None,False

def _line(a,b): # a,b=(i,y)
    m=(b[1]-a[1])/max(1,b[0]-a[0]); return lambda x:a[1]+m*(x-a[0]),m

def detect(df,N):
    piv=pivots(df,N); atr=float(_atr(df).iloc[-1]); n=len(df); out=[]
    if len(piv)<5: return out
    C=df.Close.values
    # --- OBO / TOBO: son 5 pivot ---
    for k in range(len(piv)-5,max(-1,len(piv)-9),-1):
        E=piv[k:k+5]
        if len(E)<5: continue
        typ=E[0][1]
        if [e[1] for e in E]!=[typ,'L' if typ=='H' else 'H',typ,'L' if typ=='H' else 'H',typ]: continue
        top=typ=='H'; s1,n1,hd,n2,s2=E
        if top and not (hd[2]>s1[2] and hd[2]>s2[2]): continue
        if not top and not (hd[2]<s1[2] and hd[2]<s2[2]): continue
        if abs(s1[2]-s2[2])/((s1[2]+s2[2])/2)>max(P['hs_tol'],0.5*atr/hd[2]*2): continue
        if abs(n1[2]-n2[2])/((n1[2]+n2[2])/2)>P['neck_tol']: continue
        if s2[0]-s1[0]<P['min_len']: continue
        w1,w2=hd[0]-s1[0],s2[0]-hd[0]
        if not (0.4<w1/max(1,w2)<2.5): continue
        neck,_=_line((n1[0],n1[2]),(n2[0],n2[2])); h=abs(hd[2]-neck(hd[0]))
        st,jb,vol=_state(df,s2[0],neck,not top,atr,inval=s2[2])
        bp=neck(jb) if jb else neck(n-1)
        tl=bp-0.51*h if top else bp+0.71*h; tf=bp-h if top else bp+h
        out.append(dict(type='hs' if top else 'ihs',name='Omuz–baş–omuz' if top else 'Ters omuz–baş–omuz',bull=not top,state=st,vol=vol,start=s1[0],end=s2[0],brk=jb,
                        bp=float(bp),t_lo=float(tl),t_hi=float(tf),inval=float(s2[2]),pts=[(e[0],e[2]) for e in E],neck=((n1[0],n1[2]),(n2[0],n2[2])),
                        labels=['SO','B','SaO'],score=60+(20 if st=='teyitli' else 0)+(5 if vol else 0)))
        break
    # --- İkili tepe / dip: son 3 pivot (T,D,T) ---
    for k in range(len(piv)-3,max(-1,len(piv)-7),-1):
        E=piv[k:k+3]
        if len(E)<3 or E[0][1]!=E[2][1] or E[1][1]==E[0][1]: continue
        top=E[0][1]=='H'; a,m,b=E
        if abs(a[2]-b[2])/((a[2]+b[2])/2)>P['dt_tol']: continue
        if b[0]-a[0]<P['dt_min']: continue
        depth=(min(a[2],b[2])-m[2])/min(a[2],b[2]) if top else (m[2]-max(a[2],b[2]))/m[2]
        if depth<P['dt_depth']*(1 if top else 0.9): continue
        lv=lambda x,m=m:m[2]; h=abs((a[2]+b[2])/2-m[2])
        st,jb,vol=_state(df,b[0],lv,not top,atr,inval=max(a[2],b[2]) if top else min(a[2],b[2]))
        tl=m[2]-0.43*h if top else m[2]+0.65*h; tf=m[2]-h if top else m[2]+h
        out.append(dict(type='dtop' if top else 'dbot',name='İkili tepe' if top else 'İkili dip',bull=not top,state=st,vol=vol,start=a[0],end=b[0],brk=jb,
                        bp=float(m[2]),t_lo=float(tl),t_hi=float(tf),inval=float(max(a[2],b[2]) if top else min(a[2],b[2])),pts=[(a[0],a[2]),(m[0],m[2]),(b[0],b[2])],
                        labels=['T1','T2'] if top else ['D1','D2'],score=55+(20 if st=='teyitli' else 0)+(5 if vol else 0)))
        break
    # --- Üçgen / kama / kanal / dikdörtgen: son 6 pivotta ≥2 tepe + ≥2 dip ---
    E=piv[-6:]; Hs=[e for e in E if e[1]=='H']; Ls=[e for e in E if e[1]=='L']
    if len(Hs)>=2 and len(Ls)>=2 and E[-1][0]-E[0][0]>=P['min_len']:
        fh,mh=_line((Hs[0][0],Hs[0][2]),(Hs[-1][0],Hs[-1][2])); fl,ml=_line((Ls[0][0],Ls[0][2]),(Ls[-1][0],Ls[-1][2]))
        i0=min(Hs[0][0],Ls[0][0]); i1=max(Hs[-1][0],Ls[-1][0]); g0=fh(i0)-fl(i0); g1=fh(i1)-fl(i1)
        if g0>0 and g1>0:
            L_=i1-i0; flatH=abs(mh*L_)<P['flat']*g0; flatL=abs(ml*L_)<P['flat']*g0; conv=g1<0.65*g0 and L_<=P['conv_len']; par=0.8<=g1/g0<=1.25
            th=sum(1 for e in E if e[1]=='H' and abs(e[2]-fh(e[0]))<=P['touch']*atr*2)+sum(1 for e in E if e[1]=='L' and abs(e[2]-fl(e[0]))<=P['touch']*atr*2)
            ty=None
            if flatH and flatL: ty,nm='rect','Dikdörtgen'
            elif flatH and ml>0 and conv: ty,nm='asc','Yükselen üçgen'
            elif flatL and mh<0 and conv: ty,nm='desc','Alçalan üçgen'
            elif mh<0 and ml>0 and conv: ty,nm='sym','Simetrik üçgen'
            elif mh>0 and ml>0 and conv: ty,nm='rwedge','Yükselen kama'
            elif mh<0 and ml<0 and conv: ty,nm='fwedge','Düşen kama'
            elif par and not (flatH and flatL): ty,nm=('chup','Yükselen kanal') if mh>0 else ('chdn','Alçalan kanal')
            if ty and th>=P.get('touch_min',5) and g0<P['hmax']*fh(i0):
                # apex kontrolü (üçgen/kama): kırılım apex yolunun %75'inden önce olmalı
                apex=None
                if conv and abs(mh-ml)>1e-12: apex=i0+(g0/(ml-mh)) if (ml-mh)!=0 else None
                stU,jU,vU=_state(df,i1,fh,True,atr); stD,jD,vD=_state(df,i1,fl,False,atr)
                if jU is not None and (jD is None or jU<jD): st,jb,vol,up=stU,jU,vU,True
                elif jD is not None: st,jb,vol,up=stD,jD,vD,False
                else: st,jb,vol,up='oluşuyor',None,False,None
                if apex and st=='oluşuyor' and n-1>i0+0.95*(apex-i0): st='arşiv'
                bull={'asc':True,'desc':False,'fwedge':True,'rwedge':False,'chup':True,'chdn':False}.get(ty)
                if up is not None: bull=up
                if bull is None: bull=bool(C[i0]>C[max(0,i0-30)])
                h=g0; bp=(fh(jb) if up else fl(jb)) if jb else (fh(n-1) if bull else fl(n-1))
                if ty=='sym': r=0.58 if bull else 0.36
                elif ty=='rect': r=0.78
                else: r=1.0
                if ty in ('rwedge','fwedge'): tf=(Ls[0][2] if not bull else Hs[0][2]); tl=bp+(tf-bp)*0.6
                else: tl=bp+(1 if bull else -1)*r*h; tf=bp+(1 if bull else -1)*h
                buf=max(P['buf_atr']*atr,P['buf_pct']*bp)
                if not (P['tmin']*bp<min(tl,tf) and max(tl,tf)<P['tmax']*bp): continue_=True
                else: continue_=False
                if not continue_: out.append(dict(type=ty,name=nm,bull=bull,state=st,vol=vol,start=i0,end=i1,brk=jb,bp=float(bp),t_lo=float(tl),t_hi=float(tf),
                                inval=float((bp-buf) if bull else (bp+buf)) if jb else float(fl(n-1) if bull else fh(n-1)),hl=((Hs[0][0],Hs[0][2]),(Hs[-1][0],Hs[-1][2])),ll=((Ls[0][0],Ls[0][2]),(Ls[-1][0],Ls[-1][2])),
                                touch=[(e[0],e[2]) for e in E],score=45+th*3+(20 if st=='teyitli' else 0)+(5 if vol else 0)))
    return out

def bayrak(df):
    """Sert bir yükselişin (direk) zirvesinden sonra gelen aşağı eğimli kanal; düşüş için aynası (yukarı eğimli kanal).
    Kurallar: zirve son 'geri' mumun en yükseği ve üzerinden en az 'min_mum' mum geçmiş; zirveden önceki yükseliş >= 'direk';
    üst çizgi zirveden başlar ve sonraki tepelerin hiçbirinin altında kalmaz (en az 2 temas); alt çizgi zirveden sonraki iki dibi birleştirir ve
    diğer diplerin üstünde kalmaz (en az 2 temas); iki çizgi de aynı yöne eğimli. Geri çekilme direğin yarısını aşmıyorsa "bayrak",
    aşıyorsa "kanal" (düzeltme) adını alır. Yukarı kırılım: kapanışın üst çizgiyi tamponla aşması; hedef = kırılım + kanal genişliği … + direğin yarısı."""
    B=P['bayrak']; n=len(df); out=[]; atr=float(_atr(df).iloc[-1]); C0=df.Close.values.astype(float)
    for ayna in (False,True):
        H=(-df.Low.values if ayna else df.High.values).astype(float); L=(-df.High.values if ayna else df.Low.values).astype(float); C=-C0 if ayna else C0
        s0=max(1,n-B['geri']); ip=s0+int(np.argmax(H[s0:]))
        if n-1-ip<B['min_mum'] or ip<3: continue
        g=max(0,ip-max(6,2*(n-1-ip))); taban=float(L[g:ip+1].min()); direk=H[ip]-taban
        if direk<=0 or direk/abs(taban if not ayna else H[ip])<B['direk']: continue
        tol=0.35*atr
        # üst çizgi: zirveden çıkan, sonraki tüm tepelerin üstünde kalan en dik olmayan çizgi
        j=max(range(ip+1,n),key=lambda k:(H[k]-H[ip])/(k-ip)); mu=(H[j]-H[ip])/(j-ip)
        fu=lambda x:H[ip]+mu*(x-ip)
        # alt çizgi: zirveden sonraki diplerden, hepsinin altında kalan ve en uzun aralığı kapsayan çift
        en=None
        for a in range(ip+1,n-1):
            for b in range(a+2,n):
                m=(L[b]-L[a])/(b-a)
                if all(L[k]>=L[a]+m*(k-a)-tol for k in range(ip+1,n)) and (en is None or (b-a)>(en[1]-en[0])): en=(a,b,m)
        if en is None: continue
        a,b,ml=en; fl=lambda x:L[a]+ml*(x-a)
        if not (mu<0 and ml<0): continue                                      # ikisi de direğin tersine eğimli olmalı
        g0=fu(ip)-fl(ip); g1=fu(n-1)-fl(n-1)
        if g0<=0 or g1<=0 or not (0.35<=g1/g0<=1.6): continue                    # kabaca paralel ya da hafif daralan
        tu=1+sum(1 for k in range(ip+1,n) if abs(H[k]-fu(k))<=tol); tl=sum(1 for k in range(ip+1,n) if abs(L[k]-fl(k))<=tol)
        if tu<2 or tl<2: continue
        geri_c=(H[ip]-float(L[ip:].min()))/direk; flag=geri_c<=0.5
        # gerçek fiyat uzayına dön
        S_=-1.0 if ayna else 1.0; up=lambda x:S_*fu(x); lo=lambda x:S_*fl(x)
        ust=(lambda x:lo(x)) if ayna else (lambda x:up(x)); alt=(lambda x:up(x)) if ayna else (lambda x:lo(x))      # aynada üst/alt yer değiştirir
        kir=alt if ayna else ust; bull=not ayna
        st,jb,vol=_state(df,ip+1,kir,bull,atr)
        if flag: nm='Ayı bayrağı' if ayna else 'Boğa bayrağı'; yon=bull
        else: nm='Yükselen kanal (tepki)' if ayna else 'Alçalan kanal (düzeltme)'; yon=bull      # kanal bandının direğin yönüne kırılması beklenen sinyaldir; kırılana kadar kanal sürer
        if jb is None: st='oluşuyor'
        bp=float(kir(jb if jb is not None else n-1)); gen=abs(g1); h=(0.5*direk if flag else gen)
        tl_=bp+(1 if bull else -1)*0.6*h; tf_=bp+(1 if bull else -1)*h
        inval=float((alt if bull else ust)(n-1))
        if ayna: hl=((a,-L[a]),(b,-L[b])); ll=((ip,-H[ip]),(j,-H[j]))
        else: hl=((ip,H[ip]),(j,H[j])); ll=((a,L[a]),(b,L[b]))
        hl=(hl[0],(n-1,float(ust(n-1)))); ll=(ll[0],(n-1,float(alt(n-1))))
        out.append(dict(type='bflag' if (flag and bull) else 'sflag' if flag else ('chup' if ayna else 'chdn'),name=nm,bull=bool(yon),state=st,vol=vol,start=int(ip),end=int(n-1),brk=jb,bp=bp,t_lo=float(tl_),t_hi=float(tf_),inval=inval,
                        hl=hl,ll=ll,touch=[(int(ip),float(df.Low.values[ip] if ayna else df.High.values[ip])),(int(j),float(df.Low.values[j] if ayna else df.High.values[j])),(int(a),float(df.High.values[a] if ayna else df.Low.values[a])),(int(b),float(df.High.values[b] if ayna else df.Low.values[b]))],
                        score=50+3*(tu+tl)+(20 if st=='teyitli' else 0)+(6 if flag else 0)))
    return out

def analyze(df,tfmt,tf=None,tam=None):
    """tam: pencereden uzun geçmiş (varsa). Çanak 300 muma kadar sürebildiği için fincan–kulp / çanak araması son 430 mumda yapılır."""
    global _TF,_TAM
    _TF=tf; _TAM=tam
    P.clear(); P.update(P0); P.update(TFP.get(tf) or {})
    try: return _analyze(df,tfmt)
    finally: P.clear(); P.update(P0)

def _analyze(df,tfmt):
    df=df.dropna(subset=['Close'])
    if len(df)<P['minbars']: return None
    R=detect(df,P['N1'])+detect(df,P['N2'])
    if P.get('bayrak'):      # haftalık / aylık: sert hareketten sonra gelen birkaç mumluk eğimli kanal (bayrak / düzeltme kanalı)
        try: R+=bayrak(df)
        except Exception: pass
    try:
        import canak      # fincan–kulp ve çanak (kullanıcının formasyon.py kuralları)
        g=_TAM.dropna(subset=['Close']).iloc[-430:] if (_TAM is not None and len(_TAM)>len(df)) else df; kay=len(g)-len(df)
        for q in canak.bul(g,_TF):
            if kay:
                q['start']=max(0,q['start']-kay); q['end']-=kay; q['brk']=None if q['brk'] is None else q['brk']-kay
                q['egri']=[(i-kay,y) for i,y in q['egri'] if i-kay>=0]; q['kulp']=[(i-kay,y) for i,y in (q.get('kulp') or []) if i-kay>=0] or None
                if q['end']<0 or len(q['egri'])<2 or (q['brk'] is not None and q['brk']<0): continue
            R.append(q)
    except Exception: pass
    c_=float(df.Close.iloc[-1])
    R=[p for p in R if not (p['state']=='teyitli' and ((p['bull'] and c_>=max(p['t_lo'],p['t_hi'])) or (not p['bull'] and c_<=min(p['t_lo'],p['t_hi']))))]   # hedefe ulaşan arşive
    R=[p for p in R if p['state']!='arşiv' and p['end']>=len(df)-P['recent'] and P['tmin']*p['bp']<min(p['t_lo'],p['t_hi']) and max(p['t_lo'],p['t_hi'])<P['tmax']*p['bp']]
    # çakışma: aynı bölgeyi kapsayanlardan yüksek puanlıyı tut; en fazla 1 klasik formasyon
    R.sort(key=lambda p:(-p['score'],-p['end']))
    best=R[:1]
    d=lambda i:tfmt(df.index[int(i)]); n=len(df); lines=[]; mk=[]; lv=[]; T=[]
    for p in [q for q in R[1:] if q.get('gevsek') and q['state']!='başarısız'][:1]:      # geniş fincan başka bir formasyonla birlikteyse: yalnız eğrisi ve kenar çizgisi eklenir, karar ve seviyeler değişmez
        eg=p['egri']
        for a,b in zip(eg[:-1],eg[1:]): lines.append(dict(p1=(d(a[0]),a[1]),p2=(d(b[0]),b[1]),color=GRAY,width=2))
        for a,b in zip((p.get('kulp') or [])[:-1],(p.get('kulp') or [])[1:]): lines.append(dict(p1=(d(a[0]),a[1]),p2=(d(b[0]),b[1]),color='#D97706',width=1.8))
        e2=min(n-1,(p['brk'] if p['brk'] is not None else p['end'])+8); lines.append(dict(p1=(d(p['start']),p['bp']),p2=(d(e2),p['bp']),color='#2962FF',width=1.4,dashed=True))
        mk.append(dict(time=d(eg[len(eg)//2][0]),position='belowBar',shape='circle',color=GRAY,text=f"{p['name']} · kenar {p['bp']:.2f}",size=0.5))
    for p in best:
        col=GRAY if p['state']=='oluşuyor' else FAIL if p['state']=='başarısız' else (UP if p['bull'] else DN); dash=p['state']!='teyitli'
        stx={'oluşuyor':'oluşuyor','teyitli':'teyitli','başarısız':'başarısız'}[p['state']]
        ext=min(n-1,p['end']+15)
        if p['type'] in ('hs','ihs'):
            pts=p['pts']
            for a,b in zip(pts[:-1],pts[1:]): lines.append(dict(p1=(d(a[0]),a[1]),p2=(d(b[0]),b[1]),color=col,width=2,dashed=dash))
            (a,ya),(b,yb)=p['neck']; m=(yb-ya)/max(1,b-a); e2=min(n-1,(p['brk'] or p['end'])+15)
            lines.append(dict(p1=(d(a),ya),p2=(d(e2),ya+m*(e2-a)),color=col,width=2.5))
            for (i,y),lab in zip([pts[0],pts[2],pts[4]],p['labels']): mk.append(dict(time=d(i),position='aboveBar' if p['type']=='hs' else 'belowBar',shape='circle',color=col,text='',size=0.7))
        elif p['type'] in ('dtop','dbot'):
            pts=p['pts']
            for a,b in zip(pts[:-1],pts[1:]): lines.append(dict(p1=(d(a[0]),a[1]),p2=(d(b[0]),b[1]),color=col,width=2,dashed=dash))
            e2=min(n-1,(p['brk'] or p['end'])+15); lines.append(dict(p1=(d(pts[1][0]),pts[1][1]),p2=(d(e2),pts[1][1]),color=col,width=2.5))
            for (i,y),lab in zip([pts[0],pts[2]],p['labels']): mk.append(dict(time=d(i),position='aboveBar' if p['type']=='dtop' else 'belowBar',shape='circle',color=col,text='',size=0.7))
        elif p['type'] in ('cup','rbot'):
            eg=p['egri']
            for a,b in zip(eg[:-1],eg[1:]): lines.append(dict(p1=(d(a[0]),a[1]),p2=(d(b[0]),b[1]),color=col,width=2.5))
            for a,b in zip((p.get('kulp') or [])[:-1],(p.get('kulp') or [])[1:]): lines.append(dict(p1=(d(a[0]),a[1]),p2=(d(b[0]),b[1]),color='#D97706',width=2.2))
            e2=min(n-1,(p['brk'] if p['brk'] is not None else p['end'])+8); lines.append(dict(p1=(d(p['start']),p['bp']),p2=(d(e2),p['bp']),color='#2962FF',width=1.6,dashed=True))
        else:
            for (a,ya),(b,yb) in (p['hl'],p['ll']):
                m=(yb-ya)/max(1,b-a); e2=min(n-1,max(b,(p['brk'] or b))+12)
                lines.append(dict(p1=(d(a),ya),p2=(d(e2),ya+m*(e2-a)),color=col,width=2.2,dashed=dash))
            for i,y in p['touch']: mk.append(dict(time=d(i),position='atPriceMiddle',price=y,shape='circle',color=col,text='',size=0.6))
        arrow='↑' if p['bull'] else '↓'
        mk.append(dict(time=d(p['brk'] if p['brk'] is not None else p['end']),position='belowBar' if p['bull'] else 'aboveBar',shape='arrowUp' if p['bull'] else 'arrowDown',color=col,text=f"{p['name']} {arrow} {stx}"))
        if p['state']!='başarısız':
            lv.append(dict(price=p['t_lo'],color=col,title='Hedef (Bulkowski)',dashed=True)); lv.append(dict(price=p['t_hi'],color=col,title='Hedef (tam)',dashed=True))
            lv.append(dict(price=p['inval'],color=DN,title='Geçersizlik',dashed=False))
        rng=f"{min(p['t_lo'],p['t_hi']):.2f}–{max(p['t_lo'],p['t_hi']):.2f}"
        msg={'oluşuyor':f"{p['name']} oluşuyor: kırılım seviyesi {p['bp']:.2f}; günlük kapanış + tampon (0,5×ATR / %1) ile teyit beklenir.",
             'teyitli':f"{p['name']} teyitli ({'yukarı' if p['bull'] else 'aşağı'} kırılım {p['bp']:.2f}{', hacimli' if p['vol'] else ', hacim teyidi zayıf'}).",
             'başarısız':f"{p['name']} başarısız: kırılım sonrası fiyat formasyonun içine döndü."}[p['state']]
        if p['state']!='başarısız': msg+=f" Hedef aralığı {rng} (Bulkowski oranı – tam yükseklik); geçersizlik {p['inval']:.2f}."
        if p.get('gevsek'): msg+=' Not: bu fincan katı fincan–kulp kurallarını karşılamıyor (dip yeterince yuvarlak değil ya da kulp derin); geniş kurallarla bulundu, güvenilirliği daha düşüktür.'
        T.append(msg)
    import re
    T=[re.sub(r'(\d)\.(\d)',r'\1,\2',x) for x in T]
    return dict(lines=lines,markers=mk,levels=lv,texts=T,pats=[dict(name=p['name'],type=p['type'],state=p['state'],bull=p['bull'],bp=p['bp'],t_lo=p['t_lo'],t_hi=p['t_hi'],inval=p['inval']) for p in best])
