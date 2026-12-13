"""Motor-ABD sınaması 4: uzun vade alım kademeleri (A1–A3) zamanlamaya bir şey katıyor mu?
temel_sinama.py'nin ay sonu panelini (fs2 için EV/Satış ve büyüme, sonraki 6/12 ay fazla getiri) kullanır; her ay sonu için
wl_analyze.analyze() o güne kadarki günlük veriyle yeniden çalıştırılır ve longterm.py'nin ekleme koşulları uygulanır:
fiyat ≥ 0,85 × SMA200, tamamlanmış/kırılmış ayı formasyonu yok, fiyat alım kademesinde (ALIM BÖLGESİNDE ya da A'ya ±%3 ya da A1 altı).
Ayrıca uzun vade kaydının çıkış kuralları (stop altı kapanış / en üst hedef) 12 ay içinde hangisi önce oldu ölçülür.
Çıktı: sinama_abd/sonuc_kademe.json, kademe_panel.csv.gz"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); os.chdir(ENG)
from wl_analyze import analyze

def veri(T):
    fn=os.path.join(HERE,'ohlc_8y.pkl')
    if os.path.exists(fn): return pd.read_pickle(fn)
    import yfinance as yf; D={}
    for i in range(0,len(T),50):
        x=yf.download(T[i:i+50],period='8y',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        for t in T[i:i+50]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d)>300: D[t]=d
            except Exception: pass
    pd.to_pickle(D,fn); return D

def hisse(args):
    t,d,qqq,tarihler=args; out=[]
    for tr in tarihler:
        try:
            cut=(pd.Timestamp(tr)+pd.Timedelta(days=1)).strftime('%Y-%m-%d'); sub=d[d.index<cut]
            if len(sub)<260: continue
            q=qqq[qqq.index<cut]; q3=q.iloc[-1]/q.iloc[-64]-1
            r=analyze(t,sub,None,q3)
            p=r['price']; bs=[x for x,_ in r['buys']]
            ayi=any(x.get('bull') is False and ('TAMAMLANDI' in x['name'] or 'KIRILDI' in x['name']) for x in r['pats'])
            trend_ok=not (pd.isna(r['s200']) or p<0.85*r['s200'])
            inzone=bool(bs) and (r['cls']=='ALIM BÖLGESİNDE' or any(abs(p/a-1)<=0.03 for a in bs) or p<bs[0])
            # çıkış kuralları: longterm.py ile aynı hedef/stop (analist hedefi hariç)
            tg=sorted(set([round(x,2) for x,_ in r['sells']]+([round(r['pattern']['target'],2)] if r['pattern'] and r['pattern'].get('bull') and r['pattern'].get('target') else [])))
            tg=[x for x in tg if x>p*1.03][:4]; stop=r['stop']; fut=d[d.index>=cut].iloc[:252]; cikis=None; gun=None; ret=np.nan
            if len(fut)>=200:
                for i,(c,h) in enumerate(zip(fut.Close.values,fut.High.values)):
                    if c<stop: cikis='stop'; ret=c/p-1; gun=i; break
                    if tg and h>=max(tg): cikis='hedef'; ret=max(tg)/p-1; gun=i; break
                if cikis is None: cikis='sure'; ret=fut.Close.iloc[-1]/p-1; gun=len(fut)
            out.append(dict(t=t,tarih=tr,cls=r['cls'],inzone=inzone,trend_ok=trend_ok,ayi=ayi,tscore=r['tscore'],dist_a1=r['dist_a1'],stop_mes=(p/stop-1)*100,
                            hedef_mes=(max(tg)/p-1)*100 if tg else np.nan,cikis=cikis,cikis_gun=gun,cikis_ret=ret))
        except Exception as ex: pass
    return out

def oz(Y,col='r12'):
    Y=Y.dropna(subset=[col])
    if not len(Y): return None
    return dict(n=int(len(Y)),ort=round(float(Y[col].mean())*100,2),medyan=round(float(Y[col].median())*100,2),gecen=round(float((Y[col]>0).mean()),3))

if __name__=='__main__':
    t0=time.time()
    P=pd.read_csv(os.path.join(HERE,'temel_panel.csv.gz'))
    pr=lambda c,asc=True: P.groupby('tarih')[c].rank(pct=True,ascending=asc)
    P['fs2']=(pr('evs',False)+pr('yoy'))/2*100
    T=sorted(P.t.unique()); D=veri(T+['QQQ']); qqq=D['QQQ'].Close
    tarihler=sorted(P.tarih.unique())
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],qqq,sorted(P[P.t==t].tarih)) for t in T if t in D],chunksize=2) for r in L]
    K=pd.DataFrame(res); X=P.merge(K,on=['t','tarih'],how='inner'); X.to_csv(os.path.join(HERE,'kademe_panel.csv.gz'),index=False)
    kural=lambda Y:Y[Y.trend_ok&~Y.ayi]
    G={'evren':X,'fs2>=70':X[X.fs2>=70],'kademede':X[X.inzone],'kademede+trend':kural(X[X.inzone]),
       'fs2>=70+kademede+trend (uzun vade kuralı)':kural(X[(X.fs2>=70)&X.inzone]),'fs2>=70+kademe dışı+trend':kural(X[(X.fs2>=70)&~X.inzone]),
       'fs2>=70+trend':kural(X[X.fs2>=70]),'eski fs>=60+kademede+trend':kural(X[(X.fs>=60)&X.inzone]),
       'fs2>=70+ALIM BÖLGESİNDE':X[(X.fs2>=70)&(X.cls=='ALIM BÖLGESİNDE')],'fs2>=70+A1 altı':X[(X.fs2>=70)&(X.dist_a1<0)]}
    S=dict(tarih=str(dt.date.today()),gozlem=int(len(X)),hisse=int(X.t.nunique()),sure_sn=round(time.time()-t0),grup={})
    for k,Y in G.items():
        S['grup'][k]=dict(r6=oz(Y,'r6'),r12=oz(Y,'r12'),r12_d1=oz(Y[Y.tarih<'2023-01-01']),r12_d2=oz(Y[Y.tarih>='2023-01-01']),
            cikis={c:round(float(v),3) for c,v in Y.cikis.value_counts(normalize=True).items()},cikis_ret=round(float(Y.cikis_ret.mean())*100,2) if Y.cikis_ret.notna().any() else None)
    json.dump(S,open(os.path.join(HERE,'sonuc_kademe.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
