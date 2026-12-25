"""Günlük ABD opsiyon önerileri ve önerilen kontratların takibi (kol/opsiyon).
Çıktı: <OUT>/opsiyon.json (uygulama okur), engine/opsiyon/takip.json (önerilen kontratların kâğıt üzerinde kaydı, commit edilir).

Öneriler yalnız sınanmış iki strateji üzerinden verilir (rakamlar veri/sonuc4.json'dan, geçmiş sınamanın kendisidir):
  trend : teknik olumlu hisse (kapanış > 50g ort. > 200g ort. ve 3 aylık getiri > 0), ~3 aylık ATM call
  dip   : piyasa dip dönüşü (S&P 500 son 20 günde zirveden ≥%10 aşağıda ve VIX ≥ 30 olmuş, kapanış 20g ortalamanın üstüne döndü;
          sinyalden sonraki 10 işlem günü), ~3 aylık ATM call
Bilanço öncesi call ve straddle stratejileri sınamada zarar ettiği için önerilmez (docs/notlar/opsiyon.md).
Takip kuralı (sınandı): +%50'de yarısını sat, +%100'de kalanın yarısını sat; isteğe bağlı kademeli al: −%30'da ve vadeye ≥45 gün varken yarım ekle.
Yatırım tavsiyesi değildir.
Kullanım: python oneri.py [OUT=../docs/data]"""
import os, sys, json, math, datetime as dt
import numpy as np, pandas as pd, yfinance as yf

HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri')
OUT=sys.argv[1] if len(sys.argv)>1 else os.path.join(HERE,'..','..','docs','data')
TAKIP=os.path.join(HERE,'takip.json')
sys.path.insert(0,HERE)
from dolt_cek import EVREN
ETF={'SPY','QQQ','IWM','GLD','SLV','TLT','XLE','XLF','EEM'}
HISSE=[t for t in EVREN if t not in ETF]
KURAL=dict(sat1=0.5,sat2=1.0,al=-0.3,al_gun=45)
EN_COK=12   # günde en çok öneri
KURAL_UCUZ=dict(sat1=2.0)   # riskli ucuz grup: +%200'de yarısını sat, kalan vadeye (sina8_ucuz.py)
UCUZ_EN_COK=12
ARALIK=[0,300,500,1000,1500,2000,3000,5000]   # 1 kontrat fiyatı ($, prim × 100) aralıkları; son aralık 5000 üstü
ARALIK_HAVUZ=99     # fiyat filtresi için tüm geçerli adaylar havuza girer (aday toplama aralık başına en çok 8)
def aralik(dolar):
    i=0
    for j,a in enumerate(ARALIK):
        if dolar>=a: i=j
    return i

def N(x): return 0.5*(1+math.erf(x/math.sqrt(2)))

def risk_puani(prem_pct,iv,gun,bilanco,spread,r=None):
    """1 (düşük) … 10 (çok yüksek). prem_pct: prim/hisse fiyatı (%), spread: (ask-bid)/orta."""
    p=3+min(4.0,prem_pct/2.5)+(iv>0.6)+(gun<45)+(gun<21)+bool(bilanco)+(spread>0.08)
    if r is not None and r<=-0.3: p+=1
    return int(max(1,min(10,round(p))))

def kar_olasiligi(S,K,prim,iv,gun):
    """Vadede kâra geçme olasılığı (piyasanın IV'sine göre, sürüklenme 0): P(S_T > K + prim)."""
    T=max(gun,1)/365; s=max(iv,0.05)
    return N((math.log(S/(K+prim))-0.5*s*s*T)/(s*math.sqrt(T)))

def tavsiye(r,gun,adim,tur=None,bil=None):
    """r: giriş primine göre getiri, gun: vadeye kalan gün, adim: {'sat1','sat2','al'} yapılmış adımlar."""
    if gun<=0: return ('vade','Vade doldu')
    if tur=='bilanco':
        if bil and str(dt.date.today())>bil: return ('bilanco_sat','Bilanço açıklandı: sat')
        return ('tut','Bilançoya kadar tut')
    if tur=='kucuk':
        if r>=1.0: return ('hedef_sat','2× geldi (alış fiyatından): sat')
        if gun<=7: return ('hedef_sat','Vadeye 7 gün kaldı: sat ya da kapat')
        return ('tut','Tut')
    if tur=='hedefli':
        if r>=HEDEF_KAZANC: return ('hedef_sat','Hedef kazanç (+%70) geldi: sat')
        if bil and str(dt.date.today())>bil: return ('hedef_sat','Hisse işleminin süresi bitti: sat')
        return ('tut','Tut · hisse stopa inerse sat')
    if tur=='ucuz':
        if not adim.get('sat1') and r>=KURAL_UCUZ['sat1']: return ('kademeli_sat','Kademeli sat: pozisyonun yarısını sat (+%200 kâr), kalanı vadeye tut')
        return ('tut','Tut')
    if not adim.get('sat1') and r>=KURAL['sat1']: return ('kademeli_sat','Kademeli sat: pozisyonun yarısını sat (+%50 kâr)')
    if adim.get('sat1') and not adim.get('sat2') and r>=KURAL['sat2']: return ('kademeli_sat2','Kademeli sat: kalanın yarısını sat (+%100 kâr)')
    if not adim.get('al') and r<=KURAL['al'] and gun>=KURAL['al_gun']: return ('kademeli_al','İsteğe bağlı kademeli al: yarım pozisyon ekle (riski artırır)')
    return ('tut','Tut')

