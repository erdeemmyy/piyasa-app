"""Motor-ABD sınaması 34 (ChatGPT denetimi issue #2, yorum 7874887054, 20 Ara): tarama fazlarının birleştirilmesi ve her gün tarama.
Ölçüm portfoy_mtm.portfoy (sürüm 3 + ölçüm kancaları) ile: açılış girişi, boşta nakit ^IRX (önceki seans), maliyet %0,2 ve %0,5 (gidiş-dönüş).
Havuzlar: faz 0 = canli_havuz.csv.gz, faz 1/2 = canli_havuz_f1/f2.csv.gz (her biri 3 işlem gününde bir tarama, başlangıç günü farklı).
Her gün tarama havuzu = üç fazın birleşimi (her işlem günü tam olarak bir fazda taranmış).
Seçenekler (her kural için):
  · faz 0 / 1 / 2: ayrı hesap, yayındaki risk (2h %1; 2a %2, acik'ta %1).
  · üç hesap eşit sermaye: her faza 1/3 sermaye, dengeleme yok (= üç eğrinin ortalaması). ChatGPT'nin birleştirmesi.
  · her gün tarama · 1/3 risk: tek hesap, ortak nakit, işlem başına yayındaki riskin 1/3'ü, aynı sembolde tekrar alım serbest.
  · her gün tarama · 1/3 risk · tekrar yok: aynı, ama sembolde açık pozisyon varken yeni alım yok.
Kurallar: 2h canlı (10 gün, hedef x1, yarı satış), 2h aday (20 gün, hedef x2, yarı satış, trende karşı yok), 2h trend filtresinin katkısı için
2h 20g·x2 trend filtresiz ve 2h canlı çıkış + trend filtresi; 2a canlı ve 2a aday (60 gün, hedef x1,5, yarı satış yok; 2a her gün taramada her gün 1. hisse).
Ölçümler: yıllık getiri / en büyük düşüş (günlük değerleme), 1993-2009 ve 2010-2026, on yıllar; açık risk (başlangıç stopuna göre, açık
pozisyonların stopa kadar kaybı / özsermaye; izleyen stop yükselişi hesaba katılmaz, yani üst sınır), pozisyon değeri / özsermaye, açık pozisyon sayısı,
devir hızı (yıllık alım tutarı / ortalama özsermaye), %50 tavanın bağladığı alım, aynı sembolde tekrar alım, nakit reddi.
Karşılaştırma: aylık getiri farklarında Newey-West t (gecikme 3).
Çıktılar: sonuc_birlesik.json, birlesik_ozsermaye.csv.gz, birlesik_defter.csv.gz (her gün tarama seçenekleri)."""
import os, sys, json, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
from decimal import Decimal as Dm
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.dirname(HERE))
import portfoy_mtm as PM

def rap(cv):
    return dict(tum=PM.ist(cv),A_1993_2009=PM.ist(cv,'1993-01-01','2009-12-31'),B_2010_2026=PM.ist(cv,'2010-01-01','2026-12-31'),
                on_yil=[PM.ist(cv,f'{d}-01-01',f'{d+9}-12-31')[0] for d in (1993,2000,2010,2020)])
def tfark(a,b):
    m=pd.concat([PM.aylik(a),PM.aylik(b)],axis=1,sort=True).dropna(); return PM.nwt(m.iloc[:,0]-m.iloc[:,1])

