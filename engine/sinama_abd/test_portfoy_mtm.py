"""portfoy_mtm.py birim sınamaları (yapay veri; ağ gerekmez). Çalıştırma: python3 test_portfoy_mtm.py"""
import os, sys
from decimal import Decimal as Dm
import numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import portfoy_mtm as PM
G=pd.bdate_range('2020-01-01',periods=10)

def kayit(t,giris_t,giris_f,stop,cikis_t,cikis_f,cikis_an,giris_an='acilis',h1_t=None,h1_f=None,sira=0):
    return dict(t=t,gun=giris_t,kaynak='test',dur='normal',giris_an=giris_an,giris_t=giris_t,giris_f=giris_f,stop=stop,h1_t=h1_t,h1_f=h1_f,
                cikis_t=cikis_t,cikis_f=cikis_f,cikis_an=cikis_an,sira=sira)
def kap(fiyat): return {d:fiyat for d in G}

def t1_ayni_gun_stop(risk=0.01):
    """ChatGPT örneği: açılış 100, stop 90, gün içi 89, kapanış 110 → ilk gün stoptan çıkış: özsermaye 1 − risk (%1 → 0,99; %2 → 0,98)."""
    O=np.full(10,100.0); H=O+15; L=np.r_[89.0,np.full(9,99.0)]; C=np.r_[110.0,np.full(9,110.0)]
    dd=pd.DataFrame(dict(Open=O,High=H,Low=L,Close=C),index=G); dd['EMA20']=100.0; dd['ATR']=2.0
    r=PM.yol(dict(gun=G[0]-pd.Timedelta(days=1),ref=99.0,stop=90.0,t1=130.0,t2=160.0),dd,10,1.0,True,acilis=True)
    assert r is not None and r[4]==G[0] and r[6]=='gun' and r[5]==90.0, r
    T=pd.DataFrame([kayit('A',r[0],r[1],90.0,r[4],r[5],r[6])])
    cv,df,atl=PM.portfoy(T,lambda k:risk,{'A':dict(zip(G,C))},0.0,False,None,G)
    assert len(df)==1 and abs(cv.iloc[0]-(1-risk))<1e-12, (cv.iloc[0],len(df))
    return 'aynı gün stop, risk %%%g: ilk gün özsermaye %.4f (beklenen %.4f)'%(risk*100,cv.iloc[0],1-risk)

def t2_acilis_alimi_ayni_gun_cikis_nakdini_kullanmaz():
    """A tüm nakitle alınmış, 3. gün gün içinde çıkıyor; B aynı gün açılışta alınmak isteniyor → nakit yok, atlanır. B kapanışta alınırsa alınır."""
    A=kayit('A',G[0],100.0,50.0,G[2],100.0,'gun')
    for an,beklenen in (('acilis',1),('kapanis',0)):
        B=kayit('B',G[2],100.0,50.0,G[5],100.0,'kapanis',giris_an=an,sira=1)
        cv,df,atl=PM.portfoy(pd.DataFrame([A,B]),lambda k:1.0,{'A':kap(100.0),'B':kap(100.0)},0.0,False,None,G,maxpay=Dm(1))
        assert atl==beklenen, (an,atl)
    return 'açılış alımı aynı günün çıkış nakdini kullanmıyor; kapanış alımı kullanabiliyor'

def t3_eszamanli_cikis():
    """A ve B aynı gün (biri gün içi, biri kapanış) çıkıyor → ikisi de deftere, nakit toplamı doğru."""
    A=kayit('A',G[0],100.0,90.0,G[3],110.0,'gun'); B=kayit('B',G[0],50.0,45.0,G[3],40.0,'kapanis',sira=1)
    cv,df,atl=PM.portfoy(pd.DataFrame([A,B]),lambda k:0.01,{'A':kap(100.0),'B':kap(50.0)},0.0,False,None,G)
    # A: risk 0,01 / stop payı 0,10 → tutar 0,1, kâr +0,01; B: tutar 0,1 (eq 1, sıra 2: aynı açılış özsermayesi), zarar −0,02
    assert len(df)==2 and atl==0 and abs(cv.iloc[3]-(1+0.01-0.02))<1e-12, (cv.iloc[3],atl)
    return 'eşzamanlı çıkış: özsermaye %.4f (beklenen 0,9900)'%cv.iloc[3]

