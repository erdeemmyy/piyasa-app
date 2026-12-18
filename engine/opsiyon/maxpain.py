"""Vade yaklaşırken opsiyon açık pozisyonu (OI) anlık görüntüsü: max pain, put/call OI, gamma ağırlıklı strike.
Her çalıştırmada en yakın 2 vadeyi (<=35 gün) kaydeder -> veri/maxpain.csv.gz (günde bir satır/hisse/vade).
Sonra degerlendir(): vade günü kapanışı ile karşılaştırır (fiyat max pain'e çekildi mi)."""
import os,sys,time,datetime as dt
import numpy as np,pandas as pd,yfinance as yf
sys.path.insert(0,os.path.dirname(__file__))
from dolt_cek import EVREN
from oneri import opsiyonlar   # 429'da bekleyip yeniden dener
V=os.path.join(os.path.dirname(__file__),'veri');P=os.path.join(V,'maxpain.csv.gz')
def mp(ch,S):
    sut=['strike','openInterest','impliedVolatility','volume','bid','ask']
    c,p=ch.calls.reindex(columns=sut).fillna(0),ch.puts.reindex(columns=sut).fillna(0)
    K=np.union1d(c.strike,p.strike)
    if len(K)<5 or c.openInterest.sum()+p.openInterest.sum()<500:return None
    pain=[(np.maximum(x-c.strike,0)*c.openInterest).sum()+(np.maximum(p.strike-x,0)*p.openInterest).sum() for x in K]
    m=K[int(np.argmin(pain))]
    # S yakınındaki (±%10) OI ağırlıklı strike
    w=pd.concat([c,p]);w=w[(w.strike>S*.9)&(w.strike<S*1.1)]
    ko=(w.strike*w.openInterest).sum()/w.openInterest.sum() if w.openInterest.sum()>0 else np.nan
    kmax=w.groupby('strike').openInterest.sum().idxmax() if len(w) else np.nan
    return dict(maxpain=m,coi=int(c.openInterest.sum()),poi=int(p.openInterest.sum()),
        coi_yakin=int(c[(c.strike>S*.9)&(c.strike<S*1.1)].openInterest.sum()),poi_yakin=int(p[(p.strike>S*.9)&(p.strike<S*1.1)].openInterest.sum()),
        k_oi=ko,k_enbuyuk=kmax,
        # Pan-Poteshman (NBER w10925) karşılığı: put/call HACİM oranı. 13:30 UTC'de Yahoo bir önceki seansın hacmini verir.
        cvol=int(c.volume.sum()),pvol=int(p.volume.sum()),
        # makalede en güçlü sinyal kaldıraçlı (OTM) sözleşmelerden geliyor
        cvol_otm=int(c[c.strike>S].volume.sum()),pvol_otm=int(p[p.strike<S].volume.sum()),
        # 18 Ara: ATM call gerçek alış/satış (OCC akışı → opsiyon getirisi ileri sınaması için, sina12)
        **(lambda a:dict(atm_k=float(a.strike),atm_bid=float(a.bid),atm_ask=float(a.ask),atm_iv=round(float(a.impliedVolatility),4)))(c.loc[(c.strike-S).abs().idxmin()]))
def topla():
    bug=dt.date.today();rows=[];say=dict(ok=0,bos=0,hata=0)
    for t in EVREN:
        try:
            tk=yf.Ticker(t);oo=[e for e in opsiyonlar(tk) if 0<=(dt.date.fromisoformat(e)-bug).days<=35]
            ay=[e for e in oo if dt.date.fromisoformat(e).weekday()==4 and 15<=dt.date.fromisoformat(e).day<=21]
            ex=list(dict.fromkeys(oo[:2]+ay[:1]))
            if not ex:say['bos']+=1;continue
            S=float(tk.history(period='5d').Close.iloc[-1])
            for e in ex:
                r=mp(tk.option_chain(e),S)
                if r:rows.append(dict(tarih=str(bug),t=t,vade=e,S=round(S,4),**r));say['ok']+=1
        except Exception as x:
            say['hata']+=1
            if say['hata']<=3:print('maxpain',t,repr(x)[:150])
        time.sleep(0.3)
    eski=pd.read_csv(P) if os.path.exists(P) else pd.DataFrame()
    df=pd.concat([eski,pd.DataFrame(rows)]).drop_duplicates(['tarih','t','vade'],keep='last')
    df.to_csv(P,index=False);print('maxpain',len(rows),'satır',say,'toplam',len(df))