if __name__=='__main__':
    t0=time.time(); D=PM.veri(); spy=D['SPY']; gunler=spy.index
    HV={}
    for fz,fn in ((0,'canli_havuz.csv.gz'),(1,'canli_havuz_f1.csv.gz'),(2,'canli_havuz_f2.csv.gz')):
        Y=pd.read_csv(os.path.join(HERE,fn),parse_dates=['gun']); Y=Y[Y.t.isin(D.keys())].reset_index(drop=True); Y['rid']=Y.index+fz*10**6; HV[fz]=Y
    HER=pd.concat(HV.values(),ignore_index=True)
    print('havuz',{k:len(v) for k,v in HV.items()},'her gün',len(HER),'aynı (t,gün) çifti',int(HER.duplicated(['t','gun']).sum()))
    r2h=lambda k:0.01; r2a=lambda k:0.02 if k['dur']=='normal' else 0.01
    KUR={  # ad -> (liste, trend filtresi, çıkış (gün, hedef çarpanı, yarı satış))
        '2h canlı':('2h',False,(10,1.0,True)), '2h aday':('2h',True,(20,2.0,True)),
        '2h 20g·x2 trend filtresiz':('2h',False,(20,2.0,True)), '2h canlı çıkış + trend filtresi':('2h',True,(10,1.0,True)),
        '2a canlı':('2a',False,(60,1.5,False)), '2a aday':('2a',True,(60,1.5,False))}
    def sec(L,tf,Y,her_gun):
        Y=Y[Y.score!=-3] if tf else Y
        return PM.sec_hafta(Y) if L=='2h' else PM.sec_ay(Y,ara=1 if her_gun else 3)
    S={}  # ad -> (kural adı, seçim, risk böleni, tekrar, maliyet)
    for kad,(L,tf,cik) in KUR.items():
        for mal in (0.002,0.005):
            m=f" · maliyet %{str(mal*100).rstrip('0').rstrip('.').replace('.',',')}"
            for fz in (0,1,2): S[f'{kad} · faz {fz}{m}']=(kad,sec(L,tf,HV[fz],False),1,True,mal)
            S[f'{kad} · her gün tarama · 1/3 risk{m}']=(kad,sec(L,tf,HER,True),3,True,mal)
            S[f'{kad} · her gün tarama · 1/3 risk · tekrar yok{m}']=(kad,sec(L,tf,HER,True),3,False,mal)
    cks={f'{n}_{tk}_{int(h)}_1':(n,tk,h,True) for (n,tk,h) in {v[2] for v in KUR.values()}}
    gerek=set().union(*[set(v[1].rid) for v in S.values()]); Z=HER[HER.rid.isin(gerek)]
    G={t:g.to_dict('records') for t,g in Z.groupby('t')}
    with cf.ProcessPoolExecutor() as ex: ol=[r for L_ in ex.map(PM.olay,[(t,D[t],G[t],cks) for t in G],chunksize=2) for r in L_]
    OL=pd.DataFrame(ol); OK=OL[OL.neden.isna()] if 'neden' in OL else OL
    print('olay',len(OL),'giriş yok',int(OL.neden.notna().sum()) if 'neden' in OL else 0,'sn',round(time.time()-t0))
    hk=pd.read_csv(os.path.join(HERE,'hedge_veri.csv.gz'),parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx=hk.shift(1).to_dict(); kapan={t:D[t].Close.to_dict() for t in G}
    out=dict(tarih=str(pd.Timestamp.today().date()),surum=1,aciklama=__doc__.split('\n')[0],havuz={str(k):int(len(v)) for k,v in HV.items()}); egri={}; deft=[]
    for ad,(kad,Y,bol,tek,mal) in S.items():
        L,tf,cik=KUR[kad]; key=f'{cik[0]}_{cik[1]}_{int(cik[2])}_1'
        T_=Y.merge(OK[OK.sec==key].drop(columns=[c for c in ('sec','neden') if c in OK]),on='rid'); T_['sira']=T_.groupby('gun').cumcount()
        rf=(r2a if L=='2a' else r2h); rfb=(lambda k,rf=rf,bol=bol:rf(k)/bol)
        say={}; olc={}
        cv,df,atl=PM.portfoy(T_,rfb,kapan,mal,True,irx,gunler,say=say,olc=olc,tekrar=tek); egri[ad]=cv
        g=pd.DataFrame.from_dict(olc.get('gun',{}),orient='index',columns=['risk','poz','adet','fazla'])
        yil=(cv.index[-1]-cv.index[0]).days/365.25
        o=dict(kural=kad,secilen=int(len(Y)),islem=int(len(df)),nakit_reddi=int(atl),tavan=int(say.get('tavan',0)),tekrar_alim=int(say.get('tekrar',0)),
               tekrar_atla=int(say.get('tekrar_atla',0)),
               acik_risk_yuzde=dict(ort=round(100*g.risk.mean(),2),p95=round(100*g.risk.quantile(.95),2),en_cok=round(100*g.risk.max(),2)),
               pozisyon_yuzde=dict(ort=round(100*g.poz.mean(),1),en_cok=round(100*g.poz.max(),1)),
               acik_pozisyon=dict(ort=round(g.adet.mean(),1),en_cok=int(g.adet.max())),
               tekrar_sembol_gun_payi=round(float((g.fazla>0).mean()),4),
               devir_hizi_yillik=round(float(olc.get('alim',Dm(0)))/yil/float(cv.mean()),2),**rap(cv))
        out[ad]=o; print(ad,o['tum'],o['islem'],o['nakit_reddi'],o['acik_risk_yuzde'],o['devir_hizi_yillik'])
        if 'her gün' in ad:
            q=lambda x:str(x.quantize(Dm('0.000001')))
            deft+=[dict(secenek=ad,t=p['t'],sinyal=p['gun'].date(),giris_t=p['giris_t'].date(),giris_f=round(p['giris_f'],4),stop=round(p['stop'],4),
                        cikis_an=p['cikis_an'],cikis_t=p['cikis_t'].date(),cikis_f=round(p['cikis_f'],4),donem_sonu_acik=p['acik'],
                        tutar=q(p['tutar']),gelir=q(p['gelir']),kar=q(p['kar'])) for p in df]
    # üç hesap eşit sermaye (dengeleme yok) ve karşılaştırmalar
    for kad in KUR:
        for mal in (0.002,0.005):
            m=f" · maliyet %{str(mal*100).rstrip('0').rstrip('.').replace('.',',')}"
            F=pd.concat([egri[f'{kad} · faz {fz}{m}'] for fz in (0,1,2)],axis=1).dropna(); F=F/F.iloc[0]; com=F.mean(axis=1)
            ad=f'{kad} · üç hesap eşit sermaye{m}'; egri[ad]=com
            pay=(F.iloc[-1]/F.iloc[-1].sum()*100).round(1).tolist()
            out[ad]=dict(kural=kad,donem_sonu_faz_payi_yuzde=pay,en_kotu_faz=min((out[f'{kad} · faz {fz}{m}']['tum'] for fz in (0,1,2)),key=lambda x:x[0]),**rap(com))
            for ek in (' · her gün tarama · 1/3 risk',' · her gün tarama · 1/3 risk · tekrar yok'):
                out[f'{kad}{ek}{m}']['nw_t_uc_hesaba_karsi']=tfark(egri[f'{kad}{ek}{m}'],com)
            print(ad,out[ad]['tum'],pay)
    for m in (' · maliyet %0,2',' · maliyet %0,5'):   # 2h trend filtresinin katkısı: filtreli − filtresiz, aynı çıkış
        for a,b in (('2h aday','2h 20g·x2 trend filtresiz'),('2h canlı çıkış + trend filtresi','2h canlı'),('2h 20g·x2 trend filtresiz','2h canlı')):
            for ek in [f' · faz {fz}' for fz in (0,1,2)]+[' · üç hesap eşit sermaye',' · her gün tarama · 1/3 risk',' · her gün tarama · 1/3 risk · tekrar yok']:
                out.setdefault('karsilastirma',{})[f'{a} − {b}{ek}{m}']=dict(fark_yillik=round(out[f'{a}{ek}{m}']['tum'][0]-out[f'{b}{ek}{m}']['tum'][0],1),
                                                                         nw_t=tfark(egri[f'{a}{ek}{m}'],egri[f'{b}{ek}{m}']))
    sp=spy.Close[spy.index>=min(c.index[0] for c in egri.values())]; sp=sp/sp.iloc[0]; egri['SPY toplam getiri (temettü dahil)']=sp; out['SPY toplam getiri (temettü dahil)']=rap(sp)
    pd.DataFrame(egri).to_csv(os.path.join(HERE,'birlesik_ozsermaye.csv.gz'),float_format='%.6f')
    pd.DataFrame(deft).to_csv(os.path.join(HERE,'birlesik_defter.csv.gz'),index=False)
    out['sure_sn']=round(time.time()-t0)
    json.dump(out,open(os.path.join(HERE,'sonuc_birlesik.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print('bitti',out['sure_sn'])
