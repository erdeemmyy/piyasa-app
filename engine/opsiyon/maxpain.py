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
    sut=['strike','openInterest','impliedVolatility','volume']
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
        cvol=int(c.volume.sum()),pvol=int(p.volume.sum()))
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
def hacim_deg(C=None,ufuk=5):
    """Pan-Poteshman sınaması (halka açık toplam hacimle): her gün hisseleri put payına (pvol/(cvol+pvol)) göre
    beşe böl, sonraki `ufuk` işlem günü getirisi: en düşük put payı − en yüksek. Makalede sinyal açılış hacmiyle güçlü, toplam hacimle zayıf."""
    df=pd.read_csv(P,parse_dates=['tarih'])
    if 'pvol' not in df:print('hacim verisi yok');return None
    g=df.dropna(subset=['pvol']).groupby(['tarih','t'])[['cvol','pvol']].sum().reset_index()
    g=g[g.cvol+g.pvol>=100];g['pp']=g.pvol/(g.cvol+g.pvol)
    if C is None:C=yf.download(sorted(g.t.unique()),start=str(g.tarih.min().date()),auto_adjust=True,progress=False)['Close']
    C.index=pd.to_datetime(C.index).tz_localize(None);R=C.shift(-ufuk)/C-1
    g['r']=[R[t].asof(d) if t in R else np.nan for t,d in zip(g.t,g.tarih)]
    g['r']=g.r-g.groupby('tarih').r.transform('mean');g=g.dropna(subset=['r'])
    fark=[]
    for d,x in g.groupby('tarih'):
        if len(x)<30:continue
        q=pd.qcut(x.pp.rank(method='first'),5,labels=False);fark.append(x.r[q==0].mean()-x.r[q==4].mean())
    if len(fark)<20:print('gün az',len(fark));return None
    f=np.array(fark);t=f.mean()/f.std(ddof=1)*np.sqrt(len(f)/ufuk)   # örtüşen pencere için kaba düzeltme
    s=dict(gun=len(f),fark_yuzde=round(f.mean()*100,3),t=round(t,2),artı_gun=round((f>0).mean()*100,1));print('hacim',s);return s
if __name__=='__main__':
    degerlendir() if 'deg' in sys.argv else hacim_deg() if 'hacim' in sys.argv else topla()
