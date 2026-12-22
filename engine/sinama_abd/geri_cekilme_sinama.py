"""Sınama 44: lider hissede kısa geri çekilme alımı (röportajdaki yarışmacının yöntemi; kurallar ÜÇÜNCÜ TARAF yazılı özetlerden, videonun kendisi izlenemedi).
Çalıştırma: kol/motor-abd dalındaki engine/ içinde; önce geri_cekilme_indir.py u0 ve u2, sonra bu betik (u0 | u2). Veri klasörü LK_VERI (varsayılan /tmp/lk).
Yalnız rapor; kurala hiçbir şey bağlanmaz. Tanımlar sonuçtan ÖNCE yazıldı.
Lider: 21/63/126 günlük getirinin evren içi yüzdelik sırasının en iyisi ≥ 0,90; ADR20 (ortalama H/L−1) ≥ %4; 20g ort. işlem tutarı ≥ 10 milyon $; kapanış > EMA50;
  EMA9 > EMA21; EMA21 5 gün öncesinden yüksek. Geri çekilme: son 10 günün en yükseği 2-7 işlem günü önce; o tepeden beri dip ≤ EMA9.
Piyasa süzgeci: QQQ kapanışı > EMA50 (kaynaklardan biri böyle yazıyor).
Giriş biçimleri:
  K  = dip günü EMA9'a değip (dip ≤ EMA9) EMA9 ve EMA21 üstünde, dünkü kapanışın üstünde kapanır; o KAPANIŞTA alınır, stop o günün dibi.
  KA = aynı sinyal, ERTESİ AÇILIŞTA alınır (uygulamanın gece listesiyle yapılabilecek olan).
  S  = geri çekilme sürerken (kapanış ≥ 0,98·EMA21) ertesi gün önceki günün tepesi aşılınca alınır (açılış tepe + 0,5 ADR üstündeyse alınmaz); stop giriş − 0,5 ADR.
       Günlük mumda giriş mi stop mu önce geldi bilinmez → iki sınır: S- (o gün dip ≤ stop ise stop oldu) ve S+ (yalnız kapanış ≤ stop ise stop oldu).
Çıkış: +3R'de yarısı satılır ve stop girişe çekilir (ertesi günden geçerli); kalan, kapanış EMA9 altına inince kapanışta satılır. Aynı gün stop ve hedef → stop.
Portföy: günde en çok 3 yeni (63g getiri sırası), işlem başına %0,5 risk, tek hisse en çok %50, kaldıraç yok, gidiş-dönüş maliyet %0,2, boşta bono (portfoy_mtm.portfoy).
Duyarlılık (K ve KA): çıkış EMA21; kısmi satış yok; süzgeç yok; ADR ≥3 / ≥5; risk %1. Plasebo: aynı ayda aynı sayıda, aynı lider + süzgeç koşulundaki rastgele gün, aynı çıkış.
R istatistiği: maliyet dahil (R = net getiri / ilk risk), t aylara kümelenmiş. Pencereler: 2010-2026 ana, 2017-2026 yakın, 1996-2009 kontrol."""
import sys,os,json,time,warnings,multiprocessing as mp; warnings.filterwarnings('ignore')
W=os.path.dirname(os.path.abspath(__file__))+'/'; VK=os.environ.get('LK_VERI','/tmp/lk'); sys.path[:0]=[W,os.path.dirname(W[:-1])]
import numpy as np, pandas as pd
import portfoy_mtm as PM
EV=sys.argv[1]; COST=0.002
D=pd.read_pickle(f'{VK}/{EV}.pkl'); D0=pd.read_pickle(f'{VK}/u0.pkl') if EV!='u0' else D
SPY,QQQ=D0['SPY'],D0['QQQ']; G=SPY.index; N=len(G)
q=QQQ.Close.reindex(G); REJ=(q>q.ewm(span=50,adjust=False).mean()).to_numpy()
T=[t for t in D if t not in('SPY','QQQ')]
if EV=='u2':
    DU=pd.read_csv(W+'sp500_fiyat_durum.csv.gz',parse_dates=['bas','bit']); UY={t:np.zeros(N,bool) for t in T}
    for r in DU[DU.fiyatli].itertuples():
        if r.t in UY: UY[r.t]|=np.asarray((G>=r.bas)&((G<r.bit) if r.bit==r.bit else True))
else: UY={t:np.ones(N,bool) for t in T}
ema=lambda s,n:s.ewm(span=n,adjust=False).mean()
F={}; R3={21:{},63:{},126:{}}
for t in T:
    d=D[t]; d=d[(d.Volume>0)|True].reindex(G); C=d.Close; v=C.first_valid_index()
    if v is None: continue
    e9,e21,e50=[ema(C,n).where(C.notna()).to_numpy() for n in (9,21,50)]
    F[t]=dict(O=d.Open.to_numpy(),H=d.High.to_numpy(),L=d.Low.to_numpy(),C=C.to_numpy(),e9=e9,e21=e21,e50=e50,adr=(d.High/d.Low-1).rolling(20).mean().to_numpy(),
              dv=(C*d.Volume).rolling(20).mean().to_numpy(),old=C.notna().cumsum().to_numpy())
    for n in R3: R3[n][t]=C.pct_change(n,fill_method=None).where(UY[t]).to_numpy()
