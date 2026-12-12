"""BIST'e özgü kurallar: kullanıcının "BIST algoritmaları: test ve bulgular" raporundaki önerilen kullanım (12 Aralık 2026).
Bütün ölçüler USD bazında (TL getirisi enflasyon yüzünden yanıltıcı).
1) Ana strateji: aylık momentum, XU100 USD 200 günlük ortalama filtresiyle.
   Aday: 12-1 ay USD getirisi > 0, 52 hafta USD zirvesine en çok %10 uzak, 20 günlük ortalama hacim >= 1 milyon USD; sıralama 12-1 ay getirisine göre, 10 hisse.
   Filtre: XU100 (USD) 200 günlük ortalamasının üstündeyse yeni giriş var, altındaysa yok.
   Eşit ağırlık, 21 işlem günü tutma, 3 ATR (22 günlük) stop: kullanıcının günlük tarayıcısındaki (bist/bugun.py) değerler. Sıralama 12-1 ay getirisine göredir
   (tarayıcıdaki 'skor' swing kodundan gelir; o kod uygulamada olmadığı için sıra birebir aynı olmayabilir).
2) Piyasa uyarıları (bilgi; otomatik al-sat değil): derin USD düşüşü (zirveden -%40), VIX >= 40, kur şoku (USDTRY 20 günde > +%7).
   Dip / tepe olasılıkları bist_dt.py ile kullanıcının kodundan hesaplanır ve karta eklenir.
3) Kullanılmaması önerilenler: kısa vadeli dönüş (RSI2), klasik teknik kurallar, formasyonlar (ikili dip hariç; o da zayıf), trend / kur / ABD rejimi kuralları tek başına.
Yahoo'nun BIST bölünme / bedelsiz düzeltmeleri sık hatalı: son 253 günde tek günde |getiri| > %35 olan hisse momentum listesine alınmaz."""
import numpy as np, pandas as pd
TEST=dict(donem=['2007–2016','2017–2026'],mom=[dict(g=6.8,s=0.61,d=-16),dict(g=9.1,s=0.73,d=-36)],momf=[dict(g=7.4,s=0.65,d=-15),dict(g=10.0,s=0.82,d=-23)],xu=[dict(g=-2.2,s=0.11,d=-75),dict(g=-0.5,s=0.14,d=-62)],rastgele=[6.0,5.5],
          notu='USD bazında, yön başına 15 bp maliyet. Evren bugün işlem gören hisselerden oluşuyor (borsadan çıkanlar yok; sonuçları şişirir). Katkının çoğu filtreden geliyor; aynı filtreyle rastgele seçim yıllık %6,0 / %5,5 verdi.')
def _indir(t,bas):
    import yfinance as yf
    e=yf.download(t,start=bas,interval='1d',auto_adjust=True,progress=False)
    if isinstance(e.columns,pd.MultiIndex): e.columns=e.columns.get_level_values(0)
    c=e['Close'].dropna()
    if c.index.tz is not None: c.index=c.index.tz_localize(None)
    return c
def hesapla(D,CUT,endeks,haric=(),ad=lambda t:t,sektor=lambda t:''):
    bas=(pd.Timestamp(CUT)-pd.Timedelta(days=620)).strftime('%Y-%m-%d'); kur=_indir('USDTRY=X',bas); kur=kur[kur.index<CUT]
    if len(kur)<220: raise ValueError('USDTRY verisi yetersiz')
    usd=lambda c:(c/kur.reindex(c.index).ffill()).dropna()
    xu=usd(D[endeks].Close[D[endeks].index<CUT]); o=dict(test=TEST)
    o['xu200']=round(float(xu.iloc[-1]/xu.iloc[-200:].mean()-1)*100,1) if len(xu)>=200 else None; o['acik']=bool(o['xu200'] is not None and o['xu200']>0)
    o['xu52']=round(float(xu.iloc[-1]/xu.iloc[-252:].max()-1)*100,1)
    k20=float(kur.iloc[-1]/kur.iloc[-21]-1)*100; vix=None
    try: v=_indir('^VIX',bas); v=v[v.index<CUT]; vix=float(v.iloc[-1])
    except Exception: pass
    o['uyari']=dict(dusus=o['xu52'],dusus40=bool(o['xu52']<=-40),vix=None if vix is None else round(vix,1),vix40=bool(vix is not None and vix>=40),kur20=round(k20,1),kur_sok=bool(k20>7))
    L=[]; n=0
    for t,d in D.items():
        if t in haric: continue
        try:
            d=d[d.index<CUT]; c=usd(d.Close)
            if len(c)<253: continue
            r=c.pct_change().iloc[-253:]
            if (r.abs()>0.35).any(): continue
            hac=float((d.Close*d.Volume).iloc[-20:].mean()/kur.iloc[-1])
            if hac<1e6: continue
            n+=1; mom=float(c.iloc[-22]/c.iloc[-253]-1)*100; d52=float(c.iloc[-1]/c.iloc[-252:].max()-1)*100
            if mom>0 and d52>=-10:
                atr=float(pd.concat([d.High-d.Low,(d.High-d.Close.shift()).abs(),(d.Low-d.Close.shift()).abs()],axis=1).max(axis=1).rolling(22).mean().iloc[-1]); kp=float(d.Close.iloc[-1])
                L.append(dict(t=t,name=ad(t),sector=sektor(t),mom=round(mom,0),d52=round(d52,1),close=kp,stop=round(kp-3*atr,2),stopp=round(-3*atr/kp*100,1)))
        except Exception: pass
    L.sort(key=lambda x:-x['mom']); o['evren']=n; o['aday']=len(L); o['liste']=L[:10]
    return o
