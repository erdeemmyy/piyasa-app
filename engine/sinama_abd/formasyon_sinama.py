"""Motor-ABD sınaması 7: kullanıcının formasyon.py'sindeki İkili dip ve TOBO (ayrıca fincan-kulp, çanak) kırılımları
aylık trade listesine yeni kurulum tipi olarak girmeye değer mi?
Zamanında bilinen veri: her 5 işlem gününde son 400 mumla formasyon.bull_patterns() çalıştırılır; kırılımı son 5 mumda olanlar alınır.
İşlem: giriş = kırılım kapanışı, stop = formasyonun stop'u (yoksa dip), H2 = formasyon hedefi, H1 = giriş ile hedefin ortası;
takip.py kuralları, 40 işlem günü, %0,2 maliyet (bilanco_sinama.oyna). Karşılaştırma: aylık pencerenin mevcut sonucu (+0,24R).
Ayrıca 20/60 gün SPY'ye göre fazla getiri ve aynı hisselerde rastgele gün temel oranı. Dönemler ≤2024 / ≥2025.
Çıktı: sinama_abd/sonuc_formasyon.json, formasyon_olay.csv.gz"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); sys.path.insert(0,HERE); os.chdir(ENG)
import formasyon as F
from bilanco_sinama import veri, oyna

def hisse(args):
    t,d,spy=args; out=[]; base=[]
    try:
        c=d.Close; s=spy.reindex(d.index).ffill(); gor=set()
        for i in range(260,len(d)-60,20):
            base.append(dict(t=t,gun=str(d.index[i].date()),r20=c.iloc[i+20]/c.iloc[i]-1-(s.iloc[i+20]/s.iloc[i]-1),r60=c.iloc[i+60]/c.iloc[i]-1-(s.iloc[i+60]/s.iloc[i]-1)))
        for i in range(400,len(d)-41,5):
            w=d.iloc[i-399:i+1]; off=i-399
            try: P=F.bull_patterns(w)
            except Exception: continue
            for p in P:
                k=p.get('kirilim_idx')
                if k is None or k<len(w)-5: continue
                ka=off+k; key=(p['tip'],ka)
                if key in gor: continue
                gor.add(key)
                px=float(c.iloc[ka]); stop=float(p.get('stop',p.get('kulp_dip',p.get('dip_fiyat'))) or 0); hedef=float(p['hedef'])
                if not (0<stop<px<hedef): continue
                g=F.teyit_gostergeleri(d,ka,spy)
                s_=dict(entry=px,stop=stop,t1=px+0.5*(hedef-px),t2=hedef,ref=px)
                r=oyna(s_,d.iloc[ka+1:ka+41])
                out.append(dict(t=t,tip=p['tip'],gun=str(d.index[ka].date()),yil=d.index[ka].year,R=r,rr=(hedef-px)/(px-stop),risk=1-stop/px,pot=hedef/px-1,
                    r20=c.iloc[ka+20]/px-1-(s.iloc[ka+20]/s.iloc[ka]-1) if ka+20<len(d) else np.nan,
                    r60=c.iloc[ka+60]/px-1-(s.iloc[ka+60]/s.iloc[ka]-1) if ka+60<len(d) else np.nan,**g))
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out,base

def oz(Y):
    Y=Y.dropna(subset=['R'])
    if not len(Y): return None
    d1=Y[Y.gun<'2025-01-01'].R; d2=Y[Y.gun>='2025-01-01'].R
    return dict(n=int(len(Y)),R=round(float(Y.R.mean()),3),se=round(float(Y.R.std()/np.sqrt(len(Y))),3),kazan=round(float((Y.R>0).mean()),3),
                d1=round(float(d1.mean()),3) if len(d1) else None,d2=round(float(d2.mean()),3) if len(d2) else None,
                r20=round(float(Y.r20.mean())*100,2),r60=round(float(Y.r60.mean())*100,2),yil={str(k):round(float(v),3) for k,v in Y.groupby('yil').R.mean().items()})

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY'].Close
    with cf.ProcessPoolExecutor() as ex: res=list(ex.map(hisse,[(t,d,spy) for t,d in D.items() if t!='SPY'],chunksize=3))
    X=pd.DataFrame([r for o,b in res for r in o]); B=pd.DataFrame([r for o,b in res for r in b])
    X.to_csv(os.path.join(HERE,'formasyon_olay.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),olay=int(len(X)),hisse=int(X.t.nunique()),sure_sn=round(time.time()-t0),
           temel=dict(r20=round(float(B.r20.mean())*100,2),r60=round(float(B.r60.mean())*100,2),n=int(len(B))),tip={},filtre={})
    for tp,Y in X.groupby('tip'): S['tip'][tp]=oz(Y)
    S['tip']['hepsi']=oz(X)
    F_={'trend_sablonu>=6':X[X.trend_sablonu>=6],'trend_sablonu<=3':X[X.trend_sablonu<=3],'kirilim_hacmi>=1.5':X[X.kirilim_hacmi>=1.5],
        'zirve_orani>=0.85':X[X.zirve_orani>=0.85],'rr>=2':X[X.rr>=2],'ikili_dip+TOBO':X[X.tip.isin(['İkili dip','TOBO'])],
        'ikili_dip+TOBO+trend>=6':X[X.tip.isin(['İkili dip','TOBO'])&(X.trend_sablonu>=6)],'ikili_dip+TOBO+rr>=2':X[X.tip.isin(['İkili dip','TOBO'])&(X.rr>=2)]}
    for k,Y in F_.items(): S['filtre'][k]=oz(Y)
    json.dump(S,open(os.path.join(HERE,'sonuc_formasyon.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
