"""Motor-ABD sınaması 35 (ChatGPT denetimi issue #2, yorum 7875721238, 19 Ara): 2 haftalık çıkış seçenekleri eşit riskle.
Soru: risk eşitlenince 20 gün × 2 kat hedef, yayındaki 10 gün × 1 kat hedeften hâlâ açıkça iyi mi?
ÖNCEDEN KAYIT (sonuçlara bakmadan, bu dosya ilk kez çalışmadan önce dala yazıldı; ayrıca esit_risk_kayit.md):
  · Havuz: her gün tarama (canli_havuz + f1 + f2 birleşimi, aynı sembol-gün bir kez), trend filtresi YOK, her gün hacim sırasında ilk 3, kapali'da alım yok.
  · Çıkışlar: 10g×1 (yayında), 10g×2, 20g×1, 20g×2; hepsinde H1'de yarı satış; ertesi gün açılış girişi; boşta nakit ^IRX (önceki seans).
  · Boyutlama A "sabit": işlem başına %1/3 risk (yayındaki %1'in her gün taramadaki karşılığı), %50 tavan.
  · Boyutlama B "eşit risk": aynı %1/3 temel risk × oynaklık çarpanı (hedef yıllık %15, son 60 seansın özsermaye getirisi, YALNIZ önceki seanslar,
    çarpan 0,25-2,0 arasına kırpılır) + toplam açık risk tavanı özsermayenin %15'i (başlangıç stopuna göre). Dört çıkışta aynı parametreler.
  · Maliyet: gidiş-dönüş %0,2 ve %0,5.
  · Dönemler: geliştirme 1993-01-01..2015-12-31, İLERİ TEST 2016-01-01..verinin sonu (parametreler yukarıda sabit; ileri test sonucuna göre değiştirilmez).
  · Karar kuralı ("açıkça iyi"): eşit risk boyutlamasında, iki maliyette de (a) 20g×2 − 10g×1 aylık getiri farkı tüm dönemde NW t ≥ 2,
    (b) ileri test döneminde yıllık getiri farkı > 0 ve Sharpe 20g×2 > 10g×1, (c) geliştirme döneminde de Sharpe 20g×2 > 10g×1. Biri tutmazsa "açıkça iyi değil".
  · Fiyatlar: Actions önbelleğindeki sabit kopya gunluk_1989.pkl (anahtar fiyat-kopya-20261219); sha256 sonuçta yazılır.
Ek ölçüm: açılış boşluğunda başlangıç stopunun altında kapanan işlemler (sayı, pay, stopu aşan zarar R cinsinden ve özsermaye yüzdesi olarak).
Çıktılar: sonuc_esit_risk.json, esit_risk_ozsermaye.csv.gz, esit_risk_bosluk.csv.gz (stopu aşan boşluk işlemleri)."""
import os, sys, json, time, hashlib, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
from decimal import Decimal as Dm
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.dirname(HERE))
import portfoy_mtm as PM

GEL=('1993-01-01','2015-12-31'); ILERI=('2016-01-01','2100-12-31')
CIK={'10g×1':(10,1.0,True),'10g×2':(10,2.0,True),'20g×1':(20,1.0,True),'20g×2':(20,2.0,True)}
BOY={'sabit':dict(),'eşit risk':dict(hedef_oyn=0.15,pencere=60,carpan=(0.25,2.0),risk_tavan=0.15)}

def ozet(cv,a=None,b=None):
    s=cv if a is None else cv[(cv.index>=a)&(cv.index<=b)]
    s=s/s.iloc[0]; r=s.pct_change().dropna(); y=(s.index[-1]-s.index[0]).days/365.25
    return dict(getiri=round(100*(s.iloc[-1]**(1/y)-1),2),dusus=round(100*(s/s.cummax()-1).min(),2),
                oynaklik=round(100*r.std()*np.sqrt(252),2),sharpe=round(float(r.mean()/r.std()*np.sqrt(252)),3))
def tfark(a,b,bas=None,son=None):
    m=pd.concat([PM.aylik(a),PM.aylik(b)],axis=1,sort=True).dropna()
    if bas: m=m[(m.index>=bas)&(m.index<=son)]
    return PM.nwt(m.iloc[:,0]-m.iloc[:,1])

