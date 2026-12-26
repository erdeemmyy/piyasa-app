"""Motor-ABD sınaması 18 (kullanıcı, 15 Ara): "Taradığın hisselerin hepsini almıyorum, puanı yüksek 3-5 tanesini alıyorum."
Her tarama gününde (gün sonu, 3 işlem gününde bir, bütün hisseler aynı günlerde) kısa vade ve aylık kurulumlardan yalnız en iyi 3 / 4 / 5'i alınırsa
hangi sıralama ölçüsü işe yarar? Kurulumlar tarihsel_sinama ile aynı (günlük mum, 1990-2026, uygulamadaki filtreler), sonuç yayındaki kuralla
(kapanışta AL, yarı H1, hedefte ivme sürüyorsa devam, gerçekçi stop): V1_10 (kısa vade 10 gün), V1_40 (aylık 40 gün).
Ölçüler (sinyal günü bilinen): eski liste puanı, beklenti, R/Ö, hacim oranı, kapanış konumu, kırılım payı, gövde, momentum 1/3/6/12 ay, SPY'ye göre
3 ay güç, 52 hafta zirvesine uzaklık, ATR %, beta, RSI, SMA50/200 uzaklığı, stop %. Bilanço/analist geçmişi yok (yalnız bugün var) → dışarıda.
Yürüyen ileri: her on yıl için ölçü ve yönü yalnız önceki yılların en iyi-5 sonucuna göre seçilir, o on yılda uygulanır. Karşılaştırma: o günün tüm
kurulumları (rastgele seçimin beklenen değeri). Çıktı: sinama_abd/sonuc_topn.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from tarihsel_sinama import veri
from kirilim_sinama import oyna, ozellik
TE=K.TE
OL=['puan','e','rr','hacim','konum','pay','govde','m1','m3','m6','m12','rs3','z52','atrp','beta','rsi','s50','s200','stopp']

def hisse(args):
    t,d,spy,gunler=args; out=[]
    try:
        dd=TE.ind(d); wk=TE.ind(d.resample('W-FRI').agg({'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}).dropna())
        sp=spy.Close; x=pd.concat([d.Close.pct_change(),sp.pct_change()],axis=1).dropna(); x.columns=['h','m']; c=dd.Close
        for j in range(260,len(dd)-41):
            g=dd.index[j]
            if g not in gunler: continue
            dprev=dd.iloc[:j+1]; atrp=float(dprev.ATR.iloc[-1]/dprev.Close.iloc[-1]*100)
            y=x[x.index<=g].iloc[-252:]; bt=float(y.h.cov(y.m)/y.m.var()) if len(y)>=120 else None
            if atrp<2 or not ((bt is not None and bt>=1) or atrp>=3.5): continue
            w_=wk[wk.index<g]
            for s in TE.setup(dprev.iloc[-300:],TE.trend(w_) if len(w_)>=60 else 0,2.0,'g'):
                if s['side']!='LONG' or s['type']=='Tetik bekliyor' or s['t2']<s['t1']: continue
                e,b=K.beklenti(s,dprev,dprev,atrp,True)
                if b in ('zayıf','orta') or abs(s['t2']/s['entry']-1)<0.10: continue
                cc=c.iloc[:j+1]; spi=sp.asof(g); sp63=sp.asof(dd.index[j-63])
                k=dict(t=t,gun=str(g.date()),entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],ref=float(cc.iloc[-1]),stopp=abs(s['entry']-s['stop'])/s['entry'],
                       e=e,rr=s['rr'],puan=50+150*(e-0.18)+min(s['rr'],4),m1=cc.iloc[-1]/cc.iloc[-22]-1,m3=cc.iloc[-1]/cc.iloc[-64]-1,m6=cc.iloc[-1]/cc.iloc[-127]-1,
                       m12=cc.iloc[-1]/cc.iloc[-253]-1,rs3=(cc.iloc[-1]/cc.iloc[-64])/(spi/sp63)-1,z52=cc.iloc[-1]/cc.iloc[-252:].max()-1,atrp=atrp,beta=bt,
                       rsi=float(dprev.RSI.iloc[-1]),s50=cc.iloc[-1]/cc.iloc[-50:].mean()-1,s200=cc.iloc[-1]/cc.iloc[-200:].mean()-1,**ozellik(dprev,s))
                for n in (10,40): k[f'V1_{n}']=oyna(dict(k),dd,n,True,False)[0]
                out.append(k); break
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

def sec(Y,c,ol,yon,N):
    """Her gün ölçüye göre en iyi N (yeterli kurulum olan günler); gün ortalamalarının ortalaması ve günlük tüm-kurulum ortalaması."""
    Y=Y.dropna(subset=[c,ol]); Y=Y[Y.groupby('gun').t.transform('size')>=N+2]
    if not len(Y): return None,None,0
    r=Y.groupby('gun')[ol].rank(ascending=(yon<0),method='first')
    tp=Y[r<=N].groupby('gun')[c].mean(); hep=Y.groupby('gun')[c].mean()
    return float(tp.mean()),float(hep.mean()),int(len(tp))

if __name__=='__main__':
    t0=time.time(); D=veri(); spy=D['SPY']; gunler=set(spy.index[::3])
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],spy,gunler) for t in D if t!='SPY'],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'islemler_topn.csv.gz'),index=False)
    X['on']=X.gun.str[:3]+'0lar'; S=dict(tarih=str(dt.date.today()),n=int(len(X)),gun_basi_kurulum=round(float(X.groupby('gun').size().mean()),1))
    for c in ('V1_10','V1_40'):
        A={}
        for ol in OL:
            for yon in (1,-1):
                A[f'{ol}{"+" if yon>0 else "-"}']={N:{on:sec(X[X.on==on],c,ol,yon,N) for on in sorted(X.on.unique())} for N in (3,5)}
        S[c]=dict(sabit={k:{N:{on:(round(v[0]-v[1],3) if v[0] is not None else None) for on,v in d.items()} for N,d in A_.items()} for k,A_ in A.items()})
        # yürüyen ileri: her on yıl için önceki on yıllardaki en iyi-5 farkına göre ölçü seç
        onlar=sorted(X.on.unique()); yr=[]
        for i,on in enumerate(onlar):
            if i==0: continue
            puan={k:np.mean([A[k][5][o][0]-A[k][5][o][1] for o in onlar[:i] if A[k][5][o][0] is not None]) for k in A}
            en=max(puan,key=lambda k:puan[k]); r={N:A[en][N][on] for N in (3,5)}
            r4=sec(X[X.on==on],c,en[:-1],1 if en[-1]=='+' else -1,4)
            yr.append(dict(on=on,secilen=en,egitim_farki=round(puan[en],3),**{f'en{N}':round(r[N][0],3) for N in (3,5)},en4=round(r4[0],3),hepsi=round(r[5][1],3),gun=r[5][2]))
        S[c]['yuruyen']=yr
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_topn.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps({c:S[c]['yuruyen'] for c in ('V1_10','V1_40')},ensure_ascii=False,indent=1))