def istatistik():
    p=os.path.join(V,'sonuc4.json')
    if not os.path.exists(p): return {}
    S=json.load(open(p)); out={}
    for st in ('trend','dip'):
        if st not in S: continue
        out[st]=dict(sinyal=S[st]['sinyal'],islem=S[st]['islem'],
                     tut=S[st]['tut']['hepsi'],kademeli=S[st]['kademeli_sat']['hepsi'],kademeli_al=S[st]['kademeli_al']['hepsi'],hisse=S[st]['hisse']['hepsi'],
                     yarilar={k:[S[st][k]['ilk'] and S[st][k]['ilk']['ort'],S[st][k]['son'] and S[st][k]['son']['ort']] for k in ('tut','kademeli_sat','hisse')})
    return out

def piyasa_dip(C):
    spy=C['SPY']; vix=C['^VIX']; dd=spy/spy.rolling(252,min_periods=60).max()-1; s20=spy.rolling(20).mean()
    panik=((dd<=-0.10)&(vix>=30)).rolling(20,min_periods=1).max().astype(bool); don=panik&(spy>s20)
    ilk=don&~don.shift(1,fill_value=False); son=ilk[ilk].index
    aktif=bool(len(son)) and (len(C.index)-1-C.index.get_loc(son[-1]))<=10
    return dict(aktif=aktif,son_sinyal=str(son[-1].date()) if len(son) else None,dusus=round(float(dd.iloc[-1])*100,1),vix=round(float(vix.iloc[-1]),1))

SAY=dict(zincir_bos=0,kontrat_yok=0,fark_genis=0,hata=0,ok=0)
def opsiyonlar(tk,deneme=(0,15,45)):
    """Yahoo yoğunlukta (429, crumb alınamadı) vade listesini boş döndürür: bekleyip yeniden dene."""
    import time
    for b in deneme:
        if b: time.sleep(b)
        try:
            o=tk.options
            if o: return o
        except Exception: pass
        tk=yf.Ticker(tk.ticker)
    return ()

def zincir_olas(c,X):
    """Modelden bağımsız, piyasanın ima ettiği P(S_T > X): call fiyatının kullanım fiyatına göre eğimi (−dC/dK; Breeden-Litzenberger).
    Bertsimas-Popescu (1999): opsiyon fiyatları yalnız arbitrajsızlıkla dağılım hakkında en iyi sınırları verir; burada fiyatlar
    önce arbitrajsız hale getirilir (K arttıkça call fiyatı azalan). X aralık dışındaysa None (Black-Scholes'a düşülür)."""
    try:
        d=c[(c.bid>0)&(c.ask>0)].sort_values('strike'); K=d.strike.values.astype(float); m=((d.bid+d.ask)/2).values.astype(float)
        if len(K)<4 or X<=K[0] or X>=K[-1]: return None
        m=np.minimum.accumulate(m)                      # arbitrajsızlık: azalan
        # her aralığın eğimi kendi orta noktasına aittir; X'teki değer komşu orta noktalardan doğrusal ara değerleme
        orta=(K[1:]+K[:-1])/2; eg=-np.diff(m)/np.diff(K)
        if X<=orta[0] or X>=orta[-1]: return None
        e=float(np.interp(X,orta,eg))
        return float(min(1.0,max(0.0,e)))
    except Exception: return None

def zincir_sec(tk,S,hedef=91,en_az=60):
    bugun=dt.date.today(); o=opsiyonlar(tk)
    if not o: SAY['zincir_bos']+=1; return None
    ex=[(e,(dt.date.fromisoformat(e)-bugun).days) for e in o]
    ex=[x for x in ex if x[1]>=en_az]
    if not ex: SAY['kontrat_yok']+=1; return None
    e,g=min(ex,key=lambda x:abs(x[1]-hedef))
    c=tk.option_chain(e).calls; c=c[(c.bid>0)&(c.ask>0)]
    if c.empty: SAY['kontrat_yok']+=1; return None
    r=c.loc[(c.strike-S).abs().idxmin()]
    return dict(sym=r.contractSymbol,vade=e,gun=g,K=float(r.strike),bid=float(r.bid),ask=float(r.ask),iv=float(r.impliedVolatility),
                oi=int(0 if r.openInterest!=r.openInterest else r.openInterest),hacim=int(0 if r.volume!=r.volume else r.volume),
                pz=zincir_olas(c,float(r.strike)+(float(r.bid)+float(r.ask))/2))

