"""Sınama 16: Fidelity "Technical Analysis for Options Trading" (2020) sunumundaki fikirler + kendi adaylarım. YALNIZ ARAŞTIRMA.
erdem 25 Ara: "Opsiyon için güncelleme yap". Sunumda rakam/sınama yok; fikirler burada model fiyatıyla sınanır.

Temel (bugünkü uygulama, oneri.py 'trend'): kapanış > SMA50 > SMA200 ve 63 günlük getiri > 0 → ~91 günlük ATM call.
Varyantlar (sunumdan): V1 kullanım fiyatı = 63 günlük zirve (direnç), V1s boğa call spread (ATM al, dirençte sat),
V2 Bollinger daralması (20g bant genişliği son 126 günün alt %20'si), V3 vadeye uygun ortalama (SMA63 > ve yükselen; SMA50/200 yerine),
V4 üst banda yaslanma (son 5 günün ≥3'ünde kapanış üst bantta), V5 çıkış: kapanış üst banda değince sat.
Kendi adaylarım: K2 kullanım fiyatı = üst Bollinger bandı, K3 trendde SMA20'ye geri çekilme (destekten alım), K4 ~182 gün vade.
Fiyat: Black-Scholes, o günün ~1 aylık ATM IV'si (DoltHub, 94 hisse), faiz 0, skew yok. Giriş: sinyal ertesi açılış, ask = orta × (1+m/2);
çıkış bid = orta × (1−m/2); makas m = %8 + 0,6 × OTM oranı (en çok %25), gerçek bilanço arifesi ATM makası medyanı %11 idi (sonuc15_gercek).
Komisyon 0,65 $/kontrat/yön. "2× maliyet": makas ve komisyon iki katı. Giriş her 5 işlem gününde bir (aynı hisse), 2019-02 → vadesi veri sonundan önce.
Ölçütler (erdem 25 Ara): 2× maliyette ortalama > 0; 45 günlük dönemlerin ≥%70'i artıda; liste temel listenin kopyası değil.
Çalıştırma: python engine/opsiyon/sina16_ta.py  → veri/sonuc16_ta.json
"""
import os,json
import numpy as np,pandas as pd
from scipy.special import ndtr
HERE=os.path.dirname(os.path.abspath(__file__)); VD=os.path.join(HERE,'veri'); KOM=0.65
iv=pd.read_csv(os.path.join(VD,'iv.csv.gz'),parse_dates=['date']); T=sorted(iv.t.unique())
cache='/tmp/occ/fiyat_s16.pkl'
if os.path.exists(cache): P=pd.read_pickle(cache)
else:
    import yfinance as yf
    P=yf.download(T,start='2018-01-01',end='2026-12-24',auto_adjust=True,progress=False,threads=True); P.to_pickle(cache)
O,C=(P[k].reindex(columns=T) for k in ('Open','Close'))
idx=pd.DatetimeIndex(pd.to_datetime(C.index)).tz_localize(None); O.index=idx; C.index=idx
ivw=iv.pivot_table(index='date',columns='t',values='iv').reindex(columns=T)
IV=ivw.reindex(ivw.index.union(idx)).ffill(limit=10).reindex(idx)
dn=idx.values.astype('datetime64[D]'); N=len(idx)
s20,s50,s63,s200=(C.rolling(n).mean() for n in (20,50,63,200)); sd20=C.rolling(20).std()
ust,alt=s20+2*sd20,s20-2*sd20; gen=(ust-alt)/s20
TEMEL=(C>s50)&(s50>s200)&(C/C.shift(63)-1>0)
SIK=gen<=gen.rolling(126,min_periods=100).quantile(0.2)
V3=(C>s63)&(s63>s63.shift(5))&(C/C.shift(63)-1>0)
YAS=(C>=ust).astype(int).rolling(5).sum()>=3
GERI=TEMEL&(C<=s20*1.01)&(C>=s20*0.97)
H63=C.rolling(63).max()
def bs(S,K,Tt,s):
    Tt=np.maximum(Tt,1e-9); v=s*np.sqrt(Tt); d1=(np.log(S/K)+0.5*v*v)/v; return S*ndtr(d1)-K*ndtr(d1-v)
def mk(S,K): return min(0.08+0.6*max(K/S-1,0),0.25)
def vade_ix(e,gun):
    t=dn[e]+np.timedelta64(gun,'D'); r=int((t.astype('int64')-1)%7); f=t+np.timedelta64(-r if r<=3 else 7-r,'D')
    return f,np.searchsorted(dn,f,side='right')-1
