"""Sınama 15: GitHub #6 (olağandışı opsiyon akışı) ve #7 (düşük oynaklık kırılımı). YALNIZ ARAŞTIRMA, AL-SAT'a bağlı değil.
Ön kayıt: docs/arastirma/opsiyon-onkayit-6-7.md (commit 9adacc9, sonuçlardan önce). Kurallar oradaki gibi; sapmalar aşağıda.
Çalıştırma: python engine/opsiyon/sina15_67.py   (Yahoo fiyatı /tmp/occ/fiyat_s15.pkl'e önbelleklenir)
Çıktı: veri/sonuc15_67.json (özet), veri/islemler15_67.csv.gz (anonim işlem defteri: hisse adı yok, yalnız sıra no).

Para: işlem sonuçları sente yuvarlanır (Decimal, ROUND_HALF_UP) ve sent tamsayısı olarak toplanır; model fiyatı kendisi float (BS).
Sapmalar (ön kayıtta yazmıyordu, sonuçtan önce burada sabitlendi):
- (3 hisselik deneme çalışmasından SONRA eklendi, ikincil) fark_taban: sinyal − aynı hisse/yön/vade/OTM'nin aynı dönemdeki tüm günleri. Neden: aynı ay kontrolü, sinyalden önceki günleri de seçer; kırılım gibi bir hareketten sonra gelen sinyallerde o hareketi kontrol grubuna yazar. Birincil karar yine ön kayıttaki kontrolle.
- IV 2025 öncesi haftalık: son bilinen değer ileri taşınır (en çok 10 seans). Giriş IV'si = sinyal gününün (D) IV'si.
- Model orta fiyatı < 0,05 $/hisse olan kontrat alınmaz (gerçekte işlem görmeyen kuruşluk opsiyon).
- Vade sonunda değer = içsel değer × 100 − 0,65 (pozitifse), makas yok.
- Kontrol: aynı hisse, aynı takvim ayı, o sinyalin (aynı yön) aktif olmadığı günler; ayda 3'ten az gün varsa yerine koyarak çekilir.
"""
import os,sys,json
from decimal import Decimal,ROUND_HALF_UP
import numpy as np,pandas as pd
from scipy.special import ndtr
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
VD=os.path.join(HERE,'veri')
KOM=0.65; TAVAN=500.0
BUCK={'7-14':(7,14,10),'15-30':(15,30,22),'31-60':(31,60,45),'61-90':(61,90,75)}
MON={0.0:0.04,0.05:0.06,0.10:0.10}            # OTM oranı → makas (orta fiyata oranla)
DILIM=[25,50,100,200,300,500]
rng=np.random.default_rng(7)      # bootstrap
rk=np.random.default_rng(7)       # kontrol günleri (20 Ara 2. tur: ayrı üreteç → stres çalışmalarında aynı tarih kümeleri)
STRES=float(os.environ.get('S15_STRES','1'))   # giriş primi çarpanı (ChatGPT #7 yorumu 7878868990: 1.10 / 1.25)
EK='' if STRES==1 else f'_s{int(round(STRES*100))}'

def sent(x): return None if not np.isfinite(x) else int((Decimal(str(round(float(x),6)))*100).quantize(Decimal('1'),rounding=ROUND_HALF_UP))

# ---------- veri
iv=pd.read_csv(os.path.join(VD,'iv.csv.gz'),parse_dates=['date'])
T=sorted(iv.t.unique())
if os.environ.get('S15_DENE'): T=T[:int(os.environ['S15_DENE'])]
cache=f'/tmp/occ/fiyat_s15_{len(T)}.pkl'
if os.path.exists(cache): P=pd.read_pickle(cache)
else:
    import yfinance as yf
    P=yf.download(T,start='2018-01-01',end='2026-12-19',auto_adjust=True,progress=False,threads=True); P.to_pickle(cache)
