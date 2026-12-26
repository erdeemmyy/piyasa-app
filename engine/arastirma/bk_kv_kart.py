"""Geçici: BIST/kripto kısa vade (günlük mum, 10 iş günü, kapanışta AL) sınama kartı rakamları: Ara 2023 – Ara 2026, takip.degerlendir."""
import os, sys, numpy as np, pandas as pd, multiprocessing as mp, warnings, json
warnings.filterwarnings('ignore'); os.environ['TAKIP_KURAL']='tek'; os.environ['TAKIP_DOSYA']='/tmp/x.json'
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E)
import trade_engine as TE, takip as TK
from tutma import bitis as BIT
TK.HEMEN_T='1900-01-01'; AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
def varlik(a):
    t,d0,pz=a; out=[]
    try:
        dd=TE.ind(d0); wk=d0.resample('W-FRI').agg(AG).dropna(); hac=(d0.Close*d0.Volume).rolling(20).mean()
        for j,g in enumerate(dd.index):
            if g<pd.Timestamp('2023-12-15') or j>len(dd)-12 or j%2 or hac.loc[g]<(1e7 if pz=='bist' else 1e6): continue
            dp=dd[dd.index<=g]; w_=TE.ind(wk[wk.index<g])
            for s in TE.setup(dp.iloc[-300:],TE.trend(w_) if len(w_)>=60 else 0,2.0,'günlük'):
                if s['side']!='LONG' or s.get('t1') is None or s.get('t2') is None: continue
                if pz=='kripto' and s['type']=='Geri çekilme': continue
                if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
                if s['t2']/s['entry']-1<0.10: continue
                sg=str(g.date()); k=dict(w='haftalik',kv=True,t=t,side='LONG',tip=s['type'],entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],sinyal=sg,acildi=sg,bitis=BIT(sg,'haftalik'),ref=float(dp.Close.iloc[-1]),durum='bekliyor')
                r=TK.degerlendir(k,d0,'2100-01-01')
                if r['durum'] in TK.BITTI and r.get('R') is not None: out.append(dict(pz=pz,t=t,yil=g.year,R=r['R'],h1=bool(r['h1']),h2=r['durum']=='h2',stop=r['durum']=='stop'))
    except Exception as ex: print('hata',t,ex)
    return out
if __name__=='__main__':
    import yfinance as yf, bist_kaynak
    T=list(bist_kaynak.tv_evren())[:200]
    K=[x+'-USD' for x in 'BTC ETH SOL XRP BNB DOGE ADA LINK AVAX LTC BCH DOT TRX XLM ETC ATOM NEAR UNI AAVE FIL ALGO VET XTZ EOS ICP HBAR MANA SAND AXS THETA EGLD CRV COMP SNX ZEC DASH XMR NEO KSM CHZ ENJ BAT ZIL QTUM IOTA RUNE SUI APT ARB OP INJ'.split()]
    L=[]
    for pz,TT in (('bist',T),('kripto',K)):
        P=yf.download(TT,start='2022-06-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        for t in TT:
            try:
                d=P[t].dropna(subset=['Close'])
                if d.index.tz is not None: d.index=d.index.tz_localize(None)
                if len(d)>400 and (pz=='kripto' or (d.Close.pct_change().abs()>0.25).sum()==0): L.append((t,d,pz))
            except Exception: pass
    with mp.Pool(4) as p: R=sum(p.map(varlik,L),[])
    X=pd.DataFrame(R)
    for pz,x in X.groupby('pz'):
        print('KART',pz,json.dumps(dict(n=len(x),hisse=int(x.t.nunique()),R=round(x.R.mean(),3),kazan=round((x.R>0).mean(),3),h1=round(x.h1.mean(),3),h2=round(x.h2.mean(),3),stop=round(x.stop.mean(),3),yil={str(k):round(v,3) for k,v in x.groupby('yil').R.mean().items()})))