def kontrat_fiyat(sym):
    """Takipteki kontratın güncel alış/satış fiyatı (zincirden)."""
    t=sym[:-15]; e='20'+sym[-15:-13]+'-'+sym[-13:-11]+'-'+sym[-11:-9]; K=int(sym[-8:])/1000
    tk=yf.Ticker(t)
    if e not in opsiyonlar(tk,(0,10)): return None
    c=tk.option_chain(e).calls; c=c[c.contractSymbol==sym]
    if c.empty: return None
    r=c.iloc[0]; return dict(bid=float(r.bid),ask=float(r.ask),iv=float(r.impliedVolatility),K=K,vade=e)

def bilanco_tarihi(tk):
    try:
        d=tk.get_earnings_dates(limit=8)
        if d is None or d.empty: return None
        f=[x.date() for x in d.index if x.date()>=dt.date.today()]
        return str(min(f)) if f else None
    except Exception: return None

def bilanco_bilgi(tk):
    """(sonraki bilanço tarihi, son 4 bilançodan beklentiyi aşan sayısı, son 4'ün ortalama sürprizi %)"""
    try:
        d=tk.get_earnings_dates(limit=12)
        if d is None or d.empty: return None,0,None
        bug=dt.date.today(); f=[x.date() for x in d.index if x.date()>=bug]
        g=d[[x.date()<bug for x in d.index]].dropna(subset=['Reported EPS']).sort_index().tail(4)
        return (str(min(f)) if f else None),int((g['Surprise(%)']>0).sum()) if len(g)==4 else 0,(round(float(g['Surprise(%)'].mean()),1) if len(g) else None)
    except Exception: return None,0,None

BIL_EN_COK=8
def bilanco_grup(C,tek):
    """Bilançoda sert yükselebilecek hisse: teknik olumlu + son 4 bilanço tepkisinin en az 3'ü artı, bilanço 2-30 gün içinde.
    ~%5 yukarıda call, vadesi bilançodan en az 5 gün sonra; bilançodan sonraki gün satılır.
    Sınama (sina9_bilanco.py, maliyet %10): bu seçim ortalama −%1 (2019-22) / −%4 (2023-26), kârda kapanan %42 / %32. Kanıtlanmış avantaj yok."""
    bug=dt.date.today(); out=[]; bak=0
    for t in [t for t in HISSE if bool(tek.get(t,False)) and t in C]:
        if len(out)>=BIL_EN_COK or bak>=40: break
        try:
            tk=yf.Ticker(t); bak+=1; d=tk.get_earnings_dates(limit=12)
            if d is None or d.empty: continue
            gel=sorted(x for x in d.index if 2<=(x.date()-bug).days<=30)
            if not gel: continue
            eb=gel[0]; gec=sorted(x for x in d.index if x.date()<bug)[-4:]
            if len(gec)<4: continue
            c=C[t].dropna(); tep=[]
            for x in gec:
                gnc=pd.Timestamp(x.date()); j=c.index.searchsorted(gnc)+(1 if x.hour>=12 else 0); i=j-1
                if 0<i and j<len(c): tep.append(float(c.iloc[j]/c.iloc[i]-1))
            if len(tep)<4 or sum(v>0 for v in tep)<3: continue
            S=float(c.iloc[-1]); o=opsiyonlar(tk)
            ex=[(e,(dt.date.fromisoformat(e)-bug).days) for e in o]; ex=[x for x in ex if dt.date.fromisoformat(x[0])>=eb.date()+dt.timedelta(days=5)]
            if not ex: continue
            e,g=min(ex,key=lambda x:x[1]); ch=tk.option_chain(e).calls; ch=ch[(ch.bid>0)&(ch.ask>0)]
            if ch.empty: continue
            r=ch.loc[(ch.strike-S*1.05).abs().idxmin()]; orta=(r.bid+r.ask)/2; sp=(r.ask-r.bid)/orta; pp=orta/S*100; iv=float(r.impliedVolatility)
            if sp>0.2 or iv<0.05: continue
            out.append(dict(t=t,tur='bilanco',fiyat=round(S,2),sym=r.contractSymbol,vade=e,gun=g,K=float(r.strike),bid=float(r.bid),ask=float(r.ask),iv=iv,
                oi=int(0 if r.openInterest!=r.openInterest else r.openInterest),hacim=int(0 if r.volume!=r.volume else r.volume),
                orta=round(orta,2),prim_pct=round(pp,1),spread=round(sp*100,1),bilanco=str(eb.date()),bilanco_vadede=True,
                tepkiler=[round(v*100,1) for v in tep],risk=max(8,risk_puani(pp,iv,g,True,sp)),
                kar_olasiligi=round((lambda pz:pz if pz is not None else kar_olasiligi(S,float(r.strike),orta,iv,g))(zincir_olas(ch,float(r.strike)+orta))*100),kar_bs=round(kar_olasiligi(S,float(r.strike),orta,iv,g)*100),basabas=round(float(r.strike)+orta,2),kontrat=round(float(r.ask)*100)))
        except Exception as x: print('bilanco',t,repr(x)[:100])
    out.sort(key=lambda x:x['bilanco']); print('bilanço opsiyon',len(out),'bakılan',bak); return out

