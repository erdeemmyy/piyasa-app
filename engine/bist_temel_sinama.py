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
    M['yoy']=M.groupby('t').rev.pct_change()*100
    cap_son=M.dropna(subset=['cap']).groupby('t').cap.last()
    T=sorted(set(M.t)&set(cap_son.index)); print('şirket:',len(T),'· yıl aralığı',int(M.yil.min()),'–',int(M.yil.max()))
    P=yf.download(T+['TRY=X'],start='2007-06-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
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
            w=RET[t].loc[p.index[-253]:b].abs()
            if (w>0.25).any(): continue
            r=Mi.loc[(t,Y-1)]; mcap=cap_son[t]*float(p.iloc[-1])
            s0,k0,k1=mevcut(r,mcap)
            eq=r['equity']; ast=r['assets']
            rows.append(dict(t=t,fs=s0,sec_mevcut=k0,sec_mevcut_deg=k1,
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
        D['kal']=D[['p_roe','p_om','p_fcfa','p_de']].mean(axis=1); D['deg']=D[['p_ey','p_bp','p_fy']].mean(axis=1); D['kf']=D[['p_roe','p_om','p_fcfa','p_de','p_ey','p_bp','p_fy']].mean(axis=1)
        for sk in ('kf','kal','deg'): D['sec_'+sk]=D[sk]>=D[sk].quantile(0.8)
        D['q']=pd.qcut(D.kf.rank(method='first'),5,labels=False)+1
        x=dict(yil=Y,bitis=str(b.date()),n=len(D),evren=D.r.mean(),evren_tr=D[D.trend].r.mean())
        for sk in SEC:
            s_=D[D['sec_'+sk]]; st=s_[s_.trend]
            x[sk]=s_.r.mean() if len(s_) else np.nan; x[sk+'_tr']=st.r.mean() if len(st) else np.nan; x[sk+'_n']=len(st)
        for q in range(1,6): x[f'Q{q}']=D[D.q==q].r.mean()
        S.append(x); ADAY.append(D.assign(yil=Y))
    S=pd.DataFrame(S); pd.set_option('display.width',300); pd.set_option('display.max_columns',50)
    print('\nUSD getiri %, eşit ağırlık. _tr: uzun vade trend şartıyla (asıl karşılaştırma); _n: trend şartlı seçilen hisse sayısı')
    print(S.round(1).to_string(index=False))
    tam=S[S.bitis.str[:4].astype(int)==S.yil+1]
    def ozet(c):
        v=tam[c].dropna(); g=np.prod(1+v/100)**(1/len(v))-1 if len(v) else np.nan
        return dict(ort=round(v.mean(),1),yillik=round(g*100,1),en_kotu=round(v.min(),1),yil=len(v))
    print('\nTam yıllar (%d):'%len(tam))
    for c in ['evren','evren_tr']+[s+'_tr' for s in SEC]+[s for s in SEC]+[f'Q{q}' for q in range(1,6)]: print(' ',c.ljust(14),ozet(c))
    for c in [s+'_tr' for s in SEC if s!='mevcut']:
        print('  %s > mevcut_tr: %d/%d yıl · > evren_tr: %d/%d · ilk yarı fark %.1f · ikinci yarı fark %.1f'%(c,(tam[c]>tam.mevcut_tr).sum(),len(tam),(tam[c]>tam.evren_tr).sum(),len(tam),
              (tam[c]-tam.evren_tr)[tam.yil<=2016].mean(),(tam[c]-tam.evren_tr)[tam.yil>2016].mean()))
    print('  Q5 > Q1: %d/%d yıl'%((tam.Q5>tam.Q1).sum(),len(tam)))
    S.to_csv('bist_temel_sinama_ozet.csv',index=False); pd.concat(ADAY).to_csv('bist_temel_sinama_aday.csv',index=False)

if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else 'isy_mali.csv')
