"""Geçici: BIST/kripto (1) liste sıralaması: eski puan (TE skoru, -R/R) ↔ kırılım günü hacmi / 20g ort. (ABD 138) ↔ sırasız; her gün ilk 3 ve ilk 5.
(2) takip.py DEVAM (2. hedefte kapanış EMA20 üstündeyse kapanmaz, izleyen stop) açık ↔ kapalı. Kısa vade (haftalik, 10 gün) ve aylık (40 gün), kapanışta AL."""
import os, sys, numpy as np, pandas as pd, multiprocessing as mp, warnings
warnings.filterwarnings('ignore'); os.environ['TAKIP_KURAL']='tek'; os.environ['TAKIP_DOSYA']='/tmp/x.json'
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E)
import trade_engine as TE, takip as TK
from tutma import bitis as BIT
TK.HEMEN_T='1900-01-01'; TK.DEVAM_T='1900-01-01'; AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
def R(k,d,devam):
    TK.DEVAM=devam; r=TK.degerlendir(dict(k),d,'2100-01-01')
    return r.get('R') if r['durum'] in TK.BITTI else np.nan
def varlik(a):
    t,d0,pz=a; out=[]
    try:
        dd=TE.ind(d0); wk=d0.resample('W-FRI').agg(AG).dropna(); hac=(d0.Close*d0.Volume).rolling(20).mean()
        for j,g in enumerate(dd.index):
            if g.year<2017 or j<260 or j>len(dd)-45 or hac.loc[g]<(1e7 if pz=='bist' else 1e6): continue
            dp=dd.iloc[max(0,j-300):j+1]; w_=TE.ind(wk[wk.index<g])
            for s in TE.setup(dp,TE.trend(w_) if len(w_)>=60 else 0,2.0,'günlük'):
                if s['side']!='LONG' or s.get('t1') is None or s.get('t2') is None: continue
                if pz=='kripto' and s['type']=='Geri çekilme': continue
                if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
                if s['t2']/s['entry']-1<0.10: continue
                sg=str(g.date()); v=float(dp.Volume.iloc[-1]); m=float(dp.VMA.iloc[-1]); o=dict(pz=pz,t=t,gun=sg,yil=g.year,skor=s['score'],rr=s['rr'],hk=v/m if m>0 else 0,stopp=abs(s['entry']-s['stop'])/s['entry'])
                for w in ('haftalik','aylik'):
                    k=dict(w=w,kv=True,t=t,side='LONG',tip=s['type'],entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],sinyal=sg,acildi=sg,bitis=BIT(sg,w),ref=float(dp.Close.iloc[-1]),durum='bekliyor')
                    o[w+'_d']=R(k,d0,True); o[w+'_k']=R(k,d0,False)
                out.append(o); break
    except Exception as ex: print('hata',t,ex)
    return out
if __name__=='__main__':
    import yfinance as yf, bist_kaynak
    T=list(bist_kaynak.tv_evren())[:150]
    K=[x+'-USD' for x in 'BTC ETH SOL XRP BNB DOGE ADA LINK AVAX LTC BCH DOT TRX XLM ETC ATOM NEAR UNI AAVE FIL ALGO VET XTZ EOS ICP HBAR MANA SAND AXS THETA EGLD CRV COMP SNX ZEC DASH XMR NEO KSM CHZ ENJ BAT ZIL QTUM IOTA RUNE SUI APT ARB OP INJ'.split()]
    L=[]
    for pz,TT in (('bist',T),('kripto',K)):
        P=yf.download(TT,start='2015-06-01',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        for t in TT:
            try:
                d=P[t].dropna(subset=['Close'])
                if d.index.tz is not None: d.index=d.index.tz_localize(None)
                if len(d)>500 and (pz=='kripto' or (d.Close.pct_change().abs()>0.25).sum()==0): L.append((t,d,pz))
            except Exception: pass
    with mp.Pool(4) as p: X=pd.DataFrame(sum(p.map(varlik,L),[]))
    print('kurulum:',len(X)); X['hy']=X.gun.str[:4]+np.where(X.gun.str[5:7]<'07','a','b')
    for pz,x in X.groupby('pz'):
        for w in ('haftalik','aylik'):
            c=w+'_d'
            print(f'\n{pz} {w} (DEVAM açık; R ve % getiri):')
            for ad,key in (('eski puan',lambda y:(-y.skor,-y.rr)),('hacim sırası',lambda y:(-y.hk,-y.rr)),('ters hacim',lambda y:(y.hk,-y.rr))):
                for N in (3,5):
                    S=x.assign(k1=-x.skor if ad=='eski puan' else (-x.hk if ad=='hacim sırası' else x.hk)).sort_values(['gun','k1','rr'],ascending=[True,True,False]).groupby('gun').head(N).dropna(subset=[c])
                    hy=S.groupby('hy')[c].mean()
                    print(f"   {ad:13s} ilk {N}: n {len(S):5d} · ort {S[c].mean():+.3f}R · %{(S[c]*S.stopp*100).mean():+.2f} · 2017-21 {S[S.yil<=2021][c].mean():+.3f} · 2022-26 {S[S.yil>2021][c].mean():+.3f}")
            a=x.dropna(subset=[c]); print(f"   {'hepsi (sırasız)':13s}       : n {len(a):5d} · ort {a[c].mean():+.3f}R · %{(a[c]*a.stopp*100).mean():+.2f} · 2017-21 {a[a.yil<=2021][c].mean():+.3f} · 2022-26 {a[a.yil>2021][c].mean():+.3f}")
            # puan ve hacimin yarıyıl bazında sıralama gücü: üst yarı − alt yarı
            for kol in ('skor','hk'):
                f=a.groupby('hy').apply(lambda y:y[y[kol]>=y[kol].median()][c].mean()-y[y[kol]<y[kol].median()][c].mean()); print(f"   {kol} üst-alt yarı farkı: ort {f.mean():+.3f}R · artı yarıyıl {(f>0).sum()}/{len(f)}")
            d_,k_=x[w+'_d'],x[w+'_k']; m=d_.notna()&k_.notna()
            print(f"   DEVAM açık {d_[m].mean():+.3f}R ↔ kapalı {k_[m].mean():+.3f}R · 2017-21 {d_[m&(x.yil<=2021)].mean():+.3f}/{k_[m&(x.yil<=2021)].mean():+.3f} · 2022-26 {d_[m&(x.yil>2021)].mean():+.3f}/{k_[m&(x.yil>2021)].mean():+.3f} · yarıyıl artı {(x[m].groupby('hy')[w+'_d'].mean()>x[m].groupby('hy')[w+'_k'].mean()).sum()}/{x[m].hy.nunique()}")