def bil_istatistik():
    p=os.path.join(V,'sonuc9.json')
    if not os.path.exists(p): return None
    x=json.load(open(p)).get('≥3 artı + teknik',{})
    return {h:(x.get(h) or {}).get('otm5') for h in ('2019-22','2023-26')}

def ucuz_istatistik():
    p=os.path.join(V,'sonuc8.json')
    if not os.path.exists(p): return None
    return json.load(open(p)).get('_uygulama')

def ucuz_sec(tk,S,hedef=365,otm=0.20):
    bugun=dt.date.today(); o=opsiyonlar(tk)
    if not o: return None
    ex=[(e,(dt.date.fromisoformat(e)-bugun).days) for e in o]; ex=[x for x in ex if 270<=x[1]<=500]
    if not ex: return None
    e,g=min(ex,key=lambda x:abs(x[1]-hedef))
    c=tk.option_chain(e).calls; c=c[(c.bid>0)&(c.ask>0)]
    if c.empty: return None
    r=c.loc[(c.strike-S*(1+otm)).abs().idxmin()]
    if r.strike<S*1.1: return None
    return dict(sym=r.contractSymbol,vade=e,gun=g,K=float(r.strike),bid=float(r.bid),ask=float(r.ask),iv=float(r.impliedVolatility),
                oi=int(0 if r.openInterest!=r.openInterest else r.openInterest),hacim=int(0 if r.volume!=r.volume else r.volume),
                pz=zincir_olas(c,float(r.strike)+(float(r.bid)+float(r.ask))/2))

def ucuz(C,tek,vol):
    """Riskli ucuz uzun vade: ~1 yıl, ~%20 yukarıda kullanım fiyatlı call; son 4 bilançoda beklentiyi aşmış hisse; teknik olumlu olanlar önde.
    Sınama (sina8_ucuz.py): ortanca işlem primin tamamını kaybeder; kazanç az sayıda çok büyük işlemden gelir ve yükselen piyasaya bağlıdır."""
    ad=[t for t in HISSE if t in C and C[t].notna().any()]
    ad.sort(key=lambda t:(not bool(tek.get(t,False)),float(vol.get(t,1))))
    out=[];bak=0
    for t in ad:
        if len(out)>=UCUZ_EN_COK or bak>=50: break
        try:
            tk=yf.Ticker(t); bak+=1; bil,beat,sur=bilanco_bilgi(tk)
            if beat<4: continue
            S=float(C[t].dropna().iloc[-1]); z=ucuz_sec(tk,S)
            if not z: continue
            orta=(z['bid']+z['ask'])/2; sp=(z['ask']-z['bid'])/orta; pp=orta/S*100
            if sp>0.25 or pp>8 or z['iv']<0.05: continue
            out.append(dict(t=t,tur='ucuz',fiyat=round(S,2),**z,orta=round(orta,2),prim_pct=round(pp,1),spread=round(sp*100,1),
                bilanco=bil,bilanco_vadede=bool(bil and bil<=z['vade']),beat=beat,surpriz=sur,teknik=bool(tek.get(t,False)),
                risk=max(9,risk_puani(pp,z['iv'],z['gun'],False,sp)),kar_olasiligi=round((z['pz'] if z.get('pz') is not None else kar_olasiligi(S,z['K'],orta,z['iv'],z['gun']))*100),kar_bs=round(kar_olasiligi(S,z['K'],orta,z['iv'],z['gun'])*100),
                basabas=round(z['K']+orta,2),kontrat=round(z['ask']*100),yukselis=round((z['K']+orta)/S*100-100,1),kat3=round(z['K']+3*orta,2)))
        except Exception as e: print('ucuz',t,repr(e)[:100])
    out.sort(key=lambda x:(not x['teknik'],x['prim_pct']))
    print('ucuz opsiyon',len(out),'bakılan',bak); return out

def bs_call(S,K,T,s):
    if T<=0: return max(S-K,0.0)
    d1=(math.log(S/K)+0.5*s*s*T)/(s*math.sqrt(T)); return S*N(d1)-K*N(d1-s*math.sqrt(T))

HEDEF_KAZANC=0.70   # erdem 18 Ara: "%10 için o parayı girmeyelim", opsiyonda en az %60-70