def t4_yetersiz_nakit():
    """Aynı gün iki alım, ilki nakdin %80'i → ikincisi atlanır."""
    A=kayit('A',G[1],100.0,80.0,G[6],100.0,'kapanis'); B=kayit('B',G[1],100.0,80.0,G[6],100.0,'kapanis',sira=1)
    cv,df,atl=PM.portfoy(pd.DataFrame([A,B]),lambda k:0.16,{'A':kap(100.0),'B':kap(100.0)},0.0,False,None,G,maxpay=Dm(1))
    assert atl==1 and len(df)==1, (atl,len(df))
    return 'yetersiz nakit: ikinci alım atlandı'

def t5_yari_satis_ve_cikis_ayni_gun():
    """Yarı satış ve kapanış çıkışı aynı gün: gelir = yarısı hedefte + yarısı çıkışta; maliyet %0,2 (yarısı alış, yarısı satış)."""
    A=kayit('A',G[0],100.0,90.0,G[4],105.0,'kapanis',h1_t=G[4],h1_f=110.0)
    cv,df,atl=PM.portfoy(pd.DataFrame([A]),lambda k:0.01,{'A':kap(100.0)},0.002,False,None,G)
    p=df[0]; tutar=Dm('0.1'); adet=tutar/Dm(100); m=Dm('0.001')
    gelir=(adet/2*Dm(110))*(1-m)+(adet/2*Dm(105))*(1-m)
    assert p['gelir']==gelir and p['tutar']==tutar*(1+m), (p['gelir'],gelir)
    return 'yarı satış + çıkış aynı gün: gelir %s (Decimal, birebir)'%p['gelir'].quantize(Dm('0.0000001'))

def t6_acilista_alinan_ayni_gun_yari_satis():
    A=kayit('A',G[2],100.0,90.0,G[2],95.0,'gun',h1_t=G[2],h1_f=110.0)
    cv,df,atl=PM.portfoy(pd.DataFrame([A]),lambda k:0.01,{'A':kap(100.0)},0.0,False,None,G)
    assert len(df)==1 and abs(float(df[0]['kar'])-(0.1/100*(0.5*110+0.5*95)-0.1))<1e-15 and abs(cv.loc[G[2]]-(1+float(df[0]['kar'])))<1e-12
    return 'açılışta alınan pozisyonda aynı gün yarı satış ve çıkış işlendi'

def t1b_ayni_gun_stop_yuzde2(): return t1_ayni_gun_stop(0.02)

def t7_donem_sonu_acik():
    """Veri süre dolmadan biterse işlem elenmez: son kapanışla açık döner."""
    C=np.r_[np.full(5,100.0),np.full(5,104.0)]
    dd=pd.DataFrame(dict(Open=C,High=C+1,Low=C-1,Close=C),index=G); dd['EMA20']=100.0; dd['ATR']=2.0
    r=PM.yol(dict(gun=G[2],ref=100.0,stop=90.0,t1=130.0,t2=160.0),dd,60,1.0,False)
    assert r is not None and r[7] is True and r[4]==G[-1] and r[5]==104.0, r
    return 'dönem sonunda açık işlem son kapanışla (104) defterde kalıyor'

def t8_kismi_alim():
    """Kısmi alım: nakit yetmezse nakde sığan kadar alınır."""
    A=kayit('A',G[1],100.0,80.0,G[6],100.0,'kapanis'); B=kayit('B',G[1],100.0,80.0,G[6],100.0,'kapanis',sira=1)
    cv,df,atl=PM.portfoy(pd.DataFrame([A,B]),lambda k:0.16,{'A':kap(100.0),'B':kap(100.0)},0.0,False,None,G,maxpay=Dm(1),kismi=True)
    assert atl==0 and len(df)==2 and abs(float(df[1]['tutar'])-0.2)<1e-12, (atl,[float(p['tutar']) for p in df])
    return 'kısmi alım: ikinci alım kalan nakitle (0,2) yapıldı'