O,Hh,L,C=(P[k].reindex(columns=T) for k in ('Open','High','Low','Close'))
idx=pd.DatetimeIndex(pd.to_datetime(C.index)).tz_localize(None);
for z in (O,Hh,L,C): z.index=idx
ivw=iv.pivot_table(index='date',columns='t',values='iv').reindex(columns=T)
IV=ivw.reindex(ivw.index.union(idx)).ffill(limit=10).reindex(idx)
dates=idx; N=len(dates)
E=pd.read_csv(os.path.join(VD,'earnings.csv.gz'),parse_dates=['date'])
ear={t:np.sort(g.date.values) for t,g in E.groupby('t')}

# ---------- sinyaller (D günü kapanışında bilinen veri)
lr=np.log(C).diff(); hv20=lr.rolling(20).std(); hv100=lr.rolling(100).std()
B2=(hv20/hv100<0.7)
q20=IV.shift(1).rolling(252,min_periods=120).quantile(0.2); B1=(IV<=q20)&IV.notna()
hi20=Hh.shift(1).rolling(20).max(); lo20=L.shift(1).rolling(20).min()
B3c=C>hi20; B3p=C<lo20
from occ import yukle
x=yukle(); x=x[x.t.isin(T)].copy(); x['v']=x.c+x.p
V=x.pivot_table(index='tarih',columns='t',values='v').reindex(columns=T)
CC=x.pivot_table(index='tarih',columns='t',values='c').reindex(columns=T)
cp=CC/V; v20=V.shift(1).rolling(20,min_periods=15).mean(); cp20=cp.shift(1).rolling(20,min_periods=15).mean()
A1=(V>=3*v20); A2c=(cp-cp20>=0.20); A2p=(cp-cp20<=-0.20)
def al(z): return z.reindex(idx).fillna(False).astype(bool)
A1,A2c,A2p=al(A1),al(A2c),al(A2p)
occ_ilk=V.index.min()+pd.Timedelta(days=35)   # 20 seans pencere dolduktan sonra
SIG={  # ad: {yön: bool tablo}
 'A1':{'call':A1,'put':A1},'A2':{'call':A2c,'put':A2p},'A3':{'call':A1&A2c,'put':A1&A2p},
 'B1':{'call':B1,'put':B1},'B2':{'call':B2,'put':B2},'B3':{'call':B3c,'put':B3p},
 'B1+B2':{'call':B1&B2,'put':B1&B2},'B1+B3':{'call':B1&B3c,'put':B1&B3p},'B2+B3':{'call':B2&B3c,'put':B2&B3p},
 'B4':{'call':B1&B2&B3c,'put':B1&B2&B3p}}
SIG['A3∩B4']={d:SIG['A3'][d]&SIG['B4'][d] for d in ('call','put')}

# ---------- her (hisse, giriş günü, yön, vade dilimi, OTM) için model işlem sonucu: bir kez hesapla
def bs(S,K,Tt,s,call):
    Tt=np.maximum(Tt,1e-9); v=s*np.sqrt(Tt); d1=(np.log(S/K)+0.5*v*v)/v; d2=d1-v
    return S*ndtr(d1)-K*ndtr(d2) if call else K*ndtr(-d2)-S*ndtr(-d1)
dn=dates.values.astype('datetime64[D]')
def vade(e,b):
    lo,hi,tg=BUCK[b]; d0=dn[e]; t=d0+np.timedelta64(tg,'D')
    r=int((t.astype('datetime64[D]').astype('int64')-1)%7)   # 1970-01-02 cuma → r=0
    f=t+np.timedelta64(-r if r<=3 else 7-r,'D')              # en yakın cuma
    g=int((f-d0).astype(int))
    if g<lo: f=f+np.timedelta64(7,'D')
    if g>hi: f=f-np.timedelta64(7,'D')
    x_=np.searchsorted(dn,f,side='right')-1
    return f,x_