def hedefli(en_cok=10):
    """Ucuz ve yüksek riskli ama gerekçeli opsiyonlar (SINANMAMIŞ): motorun AÇIK AL verdiği ABD hisselerinde (takip.json, LONG, durum acik)
    call seçilir. Ölçüt: hisse işlemin bitiş gününde 1. hedefe (t1) varırsa opsiyon en az %70 kazandırmalı (Black-Scholes, aynı IV ile).
    Bu koşulu sağlayanlardan en düşük kullanım fiyatı (tutma ihtimali en yüksek; K ≤ t1). Kaldıraçlı/ETF hariç (erime). Kayıp: hisse stopa inerse çıkışta opsiyon değeri,
    vadede primin tamamı gitme ihtimali zincirden (P(S_T < K)). Vade: işlem bitişinden en az 14 gün sonra (zaman erimesi az olsun)."""
    p=os.path.join(HERE,'..','takip.json')
    if not os.path.exists(p): return []
    kay=[k for k in json.load(open(p)).get('kayit',[]) if k.get('side')=='LONG' and k.get('durum')=='acik' and k.get('t1') and k.get('stop')]
    kay.sort(key=lambda k:str(k.get('giris_t') or ''),reverse=True)   # en yeni AL önce
    bugun=dt.date.today(); out=[]; gor=set()
    for k in kay:
        t=k['t']
        if t in gor or len(out)>=en_cok: continue
        gor.add(t)
        try:
            tk=yf.Ticker(t); o=opsiyonlar(tk,(0,10))
            if not o: continue
            h=tk.history(period='5d'); S=float(h.Close.iloc[-1])
            if (tk.history_metadata or {}).get('instrumentType','EQUITY')!='EQUITY': continue
            bit=dt.date.fromisoformat(k['bitis']) if k.get('bitis') else bugun+dt.timedelta(days=14)
            bit=max(bit,bugun+dt.timedelta(days=3))
            ex=[e for e in o if (dt.date.fromisoformat(e)-bit).days>=14]
            if not ex: continue
            e=ex[0]; g=(dt.date.fromisoformat(e)-bugun).days; kalan=(dt.date.fromisoformat(e)-bit).days/365
            c=tk.option_chain(e).calls; c=c[(c.bid>0)&(c.ask>0)&(c.strike<=k['t1'])&(c.strike>=S*0.9)]
            en=None
            for _,r in c.iterrows():
                orta=(r.bid+r.ask)/2
                if (r.ask-r.bid)/orta>0.25 or r.impliedVolatility<0.05: continue
                s=float(r.impliedVolatility); a=float(r.ask)
                k1=bs_call(k['t1'],r.strike,kalan,s)/a-1
                if k1<HEDEF_KAZANC: continue
                if en is None or r.strike<en['r'].strike: en=dict(r=r,k1=k1,s=s,a=a,orta=orta)   # koşulu sağlayan en düşük K = en yüksek tutma ihtimali
            if not en: continue
            r=en['r']; K=float(r.strike); s=en['s']; a=en['a']
            bas=K+a; T_=g/365
            bs=N((math.log(S/bas)-0.5*s*s*T_)/(s*math.sqrt(T_)))
            pz=zincir_olas(tk.option_chain(e).calls,bas)
            if pz is None or abs(pz-bs)>0.15: pz=bs        # bayat/eksik kotasyonda zincir değeri güvenilmez
            kayip_vade=1-pz                                 # vadede başabaşın altında kalma = zarar ihtimali
            out.append(dict(t=t,tur='hedefli',w=k.get('w'),tip=k.get('tip'),fiyat=round(S,2),sym=r.contractSymbol,vade=e,gun=g,K=K,
                bid=float(r.bid),ask=a,orta=round(en['orta'],2),iv=round(s,3),kontrat=round(a*100),
                hisse_giris=k.get('giris'),hisse_stop=round(k['stop'],2),hisse_t1=round(k['t1'],2),hisse_t2=round(k['t2'],2) if k.get('t2') else None,
                islem_bitis=str(bit),hedef_kazanc=round(en['k1']*100),
                t2_kazanc=round((bs_call(k['t2'],K,kalan,s)/a-1)*100) if k.get('t2') else None,
                stop_kayip=round((bs_call(k['stop'],K,kalan+max((bit-bugun).days,0)/365*0.5,s)/a-1)*100),
                kayip_olasiligi=round(kayip_vade*100),kar_olasiligi=round((1-kayip_vade)*100),basabas=round(K+a,2),risk=9,sinanmamis=True))
        except Exception as x: print('hedefli',t,repr(x)[:120])
    out.sort(key=lambda x:x['kontrat'])
    return out

def iv_sira():
    """IV sırası: bugünkü ~1 aylık ATM IV'nin hissenin son 1 yıllık aralığındaki yeri (0 = en düşük, 1 = en yüksek).
    Geçmiş: DoltHub günlük ATM IV (veri/iv.csv.gz) + maxpain.py'nin her gün kaydettiği en yakın vade ATM IV'si (atm_iv).
    Sınama (sina14, 94 hisse 2019-26): IV sırası ≤0,2 iken 3 aylık %10 OTM call 40 günde ortalamadan +16 puan, 8 yılın 7'sinde önde;
    model fiyatıyla, sınırda. erdem 19 Ara: etiket eklensin, ucuzlar öne. Seçim kuralını değiştirmez."""
    try:
        a=pd.read_csv(os.path.join(HERE,'veri','iv.csv.gz'),parse_dates=['date'])[['date','t','iv']]
        p=os.path.join(HERE,'veri','maxpain.csv.gz')
        if os.path.exists(p):
            m=pd.read_csv(p,parse_dates=['tarih','vade'])
            if 'atm_iv' in m:
                m=m.dropna(subset=['atm_iv']).sort_values('vade').groupby(['tarih','t']).first().reset_index()
                a=pd.concat([a,m.rename(columns={'tarih':'date','atm_iv':'iv'})[['date','t','iv']]])
        a=a[a.iv>0].sort_values('date'); son=a.date.max(); out={}
        for t,g in a.groupby('t'):
            g=g[g.date>g.date.max()-pd.Timedelta(days=365)]
            if len(g)<100 or (son-g.date.max()).days>7: continue
            lo,hi,c=g.iv.min(),g.iv.max(),g.iv.iloc[-1]
            if hi>lo: out[t]=round(float((c-lo)/(hi-lo)),2)
        return out
    except Exception as e: print('iv sırası',repr(e)[:100]); return {}