def t9_tekrar_tavan_olcum():
    """Aynı sembol iki kez: tekrar=False ikinciyi atlar; tekrar=True alır ve sayar. Risk %10 / stop payı %10 → ham tutar 1,0 > %50 tavan → tavan sayılır.
    Açık risk (başlangıç stopuna göre): 1. gün tutar 0,5, fiyat 100, stop 90 → risk 0,05."""
    A=kayit('A',G[1],100.0,90.0,G[6],100.0,'kapanis'); B=kayit('A',G[2],100.0,90.0,G[7],100.0,'kapanis')
    say={}; olc={}
    cv,df,atl=PM.portfoy(pd.DataFrame([A,B]),lambda k:0.10,{'A':kap(100.0)},0.0,False,None,G,tekrar=False,say=say,olc=olc)
    assert len(df)==1 and say.get('tekrar_atla')==1 and say.get('tavan')==1, (len(df),say)
    r=olc['gun'][G[1]]; assert abs(r[0]-0.05)<1e-12 and abs(r[1]-0.5)<1e-12 and r[2]==1 and r[3]==0, r
    assert olc['alim']==Dm('0.5'), olc['alim']
    say={}; olc={}
    cv,df,atl=PM.portfoy(pd.DataFrame([A,B]),lambda k:0.10,{'A':kap(100.0)},0.0,False,None,G,tekrar=True,say=say,olc=olc)
    assert len(df)==2 and say.get('tekrar')==1 and olc['gun'][G[2]][3]==1, (len(df),say,olc['gun'][G[2]])
    return 'tekrar yok: ikinci alım atlandı; tekrar var: alındı ve sayıldı; tavan sayıldı; açık risk 0,05 (beklenen 0,05)'

def t10_risk_tavani():
    """Risk tavanı %5: A riski 0,04 (tutar 0,4 × stop payı %10); B'nin riski 0,04 olacaktı, boşluk 0,01 → B tutarı 0,1'e küçülür. C sığmaz → alınmaz."""
    A=kayit('A',G[1],100.0,90.0,G[8],100.0,'kapanis'); B=kayit('B',G[1],100.0,90.0,G[8],100.0,'kapanis',sira=1); C=kayit('C',G[1],100.0,90.0,G[8],100.0,'kapanis',sira=2)
    say={}
    cv,df,atl=PM.portfoy(pd.DataFrame([A,B,C]),lambda k:0.04,{'A':kap(100.0),'B':kap(100.0),'C':kap(100.0)},0.0,False,None,G,maxpay=Dm(1),risk_tavan=0.05,say=say)
    tut=sorted(float(p['tutar']) for p in df)
    assert len(df)==2 and abs(tut[0]-0.1)<1e-12 and abs(tut[1]-0.4)<1e-12 and say.get('risk_kisma')==1 and say.get('risk_red')==1, (tut,say)
    return 'risk tavanı: ikinci alım 0,1 tutara küçüldü (beklenen 0,1), üçüncü alınmadı'

def t11_oynaklik_hedefi_ileri_bakmaz():
    """Oynaklık çarpanı gün d'de yalnız d'den önceki özsermayeden hesaplanır: dalgalı fiyat, pencere 3; her gün çarpan yeniden hesaplanıp karşılaştırılır."""
    GG=pd.bdate_range('2020-01-01',periods=40); px=100+10*np.sin(np.arange(40))
    kp={'A':dict(zip(GG,px))}
    A=dict(t='A',gun=GG[0],kaynak='test',dur='normal',giris_an='acilis',giris_t=GG[0],giris_f=float(px[0]),stop=50.0,h1_t=None,h1_f=None,cikis_t=GG[39],cikis_f=float(px[39]),cikis_an='kapanis',sira=0)
    Bs=[dict(A,t='A',gun=GG[i],giris_t=GG[i],giris_f=float(px[i]),sira=0) for i in (10,20,30)]
    olc={}
    cv,df,atl=PM.portfoy(pd.DataFrame([A]+Bs),lambda k:0.05,kp,0.0,False,None,GG,maxpay=Dm(1),hedef_oyn=0.15,pencere=3,carpan=(0.25,2.0),olc=olc)
    v=cv.values; n=0
    for i,d in enumerate(GG):
        if i>3:
            r=v[i-4:i][1:]/v[i-4:i][:-1]-1; sd=r.std(ddof=1)*np.sqrt(252); bek=min(max(0.15/sd,0.25),2.0) if sd>0 else 2.0
            assert abs(olc['carpan'][d]-bek)<1e-9, (d,olc['carpan'][d],bek); n+=1
    return 'oynaklık çarpanı %d günde yalnız önceki günlerle yeniden hesaplandı, hepsi tuttu'%n

if __name__=='__main__':
    for f in (t1_ayni_gun_stop,t1b_ayni_gun_stop_yuzde2,t7_donem_sonu_acik,t8_kismi_alim,t2_acilis_alimi_ayni_gun_cikis_nakdini_kullanmaz,t3_eszamanli_cikis,t4_yetersiz_nakit,t5_yari_satis_ve_cikis_ayni_gun,t6_acilista_alinan_ayni_gun_yari_satis,t9_tekrar_tavan_olcum,t10_risk_tavani,t11_oynaklik_hedefi_ileri_bakmaz):
        print('GEÇTİ', f.__name__, '·', f())