VX={b:[vade(e,b) for e in range(N)] for b in BUCK}
son_tarih=dn[-1]
REC=[]   # her işlem için satır
ARR={}   # (b,m,dir) → dict of arrays shape (ntick, N)
for b in BUCK:
    fr=np.array([v[0] for v in VX[b]]); xi=np.array([v[1] for v in VX[b]])
    ok_e=(fr<=son_tarih)&(xi>np.arange(N))
    Lmax=int((xi-np.arange(N))[ok_e].max())+1
    for m,sp in MON.items():
        for yon in ('call','put'):
            cl=yon=='call'
            cost=np.full((len(T),N),np.nan); hold=cost.copy(); x2=cost.copy(); mx=cost.copy(); fin=cost.copy(); tch=np.zeros((len(T),N),bool); bil=np.zeros((len(T),N),bool)
            for k,t in enumerate(T):
                o=O[t].values; c=C[t].values; h=Hh[t].values; l=L[t].values; s=IV[t].values
                for e in np.where(ok_e)[0]:
                    if e==0: continue
                    D=e-1; S0=o[e]; s0=s[D]
                    if not(np.isfinite(S0) and np.isfinite(s0) and s0>0): continue
                    K=S0*(1+m) if cl else S0*(1-m)
                    T0=(fr[e]-dn[e]).astype(int)/365.0
                    mid=bs(S0,K,T0,s0,cl)
                    if mid<0.05: continue
                    giris=mid*(1+sp/2)*STRES*100+KOM
                    j=np.arange(e,xi[e]+1); cj=c[j]; sj=s[j]
                    if not np.isfinite(cj).all(): continue
                    sj=np.where(np.isfinite(sj),sj,s0)
                    Tj=(fr[e]-dn[j]).astype(int)/365.0
                    val=bs(cj,K,Tj,sj,cl)*(1-sp/2)*100
                    ic=max(cj[-1]-K,0) if cl else max(K-cj[-1],0)
                    val[-1]=ic*100
                    net=np.where(val>KOM,val-KOM,0.0)
                    ex=extr=(h[j] if cl else l[j]); ex=np.where(np.isfinite(ex),ex,cj)
                    vt=bs(ex,K,np.maximum(Tj,0),sj,cl)*(1-sp/2)*100-KOM
                    hit=np.where(net>=2*giris)[0]
                    cost[k,e]=giris; fin[k,e]=net[-1]; hold[k,e]=net[-1]-giris
                    x2[k,e]=(net[hit[0]] if len(hit) else net[-1])-giris
                    mx[k,e]=net.max()/giris; tch[k,e]=(vt>=2*giris).any() or len(hit)>0
                    ea=ear.get(t)
                    if ea is not None:
                        u=np.searchsorted(ea,dn[e]); bil[k,e]=u<len(ea) and ea[u]<=min(fr[e],dn[e]+np.timedelta64(60,'D'))
            ARR[(b,m,yon)]=dict(cost=cost,hold=hold,x2=x2,mx=mx,fin=fin,tch=tch,bil=bil)
            print('hesaplandı',b,m,yon,int(np.isfinite(cost).sum()),flush=True)

# ---------- sinyal günleri (tekrar ayıklama 5 seans) ve kontroller
def gunler(tab,bas,bit):
    out=[]
    for k,t in enumerate(T):
        a=tab[t].values; son=-99
        for i in np.where(a)[0]:
            if i+1>=N or dates[i]<bas or dates[i]>bit: continue
            if i-son<=5: continue
            son=i; out.append((k,i+1))        # giriş = D+1
    return out
def kontrol(tab,sg):
    a=tab.values; ym=dates.year*12+dates.month; out=[]
    for k,e in sg:
        D=e-1; c=np.where((ym==ym[D])&(~a[:,k]))[0]+1; c=c[(c<N)&(c!=e)]
        out.append(list(rk.choice(c,3,replace=len(c)<3)) if len(c) else [])
    return out