if __name__=='__main__':
    t0=time.time(); D=PM.veri(); spy=D['SPY']; gunler=spy.index
    pk=os.path.join(HERE,'gunluk_1989.pkl'); sha=hashlib.sha256(open(pk,'rb').read()).hexdigest() if os.path.exists(pk) else None
    print('fiyat kopyası sha256',sha,'sembol',len(D),'son gün',str(gunler[-1].date()))
    HV=[]
    for fz,fn in ((0,'canli_havuz.csv.gz'),(1,'canli_havuz_f1.csv.gz'),(2,'canli_havuz_f2.csv.gz')):
        Y=pd.read_csv(os.path.join(HERE,fn),parse_dates=['gun']); Y=Y[Y.t.isin(D.keys())].reset_index(drop=True); Y['rid']=Y.index+fz*10**6; HV.append(Y)
    HER=pd.concat(HV,ignore_index=True); SEC=PM.sec_hafta(HER)
    print('her gün havuz',len(HER),'seçilen',len(SEC))
    cks={f'{n}_{tk}_{int(h)}_1':(n,tk,h,True) for (n,tk,h) in CIK.values()}
    G={t:g.to_dict('records') for t,g in SEC.groupby('t')}
    with cf.ProcessPoolExecutor() as ex: ol=[r for L_ in ex.map(PM.olay,[(t,D[t],G[t],cks) for t in G],chunksize=2) for r in L_]
    OL=pd.DataFrame(ol); OK=OL[OL.neden.isna()] if 'neden' in OL else OL
    print('olay',len(OL),'giriş yok',int(OL.neden.notna().sum()) if 'neden' in OL else 0,'sn',round(time.time()-t0))
    hk=pd.read_csv(os.path.join(HERE,'hedge_veri.csv.gz'),parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx=hk.shift(1).to_dict(); kapan={t:D[t].Close.to_dict() for t in G}
    out=dict(tarih=str(pd.Timestamp.today().date()),surum=1,aciklama=__doc__.split('\n')[0],fiyat_kopyasi_sha256=sha,sembol=len(D),son_gun=str(gunler[-1].date()),
             secilen=int(len(SEC)),donemler=dict(gelistirme=GEL,ileri_test=['2016-01-01',str(gunler[-1].date())]))
    egri={}; bos_rows=[]
    for cad,cik in CIK.items():
        key=f'{cik[0]}_{cik[1]}_{int(cik[2])}_1'
        T_=SEC.merge(OK[OK.sec==key].drop(columns=[c for c in ('sec','neden') if c in OK]),on='rid'); T_['sira']=T_.groupby('gun').cumcount()
        for bad,bk in BOY.items():
            for mal in (0.002,0.005):
                ad=f"{cad} · {bad} · maliyet %{str(mal*100).rstrip('0').rstrip('.').replace('.',',')}"
                say={}; olc={}
                cv,df,atl=PM.portfoy(T_,lambda k:1/300,kapan,mal,True,irx,gunler,say=say,olc=olc,**bk); egri[ad]=cv
                g=pd.DataFrame.from_dict(olc.get('gun',{}),orient='index',columns=['risk','poz','adet','fazla'])
                # açılış boşluğunda başlangıç stopunun altında çıkış
                mh=mal/2; n_bos=0; R_=[]; Q_=[]
                for p in df:
                    if p['cikis_an']!='acilis' or not (p['cikis_f']<p['stop']): continue
                    n_bos+=1; e=p['giris_f']; st=p['stop']; ex_=p['cikis_f']
                    adet0=float(p['tutar'])/(e*(1+mh)); kalan=adet0*(0.5 if p['h1ok'] else 1.0)
                    i=cv.index.searchsorted(p['cikis_t']); eqd=float(cv.iloc[max(i-1,0)])
                    R_.append((st-ex_)/(e-st)); Q_.append(100*(st-ex_)*kalan/eqd)
                    if mal==0.002: bos_rows.append(dict(secenek=ad,t=p['t'],giris_t=p['giris_t'].date(),giris_f=round(e,4),stop=round(st,4),cikis_t=p['cikis_t'].date(),
                                                         cikis_f=round(ex_,4),stopu_asan_R=round((st-ex_)/(e-st),3),ozsermaye_kaybi_ek_yuzde=round(Q_[-1],4)))
                o=dict(cikis=cad,boyut=bad,maliyet=mal,islem=int(len(df)),nakit_reddi=int(atl),risk_kisma=int(say.get('risk_kisma',0)),risk_red=int(say.get('risk_red',0)),
                       tum=ozet(cv),gelistirme=ozet(cv,*GEL),ileri_test=ozet(cv,*ILERI),
                       acik_risk_yuzde=dict(ort=round(100*g.risk.mean(),2),p95=round(100*g.risk.quantile(.95),2),en_cok=round(100*g.risk.max(),2)),
                       carpan_ort=round(float(np.mean(list(olc['carpan'].values()))),3) if 'carpan' in olc else 1.0,
                       bosluk_stop_alti=dict(sayi=n_bos,islem_payi_yuzde=round(100*n_bos/max(len(df),1),2),
                                             asan_R_ort=round(float(np.mean(R_)),3) if R_ else 0,asan_R_en_cok=round(float(np.max(R_)),3) if R_ else 0,
                                             ek_kayip_ozsermaye_yuzde_ort=round(float(np.mean(Q_)),3) if Q_ else 0,
                                             ek_kayip_ozsermaye_yuzde_en_cok=round(float(np.max(Q_)),3) if Q_ else 0,
                                             ek_kayip_toplam_yuzde_puan=round(float(np.sum(Q_)),2)))
                out[ad]=o; print(ad,o['tum'],o['ileri_test'],o['acik_risk_yuzde'],o['bosluk_stop_alti']['sayi'])
    K=out.setdefault('karsilastirma',{})
    for bad in BOY:
        for m in (' · maliyet %0,2',' · maliyet %0,5'):
            b=egri[f'10g×1 · {bad}{m}']
            for cad in ('10g×2','20g×1','20g×2'):
                a=egri[f'{cad} · {bad}{m}']
                K[f'{cad} − 10g×1 · {bad}{m}']=dict(t_tum=tfark(a,b),t_gelistirme=tfark(a,b,*GEL),t_ileri=tfark(a,b,*ILERI),
                    fark_getiri_tum=round(out[f'{cad} · {bad}{m}']['tum']['getiri']-out[f'10g×1 · {bad}{m}']['tum']['getiri'],2),
                    fark_getiri_ileri=round(out[f'{cad} · {bad}{m}']['ileri_test']['getiri']-out[f'10g×1 · {bad}{m}']['ileri_test']['getiri'],2))
    # önceden kayıtlı karar kuralı
    kr={}
    for m in (' · maliyet %0,2',' · maliyet %0,5'):
        a=out[f'20g×2 · eşit risk{m}']; b=out[f'10g×1 · eşit risk{m}']; k=K[f'20g×2 − 10g×1 · eşit risk{m}']
        kr[m.strip(' ·')]=dict(a_t_tum_en_az_2=bool(k['t_tum'] is not None and k['t_tum']>=2),
                               b_ileri_getiri_farki_arti=bool(k['fark_getiri_ileri']>0),b_ileri_sharpe=bool(a['ileri_test']['sharpe']>b['ileri_test']['sharpe']),
                               c_gelistirme_sharpe=bool(a['gelistirme']['sharpe']>b['gelistirme']['sharpe']))
    out['karar_kurali']=kr; out['karar']='açıkça iyi' if all(all(v.values()) for v in kr.values()) else 'açıkça iyi değil'
    sp=spy.Close/spy.Close.iloc[0]; out['SPY toplam getiri (temettü dahil)']=dict(tum=ozet(sp[sp.index>='1993-01-01']),gelistirme=ozet(sp,*GEL),ileri_test=ozet(sp,*ILERI))
    pd.DataFrame(egri).to_csv(os.path.join(HERE,'esit_risk_ozsermaye.csv.gz'),float_format='%.6f')
    pd.DataFrame(bos_rows).to_csv(os.path.join(HERE,'esit_risk_bosluk.csv.gz'),index=False)
    out['sure_sn']=round(time.time()-t0)
    json.dump(out,open(os.path.join(HERE,'sonuc_esit_risk.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print('KARAR',out['karar'],kr,'sn',out['sure_sn'])
