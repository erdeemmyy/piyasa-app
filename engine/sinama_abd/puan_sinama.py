"""Motor-ABD sınaması 13: AL önerileri için sıralayan bir puan var mı? (kullanıcı, 15 Ara: "AL dediklerini puanla, ona göre alınsın")
Mevcut liste puanı sıralamadı (takip2 işlemleri). Burada kurulumlar kisa_sinama.py ile (uygulamadaki filtreler) üretilir, takip2_sinama.izle ile
izlenir (günlük/aylık kapanışta AL, haftalık dokunuş; 10/10/40 gün, gerçekçi stop). Her kuruluma sinyal günü bilinen özellikler eklenir:
 momentum 1/3/6/12 ay, SPY'ye göre 3 ay göreli güç, 52 hafta zirvesine uzaklık, 20/60 gün hacim oranı, ATR %, stop %, RSI (pencere ve günlük),
 SMA50/200 uzaklığı, sektör yok (sızıntı olmasın diye yalnız fiyat verisi).
Yürüyen ileri sınama: her test yarıyılı için yalnız önceki veriden her özelliğin sıra korelasyonu (işaret ve büyüklük) hesaplanır,
ağırlıklı bileşik puan kurulur, o yarıyılda yüksek/orta/düşük üçte birin sonucu ölçülür (R ve eşit para % getiri). Hiçbir test verisi seçimde kullanılmaz.
Çıktı: sinama_abd/sonuc_puan.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from takip2_sinama import izle
OZ=['m1','m3','m6','m12','rs3','z52','hacim','atrp','stopp','rsi','drsi','s50','s200','kir']

def hisse(args):
    t,h,d,spy=args
    try: T=K.hisse(args)
    except Exception: return []
    c=d.Close; v=d.Volume; sc=spy.Close.reindex(c.index).ffill(); out=[]
    for k in T:
        g=pd.Timestamp(k['gun']); i=c.index.searchsorted(g,side='right')-1     # sinyal günü dahil kapanmış günlük
        if i<260: continue
        cc=c.iloc[:i+1]
        try:
            k=dict(k,m1=cc.iloc[-1]/cc.iloc[-22]-1,m3=cc.iloc[-1]/cc.iloc[-64]-1,m6=cc.iloc[-1]/cc.iloc[-127]-1,m12=cc.iloc[-1]/cc.iloc[-253]-1,
                   rs3=(cc.iloc[-1]/cc.iloc[-64])/(sc.iloc[i]/sc.iloc[i-63])-1,z52=cc.iloc[-1]/cc.iloc[-252:].max()-1,
                   hacim=float(v.iloc[i-19:i+1].mean()/max(v.iloc[i-59:i+1].mean(),1)),stopp=abs(k['entry']-k['stop_px'])/k['entry'],
                   s50=cc.iloc[-1]/cc.iloc[-50:].mean()-1,s200=cc.iloc[-1]/cc.iloc[-200:].mean()-1,kir=int(k['tip']=='Kırılım'))
        except Exception: continue
        v_=izle(k,d,'dokun' if k['w']=='haftalik' else 'hemen')
        if v_ is None or v_['R'] is None: continue
        k['Rx']=v_['R']; k['ret']=v_['R']*k['stopp']*100; out.append(k)
    return out

def yuruyen(Y,hedef):
    Y=Y.sort_values('gun').copy(); Y['yy']=Y.gun.str[:4]+np.where(Y.gun.str[5:7]<'07','a','b')
    donem=sorted(Y.yy.unique()); sonuc=[]; agir={}
    for j,p in enumerate(donem):
        egit=Y[Y.yy<p]; test=Y[Y.yy==p]
        if len(egit)<800 or len(test)<100: continue
        w={f:egit[[f,hedef]].corr(method='spearman').iloc[0,1] for f in OZ}
        w={f:x for f,x in w.items() if pd.notna(x) and abs(x)>=0.02}
        if not w: continue
        rk=sum(x*test[f].rank(pct=True) for f,x in w.items())/sum(abs(x) for x in w.values())
        q=pd.qcut(rk.rank(method='first'),3,labels=['dusuk','orta','yuksek'])
        sonuc.append(dict(donem=p,n=int(len(test)),**{f'{a}_{b}':round(float(test[q==b][a].mean()),3) for a in ('Rx','ret') for b in ('dusuk','orta','yuksek')},
                          ic=round(float(pd.Series(rk).rank().corr(test[hedef].rank())),3)))
        agir[p]={f:round(float(x),3) for f,x in w.items()}
    return sonuc,agir

if __name__=='__main__':
    t0=time.time(); H,D=K.veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,H[t],D[t],spy) for t in H if t in D and t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res); X=X[~X.bant.isin(['zayıf','orta'])&~((X.tip=='Tetik bekliyor')&(X.w!='aylik'))]
    X.to_csv(os.path.join(HERE,'islemler_puan.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),sure_sn=None)
    for w in ('gunluk','haftalik','aylik'):
        Y=X[X.w==w]
        if w=='gunluk': Y=Y[~Y.spy200]          # yayındaki kural: günlük yalnız SPY<200
        S[w]=dict(n=int(len(Y)),tek_ozellik={f:dict(R=round(float(Y[[f,'Rx']].corr(method='spearman').iloc[0,1]),3),ret=round(float(Y[[f,'ret']].corr(method='spearman').iloc[0,1]),3)) for f in OZ})
        for hedef in ('Rx','ret'):
            s,a=yuruyen(Y,hedef); S[w]['yuruyen_'+hedef]=s; S[w]['agirlik_'+hedef]=a
            if s:
                n=sum(x['n'] for x in s); S[w]['ozet_'+hedef]={k:round(sum(x[k]*x['n'] for x in s)/n,3) for k in s[0] if k not in ('donem','n')}
                S[w]['ozet_'+hedef]['yuksek_dusukten_iyi_donem']=f"{sum(1 for x in s if x[hedef+'_yuksek']>x[hedef+'_dusuk'])}/{len(s)}"
    S['sure_sn']=round(time.time()-t0)
    json.dump(S,open(os.path.join(HERE,'sonuc_puan.json'),'w'),ensure_ascii=False,indent=1,default=str)
    print(json.dumps({w:{k:v for k,v in S[w].items() if k.startswith('ozet') or k=='n'} for w in ('gunluk','haftalik','aylik')},ensure_ascii=False,indent=1))
