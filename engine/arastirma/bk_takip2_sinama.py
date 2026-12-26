"""Geçici: BIST/kripto'da takip.py e591295 ekleri. ÖNCEKİ = 1cd8163'teki tek kural; YENİ = bugünkü (aylıkta kırılım kapanışında hemen AL + stop boşlukla geçilince açılıştan çıkış);
YENİ_HEMENSİZ = bugünkü kural ama HEMEN yok (yalnız boşluk etkisi)."""
import os, sys, numpy as np, pandas as pd, multiprocessing as mp, warnings
warnings.filterwarnings('ignore'); os.environ['TAKIP_KURAL']='tek'; os.environ['TAKIP_DOSYA']='/tmp/x.json'
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E); sys.path.insert(0,os.path.join(E,'arastirma'))
import trade_engine as TE, takip as TK, takip_onceki as TO
from tutma import bitis as BIT
AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
def R(mod,k,d,hemen=None):
    if hemen is not None: eski=mod.HEMEN; mod.HEMEN=hemen
    try: r=mod.degerlendir(dict(k),d,'2100-01-01')
    finally:
        if hemen is not None: mod.HEMEN=eski
    return r.get('R') if r['durum'] in mod.BITTI else 'acik'
def varlik(a):
    t,d0,pz=a; out=[]
    try:
        d=TE.ind(d0); n=len(d); idx=d.index; hac=(d.Close*d.Volume).rolling(20).mean().values; mesgul=-1
        for i in range(260,n-90):
            if i<=mesgul or hac[i]<(1e7 if pz=='bist' else 1e6) or idx[i].year<2017: continue
            dd=d.iloc[max(0,i-400):i+1]; wk=TE.ind(d0.iloc[max(0,i-500):i+1].resample('W-FRI').agg(AG).dropna())
            for s in TE.setup(dd,TE.trend(wk),2.0,'günlük'):
                if s['side']!='LONG' or s.get('t1') is None or s.get('t2') is None: continue
                if pz=='kripto' and s['type']=='Geri çekilme': continue
                if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
                if s['t2']/s['entry']-1<0.10: continue
                sg=str(idx[i].date())
                for w in ('haftalik','aylik'):
                    k=dict(w=w,t=t,side='LONG',tip=s['type'],entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],sinyal=sg,acildi=sg,bitis=BIT(sg,w),ref=float(d.Close.iloc[i]),durum='bekliyor')
                    a,b,c=R(TO,k,d),R(TK,k,d),R(TK,k,d,())
                    if 'acik' in (a,b,c): continue
                    out.append(dict(pz=pz,yil=idx[i].year,w=w,tip=s['type'],onceki=a,yeni=b,yeni_hemensiz=c))
                mesgul=i+10; break
    except Exception as ex: print('hata',t,ex)
    return out
if __name__=='__main__':
    import yfinance as yf, bist_kaynak
    L=[]; T=list(bist_kaynak.tv_evren())[:130]
    K=[x+'-USD' for x in 'BTC ETH SOL XRP BNB DOGE ADA LINK AVAX LTC BCH DOT TRX XLM ETC ATOM NEAR UNI AAVE FIL ALGO VET XTZ EOS ICP HBAR MANA SAND AXS THETA EGLD FTM CRV COMP MKR SNX ZEC DASH XMR NEO KSM CHZ ENJ BAT ZIL QTUM WAVES IOTA RUNE'.split()]
    for pz,TT in (('bist',T),('kripto',K)):
        P=yf.download(TT,start='2015-06-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        for t in TT:
            try:
                d=P[t].dropna(subset=['Close'])
                if d.index.tz is not None: d.index=d.index.tz_localize(None)
                if len(d)>700 and (pz=='kripto' or (d.Close.pct_change().abs()>0.25).sum()==0): L.append((t,d,pz))
            except Exception: pass
    print('varlık:',len(L),flush=True)
    with mp.Pool(4) as p: Rs=sum(p.map(varlik,L),[])
    D=pd.DataFrame(Rs); print('kurulum:',len(D))
    for (pz,w),x in D.groupby(['pz','w']):
        for c in ('onceki','yeni','yeni_hemensiz'):
            v=x[c].dropna(); h1=x[x.yil<=2021][c].dropna(); h2=x[x.yil>2021][c].dropna()
            print(f"  {pz:6s} {w:8s} {c:14s} işlem {len(v):4d} · ort {v.mean():+.3f}R · toplam {v.sum():+.0f}R · kazanan %{(v>0).mean()*100:3.0f} · 2017-21 {h1.mean():+.3f} · 2022-25 {h2.mean():+.3f}")