TABAN={}
def taban(b,m,yon,don,bas,bit):
    key=(b,m,yon,don)
    if key not in TABAN:
        A=ARR[(b,m,yon)]; w=(dates>=bas)&(dates<=bit); c=A['cost'][:,w]; h=A['hold'][:,w]
        ok=np.isfinite(c)&(c<=TAVAN); TABAN[key]=np.array([h[k][ok[k]].mean() if ok[k].any() else np.nan for k in range(len(T))])
    return TABAN[key]
def satirlar(sg,ktr,yon,don,bas,bit):
    rows=[]
    for n,((k,e),kl) in enumerate(zip(sg,ktr)):
        for grp,ee in [('sinyal',[e])]+[('kontrol',kl)]:
            for e2 in ee:
                for b in BUCK:
                    for m in MON:
                        A=ARR[(b,m,yon)]; cst=A['cost'][k,e2]
                        if not np.isfinite(cst) or cst>TAVAN: continue
                        rows.append((n,grp,str(dates[e2].date()),yon,b,m,sent(cst),sent(A['hold'][k,e2]),sent(A['x2'][k,e2]),
                                     round(float(A['mx'][k,e2]),3),bool(A['tch'][k,e2]),bool(A['bil'][k,e2]),k,sent(taban(b,m,yon,don,bas,bit)[k])))
    return rows
def ozet(df):
    if len(df)==0: return None
    h=df.hold.values/100; srt=np.sort(h)
    s=(df.sort_values('giris').hold<0).astype(int).values; seri=0; c_=0
    for v in s: c_=c_+1 if v else 0; seri=max(seri,c_)
    mxx=df.mx.values; fn=(df.hold+df.cost).values
    return dict(n=len(df),ort=round(h.mean(),2),medyan=round(float(np.median(h)),2),x2_ort=round(df.x2.mean()/100,2),
        net2x=round((mxx>=2).mean()*100,1),net3x=round((mxx>=3).mean()*100,1),net5x=round((mxx>=5).mean()*100,1),net10x=round((mxx>=10).mean()*100,1),
        dokunma2x=round(df.tch.mean()*100,1),tam_kayip=round((fn<=0).mean()*100,1),en_uzun_zarar=int(seri),
        en_iyi3_haric=round(srt[:-3].mean(),2) if len(h)>3 else None,ort_maliyet=round(df.cost.mean()/100,2),
        getiri_ort_pct=round(float((df.hold/df.cost).mean()*100),1),getiri_medyan_pct=round(float((df.hold/df.cost).median()*100),1))
def fark(df,rep=2000):
    s=df[df.grp=='sinyal']; c=df[df.grp=='kontrol']
    if len(s)<20 or len(c)<20: return None
    gs=s.groupby('n').hold.agg(['sum','count']); gc=c.groupby('n').hold.agg(['sum','count'])
    G=gs.join(gc,lsuffix='_s',rsuffix='_c',how='outer').fillna(0); a=G.values
    d0=a[:,0].sum()/a[:,1].sum()-a[:,2].sum()/a[:,3].sum()
    bt=[]
    for _ in range(rep):
        z=a[rng.integers(0,len(a),len(a))]
        if z[:,1].sum()>0 and z[:,3].sum()>0: bt.append(z[:,0].sum()/z[:,1].sum()-z[:,2].sum()/z[:,3].sum())
    lo,hi=np.percentile(bt,[2.5,97.5])
    return dict(fark=round(float(d0)/100,2),ga_alt=round(float(lo)/100,2),ga_ust=round(float(hi)/100,2))

def fark_taban(df,rep=2000):   # İKİNCİL (sonradan): sinyal − aynı hisse/yön/vade/OTM'nin dönemdeki tüm günleri
    s=df[df.grp=='sinyal'].assign(d=lambda z:z.hold-z.taban).dropna(subset=['d'])
    if len(s)<20: return None
    g=s.groupby('n').d.agg(['sum','count']).values; d0=g[:,0].sum()/g[:,1].sum()
    bt=[(lambda z:z[:,0].sum()/z[:,1].sum())(g[rng.integers(0,len(g),len(g))]) for _ in range(rep)]
    lo,hi=np.percentile(bt,[2.5,97.5]); return dict(fark=round(float(d0)/100,2),ga_alt=round(float(lo)/100,2),ga_ust=round(float(hi)/100,2))