def islem(k,D,strike='atm',gun=91,cikis='kademeli',kat=1.0,spread_k=None):
    e=D+1; t=T[k]
    if e>=N: return None
    S0=O[t].values[e]; s0=IV[t].values[D]
    if not(np.isfinite(S0) and np.isfinite(s0) and s0>0): return None
    f,x=vade_ix(e,gun)
    if f>dn[-1] or x<=e: return None
    if strike=='atm': K=S0
    elif strike=='direnc': K=max(H63[t].values[D],S0*1.02)
    elif strike=='ustbant': K=max(ust[t].values[D],S0*1.02)
    if not np.isfinite(K): return None
    T0=(f-dn[e]).astype(int)/365; m=mk(S0,K)*kat; mid=bs(S0,K,T0,s0)
    if mid<0.05: return None
    j=np.arange(e,x+1); c=C[t].values[j]; s=IV[t].values[j]
    if not np.isfinite(c).all(): return None
    s=np.where(np.isfinite(s),s,s0); Tj=(f-dn[j]).astype(int)/365
    if spread_k is not None:   # boğa call spread: K al (ask), K2 sat (bid), vadeye tut
        K2=max(H63[t].values[D],S0*1.03)
        if not np.isfinite(K2): return None
        m2=mk(S0,K2)*kat; mid2=bs(S0,K2,T0,s0)
        maliyet=(mid*(1+m/2)-mid2*(1-m2/2))*100+2*KOM*kat
        if maliyet<=0: return None
        son=min(max(c[-1]-K,0),K2-K)*100; net=son-(2*KOM*kat if son>0 else 0)
        return dict(m=maliyet,pnl=net-maliyet,e=e,k=k)
    maliyet=mid*(1+m/2)*100+KOM*kat
    v=bs(c,K,Tj,s)*(1-m/2)*100; v[-1]=max(c[-1]-K,0)*100
    net=np.where(v>KOM*kat,v-KOM*kat,0.0)
    if cikis=='vade': cik=net[-1]
    elif cikis=='ustbant':
        u=ust[t].values[j]; h=np.where(c[1:]>=u[1:])[0]; cik=net[h[0]+1] if len(h) else net[-1]
    else:   # bugünkü kademeli: +%50'de yarı, +%100'de kalanın yarısı, kalan vadeye
        kal=1.0; cik=0.0; a1=a2=False
        for z in net[1:-1]:
            if not a1 and z>=1.5*maliyet: cik+=0.5*z; kal=0.5; a1=True
            elif a1 and not a2 and z>=2.0*maliyet: cik+=0.25*z; kal=0.25; a2=True
        cik+=kal*net[-1]
    return dict(m=maliyet,pnl=cik-maliyet,e=e,k=k)
VAR={ # ad: (koşul, strike, gün, çıkış, spread)
 'T0 temel (bugünkü)':(TEMEL,'atm',91,'kademeli',None),
 'T0 temel · vadeye tut':(TEMEL,'atm',91,'vade',None),
 'V1 kullanım = direnç':(TEMEL,'direnc',91,'kademeli',None),
 'V1s spread ATM→direnç':(TEMEL,'atm',91,'vade',True),
 'V2 Bollinger daralması':(TEMEL&SIK,'atm',91,'kademeli',None),
 'V3 vadeye uygun SMA63':(V3,'atm',91,'kademeli',None),
 'V4 üst banda yaslanma':(TEMEL&YAS,'atm',91,'kademeli',None),
 'V5 çıkış üst bantta':(TEMEL,'atm',91,'ustbant',None),
 'K2 kullanım = üst bant':(TEMEL,'ustbant',91,'kademeli',None),
 'K3 SMA20 geri çekilme':(GERI,'atm',91,'kademeli',None),
 'K4 182 gün vade':(TEMEL,'atm',182,'kademeli',None)}
bas=np.searchsorted(dn,np.datetime64('2019-02-15'))
def girisler(kos):
    out=[]
    for k,t in enumerate(T):
        a=kos[t].values; son=-99
        for D in range(bas,N-1):
            if a[D] and D-son>=5: out.append((k,D)); son=D
    return out
def ozet(R,kume0):
    if not R: return None
    df=pd.DataFrame(R); df['r']=df.pnl/df.m; df['tarih']=dn[df.e]
    blok=(df.tarih-pd.Timestamp(dn[bas])).dt.days//45
    b=df.groupby(blok).r.mean(); yil=df.groupby(pd.DatetimeIndex(df.tarih).year).r.mean()
    kume={(a,e) for a,e in zip(df.k,df.e)}
    return dict(n=len(df),ort_usd=round(df.pnl.mean(),2),ort_pct=round(df.r.mean()*100,1),medyan_pct=round(df.r.median()*100,1),
        kazanc_orani=round((df.pnl>0).mean()*100,1),blok_arti_pct=round((b>0).mean()*100,1),blok_n=len(b),
        gelistirme_pct=round(df[df.tarih<np.datetime64('2023-01-01')].r.mean()*100,1),sonra_pct=round(df[df.tarih>=np.datetime64('2023-01-01')].r.mean()*100,1),
        yil={int(y):round(v*100,1) for y,v in yil.items()},
        temelle_ortak_pct=round(len(kume&kume0)/len(kume)*100,1) if kume0 else None)
SON={}; kume0=None
for ad,(kos,stk,gun,cik,spr) in VAR.items():
    G=girisler(kos); res={}
    for kat in (1.0,2.0):
        R=[r for r in (islem(k,D,stk,gun,cik,kat,spr) for k,D in G) if r]
        if kat==1.0 and kume0 is None: kume0={(r['k'],r['e']) for r in R}
        res['maliyet_1x' if kat==1 else 'maliyet_2x']=ozet(R,kume0)
    o2=res['maliyet_2x']; res['olcut']=bool(o2 and o2['ort_usd']>0 and o2['blok_arti_pct']>=70)
    SON[ad]=res; a,b=res['maliyet_1x'],o2
    print(ad,'| n',a['n'],'1x',a['ort_usd'],'$',a['ort_pct'],'% blok',a['blok_arti_pct'],'| 2x',b['ort_usd'],'$',b['ort_pct'],'% blok',b['blok_arti_pct'],'| 19-22',a['gelistirme_pct'],'23-26',a['sonra_pct'],'| ortak',a['temelle_ortak_pct'],'| ölçüt',res['olcut'],flush=True)
json.dump(SON,open(os.path.join(VD,'sonuc16_ta.json'),'w'),ensure_ascii=False,indent=1)
print('bitti')