def iv_etiket(r):
    return None if r is None else 'ucuz' if r<=0.2 else 'pahali' if r>=0.8 else 'orta'

def seviye_ekle(C,L,gun=63):
    """Bilgi (sınanmamış, seçimi değiştirmez): son ~3 ayın (63 işlem günü) en düşük/en yüksek kapanışı = destek/direnç.
    Fidelity "Technical Analysis for Options Trading" s.17/21: seviyeleri opsiyonun süresine uygun dönemden al. 25 Ara."""
    eks=sorted({o['t'] for o in L if o.get('t') and o['t'] not in C.columns})
    D=pd.DataFrame()
    if eks:
        try:
            D=yf.download(eks,period='6mo',auto_adjust=True,progress=False,threads=True)['Close']
            if isinstance(D,pd.Series): D=D.to_frame(eks[0])
        except Exception as e: print('seviye',repr(e)[:80])
    for o in L:
        t=o.get('t'); s=C[t] if t in C.columns else (D[t] if t in D.columns else None)
        if s is None: continue
        s=s.dropna().tail(gun)
        if len(s)<40: continue
        o['destek']=round(float(s.min()),2); o['direnc']=round(float(s.max()),2)

def son_fiyat(C,t):
    """Son geçerli kapanış; sütun yoksa ya da tamamen boşsa (ör. borsadan çıkmış hisse) None."""
    if t not in C: return None
    s=C[t].dropna(); return float(s.iloc[-1]) if len(s) else None