DON={'7':[('gelistirme','2019-02-01','2024-12-31'),('gorulmemis','2025-01-01','2026-11-30')],
     '6':[('2025','2025-01-01','2025-12-31'),('2026','2026-01-01','2026-11-30')]}
SON={}; TUM=[]
for ad,d in SIG.items():
    seri='6' if ad.startswith('A') else '7'
    for yon in ('call','put'):
        R=[]
        for don,bas,bit in DON[seri]:
            bas_=max(pd.Timestamp(bas),occ_ilk) if seri=='6' else pd.Timestamp(bas)
            sg=gunler(d[yon],bas_,pd.Timestamp(bit)); ktr=kontrol(d[yon],sg)
            rr=pd.DataFrame(satirlar(sg,ktr,yon,don,bas_,pd.Timestamp(bit)),columns=['n','grp','giris','yon','vade','otm','cost','hold','x2','mx','tch','bil','k','taban'])
            rr['donem']=don; rr['n']=rr.n.astype(str)+don; R.append(rr)
        R=pd.concat(R); R['sinyal']=ad; R['bil']=R.bil.astype(bool); R['tch']=R.tch.astype(bool); TUM.append(R)
        s=R[R.grp=='sinyal']; c=R[R.grp=='kontrol']
        out=dict(sinyal=ozet(s),kontrol=ozet(c),fark=fark(R),fark_taban=fark_taban(R),sinyal_gun=int(s.n.nunique()))
        for don,_,_ in DON[seri]:
            q=R[R.donem==don]; out[don]=dict(sinyal=ozet(q[q.grp=='sinyal']),kontrol=ozet(q[q.grp=='kontrol']),fark=fark(q,500),fark_taban=fark_taban(q,500))
        out['dilim']={f'≤{v}':dict(s=ozet(s[(s.cost>p*100)&(s.cost<=v*100)]),k=ozet(c[(c.cost>p*100)&(c.cost<=v*100)])) for p,v in zip([0]+DILIM[:-1],DILIM)}
        out['vade']={b:dict(s=ozet(s[s.vade==b]),k=ozet(c[c.vade==b])) for b in BUCK}
        out['otm']={str(m):dict(s=ozet(s[s.otm==m]),k=ozet(c[c.otm==m])) for m in MON}
        out['bilanco']={'var':dict(s=ozet(s[s.bil]),k=ozet(c[c.bil])),'yok':dict(s=ozet(s[~s.bil]),k=ozet(c[~c.bil]))}
        f=out['fark']; d1,d2=(out[x[0]]['fark'] for x in DON[seri])
        out['isler']=bool(f and f['ga_alt']>0 and d1 and d2 and d1['fark']>0 and d2['fark']>0)
        SON[f'{ad}_{yon}']=out
        print(ad,yon,'n',out['sinyal_gun'],'fark',f,'|',d1 and d1['fark'],d2 and d2['fark'],'işler' if out['isler'] else '','| taban',out['fark_taban'],flush=True)

# kapsama: ≤500 $ kontrat payı (tüm aday günler)
kap={}
for (b,m,yon),A in ARR.items():
    c=A['cost']; v=np.isfinite(c); kap[f'{b}|{m}|{yon}']=round(float((c[v]<=TAVAN).mean()*100),1) if v.any() else None
SON['kapsama_500']=kap
json.dump(SON,open(os.path.join(VD,f'sonuc15_67{EK}.json'),'w'),ensure_ascii=False,indent=1)
D=pd.concat(TUM); D['hisse_no']=D.k; D.drop(columns=['k']).to_csv(os.path.join(VD,f'islemler15_67{EK}.csv.gz'),index=False)
print('bitti')
