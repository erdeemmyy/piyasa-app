"""Motor-ABD sınaması 33 (ChatGPT denetimi issue #2, 19 Ara): portföy ölçümünün düzeltilmesi.
Eski ölçümler (odak_sinama.portfoy ve yerel çekirdekteki port): kapanışlar giriş sırasına göre işleniyordu (odak_sinama) ve özsermaye yalnız
kapanışlarda güncelleniyordu (ikisi de) → açık pozisyonların ara düşüşü görünmüyor, en büyük düşüş küçük çıkıyor.
Bu betik: kronolojik günlük adım (SPY işlem günleri), sırayla (1) o gün dolan yarı satış ve çıkışlar, (2) o günün girişleri, (3) tüm açık
pozisyonların kapanış fiyatıyla değerlenmesi. Para hesabı Decimal (28 hane, ROUND_HALF_EVEN; adet ve tutar yuvarlanmaz, rapor 2 haneye yuvarlar).
Havuz: canli_havuz.csv.gz = islemler_tsaday.csv.gz canlı satırları (hacimli 20g kırılım, hacimli tepe kırılımı, formasyon; 3 işlem gününde bir taranmış),
h2p ≥ 0,10, 1993+, dur = abd_liste.spy_alti_durum mantığı (normal / acik: SPY<200 & >50g / kapali: SPY<200 & <50g), score = canli_mtf G+H+A.
Kurallar (yayındaki): 2 hafta = her tarama günü hacim sırasında ilk 3, %1 risk; 2 ay = 3 günde bir 1. hisse, %2 risk (acik'ta %1); kapali'da AL yok;
tek işlem en çok özsermayenin %50'si; nakit yetmezse atlanır. Çıkışlar cikis_ek.oyna_g ile aynı kurallar (fiyat olayları olarak).
Maliyet: gidiş-dönüş oranının yarısı alışta, yarısı satışta (tutar üzerinden). Boşta nakit isteğe bağlı ^IRX (hazine bonosu) faizi.
Çıktılar: sonuc_mtm.json, mtm_defter.csv.gz (işlem defteri), mtm_ozsermaye.csv.gz (günlük özsermaye serileri)."""
import os, sys, json, time, urllib.request, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
from decimal import Decimal as Dm, getcontext, ROUND_HALF_EVEN
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.dirname(HERE))
import kisa_sinama as K
from tarihsel_sinama import veri
TE=K.TE; getcontext().prec=28; getcontext().rounding=ROUND_HALF_EVEN
UA={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)','Accept-Encoding':'gzip, deflate'}
D0=Dm(0)

def dm(x): return Dm(repr(float(x)))

def yol(k,dd,n,tk,h1sat,acilis=False):
    """Fiyat olayları: (giris_t, giris_f, h1_t, h1_f, cikis_t, cikis_f) ya da None. acilis=True: sinyalin ertesi günü açılıştan giriş."""
    g=k['ref']; st=k['stop']; t1=g+tk*(k['t1']-g); t2=g+tk*(k['t2']-g)
    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right'); O,H,L,C=dd.Open.values,dd.High.values,dd.Low.values,dd.Close.values
    E20=dd.EMA20.values; A=dd.ATR.values; ix=dd.index
    if i0>=len(C): return None
    if acilis:
        e=O[i0]
        if not (e>st) or e>=t1: return None
        gt=ix[i0]
    else: e=g; gt=ix[i0-1]
    h1=None; son=i0+n; iz=False; uz=False; i=i0
    def f(x,j): return (gt,e,h1[0] if h1 else None,h1[1] if h1 else None,ix[min(j,len(C)-1)],x)
    while i<min(son,len(C)):
        o,hh,l,c=O[i],H[i],L[i],C[i]
        if o<=st and not (acilis and i==i0): return f(o,i)
        if l<=st: return f(st,i)
        if not iz and hh>=t2:
            if h1 is None and h1sat: h1=(ix[i],t1)
            if c>E20[i]: iz=True; st=max(st,t1); son=max(son,i+1+n)
            else: return f(t2,i)
        elif h1 is None and h1sat and hh>=t1: h1=(ix[i],t1)
        if iz: st=max(st,c-2*A[i])
        i+=1
        if i==son and i<len(C):
            cb=C[i-1]
            if iz: return f(cb,i-1)
            if cb>g and not uz: uz=True; st=max(st,g); son=i+n; continue
            return f(cb,i-1)
    return None