def degerlendir(C=None):
    df=pd.read_csv(P,parse_dates=['tarih','vade'])
    df=df[df.vade<=pd.Timestamp.today().normalize()]
    if df.empty:print('henüz vadesi gelen yok');return None
    if C is None:C=yf.download(sorted(df.t.unique()),start=str(df.tarih.min().date()),auto_adjust=False,progress=False)['Close']
    C.index=pd.to_datetime(C.index).tz_localize(None)
    df['ST']=[C[t].asof(v) if t in C else np.nan for t,v in zip(df.t,df.vade)]
    df['gun']=(df.vade-df.tarih).dt.days
    df['hedef']=(df.maxpain/df.S-1);df['getiri']=df.ST/df.S-1
    df['pcr']=df.poi_yakin/(df.coi_yakin+1)
    d=df.dropna(subset=['ST'])
    sonuc={}
    for g,(a,b) in {'0-2g':(0,2),'3-7g':(3,7),'8-35g':(8,35)}.items():
        x=d[(d.gun>=a)&(d.gun<=b)&(d.hedef.abs()>0.01)]
        if len(x)<20:continue
        yon=np.sign(x.hedef)==np.sign(x.getiri)
        yak=(abs(x.ST/x.maxpain-1)<abs(x.S/x.maxpain-1))
        sonuc[g]=dict(n=len(x),yon_isabet=round(yon.mean()*100,1),yaklasti=round(yak.mean()*100,1),
            ort_getiri_mp_ustte=round(x[x.hedef>0].getiri.mean()*100,2),ort_getiri_mp_altta=round(x[x.hedef<0].getiri.mean()*100,2),
            put_agir_getiri=round(x[x.pcr>1.5].getiri.mean()*100,2),call_agir_getiri=round(x[x.pcr<0.67].getiri.mean()*100,2))
    print(sonuc);return sonuc
def hacim_deg(C=None):
    """Pan-Poteshman (RFS 2006) sınaması, halka açık toplam hacimle. Makale: açılış-alım (gizli) put/call oranı en düşük beşli
    ertesi gün +42 bp, haftada +%1; halka açık (Lee-Ready) sinyal yalnız ertesi gün (30 bp) çalışıp sonra TERSİNE dönüyor.
    Kayıt 13:30 UTC = açılıştan önce, önceki seans hacmi → getiri o günün AÇILIŞINDAN ölçülür (gerçek kullanım).
    Her gün put payına göre beşe böl; düşük − yüksek beşli, 1 ve 5 işlem günü, piyasa ortalamasından arındırılmış."""
    df=pd.read_csv(P,parse_dates=['tarih'])
    if 'pvol' not in df:print('hacim verisi yok');return None
    sut=[x for x in ['cvol','pvol','cvol_otm','pvol_otm'] if x in df]
    g=df.dropna(subset=['pvol']).groupby(['tarih','t'])[sut].sum().reset_index()
    if C is None:
        D=yf.download(sorted(g.t.unique()),start=str(g.tarih.min().date()),auto_adjust=True,progress=False);C=(D['Open'],D['Close'])
    O,K=C;O.index=pd.to_datetime(O.index).tz_localize(None);K.index=pd.to_datetime(K.index).tz_localize(None)
    sonuc={}
    for ad,(cv,pv) in {'tum':('cvol','pvol'),'otm':('cvol_otm','pvol_otm')}.items():
        if pv not in g:continue
        x0=g[g[cv]+g[pv]>=50].copy();x0['pp']=x0[pv]/(x0[cv]+x0[pv])
        for u in (1,5):
            R=K.shift(-(u-1))/O-1
            x=x0.copy();x['r']=[R[t].get(d,np.nan) if t in R else np.nan for t,d in zip(x.t,x.tarih)]
            x=x.dropna(subset=['r']);x['r']=x.r-x.groupby('tarih').r.transform('mean')
            f=[]
            for d,y in x.groupby('tarih'):
                if len(y)<30:continue
                q=pd.qcut(y.pp.rank(method='first'),5,labels=False);f.append(y.r[q==0].mean()-y.r[q==4].mean())
            if len(f)<20:sonuc[f'{ad}_{u}g']=f'gün az ({len(f)})';continue
            f=np.array(f);t=f.mean()/f.std(ddof=1)*np.sqrt(len(f)/u)   # örtüşen pencere için kaba düzeltme
            sonuc[f'{ad}_{u}g']=dict(gun=len(f),fark_bp=round(f.mean()*1e4,1),t=round(t,2),arti_gun=round((f>0).mean()*100,1))
    print('hacim',sonuc);return sonuc
if __name__=='__main__':
    degerlendir() if 'deg' in sys.argv else hacim_deg() if 'hacim' in sys.argv else topla()
