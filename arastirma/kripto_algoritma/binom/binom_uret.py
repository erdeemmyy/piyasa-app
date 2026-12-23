"""Motorun kripto kurulumlarını (canlı kural) geçmişte üretir, her girişe binom ağacı ihtimali yazar. Çıktı: sonuclar/binom_kayit.csv.gz
Çalıştırma: python ../veri.py && python binom_uret.py && python binom_olc.py. Ölçütler: OLCUT.md (sonuçlardan önce yazıldı)."""
import os, sys, numpy as np, pandas as pd, multiprocessing as mp
K=os.path.dirname(os.path.abspath(__file__)); UST=os.path.dirname(K); os.environ['TAKIP_KURAL']='tek'; os.environ.setdefault('TAKIP_DOSYA',os.path.join(UST,'veri','yok.json'))
sys.path.insert(0,os.path.join(UST,'..','..','engine'))
import trade_engine as TE, takip
takip.HEMEN_T=takip.DEVAM_T='2000-01-01'      # bugünkü kural bütün geçmişe uygulanır
AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
VERI=os.environ.get('KRIPTO_PKL') or os.path.join(UST,'veri','gunluk.pkl')
MAL=0.003; PEN={'haftalik':'2 hafta','aylik':'2 ay'}

def agac(stop,hedef,sig,mu,T,m=None):
    """Binom ağacı, iki emici sınır. stop/hedef: ln uzaklık (>0), sig: günlük oynaklık, mu: günlük beklenen getiri (fiyatta), T: gün.
    Izgara: stop tam m adım; hedef iki komşu düğüm arasında ara değer. Döner: (P hedef, P stop, beklenen fiyat oranı-1)."""
    if not (stop>0 and hedef>0 and sig>0 and T>0): return np.nan,np.nan,np.nan
    if m is None: m=max(4,int(np.ceil(stop/(sig*np.sqrt(T/400)))))   # en az ~400 adım
    dx=stop/m; n=max(1,int(round(sig*sig*T/dx/dx))); n=min(n,6000); dt=T/n; dx=sig*np.sqrt(dt); m=stop/dx
    u=np.exp(dx); d=1/u; p=(np.exp(mu*dt)-d)/(u-d); p=min(max(p,0.0),1.0)
    def coz(ms,mh):
        v=np.zeros(ms+mh+1); v[ms]=1.0; ph=ps=0.0
        for _ in range(n):
            y=np.zeros_like(v); y[1:]+=p*v[:-1]; y[:-1]+=(1-p)*v[1:]
            ph+=y[-1]; ps+=y[0]; y[-1]=y[0]=0.0; v=y
        x=np.arange(-ms,mh+1)*dx
        return np.array([ph,ps,ph*np.exp(mh*dx)+ps*np.exp(-ms*dx)+(v*np.exp(x)).sum()-1])
    ms=max(1,int(round(m))); a=hedef/dx; lo=max(1,int(np.floor(a))); w=min(max(a-lo,0),1)
    r=coz(ms,lo)
    if w>1e-9: r=(1-w)*r+w*coz(ms,lo+1)
    return tuple(r)

def yol(stop,hedef,lr,T,rng,N=2000):
    """E2: coinin kendi günlük getirilerinden (ortalaması çıkarılmış) çekilen yollar; yalnız kapanışla bakar."""
    x=np.cumsum(rng.choice(lr-lr.mean()-lr.var()/2,(N,T)),axis=1); h=x>=hedef; s=x<=-stop
    ih=np.where(h.any(1),h.argmax(1),T+1); is_=np.where(s.any(1),s.argmax(1),T+1)
    return float((ih<is_).mean())

def ilk(H,L,st,hd):
    """İlk değilen: 1 hedef, -1 stop (aynı mumda stop), 0 hiçbiri."""
    a=np.flatnonzero(L<=st); b=np.flatnonzero(H>=hd); a=a[0] if len(a) else 10**9; b=b[0] if len(b) else 10**9
    return 0 if a==b==10**9 else (1 if b<a else -1)

