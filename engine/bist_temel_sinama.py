"""BIST'e özgü temel skor sınaması, uzun geçmiş (araştırma; motor çalıştırmaz). Kullanım: python bist_temel_sinama.py <isy_mali.csv>
Soru: BIST uzun vade listesinde bugünkü temel skor (ABD için yazılmış mutlak eşikler) yerine daha iyi bir seçim var mı? Hisse sayısı/değerleme düzeltmesi işe yarar mı?
Veri: İş Yatırım yıllık mali tabloları (isy_mali.py; 2008–2025, TL), Yahoo düzeltilmiş günlük fiyatlar, USDTRY.
Yöntem: her yıl 30 Haziran'da önceki mali yılın tablosuyla seçim, 12 ay tutma, getiri USD, eşit ağırlık. Evren: o gün 20 günlük işlem hacmi en yüksek %60.
Uzun vade listesindeki trend şartı (fiyat ≥ 0,85 × SMA200) bütün seçimlere uygulanır (asıl karşılaştırma); şartsız sonuç da verilir.
Veri hatası eleği: BIST'te günlük fiyat sınırı ±%10; pencerede tek günde |getiri| > %25 olan hisse-yıl (Yahoo'nun eksik bedelsiz düzeltmesi) dışarıda.
Piyasa değeri: son ödenmiş sermaye (nominal 1 TL'lik pay sayısı) × düzeltilmiş fiyat.
Seçimler:
- MEVCUT: wl_fund.fscore'un BIST'te bugün fiilen çalışan hali (büyüme + faaliyet marjı + serbest nakit + net nakit; değerleme yok). Kural: ≥60 ya da (≥50 ve büyüme ≥ %20).
- MEVCUT+DEG: aynı skor + değerleme puanları (fiyat/satış, F/K; hisse sayısı düzeltmesi yapılsaydı). Aynı kural.
- KF: kalite (özkaynak kârlılığı, faaliyet marjı, serbest nakit/varlık, düşük finansal borç/özkaynak) + değerleme (kazanç getirisi, defter/piyasa, serbest nakit/piyasa değeri)
  ölçülerinin BIST içi yüzdelik ortalaması; en iyi %20. KAL: yalnız kalite. DEG: yalnız değerleme. (Yıllık büyüme kullanılmaz: TMS 29 ve enflasyon bozar.)
Önyargılar: evren bugün işlem gören hisseler (borsadan çıkanlar yok; bütün seçimleri aynı ölçüde şişirir), bugünkü pay sayısı geçmiş bedelli artırımları yok sayar."""
import sys, os, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
YILLAR=list(range(2009,2027))
ZAMAN={      # alım zamanlaması kurguları (erdem'in önerisi: temel seçer, genel gösterge + teknik zamanlar, kademeli alım)
 'tek':dict(),                                        # oluşum günü hepsi, 12 ay tut
 'kad_zaman':dict(kademe=3,tetik='zaman'),            # 3 dilim: 0., 2., 4. ay
 'kad_dusus':dict(kademe=3,tetik='dusus'),            # 3 dilim: ilk alım, -%7, -%14 (dolmayan dilim nakit)
 'genel':dict(rejim='giris'),                         # genel gösterge açıksa al
 'genel_cik':dict(rejim='cikis'),                     # genel gösterge kapanınca nakde dön
 'genel_tek':dict(rejim='giris',teknik=True),         # genel gösterge + hisse 200g üstü
 'genel_tek_kad':dict(rejim='giris',teknik=True,kademe=3,tetik='zaman'),
 'genel_cik_tek_kad':dict(rejim='cikis',teknik=True,kademe=3,tetik='zaman'),
 'bekle':dict(bekle=True),                            # alım kademesi bekleme benzeri: fiyat 50g ortalamaya %3 yakın olunca
 'genel_bekle':dict(rejim='giris',bekle=True),
}

