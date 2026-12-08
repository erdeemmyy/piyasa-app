"""Watchlist analysis engine: indicators, ZigZag pivots, Murphy-style pattern detection, zones, scores."""
import pandas as pd, numpy as np
def ind(df):
    df=df.dropna(subset=['Close']).copy(); c=df.Close
    df['EMA20']=c.ewm(span=20,adjust=False).mean(); df['SMA50']=c.rolling(50).mean(); df['SMA200']=c.rolling(200,min_periods=120).mean()
    dl=c.diff(); up=dl.clip(lower=0).ewm(alpha=1/14,adjust=False).mean(); dn=(-dl.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()
    df['RSI']=100-100/(1+up/dn)
    m=c.ewm(span=12,adjust=False).mean()-c.ewm(span=26,adjust=False).mean(); s=m.ewm(span=9,adjust=False).mean(); df['MACD']=m; df['SIG']=s; df['HIST']=m-s
    tr=pd.concat([df.High-df.Low,(df.High-c.shift()).abs(),(df.Low-c.shift()).abs()],axis=1).max(axis=1)
    df['ATR']=tr.ewm(alpha=1/14,adjust=False).mean(); df['VMA']=df.Volume.rolling(20).mean()
    return df
def weekly(df):
    w=df.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna()
    w['SMA40']=w.Close.rolling(40,min_periods=20).mean()
    dl=w.Close.diff(); up=dl.clip(lower=0).ewm(alpha=1/14,adjust=False).mean(); dn=(-dl.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean(); w['RSI']=100-100/(1+up/dn)
    m=w.Close.ewm(span=12,adjust=False).mean()-w.Close.ewm(span=26,adjust=False).mean(); w['HIST']=m-m.ewm(span=9,adjust=False).mean()
    return w
def zigzag(df,pct):
    H,L=df.High.values,df.Low.values; piv=[]; mode=None; hi=lo=0
    for i in range(1,len(df)):
        if H[i]>H[hi]: hi=i
        if L[i]<L[lo]: lo=i
        if mode!='down' and hi<i and (H[hi]-L[i])/H[hi]>pct: piv.append((hi,'H',H[hi])); mode='down'; lo=i; hi=i; continue
        if mode!='up' and lo<i and (H[i]-L[lo])/L[lo]>pct: piv.append((lo,'L',L[lo])); mode='up'; hi=i; lo=i
    if mode=='up': piv.append((hi,'H',H[hi]))
    elif mode=='down': piv.append((lo,'L',L[lo]))
    out=[]
    for p in piv:
        if out and out[-1][1]==p[1]:
            if (p[1]=='H' and p[2]>=out[-1][2]) or (p[1]=='L' and p[2]<=out[-1][2]): out[-1]=p
        else: out.append(p)
    return out
def _confirm_break(C,level,start,up=True,filt=0.01):
    """first index >= start where close beyond level by filt or 2 consecutive closes beyond"""
    cnt=0
    for i in range(start,len(C)):
        b= C[i]>level if up else C[i]<level
        s= C[i]>level*(1+filt) if up else C[i]<level*(1-filt)
        cnt=cnt+1 if b else 0
        if s or cnt>=2: return i
    return None
def detect(df,piv):
    """returns list of pattern dicts (most relevant first). Uses Murphy (Ch.5-6) criteria."""
    n=len(df); C=df.Close.values; H=df.High.values; L=df.Low.values; V=df.Volume.values; VMA=df.VMA.values; atr=df.ATR.values[-1]
    pats=[]; idx=df.index
    Hs=[p for p in piv if p[1]=='H']; Ls=[p for p in piv if p[1]=='L']
    recent=lambda i: i>=n-60
    # --- CUP & HANDLE / CUP ---
    for a in range(len(Hs)):
        li,_,lv=Hs[a]
        if li<n-260: continue
        seg=slice(li,n)
        # right rim: a later high within 6% of left rim, at least 30 bars later
        for b in range(a+1,len(Hs)):
            ri,_,rv=Hs[b]
            if ri-li<30 or abs(rv/lv-1)>0.06: continue
            bi=li+int(np.argmin(L[li:ri+1])); bv=L[bi]; depth=(min(lv,rv)-bv)/min(lv,rv)
            if not (0.12<=depth<=0.50): continue
            # roundness: bars in lower third >= 20% of width, bottom not in first/last 20%
            w=ri-li; thr=bv+(min(lv,rv)-bv)/3; low_share=(L[li:ri+1]<=thr).mean()
            if w<35 or low_share<0.25 or (bi-li)<0.3*w or (ri-bi)<0.3*w: continue
            # no higher high than rims inside cup
            if H[li+1:ri].max()>max(lv,rv)*1.02: continue
            rim=max(lv,rv); after=slice(ri+1,n)
            status=None; handle=None; brk=None
            if ri>=n-1:
                status='Fincan (kulp bekleniyor)'
            else:
                hlow_i=ri+1+int(np.argmin(L[ri+1:])) if ri+1<n else ri; hlow=L[hlow_i]
                hdepth=(rim-hlow)/(rim-bv)
                brk=_confirm_break(C,rim,ri+1,True)
                if brk is not None and brk>=ri+5 and (brk-ri)<=40:
                    hlow_i=ri+1+int(np.argmin(L[ri+1:brk])) ; hlow=L[hlow_i]; hdepth=(rim-hlow)/(rim-bv)
                    if hdepth<=0.5: status='Fincan-kulp KIRILDI'; handle=(ri,brk,hlow)
                    else: continue
                elif brk is None and 0.05<=hdepth<=0.5 and 5<=(n-1-ri)<=40 and C[-1]>=hlow:
                    status='Fincan-kulp (kulp oluşumunda)'; handle=(ri,n-1,hlow)
                elif brk is None and (n-1-ri)<5:
                    status='Fincan (kulp bekleniyor)'
                else: continue
            if brk is not None and status=='Fincan-kulp KIRILDI' and brk<n-25: continue
            tgt=rim+(rim-bv)
            pats.append(dict(type='cup',name=status,bull=True,li=li,lv=lv,bi=bi,bv=bv,ri=ri,rv=rv,rim=rim,handle=handle,target=tgt,trigger=rim*1.01,
                              stop=(handle[2] if handle else bv+(rim-bv)*0.5)*0.985,score=3+(1 if handle else 0)+(1 if 'KIRILDI' in status else 0),end=n-1))
            break
    # --- DOUBLE BOTTOM / TOP ---
    for k in range(len(piv)-2):
        p1,pm,p2=piv[k],piv[k+1],piv[k+2]
        if p2[0]<n-80: continue
        if p1[1]=='L' and p2[1]=='L' and pm[1]=='H':
            if abs(p2[2]/p1[2]-1)<=0.035 and p2[0]-p1[0]>=20 and pm[2]/max(p1[2],p2[2])-1>=0.08:
                low=min(p1[2],p2[2]); brk=_confirm_break(C,pm[2],p2[0]+1,True)
                st='İkili dip TAMAMLANDI' if brk is not None else 'İkili dip (oluşumda)'
                if brk is not None and brk<n-30: continue
                if brk is None and C[-1]<low: continue
                pats.append(dict(type='dbot',name=st,bull=True,p1=p1,pm=pm,p2=p2,neck=pm[2],target=pm[2]+(pm[2]-low),trigger=pm[2]*1.01,stop=low*0.98,score=3+(1 if brk else 0),end=p2[0]))
        if p1[1]=='H' and p2[1]=='H' and pm[1]=='L':
            if abs(p2[2]/p1[2]-1)<=0.035 and p2[0]-p1[0]>=20 and 1-pm[2]/min(p1[2],p2[2])>=0.08:
                hi=max(p1[2],p2[2]); brk=_confirm_break(C,pm[2],p2[0]+1,False)
                st='İkili tepe TAMAMLANDI' if brk is not None else 'İkili tepe (oluşumda)'
                if brk is not None and brk<n-30: continue
                if brk is None and C[-1]>hi: continue
                pats.append(dict(type='dtop',name=st,bull=False,p1=p1,pm=pm,p2=p2,neck=pm[2],target=pm[2]-(hi-pm[2]),trigger=pm[2]*0.99,stop=hi*1.02,score=3+(1 if brk else 0),end=p2[0]))
    # --- HEAD & SHOULDERS (top / inverse) --- Murphy Ch.5
    for k in range(len(piv)-4):
        a,b,c,d,e=piv[k:k+5]
        if e[0]<n-70: continue
        lt=c[0]-a[0]; rt=e[0]-c[0]
        if lt<8 or rt<8 or not (0.5<=lt/rt<=2.0): continue
        neck_m=(d[2]-b[2])/(d[0]-b[0]); neck=lambda i: b[2]+neck_m*(i-b[0])
        if abs(neck_m)/max(b[2],1e-9)>0.004: continue
        hmin=max(0.08,3*atr/C[-1])
        if a[1]==c[1]==e[1]=='H' and c[2]>a[2]*1.04 and c[2]>e[2]*1.04 and c[2]<=(a[2]+e[2])/2*1.15 and abs(a[2]/e[2]-1)<=0.05 and e[2]>neck(e[0])*1.03 and (c[2]-neck(c[0]))/c[2]>=hmin:
            brk=_confirm_break(C,neck(n-1),e[0]+1,False)
            if C[-1]>e[2] or (brk is not None and brk<n-25): continue
            nb=neck(brk if brk is not None else n-1); h=c[2]-neck(c[0])
            st='OBO TAMAMLANDI' if brk is not None else 'OBO (oluşumda)'
            pats.append(dict(type='hs',name=st,bull=False,pts=[a,b,c,d,e],neck=(b,d),target=nb-h,trigger=neck(n-1)*0.99,stop=e[2]*1.02,score=4+(1 if brk else 0),end=e[0]))
        if a[1]==c[1]==e[1]=='L' and c[2]<a[2]*0.96 and c[2]<e[2]*0.96 and c[2]>=(a[2]+e[2])/2*0.85 and abs(a[2]/e[2]-1)<=0.05 and e[2]<neck(e[0])*0.97 and (neck(c[0])-c[2])/neck(c[0])>=hmin:
            brk=_confirm_break(C,neck(n-1),e[0]+1,True)
            if C[-1]<e[2] or (brk is not None and brk<n-25): continue
            nb=neck(brk if brk is not None else n-1); h=neck(c[0])-c[2]
            st='TOBO TAMAMLANDI' if brk is not None else 'TOBO (oluşumda)'
            pats.append(dict(type='ihs',name=st,bull=True,pts=[a,b,c,d,e],neck=(b,d),target=nb+h,trigger=neck(n-1)*1.01,stop=e[2]*0.98,score=4+(1 if brk else 0),end=e[0]))
    # --- TRIANGLES / RECTANGLE (last 4-6 pivots) ---
    rp=[p for p in piv if p[0]>=n-140]
    hs=[p for p in rp if p[1]=='H'][-3:]; ls=[p for p in rp if p[1]=='L'][-3:]
    if len(hs)>=2 and len(ls)>=2:
        hflat=max(h[2] for h in hs)/min(h[2] for h in hs)-1<=0.035; lflat=max(l[2] for l in ls)/min(l[2] for l in ls)-1<=0.035
        hdown=all(hs[i+1][2]<hs[i][2]*0.985 for i in range(len(hs)-1)); lup=all(ls[i+1][2]>ls[i][2]*1.015 for i in range(len(ls)-1))
        top=np.mean([h[2] for h in hs]); bot=np.mean([l[2] for l in ls]); start=min(hs[0][0],ls[0][0])
        inside=bot*0.97<=C[-1]<=top*1.04
        span=n-start
        if span>=15 and inside:
            if hflat and lup: pats.append(dict(type='asc',name='Yükselen üçgen',bull=True,hs=hs,ls=ls,top=top,target=top+(top-ls[0][2]),trigger=top*1.01,stop=ls[-1][2]*0.98,score=3,end=n-1))
            elif lflat and hdown: pats.append(dict(type='desc',name='Alçalan üçgen',bull=False,hs=hs,ls=ls,bot=bot,target=bot-(hs[0][2]-bot),trigger=bot*0.99,stop=hs[-1][2]*1.02,score=3,end=n-1))
            elif hdown and lup: pats.append(dict(type='sym',name='Simetrik üçgen',bull=None,hs=hs,ls=ls,target_up=hs[0][2]+(hs[0][2]-ls[0][2])*0.0,score=2,end=n-1,trigger=hs[-1][2]*1.01,stop=ls[-1][2]*0.98,target=None))
            elif hflat and lflat and top/bot-1>=0.08: pats.append(dict(type='rect',name='Dikdörtgen',bull=None,hs=hs,ls=ls,top=top,bot=bot,start=start,target=top+(top-bot),trigger=top*1.01,stop=bot*0.97,score=2,end=n-1))
    # --- SAUCER / ROUNDING BOTTOM & TOP (Murphy Ch.5: çanak dip / ters çanak) ---
    best=None
    cs=pd.Series(C).rolling(5,min_periods=1).mean().values
    for W in (60,80,100,130,160,200,240):
        s0=n-W
        if s0<0: break
        y=cs[s0:]; x=np.linspace(-1,1,W)
        A,B,C0=np.polyfit(x,y,2); fit=A*x*x+B*x+C0
        r2=1-((y-fit)**2).sum()/((y-y.mean())**2).sum()
        xv=-B/(2*A) if A!=0 else 9
        if r2<0.80 or not (-0.4<=xv<=0.4): continue
        lrim=H[s0:s0+max(5,W//10)].max() if A>0 else L[s0:s0+max(5,W//10)].min()
        if A>0:
            bi=s0+int(np.argmin(L[s0:])); bv=L[bi]; depth=(lrim-bv)/lrim
            if not (0.12<=depth<=0.55) or (bi-s0)<0.3*W or (n-1-bi)<0.25*W: continue
            rec=(C[-1]-bv)/(lrim-bv)
            if rec<0.55 or C[-1]>lrim*1.12: continue
            if H[s0+1:n].max()>lrim*1.08: continue
            st='Çanak dip KIRILDI' if C[-1]>lrim*1.01 else 'Çanak dip (oluşumda)'
            cand=dict(type='saucer',name=st,bull=True,li=s0,lv=lrim,bi=bi,bv=bv,ri=n-1,rim=lrim,target=lrim+(lrim-bv),trigger=lrim*1.01,stop=bv+(lrim-bv)*0.38,score=3+(1 if 'KIRILDI' in st else 0)+r2,end=n-1,r2=r2,fit=(s0,W,float(A),float(B),float(C0)))
        else:
            bi=s0+int(np.argmax(H[s0:])); bv=H[bi]; depth=(bv-lrim)/bv
            if not (0.12<=depth<=0.55) or (bi-s0)<0.3*W or (n-1-bi)<0.25*W: continue
            rec=(bv-C[-1])/(bv-lrim)
            if rec<0.55 or C[-1]<lrim*0.88: continue
            if L[s0+1:n].min()<lrim*0.92: continue
            st='Ters çanak KIRILDI' if C[-1]<lrim*0.99 else 'Ters çanak (oluşumda)'
            cand=dict(type='saucer',name=st,bull=False,li=s0,lv=lrim,bi=bi,bv=bv,ri=n-1,rim=lrim,target=lrim*(1-(bv-lrim)/bv),trigger=lrim*0.99,stop=bv-(bv-lrim)*0.38,score=3+(1 if 'KIRILDI' in st else 0)+r2,end=n-1,r2=r2,fit=(s0,W,float(A),float(B),float(C0)))
        if best is None or cand['r2']>best['r2']: best=cand
    if best and not any(p['type']=='cup' for p in pats): pats.append(best)
    # --- FLAGS / PENNANTS (Murphy Ch.6: dik ve hacimli direk, 1-3 hafta düşük hacimli, trende karşı eğimli duraklama) ---
    atrp=atr/C[-1]; minpole=max(0.10,3.0*atrp)
    found=False
    for fl_len in range(5,21):
        for bull in (True,False):
            pe=n-1-fl_len            # pole end (flag starts after)
            if pe<15: continue
            if bull:
                pe=pe-2+int(np.argmax(H[pe-2:pe+3])) if pe+3<=n else pe
                ps=pe-12+int(np.argmin(L[pe-12:pe+1])); pole=H[pe]-L[ps]
                if pe-ps<3 or pole/L[ps]<minpole: continue
            else:
                pe=pe-2+int(np.argmin(L[pe-2:pe+3])) if pe+3<=n else pe
                ps=pe-12+int(np.argmax(H[pe-12:pe+1])); pole=H[ps]-L[pe]
                if pe-ps<3 or pole/H[ps]<minpole: continue
            fs=pe+1
            if n-fs<5 or n-fs>20: continue
            x=np.arange(fs,n); m=np.polyfit(x,C[fs:n],1)[0]
            uh=(H[fs:n]-m*x).max(); ul=(L[fs:n]-m*x).min()
            chan=(uh-ul)/pole
            pv=np.nanmean(V[ps:pe+1]); fv=np.nanmean(V[fs:n])
            if fv>0.85*pv or chan>0.6 or pole/C[-1]>0.45: continue
            if bull:
                retr=(H[pe]-L[fs:n].min())/pole
                if not (0.1<=retr<=0.55) or m*20/pole>0.15 or H[fs:n].max()>H[pe]*1.01: continue
                up_now=uh+m*(n-1); brk=C[-1]>up_now*1.005
                pats.append(dict(type='bflag',name='Boğa bayrağı KIRILDI' if brk else 'Boğa bayrağı',bull=True,pi=ps,ph=pe,fs=fs,m=m,uh=uh,ul=ul,pole=pole,trigger=up_now*1.01,target=up_now+pole,stop=L[fs:n].min()*0.98,score=3.5+(1 if brk else 0),end=n-1))
            else:
                retr=(H[fs:n].max()-L[pe])/pole
                if not (0.1<=retr<=0.55) or -m*20/pole>0.15 or L[fs:n].min()<L[pe]*0.99: continue
                lo_now=ul+m*(n-1); brk=C[-1]<lo_now*0.995
                pats.append(dict(type='sflag',name='Ayı bayrağı KIRILDI' if brk else 'Ayı bayrağı',bull=False,pi=ps,ph=pe,fs=fs,m=m,uh=uh,ul=ul,pole=pole,trigger=lo_now*0.99,target=lo_now-pole,stop=H[fs:n].max()*1.02,score=3.5+(1 if brk else 0),end=n-1))
            found=True; break
        if found: break
    pats.sort(key=lambda p:(-p['score'],-p['end']))
    return pats
def trendlines(df,piv,kind,lookback=180,tol_atr=0.6,viol=0.01):
    n=len(df); C=df.Close.values; A=df.ATR.values
    P=[p for p in piv if p[1]==kind and p[0]>=n-lookback]; best=None
    for a in range(len(P)):
        for b in range(a+1,len(P)):
            i1,_,y1=P[a]; i2,_,y2=P[b]; m=(y2-y1)/(i2-i1)
            if kind=='L' and m<0: continue
            if kind=='H' and m>0: continue
            f=lambda i: y1+m*(i-i1); ok=True
            for i in range(i1,n):
                if kind=='L' and C[i]<f(i)*(1-viol): ok=False;break
                if kind=='H' and C[i]>f(i)*(1+viol): ok=False;break
            if not ok: continue
            t=sum(1 for (j,_,y) in P if j>=i1 and abs(y-f(j))<=tol_atr*A[j])
            if t>=3 and (best is None or (t,i2-i1)>(best['touches'],best['span'])): best=dict(i1=i1,y1=y1,m=m,touches=t,span=i2-i1,now=f(n-1),pts=[(j,y) for (j,_,y) in P if j>=i1 and abs(y-f(j))<=tol_atr*A[j]])
    return best
def levels(df,piv,price,atr):
    lv=sorted([p[2] for p in piv])
    cl=[]
    for y in lv:
        if cl and abs(y-cl[-1]['y'])<=0.6*atr: cl[-1]['ys'].append(y); cl[-1]['y']=float(np.mean(cl[-1]['ys']))
        else: cl.append(dict(y=y,ys=[y]))
    for c in cl: c['n']=len(c['ys'])
    sup=sorted([c for c in cl if c['y']<price*0.995],key=lambda c:-c['y']); res=sorted([c for c in cl if c['y']>price*1.005],key=lambda c:c['y'])
    return sup,res
def fib(df):
    n=len(df); w=df.iloc[-260:]; ih=w.High.values.argmax(); hi=w.High.values[ih]; pre=w.Low.values[:ih+1]; il=pre.argmin() if len(pre) else 0; lo=pre[il] if len(pre) else w.Low.min()
    return dict(hi=hi,lo=lo,f382=hi-(hi-lo)*0.382,f50=hi-(hi-lo)*0.5,f618=hi-(hi-lo)*0.618,hi_i=n-len(w)+ih,lo_i=n-len(w)+il)