T=list(F); RK=[pd.DataFrame(R3[n],index=G).rank(axis=1,pct=True) for n in R3]; EN=pd.concat(RK).groupby(level=0).max(); M63=pd.DataFrame(R3[63],index=G)
lag=lambda x,k:np.r_[np.full(k,np.nan),x[:-k]]
def cikis(f,i0,e,st,ema_c,kismi,ayni=None):
    """i0: girişten sonraki ilk tam gün. ayni: 'gun' ise giriş günü stop oldu."""
    O,H,L,C=f['O'],f['H'],f['L'],f['C']; E=f[ema_c]; h=None; r=e-st; hd=e+3*r; s=st; son=None
    for i in range(i0,N):
        if C[i]!=C[i]:
            if son is not None and i-son>10: return h,son,C[son],'kapanis',False
            continue
        son=i
        if O[i]<=s: return h,i,O[i],'acilis',False
        if L[i]<=s: return h,i,s,'gun',False
        if kismi and h is None and H[i]>=hd: h=(i,max(O[i],hd)); yeni=max(s,e)
        else: yeni=s
        if C[i]<E[i]: return h,i,C[i],'kapanis',False
        s=yeni
    return (h,son,C[son],'kapanis',son>=N-3) if son is not None else None
def sinyal(ad,adr=0.04,rej=True,plasebo=None):
    out=[]; hav=[]
    for t in T:
        f=F[t]; O,H,L,C=f['O'],f['H'],f['L'],f['C']; c1=lag(C,1)
        lid=(EN[t].to_numpy()>=0.90)&(f['adr']>=adr)&(f['dv']>=1e7)&(C>f['e50'])&(f['e9']>f['e21'])&(f['e21']>lag(f['e21'],5))&(f['old']>=150)&UY[t]
        if rej: lid&=REJ
        Hs=pd.Series(H); ta=(9-Hs.rolling(10).apply(np.argmax,raw=True)).to_numpy()
        ld=np.flatnonzero(lid&(ta>=2)&(ta<=7)) if plasebo is None else np.flatnonzero(lid)
        m=M63[t].to_numpy()
        for j in ld:
            if plasebo is None:
                a=j-int(ta[j])
                if np.nanmin((L-f['e9'])[a:j+1])>0: continue
            if ad in('K','KA'):
                if plasebo is None and not (L[j]<=f['e9'][j] and C[j]>f['e9'][j] and C[j]>f['e21'][j] and C[j]>c1[j]): continue
                if plasebo is not None and not C[j]>f['e9'][j]: continue
                st=L[j]; 
                if ad=='K': e,ge,gi=C[j],'kapanis',j
                else:
                    if j+1>=N or not O[j+1]>st: continue
                    e,ge,gi=O[j+1],'acilis',j+1
                if not (e-st)/e>0.003: continue
                out.append((t,j,gi,ge,e,st,m[j],None))
            else:
                if j+1>=N or not C[j]>=0.98*f['e21'][j]: continue
                A=f['adr'][j]; k=j+1
                if not H[k]>H[j] or O[k]>H[j]*(1+0.5*A): continue
                e=max(O[k],H[j]); st=e*(1-0.5*A); ay=(L[k]<=st) if ad=='S-' else (C[k]<=st)
                out.append((t,j,k,'acilis',e,st,m[j],bool(ay)))
    return pd.DataFrame(out,columns=['t','j','gi','giris_an','giris_f','stop','m63','ay'])
def tamamla(X,ema_c='e9',kismi=True):
    rows=[]
    for k in X.itertuples():
        f=F[k.t]
        if k.ay is True: c=(None,k.gi,k.stop,'gun',False)
        elif k.giris_an=='acilis' and k.ay is None: c=cikis(f,k.gi,k.giris_f,k.stop,ema_c,kismi)
        else: c=cikis(f,k.gi+1,k.giris_f,k.stop,ema_c,kismi)
        if c is None: continue
        h,ci,cf,an,acik=c; g=((h[1]+cf)/2 if h else cf)/k.giris_f-1-COST
        rows.append((G[k.gi],G[h[0]] if h else None,h[1] if h else None,G[ci],cf,an,acik,g/((k.giris_f-k.stop)/k.giris_f),g,ci-k.gi,k.Index))
    Y=pd.DataFrame(rows,columns=['giris_t','h1_t','h1_f','cikis_t','cikis_f','cikis_an','acik','R','g','sure','ix']).set_index('ix').join(X)
    Y['gun']=G[Y.j]; Y['kaynak']='geri'; Y=Y.sort_values(['gun','m63'],ascending=[True,False]); 
    # aynı hissede açık işlem varken yeniden alma yok
    son={}; tut=[]
    for r in Y.itertuples():
        ok=son.get(r.t,pd.Timestamp(0))<r.giris_t; tut.append(ok)
        if ok: son[r.t]=r.cikis_t
    return Y[tut]
