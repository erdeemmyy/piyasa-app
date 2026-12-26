"""Motor-ABD sınaması 9: listeye giren kurulumun takibi — "teknik bozulma" erken çıkışı getiriyi artırıyor mu?
Kurulumlar kisa_sinama.py ile üretilir (üç pencere, uygulamadaki filtreler). Her kurulum takip.py gibi GÜNLÜK mumlarla izlenir:
giriş dokunuşla (boşlukta açılıştan), giriş öncesi stop = iptal, aynı mumda stop önce, H1'de yarısı, süre (tutma.py 3/10/40 işlem günü), %0,2 maliyet.
Kurallar:
 A) takip.py bugünkü: kayıt anında fiyat 50 günlük ortalamanın üstündeyse ve sonra kapanış altına inerse → giriş yoksa iptal, varsa o kapanıştan çık
 B) bozulma yok: yalnız stop / hedef / süre
 C) B + süre sonunda kârdaysa stop girişe, bir süre daha (takip.py UZAT)
 D) A + C (yayındaki takip.py)
(Teknik sınıfın olumsuza dönmesi kuralı yeniden oynatılamadığı için dışarıda; SMA50 kuralı bozulmaların büyük kısmı.)
Ayrıca: tetiklenme oranı ve tetiklenene kadar geçen gün (bekleyen kurulum ne zaman AL'a döner).
Çıktı: sinama_abd/sonuc_takip.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from tutma import TUTMA
MAL=0.002

def izle(k,d,s50,bozulma,uzat):
    e,st,t1,t2=k['entry'],k['stop_px'],k['t1'],k['t2']; risk=abs(e-st) or 1e-9
    i0=d.index.searchsorted(pd.Timestamp(k['gun']),side='right'); n=TUTMA[k['w']]
    b=d.iloc[i0:i0+2*n]
    if len(b)<2*n: return None
    ust50=bool(d.Close.iloc[i0-1]>=s50.iloc[i0-1])
    g=None; h1=False; onceki=k['ref']; gun_tetik=None
    O,H,L,C=b.Open.values,b.High.values,b.Low.values,b.Close.values; S=s50.iloc[i0:i0+2*n].values
    R=lambda x:((0.5*(t1-g)+0.5*(x-g)) if h1 else (x-g))/risk-MAL*g/risk
    for i in range(n):
        o,h,l,c=O[i],H[i],L[i],C[i]; tetik=False
        if g is None:
            if onceki<e<o: g=o; tetik=True
            elif l<=e<=h: g=e; tetik=True
            elif l<=st: return dict(R=None,durum='iptal')
            if tetik: gun_tetik=i+1
        if g is not None:
            stopta=l<=st
            if tetik: stopta=stopta and c<g
            if stopta: return dict(R=R(st),durum='stop',gun_tetik=gun_tetik)
            if h>=t2: h1=True; return dict(R=R(t2),durum='h2',gun_tetik=gun_tetik)
            if h>=t1: h1=True
        if bozulma and ust50 and c<S[i]:
            if g is None: return dict(R=None,durum='bozuldu_iptal')
            return dict(R=R(c),durum='bozuldu',gun_tetik=gun_tetik)
        onceki=c
    if g is None: return dict(R=None,durum='tetiklenmedi')
    cb=C[n-1]
    if not (uzat and cb>g): return dict(R=R(cb),durum='sure',gun_tetik=gun_tetik)
    for i in range(n,2*n):
        if L[i]<=g: return dict(R=R(g),durum='basabas',gun_tetik=gun_tetik)
        if H[i]>=t2: return dict(R=R(t2),durum='h2u',gun_tetik=gun_tetik)
        if not h1 and H[i]>=t1: h1=True
    return dict(R=R(C[-1]),durum='sure_u',gun_tetik=gun_tetik)

def hisse2(args):
    t,h,d,spy=args
    try: T=K.hisse(args)
    except Exception: return []
    s50=d.Close.rolling(50).mean(); out=[]
    for k in T:
        k=dict(k)
        for ad,(bz,uz) in dict(A=(True,False),B=(False,False),C=(False,True),D=(True,True)).items():
            v=izle(k,d,s50,bz,uz)
            if v is None: k=None; break
            k['R'+ad]=v['R']; k['d'+ad]=v['durum']
            if ad=='B': k['gun_tetik']=v.get('gun_tetik')
        if k: out.append(k)
    return out

def oz(Y,c):
    Y=Y.dropna(subset=[c])
    if not len(Y): return None
    sinir='2025-07-01' if Y.w.iloc[0]!='aylik' else '2025-01-01'
    d1=Y[Y.gun<sinir][c]; d2=Y[Y.gun>=sinir][c]
    return dict(n=int(len(Y)),R=round(float(Y[c].mean()),3),kazan=round(float((Y[c]>0).mean()),3),kotu5=round(float(Y[c].quantile(.05)),2),
                d1=round(float(d1.mean()),3),d2=round(float(d2.mean()),3),yil={str(a):round(float(b),3) for a,b in Y.groupby('yil')[c].mean().items()})

if __name__=='__main__':
    t0=time.time(); H,D=K.veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse2,[(t,H[t],D[t],spy) for t in H if t in D and t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res); X=X[~X.bant.isin(['zayıf','orta'])&~((X.tip=='Tetik bekliyor')&(X.w!='aylik'))]
    X.to_csv(os.path.join(HERE,'islemler_takip.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),sure_sn=round(time.time()-t0))
    for w in ('gunluk','haftalik','aylik'):
        Y=X[X.w==w]
        S[w]=dict(kural={a:oz(Y,'R'+a) for a in 'ABCD'},durum_A=Y.dA.value_counts(normalize=True).round(3).to_dict(),durum_B=Y.dB.value_counts(normalize=True).round(3).to_dict(),
                  tetiklenen=round(float(Y.RB.notna().mean()),3),tetik_gun=Y.gun_tetik.dropna().value_counts(normalize=True).sort_index().round(3).to_dict(),
                  bozulan_A=oz(Y[Y.dA=='bozuldu'],'RB'),bozulan_A_A=oz(Y[Y.dA=='bozuldu'],'RA'))
    json.dump(S,open(os.path.join(HERE,'sonuc_takip.json'),'w'),ensure_ascii=False,indent=1,default=str); print(json.dumps(S,ensure_ascii=False,indent=1,default=str))
