"""Geçici: BIST/kripto haftalık pencere hangi mumla aranmalı? 4 saatlik (bugünkü; yön günlük, min R/R 1,8) ↔ günlük mum (yön haftalık, min R/R 2,0); ikisi de hedef ≥ %10, 10 iş günü.
Sonuç takip.degerlendir ile birebir: 'kapanış' (kırılım kapanışında AL, ABD'nin yeni kısa vadesi) ve 'dokun' (giriş seviyesine değince). Aynı dönem: saatlik verinin olduğu son ~2 yıl.
Ek: 1 saatlik (bugünkü günlük pencere, 3→10 gün) de ölçülür. Tarama gün sonunda, 2 işlem gününde bir."""
import os, sys, numpy as np, pandas as pd, multiprocessing as mp, warnings
warnings.filterwarnings('ignore'); os.environ['TAKIP_KURAL']='tek'; os.environ['TAKIP_DOSYA']='/tmp/x.json'
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E)
import trade_engine as TE, takip as TK
from tutma import bitis as BIT
TK.HEMEN_T='1900-01-01'
AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
MUM={'1s':(1.5,0.05),'4s':(1.8,0.10),'gunluk':(2.0,0.10)}
def sonuc(s,d,g,w):
    sg=str(g.date())
    k=dict(w=w,t='x',side='LONG',tip=s['type'],entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],sinyal=sg,acildi=sg,bitis=BIT(sg,w),ref=float(d.Close[d.index<=g].iloc[-1]),durum='bekliyor')
    r=TK.degerlendir(k,d,'2100-01-01')
    return r.get('R') if r['durum'] in TK.BITTI else 'acik'
def varlik(a):
    t,d0,h,pz=a; out=[]
    try:
        dd_all=TE.ind(d0); wk_all=d0.resample('W-FRI').agg(AG).dropna()
        h1=TE.ind(h); h4=TE.ind(h.resample('4h').agg(AG).dropna(subset=['Close'])); g1=h1.index.normalize(); g4=h4.index.normalize()
        hac=(d0.Close*d0.Volume).rolling(20).mean()
        gunler=[g for g in dd_all.index if g>=g1[0]+pd.Timedelta(days=30)]
        for j,g in enumerate(gunler[:-12]):
            if j%2 or hac.loc[g]<(1e7 if pz=='bist' else 1e6): continue
            dprev=dd_all[dd_all.index<=g]; s1=h1[g1<=g]; s4=h4[g4<=g]; w_=TE.ind(wk_all[wk_all.index<g])
            ad=[('gunluk',dprev,TE.trend(w_) if len(w_)>=60 else 0)]
            if len(s4)>=80: ad.append(('4s',s4,TE.trend(dprev)))
            if len(s1)>=120 and len(s4)>=60: ad.append(('1s',s1,TE.trend(s4)))
            for mum,df,htf in ad:
                rr,mh=MUM[mum]
                for s in TE.setup(df.iloc[-300:],htf,rr,mum):
                    if s['side']!='LONG' or s.get('t1') is None or s.get('t2') is None: continue
                    if pz=='kripto' and s['type']=='Geri çekilme' and mum=='gunluk': pass
                    if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
                    if s['t2']/s['entry']-1<mh: continue
                    a_=sonuc(s,d0,g,'gunluk'); b_=sonuc(s,d0,g,'haftalik')
                    if 'acik' in (a_,b_): continue
                    out.append(dict(pz=pz,t=t,mum=mum,gun=str(g.date()),tip=s['type'],kapanis=a_,dokun=b_,stopp=abs(s['entry']-s['stop'])/s['entry']))
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out
if __name__=='__main__':
    import yfinance as yf, bist_kaynak
    T=list(bist_kaynak.tv_evren())[:150]
    K=[x+'-USD' for x in 'BTC ETH SOL XRP BNB DOGE ADA LINK AVAX LTC BCH DOT TRX XLM ETC ATOM NEAR UNI AAVE FIL ALGO VET XTZ EOS ICP HBAR MANA SAND AXS THETA EGLD CRV COMP SNX ZEC DASH XMR NEO KSM CHZ ENJ BAT ZIL QTUM IOTA RUNE SUI APT ARB OP INJ'.split()]
    L=[]
    for pz,TT,tz in (('bist',T,'Europe/Istanbul'),('kripto',K,'UTC')):
        P=yf.download(TT,start='2022-01-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        H=yf.download(TT,period='729d',interval='1h',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        for t in TT:
            try:
                d=P[t].dropna(subset=['Close']); h=H[t].dropna(subset=['Close'])
                if d.index.tz is not None: d.index=d.index.tz_localize(None)
                if h.index.tz is not None: h.index=h.index.tz_convert(tz).tz_localize(None)
                if len(d)>400 and len(h)>1000: L.append((t,d,h,pz))
            except Exception: pass
    print('varlık:',sum(1 for x in L if x[3]=='bist'),'BIST ·',sum(1 for x in L if x[3]=='kripto'),'kripto',flush=True)
    with mp.Pool(4) as p: R=sum(p.map(varlik,L),[])
    X=pd.DataFrame(R); print('kurulum:',len(X))
    bas=X.groupby('pz').gun.min().to_dict(); print('başlangıç:',bas)
    for (pz,mum),x in X.groupby(['pz','mum']):
        for c in ('kapanis','dokun'):
            v=x[c].dropna(); hy=x.dropna(subset=[c]); hy=hy.groupby(hy.gun.str[:4]+np.where(hy.gun.str[5:7]<'07','a','b'))[c].mean().round(2).to_dict()
            print(f"  {pz:6s} {mum:7s} {c:8s} işlem {len(v):5d} · ort {v.mean():+.3f}R · getiri %{(v*x.loc[v.index,'stopp']*100).mean():+.2f} · kazanan %{(v>0).mean()*100:3.0f} · en kötü %5 {v.quantile(.05):+.2f} · yarıyıl {hy}")
