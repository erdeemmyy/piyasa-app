"""Piyasa yönü kartı — BIST ve kripto (ABD kartındaki algoritmadan bağımsız, ayrı ve sade bir gösterge).
Her parametre +1 (olumlu) / 0 (nötr) / −1 (olumsuz) verir; parametreler geçmişteki isabetine göre dinamik ağırlıklanır (bkz. agirlikli).
Ağırlıklı puan (−1…+1) rozeti belirler:  >= 0,4 AL · >= 0,1 ZAYIF AL · >= −0,2 TUT · altı SAT.
BIST parametreleri : BIST 100 trendi (200 ve 50 günlük ortalama), TCMB politika faizinin yönü (6 ay öncesine göre), dolar bazında BIST 100 trendi,
                     kurdaki hız (dolar/TL 3 aylık değişim), banka endeksinin göreli gücü, gelişen piyasalar (EEM) trendi, BIST 100'ün kendi oynaklığı, piyasa genişliği.
Kripto parametreleri: Bitcoin trendi (200 ve 50 gün), ABD kısa vadeli faizinin yönü (3 aylık Hazine bonosu), dolar endeksi trendi, Nasdaq trendi,
                     ETH/BTC (risk iştahı), piyasa genişliği.
Sınama (sinama): her işlem günü puan hesaplanır, sonraki 63 işlem gününün (3 ay) endeks getirisi puan grubuna göre ölçülür. Genişlik uzun geçmişte hesaplanamadığı için sınamaya girmez.
Bu bir kural tabanlı okumadır; yatırım tavsiyesi değildir."""
import os, json, datetime as dt
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__))
# TCMB bir hafta vadeli repo (politika) faizi: karar tarihi → oran. Kaynak: TCMB duyuruları. Yeni kararlar BIS veri servisinden denenir; olmazsa bu tablo kullanılır.
TCMB=[('2018-06-07',17.75),('2018-09-13',24.0),('2019-07-25',19.75),('2019-09-12',16.5),('2019-10-24',14.0),('2019-12-12',12.0),('2020-01-16',11.25),('2020-02-19',10.75),('2020-03-17',9.75),
      ('2020-04-22',8.75),('2020-05-21',8.25),('2020-09-24',10.25),('2020-11-19',15.0),('2020-12-24',17.0),('2021-03-18',19.0),('2021-09-23',18.0),('2021-10-21',16.0),('2021-11-18',15.0),
      ('2021-12-16',14.0),('2022-08-18',13.0),('2022-09-22',12.0),('2022-10-20',10.5),('2022-11-24',9.0),('2023-02-23',8.5),('2023-06-22',15.0),('2023-07-20',17.5),('2023-08-24',25.0),
      ('2023-09-21',30.0),('2023-10-26',35.0),('2023-11-23',40.0),('2023-12-21',42.5),('2024-01-25',45.0),('2024-03-21',50.0),('2024-12-26',47.5),('2025-01-23',45.0),('2025-03-06',42.5),
      ('2025-04-17',46.0),('2025-07-24',43.0),('2025-09-11',40.5),('2025-10-23',39.5),('2025-12-11',38.0),('2026-01-22',37.0),('2026-10-22',36.0)]
SEMBOL=dict(bist=['XU100.IS','XBANK.IS','TRY=X','EEM'],kripto=['BTC-USD','ETH-USD','DX-Y.NYB','QQQ','^IRX'])

