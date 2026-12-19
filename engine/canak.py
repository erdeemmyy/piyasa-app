"""Fincan–kulp ve çanak: kullanıcının formasyon.py dosyasındaki kurallar DEĞİŞTİRİLMEDEN kullanılır (formasyon.find_rounded / cup_with_handle /
rounding_bottom / curve_points). Bu dosya yalnızca köprüdür: sonucu uygulamanın formasyon kaydı biçimine çevirir ve çizim noktalarını üretir.
- Günlük ve gün içi mumlarda formasyon.find_rounded aynen çağrılır (dosyadaki varsayılanlar günlük grafik içindir).
- Haftalık / aylık mumlarda aynı işlevler, yalnızca mum sayısı sınırları o mumlara göre küçültülerek çağrılır (kurallar ve oranlar aynı).
- Durum: dosyadaki 'teyit' → teyitli; kırılımdan sonra 2 kapanış kenarın altına dönerse uygulamanın genel kuralıyla 'başarısız'.
- Hedef (tam) dosyadaki hedeftir (kenar + derinlik); temkinli hedef kenar + derinliğin yarısıdır. Geçersizlik: kulp dibi (çanakta kenar − derinliğin %30'u)."""
import numpy as np
import formasyon as F
TFK=dict(w=dict(cup=dict(cup_min=8,cup_max=60,handle_min=2,handle_max=10,prior_lookback=40),rb=dict(min_len=15,max_len=120)),
         mo=dict(cup=dict(cup_min=5,cup_max=30,handle_min=1,handle_max=5,prior_lookback=24),rb=dict(min_len=6,max_len=48)))
IZ=dict(d=40,w=26,mo=18)

def _alt_zarf(P):
    """Noktaların alt dışbükey zarfı (x'e göre sıralı). Fincan/kulp çizgisi gerçek diplere oturur ve hiçbir mumun dibinin üstünden geçmez
    (18 Ara: erdem "çizgiler daha düzgün olsun"; önceki uydurma U eğrisi yer yer fiyatın altında boşlukta, yer yer mumların içinden geçiyordu)."""
    H=[]
    for x,y in sorted(P):
        while len(H)>=2 and (H[-1][0]-H[-2][0])*(y-H[-2][1])-(H[-1][1]-H[-2][1])*(x-H[-2][0])<=0: H.pop()
        H.append((x,y))
    return [(int(x),float(y)) for x,y in H]
def _yumusat(P,df,tur=3):
    """Köşeleri yuvarlar (Chaikin), sonra her mumda çizgiyi gövdenin dibine kırpar: eğri yumuşak olur, hiçbir mum gövdesini kesmez."""
    import numpy as np
    for _ in range(tur):
        Q=[P[0]]
        for (x0,y0),(x1,y1) in zip(P[:-1],P[1:]): Q+=[(0.75*x0+0.25*x1,0.75*y0+0.25*y1),(0.25*x0+0.75*x1,0.25*y0+0.75*y1)]
        P=Q+[P[-1]]
    xs=np.array([p[0] for p in P]); ys=np.array([p[1] for p in P]); a,b=int(round(xs[0])),int(round(xs[-1]))
    gd=np.minimum(df['Open'].values,df['Close'].values); out=[]
    for i in range(a,b+1):
        y=float(np.interp(i,xs,ys))
        if a<i<b: y=min(y,float(gd[i]))
        out.append((i,y))
    return out
def _egri(df,i,j,yl,yr):
    """Fincan: sol kenar tepesi → mum dipleri boyunca alt zarf (yumuşatılmış) → sağ kenar tepesi."""
    lo=df['Low'].values
    return _yumusat(_alt_zarf([(i,float(yl))]+[(x,float(lo[x])) for x in range(i+1,j)]+[(j,float(yr))]),df)

def ham(df,tf=None):
    """formasyon.py çıktısı (değiştirilmemiş kayıtlar)."""
    k=TFK.get(tf)
    if not k: return F.find_rounded(df)
    pv=F.zigzag(df,k=2.5); cups=F.cup_with_handle(df,pv,**k['cup'])
    rbs=[r for r in F.rounding_bottom(df,pv,**k['rb']) if all(r['sag']<c['sol'] or r['sol']>c['sag'] for c in cups)]
    return sorted(cups+rbs,key=lambda p:p['sol'])

