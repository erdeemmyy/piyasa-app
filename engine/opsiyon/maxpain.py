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
    c,p=ch.calls[['strike','openInterest','impliedVolatility']].fillna(0),ch.puts[['strike','openInterest','impliedVolatility']].fillna(0)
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
        k_oi=ko,k_enbuyuk=kmax)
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
if __name__=='__main__':
    degerlendir() if 'deg' in sys.argv else topla()
