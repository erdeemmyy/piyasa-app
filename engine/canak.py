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

def ham(df,tf=None):
    """formasyon.py çıktısı (değiştirilmemiş kayıtlar)."""
    k=TFK.get(tf)
    if not k: return F.find_rounded(df)
    pv=F.zigzag(df,k=2.5); cups=F.cup_with_handle(df,pv,**k['cup'])
    rbs=[r for r in F.rounding_bottom(df,pv,**k['rb']) if all(r['sag']<c['sol'] or r['sol']>c['sag'] for c in cups)]
    return sorted(cups+rbs,key=lambda p:p['sol'])

def bul(df,tf=None):
    """En güncel geçerli fincan–kulp / çanak, uygulamanın kayıt biçiminde (en çok 1 kayıt)."""
    n=len(df)
    if n<40: return []
    try: L=ham(df,tf)
    except Exception: return []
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
        xs,ys=F.curve_points(df,p,n=28); eg=[]
        for x,y in zip(xs,ys):
            i=int(round(float(x)))
            if not eg or i>eg[-1][0]: eg.append((i,float(y)))
        kulp=None
        if fk:
            x2=brk if brk is not None else p['kulp_bitis']; y2=kenar if brk is not None else float(C[p['kulp_bitis']])
            cx,cy=F._smooth_handle(p['sag'],kenar,p['kulp_dip_idx'],float(p['kulp_dip']),x2,y2,n=8); kulp=[]
            for x,y in zip(cx,cy):
                i=int(round(float(x)))
                if not kulp or i>kulp[-1][0]: kulp.append((i,float(y)))
        u=p['u']
        out.append(dict(type='cup' if fk else 'rbot',name='Fincan–kulp' if fk else 'Çanak',bull=True,state=st,vol=bool(p.get('hacim_teyidi')),start=int(p['sol']),end=int(p.get('kulp_bitis') or p['sag']),brk=brk,
                        bp=kenar,t_lo=float(kenar+0.5*h),t_hi=float(p['hedef']),inval=float(p['kulp_dip']) if fk else float(kenar-0.3*h),egri=eg,kulp=kulp,
                        score=58+(20 if st=='teyitli' else 0)+(5 if p.get('hacim_teyidi') else 0)+(4 if fk else 0)+min(8,int(10*u['r2']*u['bottom_frac']))))
        break
    return out

def find_rounded(df,tf=None): return ham(df,tf)