def faiz_serisi(idx):
    """Politika faizi günlük seri. Önce BIS (resmî merkez bankası faizleri veri seti), olmazsa gömülü tablo."""
    tab=list(TCMB); kaynak='tablo'
    try:
        import requests, io
        r=requests.get('https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/D.TR',params={'format':'csv','startPeriod':'2018-01-01'},headers={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)'},timeout=30)
        if r.status_code==200 and 'OBS_VALUE' in r.text[:2000]:
            b=pd.read_csv(io.StringIO(r.text)); s=pd.Series(b['OBS_VALUE'].values,index=pd.to_datetime(b['TIME_PERIOD'])).dropna().sort_index()
            if len(s)>500 and 5<float(s.iloc[-1])<80:
                ch=s[s.diff().fillna(1)!=0]; tab=[(str(i.date()),float(v)) for i,v in ch.items()]; kaynak='BIS'
    except Exception: pass
    s=pd.Series([v for _,v in tab],index=pd.to_datetime([d for d,_ in tab])).sort_index()
    return s.reindex(s.index.union(idx)).ffill().reindex(idx), kaynak, tab[-1]

def _sma(s,n): return s.rolling(n).mean()

def sinyaller(pz,D,genislik=None):
    """D: {sembol: kapanış serisi}. Döner: (endeks serisi, sinyal tablosu [-1/0/+1], açıklama sözlüğü, ek bilgi)."""
    ek={}
    if pz=='bist':
        x=D['XU100.IS'].dropna(); ix=x.index; f=lambda s:s.reindex(ix).ffill()
        usd=f(D['TRY=X']); bank=f(D['XBANK.IS']); eem=f(D['EEM']); fz,kay,sonk=faiz_serisi(ix); xd=x/usd
        S=pd.DataFrame(index=ix)
        S['trend200']=np.where(x>_sma(x,200),1,-1); S['trend50']=np.where(x>_sma(x,50),1,-1)
        d6=fz-fz.shift(126); S['faiz']=np.where(d6<-0.01,1,np.where(d6>0.01,-1,0))
        S['dolar_bazli']=np.where(xd>_sma(xd,200),1,-1)
        k3=usd/usd.shift(63)-1; S['kur']=np.where(k3>0.10,-1,np.where(k3<0.05,1,0))
        rb=(bank/x); S['banka']=np.where(rb>rb.shift(63),1,-1)
        S['gelisen']=np.where(eem>_sma(eem,200),1,-1)
        # BIST'in kendi oynaklığı: Borsa İstanbul'un yayımladığı tarihsel volatilite ile aynı yöntem (kapanıştan kapanışa, 21 işlem günü, yıllıklandırılmış).
        # ABD'nin VIX endeksi kullanılmaz; BIST için opsiyon tabanlı (örtük) bir korku endeksi yayımlanmıyor.
        oy=np.log(x/x.shift(1)).rolling(21).std()*np.sqrt(252)*100; yz=oy.rolling(504,min_periods=252).rank(pct=True)
        S['oynaklik']=np.where(yz>0.8,-1,np.where(yz<0.4,1,0))
        AD=dict(trend200='BIST 100, 200 günlük ortalamaya göre',trend50='BIST 100, 50 günlük ortalamaya göre',faiz='TCMB politika faizinin yönü (6 ay)',dolar_bazli='Dolar bazında BIST 100 trendi',
                kur='Dolar/TL hızı (3 ay)',banka='Banka endeksinin göreli gücü (3 ay)',gelisen='Gelişen piyasalar (EEM) trendi',oynaklik='BIST 100 oynaklığı (21 günlük, son 2 yıla göre)',genislik='Piyasa genişliği (200 gün üstü hisse oranı)')
        ek=dict(faiz=float(fz.iloc[-1]),faiz6=float(fz.shift(126).iloc[-1]) if fz.shift(126).notna().iloc[-1] else None,faiz_kaynak=kay,faiz_son=sonk,kur=float(usd.iloc[-1]),kur3=float(k3.iloc[-1])*100,oynaklik=float(oy.iloc[-1]))
    else:
        x=D['BTC-USD'].dropna(); ix=x.index; f=lambda s:s.reindex(ix).ffill()
        eth=f(D['ETH-USD']); dxy=f(D['DX-Y.NYB']); qqq=f(D['QQQ']); irx=f(D['^IRX'])
        S=pd.DataFrame(index=ix)
        S['trend200']=np.where(x>_sma(x,200),1,-1); S['trend50']=np.where(x>_sma(x,50),1,-1)
        d6=irx-irx.shift(182); S['faiz']=np.where(d6<-0.25,1,np.where(d6>0.25,-1,0))
        S['dolar']=np.where(dxy<_sma(dxy,200),1,-1); S['nasdaq']=np.where(qqq>_sma(qqq,200),1,-1)
        eb=eth/x; S['ethbtc']=np.where(eb.notna()&(eb>eb.shift(63)),1,np.where(eb.notna(),-1,0))
        AD=dict(trend200='Bitcoin, 200 günlük ortalamaya göre',trend50='Bitcoin, 50 günlük ortalamaya göre',faiz='ABD kısa vadeli faizinin yönü (6 ay)',dolar='Dolar endeksi (DXY) trendi',
                nasdaq='Nasdaq trendi',ethbtc='ETH/BTC (risk iştahı, 3 ay)',genislik='Piyasa genişliği (200 gün üstü coin oranı)')
        ek=dict(faiz=float(irx.iloc[-1]),faiz6=float(irx.shift(182).iloc[-1]),dxy=float(dxy.iloc[-1]))
    S=S.iloc[220:]
    if genislik is not None:
        g=int(1 if genislik>55 else -1 if genislik<35 else 0); ek['genislik']=float(genislik); S['genislik']=0; S.iloc[-1,S.columns.get_loc('genislik')]=g
    return x,S,AD,ek

def rozet(v): return 'AL' if v>=0.4 else 'ZAYIF AL' if v>=0.1 else 'TUT' if v>=-0.2 else 'SAT'

def agirlikli(x,S,ufuk=63,pencere=1260,adim=21,esik=0.03):
    """Dinamik ağırlık: her parametrenin ağırlığı, son 'pencere' günde o parametre ile sonraki 'ufuk' günün getirisi arasındaki korelasyondur (işaretiyle).
    Geçmişte ters çalışan parametre ters işaretle katılır; ilişkisi zayıf olan (|kor| < esik) katılmaz. Ağırlıklar ayda bir, yalnızca o güne kadar
    sonucu belli olan veriyle güncellenir (ileriye bakış yok). Puan −1…+1 arasıdır. Döner: (puan serisi, son ağırlıklar)."""
    T=S.drop(columns=[c for c in ('genislik',) if c in S]).astype(float); fw=(x.shift(-ufuk)/x-1).reindex(T.index); n=len(T); P=pd.Series(np.nan,index=T.index); w=None
    for i in range(pencere//2+ufuk,n):
        if w is None or (i%adim)==0:
            a0=max(0,i-ufuk-pencere); A=T.iloc[a0:i-ufuk]; f=fw.iloc[a0:i-ufuk]; w={}
            for c in T:
                k=np.corrcoef(A[c],f)[0,1] if A[c].std()>0 else 0.0
                w[c]=0.0 if (k!=k or abs(k)<esik) else float(k)
        t=sum(abs(v) for v in w.values())
        P.iloc[i]=sum(w[c]*T[c].iloc[i] for c in T)/t if t>0 else 0.0
    return P,(w or {})

def sinama(x,S,ufuk=63):
    """Dinamik ağırlıklı puanın örneklem dışı sınaması: rozete göre sonraki 'ufuk' günün getirisi."""
    P,w=agirlikli(x,S,ufuk); fw=(x.shift(-ufuk)/x-1).reindex(P.index); m=fw.notna()&P.notna(); p=P[m]; f=fw[m]; out={}
    for ad in ('AL','ZAYIF AL','TUT','SAT'):
        mk=p.map(rozet)==ad; v=f[mk]; out[ad]=dict(n=int(mk.sum()),ort=round(float(v.mean())*100,1) if len(v) else None,yuk=round(float((v>0).mean())*100) if len(v) else None)
    out['tum']=dict(n=int(len(f)),ort=round(float(f.mean())*100,1),yuk=round(float((f>0).mean())*100)); out['bas']=str(p.index[0].date()); out['kor']=round(float(np.corrcoef(p,f)[0,1]),3)
    return out,P,w

def indir(pz):
    import yfinance as yf
    x=yf.download(SEMBOL[pz],period='12y',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True); D={}
    for t in SEMBOL[pz]:
        d=x[t]['Close'].dropna()
        if d.index.tz is not None: d.index=d.index.tz_localize(None)
        D[t]=d
    return D

def kart(pz,D=None,genislik=None):
    """Uygulamaya gidecek kart."""
    D=D or indir(pz); x,S,AD,ek=sinyaller(pz,D,genislik); son=S.iloc[-1]; T,P,w=sinama(x,S); v=float(P.iloc[-1]) if P.notna().iloc[-1] else 0.0
    par=[dict(k=c,ad=AD[c],v=int(son[c]),w=round(float(w.get(c,0.0)),3),etki=round(float(w.get(c,0.0))*int(son[c]),3)) for c in S.columns]
    ps=P.iloc[-260:]
    return dict(pz=pz,tarih=str(S.index[-1].date()),puan=round(v,2),rozet=rozet(v),param=par,ek=ek,sinama=T,
                gecmis=[[round(float(a),6 if a<1 else 2),round(float(b),2) if b==b else 0] for a,b in zip(x.reindex(ps.index).values[::3],ps.values[::3])])

if __name__=='__main__':
    import sys
    k=kart(sys.argv[1] if len(sys.argv)>1 else 'bist'); print(json.dumps({a:b for a,b in k.items() if a!='gecmis'},ensure_ascii=False,indent=1))