def portfoy(T_,riskf,kapan,maliyet=0.002,nakit=False,irx=None,gunler=None,maxpay=Dm('0.5')):
    """T_: seçilmiş işlemler + olaylar. kapan: t -> kapanış Serisi. Dönüş: (günlük özsermaye float Serisi, defter listesi, atlanan sayısı)."""
    mh=dm(maliyet)/2; cash=Dm(1); acik=[]; curve={}; defter=[]; atl=0
    T_=T_.sort_values(['giris_t','sira']); recs=T_.to_dict('records'); j=0; n=len(recs)
    for d in gunler[gunler>=T_.giris_t.min()]:
        if nakit:
            r=irx.get(d)
            if r is not None and r==r: cash+=cash*dm(r)/Dm(100)/Dm(252)
        for p in list(acik):
            if p['h1_t'] is not None and p['h1_t']<=d and not p['h1ok']:
                q=p['adet']/2; tut=q*dm(p['h1_f']); m=tut*mh; cash+=tut-m; p['adet']-=q; p['gelir']+=tut-m; p['h1ok']=True
            if p['cikis_t']<=d:
                tut=p['adet']*dm(p['cikis_f']); m=tut*mh; cash+=tut-m; p['gelir']+=tut-m
                p['kar']=p['gelir']-p['tutar']; defter.append(p); acik.remove(p)
        while j<n and recs[j]['giris_t']<=d:
            k=recs[j]; j+=1
            if k['giris_t']<d: continue
            eq=cash+sum(p['adet']*p['son'] for p in acik)
            e=dm(k['giris_f']); rp=(e-dm(k['stop']))/e
            if rp<=0: continue
            pos=min(dm(riskf(k))*eq/rp,maxpay*eq); m=pos*mh
            if pos+m>cash: atl+=1; continue
            cash-=pos+m
            acik.append(dict(t=k['t'],gun=k['gun'],kaynak=k['kaynak'],giris_t=d,giris_f=k['giris_f'],stop=k['stop'],adet=pos/e,tutar=pos+m,
                             h1_t=k['h1_t'],h1_f=k['h1_f'],h1ok=False,cikis_t=k['cikis_t'],cikis_f=k['cikis_f'],gelir=D0,son=e))
        for p in acik:
            c=kapan[p['t']].get(d)
            if c is not None and c==c: p['son']=dm(c)
        curve[d]=float(cash+sum(p['adet']*p['son'] for p in acik))
    return pd.Series(curve),defter,atl

def eski_egri(defter,bas):
    """Eski ölçüm: özsermaye yalnız kapanış günlerinde (karşılaştırma için)."""
    s=sorted(defter,key=lambda p:p['cikis_t']); eq=1.0; c={pd.Timestamp(bas):1.0}
    for p in s: eq+=float(p['kar']); c[p['cikis_t']]=eq
    return pd.Series(c).groupby(level=0).last()

def ist(cv,a=None,b=None):
    if a: cv=cv[(cv.index>=a)&(cv.index<=b)]; cv=cv/cv.iloc[0]
    y=(cv.index[-1]-cv.index[0]).days/365.25
    return [round(100*(cv.iloc[-1]**(1/y)-1),1), round(100*(cv/cv.cummax()-1).min(),1)]
def aylik(cv): return cv.resample('ME').last().pct_change().dropna()
def nwt(x,lag=3):
    x=np.asarray(x,float); x=x[np.isfinite(x)]; n=len(x); e=x-x.mean(); v=(e@e)/n
    for k in range(1,lag+1): v+=2*(1-k/(lag+1))*(e[k:]@e[:-k])/n
    return round(float(x.mean()/np.sqrt(v/n)),2) if v>0 else None
def rap(cv,base=None):
    o=dict(tum=ist(cv),A_1993_2009=ist(cv,'1993-01-01','2009-12-31'),B_2010_2026=ist(cv,'2010-01-01','2026-12-31'),
           on_yil=[ist(cv,f'{d}-01-01',f'{d+9}-12-31')[0] for d in (1993,2000,2010,2020)])
    if base is not None:
        m=pd.concat([aylik(cv),aylik(base)],axis=1,sort=True).dropna(); o['nw_t_fark']=nwt(m.iloc[:,0]-m.iloc[:,1])
    return o

def sec_hafta(Y,N=3,key='hk'):
    Y=Y[Y.dur!='kapali'].sort_values(['gun',key],ascending=[True,False]).drop_duplicates(['t','gun'])
    return Y[Y.groupby('gun').cumcount()<N]
def sec_ay(Y,ara=3,key='hk',N=1):
    Y=Y[Y.dur!='kapali'].sort_values(['gun',key],ascending=[True,False]).drop_duplicates(['t','gun'])
    Y=Y[Y.groupby('gun').cumcount()<N]; sec=[]; son=-99
    for g,gg in Y.groupby('tp'):
        if g-son>=ara: sec+=list(gg.index); son=g
    return Y.loc[sec]

