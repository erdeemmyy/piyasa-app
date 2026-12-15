"""Motor-ABD sınaması 10: AL anı ve gece haberi (gap) kuralı. Kullanıcı (14 Ara): kırılım mum kapanışında olunca AL gelsin,
fiyat geri düşse de BEKLE'ye dönmesin; AL'dan sonra gece önemli haber gelirse önlem.
Kurulumlar kisa_sinama.py ile (uygulamadaki filtreler), izleme günlük mumlarla, tutma 3/10/40 işlem günü, süre sonu uzatma (takip.UZAT), %0,2 maliyet.
Stop açılışta boşlukla geçilirse çıkış açılıştan (gerçekçi; yayındaki takip.py stop fiyatından sayıyor).
AL anı:
 C) yayındaki takip.py: sinyalden sonraki günlük mum giriş seviyesine değerse (yukarı boşlukta değmezse tetiklenmez)
 E) hemen: kırılım/geri çekilme kurulumu sinyal mumunun kapanışında AL (giriş = o kapanış); 'Tetik bekliyor' günlük kapanış girişi geçince AL (giriş = o kapanış)
Gece haberi (gap) kuralı, E üzerine (AL'dan sonraki her açılışta):
 E5) açılış girişin 0,5R'den fazla altındaysa açılıştan çık
 E10) aynı, 1R
 EU) açılış girişin 0,5R'den fazla üstündeyse (olumlu haber) stopu girişe çek
Çıktı: sinama_abd/sonuc_takip2.json"""
import os, sys, json, time, datetime as dt, concurrent.futures as cf
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import kisa_sinama as K
from tutma import TUTMA
MAL=0.002

def izle(k,d,mod,gap=None,yukari=False):
    e,st,t1,t2=k['entry'],k['stop_px'],k['t1'],k['t2']; risk=abs(e-st) or 1e-9
    i0=d.index.searchsorted(pd.Timestamp(k['gun']),side='right'); n=TUTMA[k['w']]
    b=d.iloc[i0:i0+2*n]
    if len(b)<2*n: return None
    O,H,L,C=b.Open.values,b.High.values,b.Low.values,b.Close.values
    bekle=k['tip']=='Tetik bekliyor'
    g=None; h1=False; onceki=k["ref"]
    if mod=='hemen' and not bekle: g=k['ref']
    R=lambda x:((0.5*(t1-g)+0.5*(x-g)) if h1 else (x-g))/risk-MAL*g/risk
    stp=st
    def son(i):
        nonlocal h1,stp
        o,h,l=O[i],H[i],L[i]
        if gap is not None and o<g-gap*risk: return dict(R=R(o),durum='gap')
        if yukari and o>g+0.5*risk: stp=max(stp,g)
        if o<=stp: return dict(R=R(o),durum='stop')
        if l<=stp: return dict(R=R(stp),durum='stop')
        if h>=t2: h1=True; return dict(R=R(t2),durum='h2')
        if h>=t1: h1=True
        return None
    for i in range(n):
        o,h,l,c=O[i],H[i],L[i],C[i]
        if g is None:
            if mod=='hemen':
                if l<=st: return dict(R=None,durum='iptal')
                if c>=e: g=c                                    # kapanışla tetik: AL ertesi açılıştan itibaren izlenir
                onceki=c; continue
            tetik=False
            if onceki<e<o: g=o; tetik=True
            elif l<=e<=h: g=e; tetik=True
            elif l<=st: return dict(R=None,durum='iptal')
            if tetik:
                if l<=st and c<g: return dict(R=R(st),durum='stop')
                if h>=t2: h1=True; return dict(R=R(t2),durum='h2')
                if h>=t1: h1=True
                onceki=c; continue
        if g is not None:
            v=son(i)
            if v: return v
        onceki=c
    if g is None: return dict(R=None,durum='tetiklenmedi')
    cb=C[n-1]
    if not cb>g: return dict(R=R(cb),durum='sure')
    stp=max(stp,g)
    for i in range(n,2*n):
        v=son(i)
        if v: return v if v['durum']!='stop' else dict(R=v['R'],durum='basabas')
    return dict(R=R(C[-1]),durum='sure_u')

KUR=dict(C=('dokun',None,False),E=('hemen',None,False),E5=('hemen',0.5,False),E10=('hemen',1.0,False),EU=('hemen',None,True),E5U=('hemen',0.5,True))

def hisse2(args):
    t,h,d,spy=args
    try: T=K.hisse(args)
    except Exception: return []
    out=[]
    for k in T:
        k=dict(k)
        for ad,(m,gp,yk) in KUR.items():
            v=izle(k,d,m,gp,yk)
            if v is None: k=None; break
            k['R'+ad]=v['R']; k['d'+ad]=v['durum']
        if k: out.append(k)
    return out

def oz(Y,c):
    Y=Y.dropna(subset=[c])
    if not len(Y): return None
    sinir='2025-07-01' if Y.w.iloc[0]!='aylik' else '2025-01-01'
    d1=Y[Y.gun<sinir][c]; d2=Y[Y.gun>=sinir][c]
    return dict(n=int(len(Y)),R=round(float(Y[c].mean()),3),kazan=round(float((Y[c]>0).mean()),3),kotu5=round(float(Y[c].quantile(.05)),2),
                d1=round(float(d1.mean()),3),d2=round(float(d2.mean()),3))

if __name__=='__main__':
    t0=time.time(); H,D=K.veri(); spy=D['SPY']
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse2,[(t,H[t],D[t],spy) for t in H if t in D and t!='SPY'],chunksize=3) for r in L]
    X=pd.DataFrame(res); X=X[~X.bant.isin(['zayıf','orta'])&~((X.tip=='Tetik bekliyor')&(X.w!='aylik'))]
    X.to_csv(os.path.join(HERE,'islemler_takip2.csv.gz'),index=False)
    S=dict(tarih=str(dt.date.today()),sure_sn=round(time.time()-t0))
    for w in ('gunluk','haftalik','aylik'):
        Y=X[X.w==w]
        S[w]=dict(kural={a:oz(Y,'R'+a) for a in KUR},toplam=int(len(Y)),
                  islem_basi_kurulum={a:round(float(Y['R'+a].fillna(0).mean()),3) for a in KUR},
                  durum_E=Y.dE.value_counts(normalize=True).round(3).to_dict(),gap_orani_E5=round(float((Y.dE5=='gap').mean()),3))
    json.dump(S,open(os.path.join(HERE,'sonuc_takip2.json'),'w'),ensure_ascii=False,indent=1,default=str); print(json.dumps(S,ensure_ascii=False,indent=1,default=str))
