"""BIST "dönüş yapan riskli hisse" taraması sınaması (araştırma; motor çalıştırmaz). Kullanım: python bist_donus_sinama.py
Fikir (erdem, 13 Ara 2026; örnek KTLEV): sert düşmüş bir hisse dönmeye başlayınca büyük getiri verebilir. Riskli liste olarak önerilecek kural bu mu?
Sinyal (günlük, USD bazında):
- Derin düşüş: son 252 günün zirvesinden son 120 günün dibine en az %50 (D60 kurgusunda %60) düşüş.
- Dönüş: kapanış 50 günlük ortalamayı bugün yukarı kesti (dün altındaydı) ve fiyat dipten en az %20 yukarıda.
- Hacim: 20 günlük ortalama TL hacim, 120 günlük ortalamanın en az 1,5 katı.
- Likidite: 20 günlük ortalama işlem hacmi ≥ 250 bin $.
- Aynı hisse için 120 işlem günü içinde tek sinyal.
Kurgular: TEMEL (yukarıdaki), GENEL (+ BIST 100 USD 200 gün ortalamasının üstünde), D60 (düşüş ≥ %60), HACIMSIZ (hacim şartı yok).
Ölçü: sinyalden sonra 63 / 126 / 252 işlem günü USD getirisi; aynı pencerede likit BIST'in eşit ağırlıklı ortalamasına göre fark; isabet; büyük kayıp oranı.
Önyargı: evren bugün işlem gören hisseler. Batıp borsadan çıkanlar yok; bu, düşmüş hisse taramasını özellikle olduğundan iyi gösterir.
Veri hatası eleği: BIST günlük fiyat sınırı ±%10; ölçüm penceresinde tek günde |getiri| > %25 olan sinyal (eksik bedelsiz düzeltmesi) dışarıda."""
import os, sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
UFUK=(63,126,252)

def main():
    import yfinance as yf, bist_kaynak
    T=sorted(bist_kaynak.tv_evren()); print('hisse:',len(T))
    P=yf.download(T+['TRY=X','XU100.IS'],start='2008-01-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
    kur=P['TRY=X']['Close'].dropna()
    C={};V={}
    for t in T:
        try:
            d=P[t].dropna(subset=['Close'])
            if len(d)>300: C[t]=d.Close; V[t]=d.Close*d.Volume
        except Exception: pass
    C=pd.DataFrame(C); V=pd.DataFrame(V)
    for x in (C,V):
        if x.index.tz is not None: x.index=x.index.tz_localize(None)
    if kur.index.tz is not None: kur.index=kur.index.tz_localize(None)
    k=kur.reindex(C.index).ffill(); U=C.div(k,axis=0); VU=V.div(k,axis=0)
    xu=P['XU100.IS']['Close'].dropna()
    if xu.index.tz is not None: xu.index=xu.index.tz_localize(None)
    xuu=(xu/kur.reindex(xu.index).ffill()); REJ=(xuu>xuu.rolling(200).mean()).reindex(C.index).ffill().fillna(False)
    R=U.pct_change(); HATA=(C.pct_change().abs()>0.25)
    tepe=U.rolling(252,min_periods=200).max(); dip=U.rolling(120,min_periods=100).min(); s50=U.rolling(50).mean()
    v20=V.rolling(20).mean(); v120=V.rolling(120).mean(); likit=VU.rolling(20).mean()>=2.5e5
    dd=dip/tepe-1; kes=(U>s50)&(U.shift(1)<=s50.shift(1)); yuk=U/dip-1>=0.20; hac=v20>=1.5*v120
    # pencere getirileri ve evren ortalaması
    FWD={h:U.shift(-h)/U-1 for h in UFUK}; HPEN={h:HATA.astype(float)[::-1].rolling(h,min_periods=1).max()[::-1].shift(-1).fillna(0).astype(bool) for h in UFUK}
    EV={h:FWD[h].where(likit).mean(axis=1) for h in UFUK}
    KURGU={'TEMEL':(dd<=-0.5)&kes&yuk&hac&likit,'GENEL':(dd<=-0.5)&kes&yuk&hac&likit&REJ.values[:,None],'D60':(dd<=-0.6)&kes&yuk&hac&likit,'HACIMSIZ':(dd<=-0.5)&kes&yuk&likit}
    out={}
    for ad,S in KURGU.items():
        L=[]
        for t in S.columns:
            idx=np.where(S[t].values)[0]; son=-10**9
            for i in idx:
                if i-son<120: continue
                son=i; d=S.index[i]; o=dict(t=t,tarih=str(d.date()),dd=round(float(dd[t].iloc[i])*100,1))
                for h in UFUK:
                    f=FWD[h][t].iloc[i]
                    if f!=f or HPEN[h][t].iloc[i]: o[f'r{h}']=np.nan; o[f'x{h}']=np.nan
                    else: o[f'r{h}']=float(f)*100; o[f'x{h}']=float(f-EV[h].iloc[i])*100
                L.append(o)
        D=pd.DataFrame(L); out[ad]=D
        print(f'\n== {ad}: {len(D)} sinyal, {D.t.nunique() if len(D) else 0} hisse')
        if not len(D): continue
        for h in UFUK:
            r=D[f'r{h}'].dropna(); x=D[f'x{h}'].dropna()
            if not len(r): continue
            print(f'  {h:>3} gün: n={len(r)} · ortalama {r.mean():.1f}% · medyan {r.median():.1f}% · evrene göre fark ort {x.mean():.1f} / medyan {x.median():.1f} puan · evreni geçen %{(x>0).mean()*100:.0f}'
                  f' · +%100 üstü %{(r>100).mean()*100:.0f} · −%30 altı %{(r<-30).mean()*100:.0f}')
        D['yil']=D.tarih.str[:4]
        g=D.groupby('yil').agg(n=('t','size'),x126=('x126','mean'),x252=('x252','mean')).round(1)
        print('  yıllara göre (126/252 gün evrene fark):',g.to_dict('index'))
        print('  ilk yarı (≤2016) 252g fark %.1f · ikinci yarı %.1f'%(D[D.yil<='2016'].x252.mean(),D[D.yil>'2016'].x252.mean()))
    k_=out['TEMEL']; print('\nKTLEV sinyalleri:',k_[k_.t=='KTLEV.IS'].to_dict('records') if len(k_) else [])
    print('Son 60 günün TEMEL sinyalleri:',k_[k_.tarih>=str((C.index[-1]-pd.Timedelta(days=90)).date())][['t','tarih','dd']].to_dict('records') if len(k_) else [])
    pd.concat([d.assign(kurgu=a) for a,d in out.items()]).to_csv('bist_donus_sinama.csv',index=False)

if __name__=='__main__': main()