def sic_al(tk):
    """SEC SIC kodları (sektör momentumu için); önbellek sic.csv."""
    fn=os.path.join(HERE,'sic.csv')
    if os.path.exists(fn): return pd.read_csv(fn).set_index('t').sic.to_dict()
    cik={v['ticker']:v['cik_str'] for v in json.load(open(os.path.join(os.path.dirname(HERE),'cik_all.json'))).values()}; out={}
    for t in tk:
        c=cik.get(t) or cik.get(t.replace('-','.'))
        if not c: continue
        try:
            rq=urllib.request.Request(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json',headers=UA)
            raw=urllib.request.urlopen(rq,timeout=20).read()
            import gzip
            try: raw=gzip.decompress(raw)
            except OSError: pass
            s=json.loads(raw).get('sic')
            if s: out[t]=int(s)
        except Exception as ex: print('sic',t,type(ex).__name__)
        time.sleep(0.12)
    pd.DataFrame(dict(t=list(out),sic=list(out.values()))).to_csv(fn,index=False); return out

def olay(args):
    t,d,R,secs=args; out=[]
    try:
        dd=TE.ind(d)
        for k in R:
            for ad,(n,tk,h,ac) in secs.items():
                r=yol(k,dd,n,tk,h,ac)
                if r: out.append(dict(rid=k['rid'],sec=ad,giris_t=r[0],giris_f=r[1],h1_t=r[2],h1_f=r[3],cikis_t=r[4],cikis_f=r[5]))
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=spy.index
    X=pd.read_csv(os.path.join(HERE,'canli_havuz.csv.gz'),parse_dates=['gun']); X=X[X.t.isin(D.keys())].reset_index(drop=True); X['rid']=X.index
    # göreli güç: 126 işlem günü getirisi − SPY'ninki; sektör momentumu: aynı SIC 2 hane grubundaki hisselerin 126g ortalaması (grup <5 hisse ise SIC 1 hane)
    sp126=spy.Close.pct_change(126); R126={t:D[t].Close.pct_change(126) for t in X.t.unique()}
    X['rs']=[R126[t].get(g,np.nan)-sp126.get(g,np.nan) for t,g in zip(X.t,X.gun)]
    sic=sic_al(sorted(X.t.unique())); X['sic']=X.t.map(sic)
    Pan=pd.DataFrame({t:s for t,s in R126.items()}).reindex(gunler)
    grp={t:(f'{sic[t]//100:02d}' if t in sic else None) for t in R126}
    say=pd.Series([g for g in grp.values() if g]).value_counts(); grp={t:(g if g and say.get(g,0)>=5 else (g[0] if g else None)) for t,g in grp.items()}
    GM=pd.DataFrame({g:Pan[[t for t in Pan if grp.get(t)==g]].mean(axis=1) for g in set(v for v in grp.values() if v)})
    GR=GM.rank(axis=1,pct=True)
    X['sm']=[GR[grp[t]].get(g,np.nan) if grp.get(t) else np.nan for t,g in zip(X.t,X.gun)]
    print('rs dolu',X.rs.notna().mean().round(3),'sm dolu',X.sm.notna().mean().round(3),'sic',len(sic))
    r2h=lambda k:0.01; r2a=lambda k:0.02 if k['dur']=='normal' else 0.01
    TR=X[X.score!=-3]
    S={}  # ad -> (liste, seçim, çıkış, giriş açılış mı, maliyet, nakit)
    def ekle(ad,L,Y,cik,ac=False,mal=0.002,nk=False): S[ad]=(L,Y,cik,ac,mal,nk)
    for L,sel,cik,base in (('2a',sec_ay,(60,1.5,False),'2a canlı'),('2h',sec_hafta,(10,1.0,True),'2h canlı')):
        ekle(base,L,sel(X),cik)
        ekle(base+' · ertesi gün açılış',L,sel(X),cik,ac=True)
        ekle(base+' · maliyet %0,5',L,sel(X),cik,mal=0.005)
        ekle(base+' · trende karşı yok',L,sel(TR),cik)
        ekle(base+' · göreli güç sırası',L,sel(X,key='rs'),cik)
        ekle(base+' · göreli güç > SPY',L,sel(X[X.rs>0]),cik)
        ekle(base+' · sektör momentumu üst yarı',L,sel(X[X.sm>=0.5]),cik)
        ekle(base+' · sektör momentumu sırası',L,sel(X.assign(smk=X.sm.fillna(0)*100+X.hk/100),key='smk'),cik)
    ekle('2a aday: trende karşı yok + bono','2a',sec_ay(TR),(60,1.5,False),nk=True)
    ekle('2a aday · ertesi gün açılış','2a',sec_ay(TR),(60,1.5,False),ac=True,nk=True)
    ekle('2a aday · maliyet %0,5','2a',sec_ay(TR),(60,1.5,False),mal=0.005,nk=True)
    ekle('2h aday: 20g + hedef×2','2h',sec_hafta(X),(20,2.0,True))
    ekle('2h aday: 20g + hedef×2 + trende karşı yok + bono','2h',sec_hafta(TR),(20,2.0,True),nk=True)
    ekle('2h aday · ertesi gün açılış','2h',sec_hafta(TR),(20,2.0,True),ac=True,nk=True)
    ekle('2h aday · maliyet %0,5','2h',sec_hafta(TR),(20,2.0,True),mal=0.005,nk=True)
    cks={f'{n}_{tk}_{int(h)}_{int(ac)}':(n,tk,h,ac) for (_,_,(n,tk,h),ac,_,_) in S.values()}
    gerek=set().union(*[set(v[1].rid) for v in S.values()]); Z=X[X.rid.isin(gerek)]
    G={t:g.to_dict('records') for t,g in Z.groupby('t')}
    with cf.ProcessPoolExecutor() as ex: ol=[r for L_ in ex.map(olay,[(t,D[t],G[t],cks) for t in G],chunksize=2) for r in L_]
    OL=pd.DataFrame(ol); print('olay',len(OL),'sn',round(time.time()-t0))
    hk=pd.read_csv(os.path.join(HERE,'hedge_veri.csv.gz'),parse_dates=['Date']).set_index('Date')['^IRX'].dropna()
    irx=hk.reindex(gunler).ffill().to_dict(); kapan={t:D[t].Close.to_dict() for t in G}
    out=dict(tarih=str(pd.Timestamp.today().date()),havuz=int(len(X)),aciklama=__doc__.split('\n')[0]); egri={}; deft={}
    for ad,(L,Y,cik,ac,mal,nk) in S.items():
        key=f'{cik[0]}_{cik[1]}_{int(cik[2])}_{int(ac)}'
        T_=Y.merge(OL[OL.sec==key].drop(columns='sec'),on='rid'); T_['sira']=T_.groupby('gun').cumcount()
        cv,df,atl=portfoy(T_,r2a if L=='2a' else r2h,kapan,mal,nk,irx,gunler); egri[ad]=cv; deft[ad]=df
        print(ad,len(T_),len(df),atl,ist(cv))
        out[ad]=dict(liste=L,islem=int(len(df)),atlanan=int(atl),secilen=int(len(Y)),**rap(cv))
    for ad in out:
        if isinstance(out[ad],dict) and 'liste' in out[ad]:
            b=egri['2a canlı' if out[ad]['liste']=='2a' else '2h canlı']
            m=pd.concat([aylik(egri[ad]),aylik(b)],axis=1,sort=True).dropna(); out[ad]['nw_t_fark_canliya_gore']=nwt(m.iloc[:,0]-m.iloc[:,1])
    for ad in ('2a canlı','2h canlı','2a aday: trende karşı yok + bono','2h aday: 20g + hedef×2 + trende karşı yok + bono'):
        e=eski_egri(deft[ad],egri[ad].index[0]); out[ad]['eski_olcum_yalniz_kapanis']=dict(tum=ist(e),A_1993_2009=ist(e,'1993-01-01','2009-12-31'),B_2010_2026=ist(e,'2010-01-01','2026-12-31'))
    sp=spy.Close[spy.index>=egri['2a canlı'].index[0]]; sp=sp/sp.iloc[0]; egri['SPY toplam getiri (temettü dahil)']=sp
    out['SPY toplam getiri (temettü dahil)']=rap(sp)
    pd.DataFrame(egri).to_csv(os.path.join(HERE,'mtm_ozsermaye.csv.gz'),float_format='%.6f')
    rows=[]
    for ad in ('2a canlı','2h canlı','2a aday: trende karşı yok + bono','2h aday: 20g + hedef×2 + trende karşı yok + bono'):
        for p in deft[ad]:
            q=lambda x:str(x.quantize(Dm('0.000001'))) if isinstance(x,Dm) else x
            rows.append(dict(secenek=ad,t=p['t'],sinyal=p['gun'].date(),kaynak=p['kaynak'],giris_t=p['giris_t'].date(),giris_f=round(p['giris_f'],4),stop=round(p['stop'],4),
                             yari_satis_t=p['h1_t'].date() if p['h1_t'] is not None else None,yari_satis_f=round(p['h1_f'],4) if p['h1_f'] else None,
                             cikis_t=p['cikis_t'].date(),cikis_f=round(p['cikis_f'],4),tutar=q(p['tutar']),gelir=q(p['gelir']),kar=q(p['kar'])))
    pd.DataFrame(rows).to_csv(os.path.join(HERE,'mtm_defter.csv.gz'),index=False)
    out['sure_sn']=round(time.time()-t0)
    json.dump(out,open(os.path.join(HERE,'sonuc_mtm.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps({k:(v.get('tum'),v.get('A_1993_2009'),v.get('B_2010_2026')) for k,v in out.items() if isinstance(v,dict)},ensure_ascii=False,indent=0))