def sec(Y,n=3,rng=None):
    Y=Y.copy(); Y['sira']=Y.groupby('gun').cumcount(); Y=Y[Y.sira<n]; Y['h1_t']=[None if x is None or x!=x else x for x in Y.h1_t.astype(object)]; return Y
hv=pd.read_csv(W+'hedge_veri.csv.gz',parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(G).ffill().shift(1).to_dict()
PEN={'2010-2026':('2010-01-01','2026-12-31'),'2017-2026':('2017-01-01','2026-12-31'),'1996-2009':('1996-01-01','2009-12-31')}
def rist(Y,a,b):
    y=Y[(Y.gun>=a)&(Y.gun<=b)]
    if len(y)<20: return dict(n=len(y))
    m=y.groupby(y.gun.dt.to_period('M')).R.agg(['sum','size']); mu=y.R.mean(); z=m['sum']-mu*m['size']; se=np.sqrt((z**2).sum())/len(y)
    return dict(n=len(y),kazanan=round(100*(y.R>0).mean(),1),ortR=round(mu,3),t=round(mu/se,2),ort_kazanc=round(y.R[y.R>0].mean(),2),ort_kayip=round(y.R[y.R<=0].mean(),2),getiri=round(100*y.g.mean(),2),stop=round(100*((y.giris_f-y['stop'])/y.giris_f).median(),2),sure=round(y.sure.mean(),1),enb5=round(100*y.R.nlargest(max(1,len(y)//20)).sum()/abs(y.R.sum()),0))
def port(Y,risk,bas):
    kp={t:pd.Series(F[t]['C'],index=G).dropna().to_dict() for t in Y.t.unique()}
    y=Y[Y.gun>=bas]; cv,df,atl=PM.portfoy(y,lambda k:risk,kp,COST,True,hv,G,); return cv,len(df),atl
def kos(a):
    ad,giris,kw,ek,risk,eski,pl=a; t0=time.time()
    X=sinyal(giris,**kw); 
    if pl is not None:
        P=sinyal(giris,plasebo=True,**kw); rg=np.random.default_rng(pl); Xm=pd.Series(G[X.j]).dt.to_period('M').value_counts(); P['ay_']=pd.Series(G[P.j]).dt.to_period('M').to_numpy()
        X=pd.concat([g.sample(min(len(g),int(Xm.get(m,0))),random_state=int(rg.integers(1e9))) for m,g in P.groupby('ay_') if Xm.get(m,0)>0]).drop(columns='ay_').reset_index(drop=True)
    Y=sec(tamamla(X,**ek)); o=dict(sinyal=len(X),R={p:rist(Y,*w) for p,w in PEN.items()})
    cv,n,atl=port(Y,risk,'1996-01-01' if eski else '2010-01-01'); o['portfoy']={p:PM.ist(cv,*w) for p,w in PEN.items() if eski or p!='1996-2009'}; o['islem']=n; o['nakit_atlanan']=atl; o['sn']=round(time.time()-t0)
    return ad,o,cv
if __name__=='__main__':
    t0=time.time(); J=[]
    for g in ('K','KA','S-','S+'): J.append((g+' ana',g,{}, {},0.005,True,None))
    for g in ('K','KA'):
        J+=[(g+' çıkış EMA21',g,{},{'ema_c':'e21'},0.005,False,None),(g+' kısmi satış yok',g,{},{'kismi':False},0.005,False,None),(g+' süzgeç yok',g,{'rej':False},{},0.005,False,None),
            (g+' ADR≥3',g,{'adr':0.03},{},0.005,False,None),(g+' ADR≥5',g,{'adr':0.05},{},0.005,False,None),(g+' risk %1',g,{},{},0.01,False,None)]
        J+=[(f'{g} plasebo {i}',g,{},{},0.005,False,i) for i in range(10)]
    with mp.get_context('fork').Pool(4) as p: res=p.map(kos,J,chunksize=1)
    out={a:o for a,o,_ in res}; pd.DataFrame({a:c for a,_,c in res if 'plasebo' not in a}).to_pickle(f'{VK}/egri_{EV}.pkl')
    s=SPY.Close; out['SPY al-tut']=dict(portfoy={p:PM.ist(s,*w) for p,w in PEN.items()})
    json.dump(out,open(f'{VK}/sonuc_{EV}.json','w'),ensure_ascii=False,indent=1,default=str)
    for a,o in out.items(): print(a,o['portfoy'],o.get('islem'),o.get('nakit_atlanan'),{k:v for k,v in o.get('R',{}).items() if k!='2017-2026'} if 'plasebo' not in a else o['R']['2010-2026'])
    print('sn',round(time.time()-t0))
