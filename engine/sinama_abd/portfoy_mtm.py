"""Motor-ABD sınaması 33 (ChatGPT denetimi issue #2, 19 Ara): portföy ölçümünün düzeltilmesi. Sürüm 3 (yorum 7873205067): dönem sonunda açık işlemler
elenmez (son kapanışla, defterde donem_sonu_acik), bono faizi önceki seansın ^IRX oranıyla, 2 ayda kısmi alım seçeneği, tarama fazları, kayıt sayımı.
Eski ölçümler (odak_sinama.portfoy ve yerel çekirdekteki port): kapanışlar giriş sırasına göre işleniyordu (odak_sinama) ve özsermaye yalnız
kapanışlarda güncelleniyordu (ikisi de) → açık pozisyonların ara düşüşü görünmüyor, en büyük düşüş küçük çıkıyor.
Bu betik (sürüm 2, denetim yorumu 7872306014 sonrası): kronolojik günlük adım (SPY işlem günleri), gün içi sıra:
(1) açılış alımları, yalnız önceki kapanışın nakdi ve özsermayesiyle; (2) açılış boşluğu çıkışları; (3) gün içi olaylar (yarı satış, stop, hedef),
o gün açılışta alınan pozisyonlar dahil; (4) kapanış çıkışları (süre sonu, izleyen stop); (5) açık pozisyonların kapanış değeri; (6) kapanış alımları
(kapanış özsermayesiyle, gün içi çıkış nakdi kullanılabilir); (7) günün özsermayesi. Para hesabı Decimal (28 hane, ROUND_HALF_EVEN; adet ve tutar yuvarlanmaz, rapor 2 haneye yuvarlar).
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
    """Fiyat olayları: (giris_t, giris_f, h1_t, h1_f, cikis_t, cikis_f, cikis_an, acik) ya da None (giriş yapılamadı); cikis_an ∈ acilis / gun / kapanis;
    acik=True: veri bitti, pozisyon dönem sonunda açık (son kapanışla).
    acilis=True: sinyalin ertesi günü açılıştan giriş (o gün de stop ve hedefler geçerli)."""
    g=k['ref']; st=k['stop']; t1=g+tk*(k['t1']-g); t2=g+tk*(k['t2']-g)
    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right'); O,H,L,C=dd.Open.values,dd.High.values,dd.Low.values,dd.Close.values
    E20=dd.EMA20.values; A=dd.ATR.values; ix=dd.index
    if i0>=len(C): return None
    if acilis:
        e=O[i0]
        if not (e>st) or e>=t1: return None   # açılış stopun altında ya da 1. hedefin üstünde: girişte bilinir
        gt=ix[i0]
    else: e=g; gt=ix[i0-1]
    h1=None; son=i0+n; iz=False; uz=False; i=i0
    def f(x,j,an,acik=False): return (gt,e,h1[0] if h1 else None,h1[1] if h1 else None,ix[min(j,len(C)-1)],x,an,acik)
    while i<min(son,len(C)):
        o,hh,l,c=O[i],H[i],L[i],C[i]
        if o<=st and not (acilis and i==i0): return f(o,i,'acilis')
        if l<=st: return f(st,i,'gun')
        if not iz and hh>=t2:
            if h1 is None and h1sat: h1=(ix[i],t1)
            if c>E20[i]: iz=True; st=max(st,t1); son=max(son,i+1+n)
            else: return f(c,i,'kapanis')   # devam kararı kapanışa bakıyor → satış o kapanışta (issue #28, Sınama 57 B1; canlı takip._h2_cikis ile aynı)
        elif h1 is None and h1sat and hh>=t1: h1=(ix[i],t1)
        if iz: st=max(st,c-2*A[i])
        i+=1
        if i==son and i<len(C):
            cb=C[i-1]
            if iz: return f(cb,i-1,'kapanis')
            if cb>g and not uz: uz=True; st=max(st,g); son=i+n; continue
            return f(cb,i-1,'kapanis')
    return f(C[-1],len(C)-1,'kapanis',True)   # veri bitti: dönem sonunda açık, son kapanışla değerlenir (gelecek bilgisiyle elenmez)

def portfoy(T_,riskf,kapan,maliyet=0.002,nakit=False,irx=None,gunler=None,maxpay=Dm('0.5'),kismi=False,say=None,tekrar=True,olc=None,hedef_oyn=None,pencere=60,carpan=(0.25,2.0),risk_tavan=None):
    """T_: seçilmiş işlemler + olaylar (giris_an: acilis/kapanis, cikis_an). kapan: t -> {tarih: kapanış}.
    Dönüş: (günlük özsermaye float Serisi, defter listesi, atlanan sayısı). Gün içi sıra modül açıklamasında.
    tekrar=False: aynı sembolde açık pozisyon varken yeni alım yapılmaz (say['tekrar_atla']). olc (dict, sürüm 4): yalnız ölçüm, para hesabına
    girmez: olc['alim'] alım tutarları toplamı (Decimal), olc['gun'][tarih]=(başlangıç stopuna göre açık risk / özsermaye, pozisyon değeri / özsermaye,
    açık pozisyon sayısı, aynı sembolde fazladan açık pozisyon sayısı) float olarak; say['tavan'] %50 tavanın bağladığı alımlar,
    say['tekrar'] sembolde zaten açık pozisyon varken yapılan alımlar.
    Eşit risk (sürüm 5): hedef_oyn (yıllık, ör. 0.15) verilirse her gün, YALNIZ önceki seansların özsermayesinden son `pencere` günlük getirinin
    yıllık oynaklığı ölçülür ve işlem riski hedef/oynaklık çarpanıyla ölçeklenir (çarpan `carpan` aralığına kırpılır; pencere dolmadan 1).
    risk_tavan (ör. 0.15): açık risk (başlangıç stopuna göre, kapanış/son fiyatla) + yeni alımın riski özsermayenin bu payını aşamaz; aşacaksa
    pozisyon sığan kadar küçültülür (say['risk_kisma']), sığan risk özsermayenin binde 1'inden azsa alım yapılmaz (say['risk_red']).
    Oynaklık float ile ölçülür (istatistik); çarpan Decimal'e çevrilip para hesabına öyle girer."""
    mh=dm(maliyet)/2; cash=Dm(1); acik=[]; curve={}; defter=[]; atl=0; eq_dun=Dm(1)
    T_=T_.sort_values(['giris_t','sira']); recs=T_.to_dict('records'); j=0; n=len(recs)
    def al(k,d,eq):
        nonlocal cash,atl
        e=dm(k['giris_f']); rp=(e-dm(k['stop']))/e
        if rp<=0:
            if say is not None: say['rp<=0']=say.get('rp<=0',0)+1
            return
        ayni=any(p['t']==k['t'] for p in acik)
        if ayni and not tekrar:
            if say is not None: say['tekrar_atla']=say.get('tekrar_atla',0)+1
            return
        ham=dm(riskf(k))*carp*eq/rp; pos=min(ham,maxpay*eq)
        if risk_tavan is not None:
            bos=dm(risk_tavan)*eq-sum(max(p['son']-dm(p['stop']),D0)*p['adet'] for p in acik)
            if bos<Dm('0.001')*eq:
                if say is not None: say['risk_red']=say.get('risk_red',0)+1
                return
            if pos*rp>bos:
                pos=bos/rp
                if say is not None: say['risk_kisma']=say.get('risk_kisma',0)+1
        m=pos*mh
        if pos+m>cash:
            if kismi and cash>Dm('0.01')*eq:   # nakde sığan kısmi alım (en az özsermayenin %1'i)
                pos=cash/(1+mh); m=pos*mh
                if say is not None: say['kismi']=say.get('kismi',0)+1
            else: atl+=1; return
        cash-=pos+m
        if say is not None:
            if ham>maxpay*eq: say['tavan']=say.get('tavan',0)+1
            if ayni: say['tekrar']=say.get('tekrar',0)+1
        if olc is not None: olc['alim']=olc.get('alim',D0)+pos+m
        acik.append(dict(t=k['t'],gun=k['gun'],kaynak=k['kaynak'],giris_t=d,giris_an=k['giris_an'],giris_f=k['giris_f'],stop=k['stop'],adet=pos/e,tutar=pos+m,
                         h1_t=k['h1_t'],h1_f=k['h1_f'],h1ok=False,cikis_t=k['cikis_t'],cikis_f=k['cikis_f'],cikis_an=k['cikis_an'],acik=bool(k.get('acik',False)),gelir=D0,son=e))
    def sat(p,fiyat,q):
        nonlocal cash
        tut=q*dm(fiyat); m=tut*mh; cash+=tut-m; p['gelir']+=tut-m; p['adet']-=q
    def kapat(p,d):
        sat(p,p['cikis_f'],p['adet']); p['kar']=p['gelir']-p['tutar']; defter.append(p); acik.remove(p)
    carp=Dm(1); gecmis=[]
    for d in gunler[gunler>=T_.giris_t.min()]:
        if hedef_oyn is not None and len(gecmis)>pencere:
            g_=np.asarray(gecmis[-(pencere+1):],float); r_=g_[1:]/g_[:-1]-1; v_=float(r_.std(ddof=1))*np.sqrt(252)
            carp=dm(min(max(hedef_oyn/v_,carpan[0]),carpan[1])) if v_>0 else dm(carpan[1])
        if olc is not None and hedef_oyn is not None: olc.setdefault('carpan',{})[d]=float(carp)
        if nakit:
            r=irx.get(d)
            if r is not None and r==r: cash+=cash*dm(r)/Dm(100)/Dm(252)
        while j<n and recs[j]['giris_t']<d: j+=1          # işlem günü olmayan tarihli kayıt (olmamalı)
        bugun=[]
        while j<n and recs[j]['giris_t']==d: bugun.append(recs[j]); j+=1
        for k in bugun:                                     # (1) açılış alımları: önceki kapanış nakdi
            if k['giris_an']=='acilis': al(k,d,eq_dun)
        for p in list(acik):                                # (2) açılış boşluğu çıkışları (ve gecikmiş kayıtlar)
            if p['cikis_t']<d or (p['cikis_t']==d and p['cikis_an']=='acilis'): kapat(p,d)
        for p in list(acik):                                # (3) gün içi: yarı satış, stop, hedef
            if p['h1_t'] is not None and p['h1_t']<=d and not p['h1ok']: sat(p,p['h1_f'],p['adet']/2); p['h1ok']=True
            if p['cikis_t']==d and p['cikis_an']=='gun': kapat(p,d)
        for p in list(acik):                                # (4) kapanış çıkışları
            if p['cikis_t']==d: kapat(p,d)
        for p in acik:                                      # (5) kapanış değeri
            c=kapan[p['t']].get(d)
            if c is not None and c==c: p['son']=dm(c)
        eq=cash+sum(p['adet']*p['son'] for p in acik)
        for k in bugun:                                     # (6) kapanış alımları
            if k['giris_an']=='kapanis': al(k,d,eq)
        eq_dun=cash+sum(p['adet']*p['son'] for p in acik); curve[d]=float(eq_dun); gecmis.append(float(eq_dun))
        if olc is not None and eq_dun>0:
            ts=[p['t'] for p in acik]
            olc.setdefault('gun',{})[d]=(float(sum(max(p['son']-dm(p['stop']),D0)*p['adet'] for p in acik)/eq_dun),
                                         float(sum(p['adet']*p['son'] for p in acik)/eq_dun),len(acik),len(ts)-len(set(ts)))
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
                if r: out.append(dict(rid=k['rid'],sec=ad,giris_t=r[0],giris_f=r[1],h1_t=r[2],h1_f=r[3],cikis_t=r[4],cikis_f=r[5],cikis_an=r[6],acik=r[7],giris_an='acilis' if ac else 'kapanis'))
                else:
                    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right')
                    nd='sinyal verinin son günü' if i0>=len(dd) else ('açılış stopun altında' if dd.Open.values[i0]<=k['stop'] else 'açılış 1. hedefin üstünde')
                    out.append(dict(rid=k['rid'],sec=ad,neden=nd))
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
    # tarama fazları (istek 2): faz 0 = canli_havuz.csv.gz, faz 1/2 = portfoy_faz.py çıktıları (varsa)
    HV={0:X}
    for fz in (1,2):
        fn=os.path.join(HERE,f'canli_havuz_f{fz}.csv.gz')
        if os.path.exists(fn):
            Y=pd.read_csv(fn,parse_dates=['gun']); Y=Y[Y.t.isin(D.keys())].reset_index(drop=True); Y['rid']=Y.index+fz*10**6; HV[fz]=Y
    S={}  # ad -> (liste, seçim, çıkış, açılış mı, maliyet, bono, kısmi, irx gecikmeli mi)
    def ad_(L,kural,ac,nk,mal,ek=''): return f"{L} {kural} · {'açılış' if ac else 'kapanış'} · bono {'var' if nk else 'yok'} · maliyet %{str(mal*100).rstrip('0').rstrip('.').replace('.',',')}{ek}"
    def kur(Xf):
        TR=Xf[Xf.score!=-3]
        return {'2a':(('canlı',sec_ay(Xf),(60,1.5,False)),('aday',sec_ay(TR),(60,1.5,False))),
                '2h':(('canlı',sec_hafta(Xf),(10,1.0,True)),('aday',sec_hafta(TR),(20,2.0,True)))}
    K0=kur(X)
    for L,kl in K0.items():
        for kural,Y,cik in kl:
            for ac in (False,True):
                for nk in (False,True):
                    for mal in (0.002,0.005): S[ad_(L,kural,ac,nk,mal)]=(L,Y,cik,ac,mal,nk,False,True)
            for mal in (0.002,0.005): S[ad_(L,kural,True,True,mal,' · kısmi alım')]=(L,Y,cik,True,mal,True,True,True)
            S[ad_(L,kural,True,True,0.002,' · ^IRX aynı gün')]=(L,Y,cik,True,0.002,True,False,False)
    for fz in [f for f in HV if f]:
        for L,kl in kur(HV[fz]).items():
            for kural,Y,cik in kl:
                for mal in (0.002,0.005): S[ad_(L,kural,True,True,mal,f' · faz {fz}')]=(L,Y,cik,True,mal,True,False,True)
    cks={f'{n}_{tk}_{int(h)}_{int(ac)}':(n,tk,h,ac) for (_,_,(n,tk,h),ac,*_) in S.values()}
    gerek=set().union(*[set(v[1].rid) for v in S.values()]); Z=pd.concat(HV.values()); Z=Z[Z.rid.isin(gerek)]
    G={t:g.to_dict('records') for t,g in Z.groupby('t')}
    with cf.ProcessPoolExecutor() as ex: ol=[r for L_ in ex.map(olay,[(t,D[t],G[t],cks) for t in G],chunksize=2) for r in L_]
    OL=pd.DataFrame(ol); OK=OL[OL.neden.isna()] if 'neden' in OL else OL; print('olay',len(OL),'giriş yok',int(OL.neden.notna().sum()) if 'neden' in OL else 0,'sn',round(time.time()-t0))
    hk=pd.read_csv(os.path.join(HERE,'hedge_veri.csv.gz'),parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    IRX={True:hk.shift(1).to_dict(),False:hk.to_dict()}   # True: önceki seansın oranı (varsayılan, istek 5)
    kapan={t:D[t].Close.to_dict() for t in G}
    out=dict(tarih=str(pd.Timestamp.today().date()),surum=3,havuz=int(len(X)),fazlar=sorted(HV),aciklama=__doc__.split('\n')[0]); egri={}; deft={}; SAY={}
    for ad,(L,Y,cik,ac,mal,nk,ks,gec) in S.items():
        key=f'{cik[0]}_{cik[1]}_{int(cik[2])}_{int(ac)}'
        T_=Y.merge(OK[OK.sec==key].drop(columns=[c for c in ('sec','neden') if c in OK]),on='rid'); T_['sira']=T_.groupby('gun').cumcount()
        say={}; cv,df,atl=portfoy(T_,r2a if L=='2a' else r2h,kapan,mal,nk,IRX[gec],gunler,kismi=ks,say=say); egri[ad]=cv; deft[ad]=df
        nd=OL[(OL.sec==key)&OL.rid.isin(Y.rid)].neden.value_counts().to_dict() if 'neden' in OL else {}
        SAY[ad]=dict(secilen=int(len(Y)),giris_yok=nd,olayli=int(len(T_)),kapanan=int(sum(not p['acik'] for p in df)),donem_sonu_acik=int(sum(p['acik'] for p in df)),
                     nakit_reddi=int(atl),**{k:int(v) for k,v in say.items()})
        SAY[ad]['aciklanamayan']=SAY[ad]['secilen']-sum(nd.values())-len(df)-atl-say.get('rp<=0',0)
        print(ad,SAY[ad],ist(cv))
        out[ad]=dict(liste=L,islem=int(len(df)),atlanan=int(atl),secilen=int(len(Y)),sayim=SAY[ad],**rap(cv))
    sp=spy.Close[spy.index>=min(c.index[0] for c in egri.values())]; sp=sp/sp.iloc[0]; SPYAD='SPY toplam getiri (temettü dahil)'
    def tfark(a,b):
        m=pd.concat([aylik(a),aylik(b)],axis=1,sort=True).dropna(); return nwt(m.iloc[:,0]-m.iloc[:,1])
    for ad in list(S):
        out[ad]['nw_t_spy_karsi']=tfark(egri[ad],sp)
        if ' aday · ' in ad: out[ad]['nw_t_canliya_karsi_ayni_kosul']=tfark(egri[ad],egri[ad.replace(' aday · ',' canlı · ')])
    egri[SPYAD]=sp; out[SPYAD]=rap(sp)
    pd.DataFrame(egri).to_csv(os.path.join(HERE,'mtm_ozsermaye.csv.gz'),float_format='%.6f')
    q=lambda x:str(x.quantize(Dm('0.000001'))) if isinstance(x,Dm) else x
    rows=[dict(secenek=ad,t=p['t'],sinyal=p['gun'].date(),kaynak=p['kaynak'],giris_an=p['giris_an'],giris_t=p['giris_t'].date(),giris_f=round(p['giris_f'],4),stop=round(p['stop'],4),
               yari_satis_t=p['h1_t'].date() if p['h1_t'] is not None else None,yari_satis_f=round(p['h1_f'],4) if p['h1_f'] else None,
               cikis_an=p['cikis_an'],cikis_t=p['cikis_t'].date(),cikis_f=round(p['cikis_f'],4),donem_sonu_acik=p['acik'],tutar=q(p['tutar']),gelir=q(p['gelir']),kar=q(p['kar']))
          for ad in S for p in deft[ad]]
    pd.DataFrame(rows).to_csv(os.path.join(HERE,'mtm_defter.csv.gz'),index=False)
    out['sure_sn']=round(time.time()-t0)
    json.dump(out,open(os.path.join(HERE,'sonuc_mtm.json'),'w'),ensure_ascii=False,indent=1,default=str)
    for k,v in out.items():
        if isinstance(v,dict): print(k,v.get('tum'),v.get('A_1993_2009'),v.get('B_2010_2026'),v.get('nw_t_canliya_karsi_ayni_kosul'),v.get('nw_t_spy_karsi'))