def mevcut(r,mcap):
    s=0; yoy=r['yoy']; rev=r['rev']; om=r['op']/rev*100 if rev and rev>0 and r['op']==r['op'] else np.nan
    if yoy==yoy: s+=30 if yoy>40 else 24 if yoy>20 else 16 if yoy>10 else 8 if yoy>0 else 0
    if om==om: s+=20 if om>25 else 15 if om>10 else 10 if om>0 else 0
    if r['fcf']==r['fcf'] and r['fcf']>0: s+=15+(5 if rev and r['fcf']/rev>0.15 else 0)
    if r['cash']==r['cash']:
        nc=r['cash']-(r['findebt'] if r['findebt']==r['findebt'] else 0)
        if nc>0: s+=10
        elif rev and rev>0 and -nc/rev<1: s+=5
    s0=min(s,100)
    ps=mcap/rev if mcap==mcap and rev and rev>0 else np.nan; pe=mcap/r['ni'] if mcap==mcap and r['ni']==r['ni'] and r['ni']>0 else np.nan
    if ps==ps: s+=15 if ps<5 else 10 if ps<10 else 5 if ps<20 else 0
    if pe==pe and pe<30: s+=5
    kural=lambda x:(x>=60 or (x>=50 and yoy==yoy and yoy>=20))
    return s0,kural(s0),kural(min(s,100))

