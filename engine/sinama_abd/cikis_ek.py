"""Motor-ABD sınaması 32 (erdem 19 Ara: "trade ... yüzde 20-30lardan bahsediyor daha fazla olsun"): canlı havuzun (islemler_tsaday.csv.gz, grup=canli)
her AL'ı için çıkış seçenekleri: süre n ∈ {10, 20, 40, 60} işlem günü, hedef uzaklığı tk ∈ {1, 1,5, 2} (girişten hedeflere uzaklık çarpanı),
1. hedefte yarı satış (h) ya da satmama (y). Ortak kural (yayındaki gibi): kapanışta AL, açılış boşluğunda gerçekçi stop, 2. hedefte kapanış EMA20 üstündeyse
devam (stop 1. hedefe, sonra kapanış − 2 ATR izleyen), süre sonunda kârdaysa stop girişe + bir süre uzatma, %0,2 maliyet.
(n=10, tk=1, h) = yayındaki 2 hafta; (n=60, tk=1,5, y) = yayındaki 2 ay. Çıktı: sinama_abd/cikis_ek.csv.gz (R, risk payı, çıkış tarihi; analiz yerelde)."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.dirname(HERE))
import kisa_sinama as K
from tarihsel_sinama import veri
TE=K.TE; MAL=0.002
SEC=[(n,tk,h) for n in (10,20,40,60) for tk in (1.0,1.5,2.0) for h in ('h','y')]

def oyna_g(k,dd,n,tk,h1sat):
    g=k['ref']; st=k['stop']; t1=g+tk*(k['t1']-g); t2=g+tk*(k['t2']-g); risk=abs(g-st) or 1e-9
    i0=dd.index.searchsorted(pd.Timestamp(k['gun']),side='right'); O,H,L,C=dd.Open.values,dd.High.values,dd.Low.values,dd.Close.values; E20=dd.EMA20.values; A=dd.ATR.values
    h1=False; son=i0+n; iz=False; uz=False; i=i0
    def f(x,j):
        r=((0.5*(t1-g)+0.5*(x-g)) if (h1 and h1sat) else (x-g))/risk-MAL*g/risk
        return r, risk/g, dd.index[min(j,len(C)-1)]
    while i<min(son,len(C)):
        o,hh,l,c=O[i],H[i],L[i],C[i]
        if o<=st: return f(o,i)
        if l<=st: return f(st,i)
        if not iz and hh>=t2:
            h1=True
            if c>E20[i]: iz=True; st=max(st,t1); son=max(son,i+1+n)
            else: return f(t2,i)
        elif not h1 and hh>=t1: h1=True
        if iz: st=max(st,c-2*A[i])
        i+=1
        if i==son and i<len(C):
            cb=C[i-1]
            if iz: return f(cb,i-1)
            if cb>g and not uz: uz=True; st=max(st,g); son=i+n; continue
            return f(cb,i-1)
    return None

def hisse(args):
    t,d,R=args; out=[]
    try:
        dd=TE.ind(d)
        for k in R:
            o=dict(t=t,gun=k['gun'],kaynak=k['kaynak'])
            for n,tk,h in SEC:
                r=oyna_g(k,dd,n,tk,h=='h'); ad=f'{n}_{tk}_{h}'
                o['R_'+ad],o['rp_'+ad],o['c_'+ad]=(r[0],r[1],str(r[2].date())) if r else (np.nan,np.nan,None)
            out.append(o)
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

if __name__=='__main__':
    t0=time.time()
    X=pd.read_csv(os.path.join(HERE,'islemler_tsaday.csv.gz')); X=X[X.grup=='canli'][['t','gun','kaynak','entry','stop','t1','t2','ref']]
    D=veri(); G={t:g.to_dict('records') for t,g in X.groupby('t') if t in D}
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,D[t],G[t]) for t in G],chunksize=2) for r in L]
    Y=pd.DataFrame(res); Y.to_csv(os.path.join(HERE,'cikis_ek.csv.gz'),index=False)
    print(len(Y),'işlem'); print(Y[[c for c in Y if c.startswith('R_')]].mean().round(3).to_string()); print('süre sn',round(time.time()-t0))
