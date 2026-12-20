"""Küçük Bütçe opsiyon taraması (GitHub #5, erdem onayı 20 Ara "Hepsi evet"). SINANMAMIŞ · bilgi.
İşlem başına toplam en çok 500 $: tam kontrat, giriş ASK × 100 × adet + giriş komisyonu + çıkış komisyonu rezervi.
Çıkış BID ile (fiyat yoksa satış varsayılmaz). Yalnız tek bacaklı, tamamı ödenmiş long call (açığa satış, marjin, kesirli kontrat yok).
PARA: tüm dolar tutarları Decimal; prim 0,01 $'a, kontrat tutarı 1 sente; yuvarlama ROUND_HALF_UP; bütçe kontrolü yuvarlamadan
SONRA yapılır (500,00 kabul, 500,01 ret). Komisyon varsayımı: kontrat başına 0,65 $ (giriş) + 0,65 $ (çıkış rezervi); kullanıcı ücretsiz
aracı kullanıyorsa toplam 1,30 $ daha az olur.
Seçim: teknik olumlu hisseler + motorun açık AL verdiği hisseler; vade 15-90 gün; kullanım fiyatı hissenin %0-25 üstü;
canlı çift taraflı fiyat (bid>0, ask≥bid), makas ≤ ortanın %25'i, açık pozisyon ≥100, son işlem ≤3 gün önce.
Her bütçe diliminde (≤25, 25-50, 50-100, 100-200, 200-300, 300-500 $; üst sınır dahil) piyasanın fiyatladığı kâr ihtimaline göre ilk 8."""
import math, datetime as dt
from decimal import Decimal, ROUND_HALF_UP
import pandas as pd

CARPAN=100
KOMISYON=Decimal('0.65')            # kontrat başına, tek yön
TAVAN=Decimal('500.00')
DILIM=[Decimal(x) for x in ('25','50','100','200','300','500')]
SENT=Decimal('0.01')

def D(x): return Decimal(str(x)).quantize(SENT,rounding=ROUND_HALF_UP)
def toplam_maliyet(ask,adet=1):
    """Giriş: ask × 100 × adet + giriş komisyonu + çıkış komisyonu rezervi (Decimal, 1 sent)."""
    return (D(ask)*CARPAN*adet+KOMISYON*adet*2).quantize(SENT,rounding=ROUND_HALF_UP)
def butcede(maliyet,limit=TAVAN): return maliyet<=Decimal(str(limit))
def dilim(maliyet):
    for i,u in enumerate(DILIM):
        if maliyet<=u: return i
    return None
def gerekli_fiyat(K,maliyet,kat):
    """Vadede net kat× (çıkış komisyonu sonrası) için gereken hisse fiyatı: K + (kat × maliyet + çıkış komisyonu) / 100."""
    return (Decimal(str(K))+(maliyet*kat+KOMISYON)/CARPAN).quantize(SENT,rounding=ROUND_HALF_UP)

def tara(adaylar,opsiyonlar,zincir_olas,N,en_cok_hisse=30,dilim_basi=8,bugun=None):
    """adaylar: [(t, S, kaynak)]; opsiyonlar(tk) vade listesi; zincir_olas(c,X) piyasa olasılığı."""
    import yfinance as yf
    bugun=bugun or dt.date.today(); havuz=[]; say=dict(hisse=0,zincir=0,kontrat=0,bayat=0,makas=0,oi=0,butce_disi=0)
    for t,S,kaynak in adaylar[:en_cok_hisse]:
        try:
            tk=yf.Ticker(t); o=opsiyonlar(tk,(0,10)); say['hisse']+=1
            ex=[(e,(dt.date.fromisoformat(e)-bugun).days) for e in (o or [])]
            ex=[x for x in ex if 15<=x[1]<=90]
            sec=[]
            for hedef in (30,60):            # iki vade: ~1 ay ve ~2 ay
                if ex:
                    e=min(ex,key=lambda x:abs(x[1]-hedef))
                    if e not in sec: sec.append(e)
            for e,g in sec:
                c=tk.option_chain(e).calls; say['zincir']+=1
                for r in c.itertuples():
                    if not (S<=r.strike<=S*1.25): continue
                    say['kontrat']+=1
                    bid,ask=float(r.bid or 0),float(r.ask or 0)
                    if not (bid>0 and ask>=bid): say['makas']+=1; continue
                    orta=(bid+ask)/2
                    if (ask-bid)/orta>0.25: say['makas']+=1; continue
                    oi=int(0 if r.openInterest!=r.openInterest else r.openInterest)
                    if oi<100: say['oi']+=1; continue
                    lt=pd.Timestamp(r.lastTradeDate).tz_localize(None) if getattr(r,'lastTradeDate',None) is not None else None
                    if lt is None or (pd.Timestamp(bugun)-lt.normalize()).days>3: say['bayat']+=1; continue
                    m=toplam_maliyet(ask)
                    if not butcede(m): say['butce_disi']+=1; continue
                    K=float(r.strike); bas=gerekli_fiyat(K,m,1)
                    pz=zincir_olas(c,float(bas))
                    iv=float(r.impliedVolatility or 0)
                    if pz is None and iv>0:
                        T=g/365; pz=N((math.log(S/float(bas))-0.5*iv*iv*T)/(iv*math.sqrt(T)))
                    kat={str(k):str(gerekli_fiyat(K,m,k)) for k in (2,3,5)}
                    havuz.append(dict(t=t,kaynak=kaynak,tur='kucuk',sym=r.contractSymbol,vade=e,gun=g,K=K,fiyat=round(S,2),
                        bid=bid,ask=ask,orta=round(orta,2),makas=round((ask-bid)/orta*100,1),oi=oi,hacim=int(0 if r.volume!=r.volume else r.volume),
                        iv=round(iv,3),son_islem=str(lt.date()),maliyet=str(m),kontrat=float(m),dilim=dilim(m),basabas=str(bas),
                        basabas_pct=round((float(bas)/S-1)*100,1),kat_fiyat=kat,kat_pct={k:round((float(v)/S-1)*100,1) for k,v in kat.items()},
                        kar_olasiligi=round(pz*100) if pz is not None else None,hisse_sermaye=str(D(K)*CARPAN),risk=10))
        except Exception as x: print('kucuk',t,repr(x)[:100])
    out=[]
    for i in range(len(DILIM)):
        d=[h for h in havuz if h['dilim']==i]
        d.sort(key=lambda h:-(h['kar_olasiligi'] or 0))
        gor=set(); n=0
        for h in d:
            if (h['t'],h['vade']) in gor: continue          # aynı hisse+vadeden tek kontrat
            gor.add((h['t'],h['vade'])); out.append(h); n+=1
            if n>=dilim_basi: break
    print('küçük bütçe',len(out),'öneri',say)
    return out,say