GV=dict(d=(40,320,12),w=(10,70,5),mo=(5,30,3))
def genis(df,tf=None):
    """Geniş fincan (gevşek): dosyadaki katı kurallar hiçbir şey bulamadığında bakılır; kayıt 'gevsek' diye işaretlenir.
    Aynı ölçüler (formasyon.zigzag / _local_max / u_shape), daha geniş sınırlar: fincan günlükte 40–320 mum (haftalıkta 10–70, aylıkta 5–30),
    iki kenar %6 içinde, derinlik %12–55, U uyumu r2 >= 0.5 ve dipte geçen süre >= %15, dip ortada. Kulp derin olabilir: sağ kenardan sonraki
    geri çekilme fincan yüksekliğinin %50'sini geçmemeli ve fiyat şu an yüksekliğin en az yarısını geri almış olmalı. Kırılım: kapanış > sağ kenar × 1,005."""
    mn,mx,w=GV.get(tf,GV['d']); hi,lo,cl=df['High'].values,df['Low'].values,df['Close'].values; n=len(df); out=[]
    for (i,left,t) in F.zigzag(df,k=2.5):
        if t!='H': continue
        for j in range(i+mn,min(n-2,i+mx)+1):
            right=hi[j]
            if not F._local_max(hi,j,w) or abs(right-left)/((right+left)/2)>0.06: continue
            if hi[i+1:j].size and hi[i+1:j].max()>min(left,right)*1.02: break
            b=i+int(lo[i:j+1].argmin()); bottom=lo[b]; rim=min(left,right); h=right-bottom
            if not 0.12<=(rim-bottom)/rim<=0.55: continue
            u=F.u_shape(cl[i:j+1])
            if u['a']<=0 or u['r2']<0.5 or u['bottom_frac']<0.15 or not 0.25<=u['vertex']<=0.75: continue
            lvl=right*1.005; brk=next((k for k in range(j+1,n) if cl[k]>lvl),None); end=brk if brk is not None else n
            if end-j-1<1 or n-1-j>max(mn,(j-i)//2)+(0 if brk is None else 10**6): continue
            hl=lo[j+1:end].min(); hli=j+1+int(lo[j+1:end].argmin())
            if (right-hl)/h>0.5: continue   # 19 Ara: kulp geri çekilmesi en çok %50
            if brk is None and cl[-1]<bottom+0.5*h: continue
            out.append(dict(tip='Fincan-kulp',gevsek=True,sol=i,sag=j,dip=b,kulp_bitis=end-1,kenar=right,dip_fiyat=bottom,kulp_dip=hl,kulp_dip_idx=hli,egri=u['coef'],u=u,
                            hedef=right+h,durum='teyit' if brk is not None else 'oluşuyor',kirilim_idx=brk,hacim_teyidi=F._vol_ok(df,brk) if brk is not None else None,
                            noktalar=[(i,left),(b,bottom),(j,right)]))
            break
    return sorted(out,key=lambda p:p['sag']-p['sol'])[-1:]      # en geniş (asıl kenarlı) fincan

def bul(df,tf=None):
    """En güncel geçerli fincan–kulp / çanak, uygulamanın kayıt biçiminde (en çok 1 kayıt)."""
    n=len(df)
    if n<40: return []
    try: L=ham(df,tf)
    except Exception: return []
    if not L:
        try: L=genis(df,tf)
        except Exception: L=[]
    C=df['Close'].values; iz=IZ.get(tf,40); out=[]
    for p in L[::-1]:
        brk=p['kirilim_idx']; kenar=float(p['kenar']); dip=float(p['dip_fiyat']); h=kenar-dip; fk=p['tip']=='Fincan-kulp'
        if brk is not None:
            if n-1-brk>iz: continue
            st='teyitli'; ic=0
            for k in range(brk+1,n):
                ic=ic+1 if C[k]<kenar else 0
                if ic>=2: st='başarısız'; break
        else: st='oluşuyor'
        (i0,yl),_,(j0,yr)=p['noktalar']; eg=_egri(df,int(i0),int(j0),yl,yr)
        kulp=None
        if fk:
            x2=brk if brk is not None else p['kulp_bitis']; y2=kenar if brk is not None else float(C[p['kulp_bitis']])
            j0=int(p['sag']); x2=int(x2)
            gd=np.minimum(df['Open'].values,df['Close'].values)   # kulp: fiyatın kendi yolunu izler (gövde dipleri, 3 mum ortalaması), kenardan kırılıma
            kulp=[(j0,kenar)]+[(x,float(np.mean(gd[max(j0+1,x-1):x+2]))) for x in range(j0+1,x2)]+[(x2,float(y2))]
        u=p['u']
        out.append(dict(type='cup' if fk else 'rbot',name=('Geniş fincan–kulp' if p.get('gevsek') else 'Fincan–kulp') if fk else 'Çanak',gevsek=bool(p.get('gevsek')),bull=True,state=st,vol=bool(p.get('hacim_teyidi')),start=int(p['sol']),end=int(p.get('kulp_bitis') or p['sag']),brk=brk,
                        bp=kenar,t_lo=float(kenar+0.5*h),t_hi=float(p['hedef']),inval=float(p['kulp_dip']) if fk else float(kenar-0.3*h),egri=eg,kulp=kulp,
                        score=(8 if p.get('gevsek') else 58+(20 if st=='teyitli' else 0)+(5 if p.get('hacim_teyidi') else 0)+(4 if fk else 0)+min(8,int(10*u['r2']*u['bottom_frac'])))))
        break
    return out

def find_rounded(df,tf=None): return ham(df,tf)