def coin(c):
    D=pd.read_pickle(VERI); d0=D[c]; d0=d0[~d0.index.duplicated()].sort_index(); BTC=D['BTC'].Close; B50=BTC.rolling(50).mean()
    d=TE.ind(d0); idx=d.index; n=len(d); lr=np.log(d.Close).diff().values; hac=d.Volume.rolling(20).mean().values
    H,L,C=d.High.values,d.Low.values,d.Close.values; son=idx[-1]; bitik={w:None for w in PEN}; out=[]; rng=np.random.default_rng(sum(map(ord,c)))
    ew=pd.Series(lr).pow(2).ewm(alpha=0.06,min_periods=30).mean().pow(.5).values
    for i in range(260,n-1):
        if not hac[i]>=1e6: continue
        acik=[w for w in PEN if bitik[w] is None or idx[i]>bitik[w]]
        if not acik: continue
        wk=TE.ind(d0.iloc[max(0,i-500):i+1].resample('W-FRI').agg(AG).dropna())
        S=[s for s in TE.setup(d.iloc[max(0,i-400):i+1],TE.trend(wk),2.0,'günlük') if s['side']=='LONG' and s['type']!='Geri çekilme' and s.get('t2')]
        for s in S:
            t1,t2=sorted((s['t1'],s['t2']))
            if t2/s['entry']-1<0.10: continue
            sin=str(idx[i].date()); ac=str((idx[i]+pd.Timedelta(days=1)).date()); vma=d.VMA.values[i]
            for w in acik:
                k=dict(w=w,t=c,side='LONG',tip=s['type'],entry=s['entry'],stop=s['stop'],t1=t1,t2=t2,sinyal=sin,acildi=ac,bitis=takip._bitis(ac,w),ref=C[i],kv=True)
                if pd.Timestamp(k['bitis'])>=son: continue
                takip.degerlendir(k,d,'2100-01-01')
                bitik[w]=pd.Timestamp(k.get('cikis_t') or k['bitis'])
                if k.get('giris') is None or k.get('R') is None: continue
                g=k['giris']; j=idx.get_loc(pd.Timestamp(k['giris_t'])); T=(pd.Timestamp(k['bitis'])-idx[j]).days
                if not (k['stop']<g<t1) or T<1: continue
                if str(son.date())<=k.get('bitis2',''): 
                    if k['durum'] not in ('h2','stop','h1stop','sure'): continue
                e=idx.searchsorted(pd.Timestamp(k['bitis']),'right'); x=lr[j-29:j+1]; sg=np.nanstd(x,ddof=1); mu=np.nanmean(x)+sg*sg/2
                if not sg>0: continue
                st=np.log(g/k['stop']); h1,h2=np.log(t1/g),np.log(t2/g); r=dict(coin=c,t=idx[j],sinyal=idx[i],w=w,tip=s['type'],T=T,giris=g,stop=k['stop'],t1=t1,t2=t2,sig=sg,mu=mu,
                    hacim_kat=d.Volume.values[i]/vma if vma>0 else np.nan,btc50=bool(BTC.get(idx[i],np.nan)>B50.get(idx[i],np.nan)),kapanis=max(idx[j],bitik[w]),bitis=pd.Timestamp(k['bitis']),durum=k['durum'],R=k['R'],net=k['R']*(g-k['stop'])/g-0,
                    risk=(g-k['stop'])/g)
                r['R']=k['R']*abs(k['entry']-k['stop'])/(g-k['stop']); r['net']=k['R']*abs(k['entry']-k['stop'])/g-MAL
                for ad,h,hd in (('h1',h1,t1),('h2',h2,t2)):
                    r['y_'+ad]=ilk(H[j+1:e],L[j+1:e],k['stop'],hd)
                    r['m0_'+ad],_,r['ev0_'+ad]=agac(st,h,sg,0.0,T); r['m1_'+ad],_,r['ev1_'+ad]=agac(st,h,sg,mu,T)
                    r['e1_'+ad]=agac(st,h,ew[j],0.0,T)[0]; r['e2_'+ad]=yol(st,h,lr[max(1,j-249):j+1],T,rng)
                # rastgele giriş: aynı coin, aynı yüzde, aynı dönem yarısı, 3 gün
                hv=[q for q in range(260,n-T-1) if (idx[q].year<=2021)==(idx[j].year<=2021) and hac[q]>=1e6]
                for z,q in enumerate(rng.choice(hv,3) if hv else []):
                    sq=np.nanstd(lr[q-29:q+1],ddof=1)
                    for ad,h in (('h1',h1),('h2',h2)):
                        r[f'r{z}y_'+ad]=ilk(H[q+1:q+1+T],L[q+1:q+1+T],C[q]*np.exp(-st),C[q]*np.exp(h)); r[f'r{z}p_'+ad]=agac(st,h,sq,0.0,T)[0]
                out.append(r)
            break
    return out

if __name__=='__main__':
    D=pd.read_pickle(VERI)
    with mp.Pool(os.cpu_count()) as p: R=sum(p.imap_unordered(coin,list(D)),[])
    T=pd.DataFrame(R).sort_values(['t','coin','w']); T.to_csv(os.path.join(UST,'sonuclar','binom_kayit.csv.gz'),index=False); print(len(T),'kayıt',T.w.value_counts().to_dict())