def main(fn):
    import yfinance as yf
    M=pd.read_csv(fn); M=M.sort_values(['t','yil'])
    import re, bist_kaynak
    AD=bist_kaynak.tv_evren()
    GYO={t for t,a in AD.items() if re.search(r'(GYO|GY)\.IS$',t) or re.search(r'(?i)gayr[iı]menkul yat',a or '')}
    print('GYO sayısı:',len(GYO))
    M['yoy']=M.groupby('t').rev.pct_change()*100
    cap_son=M.dropna(subset=['cap']).groupby('t').cap.last()
    T=sorted(set(M.t)&set(cap_son.index)); print('şirket:',len(T),'· yıl aralığı',int(M.yil.min()),'–',int(M.yil.max()))
    P=yf.download(T+['TRY=X','XU100.IS'],start='2007-06-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
    kur=P['TRY=X']['Close'].dropna()
    C={};V={}
    for t in T:
        try:
            d=P[t].dropna(subset=['Close'])
            if len(d)>250: C[t]=d.Close; V[t]=d.Close*d.Volume
        except Exception: pass
    C=pd.DataFrame(C); V=pd.DataFrame(V)
    if C.index.tz is not None: C.index=C.index.tz_localize(None); V.index=V.index.tz_localize(None)
    if kur.index.tz is not None: kur.index=kur.index.tz_localize(None)
    U=C.div(kur.reindex(C.index).ffill(),axis=0); RET=C.pct_change()
    xu=P['XU100.IS']['Close'].dropna()
    if xu.index.tz is not None: xu.index=xu.index.tz_localize(None)
    xuu=(xu/kur.reindex(xu.index).ffill()).dropna(); REJ=(xuu>xuu.rolling(200).mean()).reindex(C.index).ffill().fillna(False)      # genel gösterge: BIST 100 (USD) 200 gün ortalamasının üstünde
    S200=U.rolling(200,min_periods=150).mean(); S50=U.rolling(50,min_periods=40).mean()
    def sim(L,o,b,kademe=1,tetik='hemen',rejim='yok',teknik=False,bekle=False):
        """Seçilen hisseler (L) için ay sonlarında karar veren alım simülasyonu; nakit USD'de getirisiz. Hisse başına eşit sermaye; kademe sayısı kadar dilim.
        tetik: 'hemen' (bütün dilimler ilk uygun ayda), 'zaman' (dilim i, i*2. aydan itibaren), 'dusus' (dilim i, ilk alım fiyatının %7*i altına inince; ilk dilim ilk uygun ayda).
        rejim: 'yok' | 'giris' (genel gösterge kapalıyken yeni alım yok) | 'cikis' (kapalıyken yeni alım yok ve eldekiler nakde döner).
        teknik: alım için hisse kendi 200 gün ortalamasının (USD) üstünde olmalı. bekle: alım için fiyat 50 gün ortalamasının en çok %3 üstünde olmalı (geri çekilme / alım kademesi bekleme)."""
        ay=[d for d in pd.date_range(o,b,freq='BME') if d<=b]; ay=[C.index[C.index<=d][-1] for d in ay]; ay=sorted(set([o]+ay))
        out=[]
        for t in L:
            u=U[t]; pay=0.0; nakit=1.0; dil=1.0/kademe; alinan=0; ilk=None
            for i,d in enumerate(ay[:-1]):
                p=u.loc[d]
                if p!=p: continue
                rj=bool(REJ.loc[d])
                if rejim=='cikis' and not rj and pay>0: nakit+=pay*p; pay=0.0; alinan=0; ilk=None
                ok=(rejim=='yok' or rj) and (not teknik or (S200[t].loc[d]==S200[t].loc[d] and p>S200[t].loc[d])) and (not bekle or (S50[t].loc[d]==S50[t].loc[d] and p<=1.03*S50[t].loc[d]))
                while ok and alinan<kademe and nakit>1e-9:
                    if tetik=='zaman' and i<2*alinan: break
                    if tetik=='dusus' and alinan>0 and p>ilk*(1-0.07*alinan): break
                    tut=min(dil,nakit); pay+=tut/p; nakit-=tut; alinan+=1; ilk=ilk or p
                    if tetik=='hemen': continue
                    if tetik=='zaman': break
            pb=u.loc[ay[-1]]
            out.append((nakit+pay*pb-1)*100 if pb==pb else np.nan)
        return float(np.nanmean(out)) if out else np.nan
    Mi=M.set_index(['t','yil']); S=[]; ADAY=[]
    SEC=('mevcut','mevcut_deg','kf','kal','deg')
    for Y in YILLAR:
        o=C.index[C.index<=f'{Y}-06-30']
        if not len(o): continue
        o=o[-1]; b=C.index[C.index<=f'{Y+1}-06-30'][-1]
        if (b-o).days<60: continue
        hac=V.loc[:o].iloc[-20:].mean().dropna().sort_values(ascending=False); likit=set(hac.index[:int(len(hac)*0.6)])
        rows=[]
        for t in likit:
            if (t,Y-1) not in Mi.index: continue
            p=C[t].loc[:o].dropna()
            if len(p)<200 or pd.isna(U[t].loc[o]) or pd.isna(U[t].loc[b]): continue
            w=RET[t].loc[p.index[max(-253,-len(p))]:b].abs()
            if (w>0.25).any(): continue
            r=Mi.loc[(t,Y-1)]; mcap=cap_son[t]*float(p.iloc[-1])
            s0,k0,k1=mevcut(r,mcap)
            eq=r['equity']; ast=r['assets']
            yag=r['yag'] if 'yag' in r and r['yag']==r['yag'] else 0.0; nia=r['ni']-yag if r['ni']==r['ni'] else np.nan
            rows.append(dict(t=t,gyo=t in GYO,roec=(r['op'] if t in GYO else r['ni'])/eq if eq==eq and eq>0 else np.nan,ocfe=r['ocf']/eq if eq==eq and eq>0 and r['ocf']==r['ocf'] else np.nan,roea=nia/eq if eq==eq and eq>0 else np.nan,yagp=yag/r['ni'] if r['ni']==r['ni'] and r['ni']>0 else np.nan,fs=s0,sec_mevcut=k0,sec_mevcut_deg=k1,
                roe=r['ni']/eq if eq==eq and eq>0 else np.nan, om=r['op']/r['rev'] if r['rev']==r['rev'] and r['rev']>0 and r['op']==r['op'] else np.nan,
                fcfa=r['fcf']/ast if ast==ast and ast>0 else np.nan, de=-(r['findebt']/eq) if eq==eq and eq>0 and r['findebt']==r['findebt'] else np.nan,
                ey=r['ni']/mcap if mcap>0 else np.nan, bp=eq/mcap if mcap>0 and eq==eq else np.nan, fy=r['fcf']/mcap if mcap>0 else np.nan,
                trend=float(p.iloc[-1])>=0.85*float(p.iloc[-200:].mean()), r=float(U[t].loc[b]/U[t].loc[o]-1)*100))
        D=pd.DataFrame(rows)
        if len(D)<30: continue
        for c_ in ('roe','om','fcfa','de','ey','bp','fy'):
            D[c_]=D[c_].replace([np.inf,-np.inf],np.nan)
            if c_ in ('ey','fy','bp'): D.loc[D[c_].abs()>5,c_]=np.nan
            D['p_'+c_]=D[c_].rank(pct=True)*100
        for c_ in ('ocfe','roea','roec'): D[c_]=D[c_].replace([np.inf,-np.inf],np.nan); D['p_'+c_]=D[c_].rank(pct=True)*100
        D['kal']=D[['p_roe','p_om','p_fcfa','p_de']].mean(axis=1)
        # GYO düzeltmeleri: V1 nakit (GYO'da özkaynak kârlılığı ve marj yerine işletme nakit akışı/özkaynak), V3 GYO'lar kendi içinde (nakit ölçüleriyle) sıralanır, V4 değer artışı kârdan ayıklanır
        D['kal_nakit']=np.where(D.gyo,D[['p_ocfe','p_fcfa','p_de']].mean(axis=1),D.kal)
        D['kal_yag']=np.where(D.gyo,D[['p_roea','p_om','p_fcfa','p_de']].mean(axis=1),D.kal)
        g=D.gyo
        D['kal_ayri']=D.kal.rank(pct=True)*100
        if g.sum()>=5: D.loc[g,'kal_ayri']=D.loc[g,['ocfe','fcfa','de']].rank(pct=True).mean(axis=1).rank(pct=True)*100
        # V5 çekirdek (değer artışı ve vergi oynaklığı dışarıda): GYO'da özkaynak kârlılığı = esas faaliyet kârı / özkaynak
        D['kal_cek']=D[['p_roec','p_om','p_fcfa','p_de']].mean(axis=1)
        D['kal_cek_ayri']=D.kal.rank(pct=True)*100; D['kal_cek_nav']=D.kal.rank(pct=True)*100
        if g.sum()>=5:
            D.loc[g,'kal_cek_ayri']=D.loc[g,['roec','om','ocfe','fcfa','de']].rank(pct=True).mean(axis=1).rank(pct=True)*100
            D.loc[g,'kal_cek_nav']=D.loc[g,['roec','om','ocfe','fcfa','de','bp']].rank(pct=True).mean(axis=1).rank(pct=True)*100
        D['kal_filtre']=np.where(D.gyo&(D.yagp>0.5),-1,D.kal)     # değer artışı net kârın yarısından çoksa GYO alınmaz
        D['kal_haric']=np.where(D.gyo,-1,D.kal); D['deg']=D[['p_ey','p_bp','p_fy']].mean(axis=1); D['kf']=D[['p_roe','p_om','p_fcfa','p_de','p_ey','p_bp','p_fy']].mean(axis=1)
        for sk in ('kf','kal','deg','kal_nakit','kal_yag','kal_ayri','kal_cek','kal_cek_ayri','kal_cek_nav'): D['sec_'+sk]=D[sk]>=D[sk].quantile(0.8)
        D['sec_kal_haric']=(~D.gyo)&(D.kal>=D.loc[~D.gyo,'kal'].quantile(0.8)); D['sec_kal_filtre']=(D.kal_filtre>=0)&(D.kal>=D.kal.quantile(0.8))
        D['q']=pd.qcut(D.kf.rank(method='first'),5,labels=False)+1
        x=dict(yil=Y,bitis=str(b.date()),n=len(D),evren=D.r.mean(),evren_tr=D[D.trend].r.mean())
        for sk in SEC+('kal_nakit','kal_yag','kal_ayri','kal_haric','kal_cek','kal_cek_ayri','kal_cek_nav','kal_filtre'):
            s_=D[D['sec_'+sk]]; st=s_[s_.trend]
            x[sk+'_gyo']=float(st.gyo.mean()*100) if len(st) else np.nan
            x[sk]=s_.r.mean() if len(s_) else np.nan; x[sk+'_tr']=st.r.mean() if len(st) else np.nan; x[sk+'_n']=len(st)
        for q in range(1,6): x[f'Q{q}']=D[D.q==q].r.mean()
        for sk in ('mevcut','kal','kf'):
            L=list(D[D['sec_'+sk]].t)
            if not L: continue
            for ad,kw in ZAMAN.items(): x[f'{sk}:{ad}']=sim(L,o,b,**kw)
        x['rejim_acik']=bool(REJ.loc[o]); x['gyo_yag_ort']=float(D[D.gyo].yagp.median()) if D.gyo.any() else np.nan
        S.append(x); ADAY.append(D.assign(yil=Y))
    S=pd.DataFrame(S); pd.set_option('display.width',300); pd.set_option('display.max_columns',50)
    print('\nUSD getiri %, eşit ağırlık. _tr: uzun vade trend şartıyla (asıl karşılaştırma); _n: trend şartlı seçilen hisse sayısı')
    print(S.round(1).to_string(index=False))
    tam=S[S.bitis.str[:4].astype(int)==S.yil+1]
    def ozet(c):
        v=tam[c].dropna(); g=np.prod(1+v/100)**(1/len(v))-1 if len(v) else np.nan
        return dict(ort=round(float(v.mean()),1),yillik=round(float(g*100),1),en_kotu=round(float(v.min()),1),yil=len(v))
    print('\nTam yıllar (%d):'%len(tam))
    for c in ['evren','evren_tr']+[s+'_tr' for s in SEC]+[s for s in SEC]+[f'Q{q}' for q in range(1,6)]: print(' ',c.ljust(14),ozet(c))
    for c in [s+'_tr' for s in SEC if s!='mevcut']:
        print('  %s > mevcut_tr: %d/%d yıl · > evren_tr: %d/%d · ilk yarı fark %.1f · ikinci yarı fark %.1f'%(c,(tam[c]>tam.mevcut_tr).sum(),len(tam),(tam[c]>tam.evren_tr).sum(),len(tam),
              (tam[c]-tam.evren_tr)[tam.yil<=2016].mean(),(tam[c]-tam.evren_tr)[tam.yil>2016].mean()))
    print('  Q5 > Q1: %d/%d yıl'%((tam.Q5>tam.Q1).sum(),len(tam)))
    print('\nGYO düzeltmeleri (trend şartlı, tam yıllar):')
    for c in ('kal',)+('kal_nakit','kal_yag','kal_ayri','kal_haric','kal_cek','kal_cek_ayri','kal_cek_nav','kal_filtre'):
        o_=ozet(c+'_tr'); print('  ',c.ljust(11),o_,'· seçimde GYO payı %%%.0f'%tam[c+'_gyo'].mean(),'· > kal: %d/%d yıl'%((tam[c+'_tr']>tam.kal_tr).sum(),len(tam)),'· ilk yarı evrene fark %.1f · ikinci yarı %.1f'%((tam[c+'_tr']-tam.evren_tr)[tam.yil<=2016].mean(),(tam[c+'_tr']-tam.evren_tr)[tam.yil>2016].mean()))
    print('  GYO\'larda değer artışı / net kâr medyanı (yıllara göre):',tam.set_index('yil').gyo_yag_ort.round(2).to_dict())
    print('\nZamanlama kurguları (tam yıllar; ort = yıllık ortalama, yillik = bileşik):')
    for sk in ('mevcut','kal','kf'):
        for ad in ZAMAN:
            c=f'{sk}:{ad}'
            if c in tam: o_=ozet(c); print('  ',c.ljust(26),o_,'· ilk yarı %.1f · ikinci yarı %.1f'%(tam[c][tam.yil<=2016].mean(),tam[c][tam.yil>2016].mean()))
    S.to_csv('bist_temel_sinama_ozet.csv',index=False); pd.concat(ADAY).to_csv('bist_temel_sinama_aday.csv',index=False)

if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else 'isy_mali.csv')