def main():
    os.makedirs(OUT,exist_ok=True)
    C=yf.download(HISSE+['SPY','^VIX'],period='15mo',auto_adjust=True,progress=False,threads=True)['Close']
    C.index=pd.to_datetime(C.index).tz_localize(None); C=C.dropna(how='all').ffill(limit=3)
    s50=C.rolling(50).mean(); s200=C.rolling(200).mean(); mom=C/C.shift(63)-1
    tek=((C>s50)&(s50>s200)&(mom>0)).iloc[-1]
    dip=piyasa_dip(C); ist=istatistik(); bugun=str(dt.date.today())
    adaylar=[(t,'dip') for t in HISSE] if dip['aktif'] else []
    adaylar+=[(t,'trend') for t in HISSE if bool(tek.get(t,False)) and not dip['aktif']]
    oneriler=[]
    adaylar=[(t,tur) for t,tur in adaylar if t in C and C[t].notna().any()]
    vol=np.log(C).diff().tail(63).std()
    adaylar.sort(key=lambda x: float(vol.get(x[0],1)))     # düşük oynaklık önce: düşük prim oranı, düşük risk puanı
    # 1 kontrat fiyatı tahmini (ATM ~3 ay: 0,4·S·σ·√T·100) ile aralıklara dağıt, aralıklar arasında sırayla dene: her fiyat aralığında öneri olsun
    def tahmin(t):
        S=float(C[t].dropna().iloc[-1]); return 0.4*S*float(vol.get(t,0.02))*math.sqrt(252)*math.sqrt(91/365)*100
    kova={}
    for a in adaylar: kova.setdefault(aralik(tahmin(a[0])),[]).append(a)
    sira=[]
    while any(kova.values()):
        for b in sorted(kova):
            if kova[b]: sira.append(kova[b].pop(0))
    adaylar=sira; dolu={}
    for t,tur in adaylar:
        if len(oneriler)>=EN_COK*4: break                  # Yahoo'yu gereksiz yormamak için
        if dolu.get(aralik(tahmin(t)),0)>=8: continue
        try:
            S=float(C[t].dropna().iloc[-1]); tk=yf.Ticker(t); z=zincir_sec(tk,S)
            if not z: continue
            orta=(z['bid']+z['ask'])/2; spread=(z['ask']-z['bid'])/orta
            if spread>0.15 or z['iv']<0.05: SAY['fark_genis']+=1; continue
            SAY['ok']+=1; dolu[aralik(tahmin(t))]=dolu.get(aralik(tahmin(t)),0)+1
            bil=bilanco_tarihi(tk); bil_ic=bool(bil and bil<=z['vade'])
            pp=orta/S*100; st=ist.get(tur,{})
            oneriler.append(dict(t=t,tur=tur,fiyat=round(S,2),**z,orta=round(orta,2),prim_pct=round(pp,1),spread=round(spread*100,1),
                bilanco=bil,bilanco_vadede=bil_ic,risk=risk_puani(pp,z['iv'],z['gun'],bil_ic,spread),
                kar_olasiligi=round((z['pz'] if z.get('pz') is not None else kar_olasiligi(S,z['K'],orta,z['iv'],z['gun']))*100),kar_bs=round(kar_olasiligi(S,z['K'],orta,z['iv'],z['gun'])*100),
                basabas=round(z['K']+orta,2),kontrat=round(z['ask']*100),gecmis=dict(isabet=(st.get('kademeli') or {}).get('isabet'),ort=(st.get('kademeli') or {}).get('ort'),medyan=(st.get('kademeli') or {}).get('medyan'))))
        except Exception as e: SAY['hata']+=1; print('oneri',t,repr(e)[:100])
    U=ucuz(C,tek,vol)
    B=bilanco_grup(C,tek)
    H=hedefli()
    try:
        import kucuk
        tk_al=[]
        p=os.path.join(HERE,'..','takip.json')
        if os.path.exists(p):
            for k in json.load(open(p)).get('kayit',[]):
                if k.get('side')=='LONG' and k.get('durum')=='acik' and k.get('son'): tk_al.append((k['t'],float(k['son']),'AL'))
        ad=[x for x in tk_al if x[1]<=150]+[(t,son_fiyat(C,t),'trend') for t in HISSE if bool(tek.get(t,False)) and son_fiyat(C,t)]
        gor=set(); ad=[x for x in ad if not (x[0] in gor or gor.add(x[0]))]
        KB,KB_say=kucuk.tara(ad,opsiyonlar,zincir_olas,N)
    except Exception as e: print('küçük bütçe',repr(e)[:150]); KB,KB_say=[],{}
    IVR=iv_sira()
    for o in oneriler+U+B+H: o['iv_sira']=IVR.get(o['t']); o['iv_etiket']=iv_etiket(o['iv_sira'])
    print('iv sırası',len(IVR),'hisse; ucuz',sum(v<=0.2 for v in IVR.values()))
    try: seviye_ekle(C,oneriler+U+B+H+KB)
    except Exception as e: print('seviye',repr(e)[:120])
    oneriler.sort(key=lambda x:(x.get('iv_etiket')!='ucuz',x['risk'],-x['kar_olasiligi']))   # ucuzlar öne (sınırda bulgu, erdem onayı 19 Ara)
    U.sort(key=lambda x:(x.get('iv_etiket')!='ucuz',not x['teknik'],x['prim_pct']))
    havuz=[]; say_ar={}
    for o in oneriler:                                    # fiyat filtresi için: her aralıktan en iyi ARALIK_HAVUZ öneri
        b=aralik(o['kontrat'])
        if say_ar.get(b,0)<ARALIK_HAVUZ: havuz.append(o); say_ar[b]=say_ar.get(b,0)+1
    oneriler=oneriler[:EN_COK]
    print('opsiyon fiyat aralıkları (1 kontrat $):',{f"{ARALIK[b]}+":n for b,n in sorted(say_ar.items())})
    print('opsiyon adaylar',len(adaylar),'sayac',SAY)
    # takip: önerilen kontratların kâğıt kaydı
    T=json.load(open(TAKIP)) if os.path.exists(TAKIP) else dict(acik={},kapanan=[])
    eski=False
    if KB: T['son_kucuk']=dict(tarih=bugun,liste=KB)
    elif T.get('son_kucuk'): KB=T['son_kucuk']['liste']
    if H: T['son_hedefli']=dict(tarih=bugun,liste=H)
    elif T.get('son_hedefli'): H=T['son_hedefli']['liste']
    if B: T['son_bil']=dict(tarih=bugun,liste=B)
    elif T.get('son_bil'): B=[b for b in T['son_bil']['liste'] if b['bilanco']>=bugun]
    if U: T['son_ucuz']=dict(tarih=bugun,liste=U)
    elif T.get('son_ucuz'): U=T['son_ucuz']['liste']
    if havuz: T['son_havuz']=dict(tarih=bugun,liste=havuz)
    elif T.get('son_havuz'): havuz=T['son_havuz']['liste']
    if oneriler: T['son_oneriler']=dict(tarih=bugun,liste=oneriler)
    elif adaylar and T.get('son_oneriler'):              # Yahoo bugün zincir vermediyse son geçerli öneriler (tarihiyle) gösterilir
        oneriler=T['son_oneriler']['liste']; eski=T['son_oneriler']['tarih']
    for o in ([] if eski else oneriler)+(U if T.get('son_ucuz',{}).get('tarih')==bugun else [])+(B if T.get('son_bil',{}).get('tarih')==bugun else [])+(H if T.get('son_hedefli',{}).get('tarih')==bugun else [])+(KB if T.get('son_kucuk',{}).get('tarih')==bugun else []):
        if o['sym'] not in T['acik']:
            T['acik'][o['sym']]=dict(t=o['t'],tur=o['tur'],K=o['K'],vade=o['vade'],tarih=bugun,giris=(o['ask'] if o['tur']=='kucuk' else o['orta']),S0=o['fiyat'],adim={},nakit=0.0,adet=1.0,maliyet=(o['ask'] if o['tur']=='kucuk' else o['orta']),**({'bil':o['bilanco']} if o['tur']=='bilanco' else {}),**({'bitis':o['islem_bitis']} if o['tur']=='hedefli' else {}))
    fiyatlar={}
    for sym,k in list(T['acik'].items()):
      try:
          gun=(dt.date.fromisoformat(k['vade'])-dt.date.today()).days
          try: q=kontrat_fiyat(sym)
          except Exception: q=None
          if q and q['bid']>=0 and q['ask']>0:
              m=q['bid'] if k.get('tur')=='kucuk' else (q['bid']+q['ask'])/2; S=son_fiyat(C,k['t'])   # küçük bütçe: çıkış bid
              r=m/k['giris']-1; kod,metin=tavsiye(r,gun,k['adim'],k.get('tur'),k.get('bil') or k.get('bitis'))
              if kod=='kademeli_sat': k['nakit']+=0.5*k['adet']*m; k['adet']*=0.5; k['adim']['sat1']=bugun
              elif kod=='kademeli_sat2': k['nakit']+=0.5*k['adet']*m; k['adet']*=0.5; k['adim']['sat2']=bugun
              sp=(q['ask']-q['bid'])/m if m>0 else 1
              k['son']=dict(tarih=bugun,orta=round(m,2),bid=q['bid'],ask=q['ask'],iv=round(q['iv'],3),S=S,r=round(r*100,1),gun=gun,
                            risk=risk_puani(m/S*100 if S else 5,q['iv'],gun,False,sp,r),tavsiye=kod,metin=metin)
              fiyatlar[sym]=dict(t=k['t'],K=k['K'],vade=k['vade'],orta=round(m,2),bid=q['bid'],ask=q['ask'],iv=round(q['iv'],3),S=S,gun=gun)
          if q and q['ask']>0 and k.get('son',{}).get('tavsiye') in ('bilanco_sat','hedef_sat'):   # bilanço grubu: açıklamadan sonraki gün kâğıtta kapat
              deger=k['nakit']+k['adet']*k['son']['orta']
              T['kapanan'].append(dict(sym=sym,t=k['t'],tur=k['tur'],tarih=k['tarih'],vade=k['vade'],getiri=round((deger/k['maliyet']-1)*100,1))); del T['acik'][sym]; continue
          if gun<-3:
              son=k.get('son',{}); deger=k['nakit']+k['adet']*max((son.get('S') or 0)-k['K'],0)
              T['kapanan'].append(dict(sym=sym,t=k['t'],tur=k['tur'],tarih=k['tarih'],vade=k['vade'],getiri=round((deger/k['maliyet']-1)*100,1)))
              del T['acik'][sym]
      except Exception as e: SAY['hata']+=1; print('takip',sym,repr(e)[:120])   # tek kayıt bütün dosyayı düşürmesin
    json.dump(T,open(TAKIP,'w'),ensure_ascii=False,indent=0)
    kap=T['kapanan']
    kayit=dict(acik=len(T['acik']),kapanan=len(kap),ort=round(float(np.mean([x['getiri'] for x in kap])),1) if kap else None,
               isabet=round(float(np.mean([x['getiri']>0 for x in kap]))*100) if kap else None)
    J=dict(tarih=dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes'),oneri_tarihi=eski or bugun,eski=bool(eski),sayac=SAY,piyasa=dip,istatistik=ist,kural=KURAL,oneriler=oneriler,havuz=havuz,aralik=ARALIK,ucuz=U,ucuz_ist=ucuz_istatistik(),bilanco=B,bil_ist=bil_istatistik(),hedefli=H,hedef_kazanc=HEDEF_KAZANC,kucuk=KB,kucuk_sayac=KB_say,kucuk_kural=dict(komisyon='0.65',tavan='500.00',dilim=['25','50','100','200','300','500']),occ=(json.load(open(os.path.join(HERE,'veri','occ_ozet.json'))) if os.path.exists(os.path.join(HERE,'veri','occ_ozet.json')) else None),kural_ucuz=KURAL_UCUZ,
           fiyatlar=fiyatlar,kagit={s:{**{x:k[x] for x in ('t','tur','K','vade','tarih','giris')},**k.get('son',{})} for s,k in T['acik'].items()},kayit=kayit)
    json.dump(J,open(os.path.join(OUT,'opsiyon.json'),'w'),ensure_ascii=False)
    print('opsiyon:',len(oneriler),'öneri,',len(T['acik']),'takipte; dip aktif' if dip['aktif'] else '')

if __name__=='__main__': main()
