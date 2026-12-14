"""Geçici araştırma: BIST ve kriptoda takip kuralı. ESKİ: teknik bozulma çıkışı var (görünüm ZAYIF / BEKLE ya da SWING SHORT oldu, veya 50g üstünde açılıp altına indi).
YENİ (ABD'nin tek kuralı): stop tek çıkış; süre sonunda kârdaysa stop girişe, bir süre daha. İkisi de takip.degerlendir ile birebir (giriş, iptal, H1 yarım, uzatma).
Kurulumlar: motorun günlük (aylık pencere) kurulumları; haftalık pencere için aynı kurulumlar 10 iş günü süreyle (yaklaşık; 4 saatlik geçmiş veri yok)."""
import os, sys, numpy as np, pandas as pd, multiprocessing as mp, warnings
warnings.filterwarnings('ignore'); os.environ['TAKIP_KURAL']='tek'; os.environ['TAKIP_DOSYA']='/tmp/x.json'
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E)
import trade_engine as TE, wl_analyze as WA, takip as TK
from tutma import bitis as BIT
AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
OLUMSUZ=('ZAYIF / BEKLE','SWING SHORT')
def kayit(s,df,i,w):
    sg=str(df.index[i].date())
    return dict(w=w,t='x',side='LONG',entry=s['entry'],stop=s['stop'],t1=s['t1'],t2=s['t2'],sinyal=sg,acildi=sg,bitis=BIT(sg,w),ref=float(df.Close.iloc[i]),durum='bekliyor')
def kos(d0,d,i,s,w):
    """Yeni ve eski kural için R (None = giriş yok)."""
    k=kayit(s,d,i,w); son=pd.Timestamp('2100-01-01')
    yeni=dict(TK.degerlendir(dict(k),d,str(son.date())))
    # eski: her gün sonu bozulma kontrolü (takip.guncelle'deki gibi)
    s50_0=float(d.Close.iloc[i-49:i+1].mean()); ust50=float(d.Close.iloc[i])>=s50_0
    try: neg0=WA.analyze('x',d0.iloc[:i+1])['cls'] in OLUMSUZ
    except Exception: neg0=False
    TK.UZAT=True; eski=None; j=i+1; n=len(d)
    while j<n:
        cut=str((d.index[j]+pd.Timedelta(days=1)).date()); e=dict(TK.degerlendir(dict(k),d,cut))
        if e['durum'] in TK.BITTI: eski=e; break
        if str(d.index[j].date())>(e.get('bitis2') or e['bitis']): eski=e; break
        c=float(d.Close.iloc[j]); s50=float(d.Close.iloc[j-49:j+1].mean()); ned=False
        if ust50 and c<s50: ned=True
        else:
            try: ned=(WA.analyze('x',d0.iloc[:j+1])['cls'] in OLUMSUZ) and not neg0
            except Exception: pass
        if ned:
            if e.get('giris') is None: e['R']=None; e['durum']='bozuldu'
            else:
                g=e['giris']; risk=abs(k['entry']-k['stop']) or 1e-9; yon=(c-g)/risk; yar=0.5*abs(k['t1']-g)/risk if e.get('h1') else 0.0
                e['R']=round(yar+0.5*yon if e.get('h1') else yon,2); e['durum']='bozuldu'
            eski=e; break
        j+=1
    if eski is None or yeni.get('durum') not in TK.BITTI: return None
    return yeni.get('R'),eski.get('R'),eski['durum']=='bozuldu'
def varlik(a):
    t,d0,pz=a; out=[]
    try:
        d=TE.ind(d0); n=len(d); idx=d.index; hac=(d.Close*d.Volume).rolling(20).mean().values; mesgul=-1
        for i in range(260,n-60):
            if i<=mesgul or hac[i]<(1e7 if pz=='bist' else 1e6) or idx[i].year<2017: continue
            dd=d.iloc[max(0,i-400):i+1]; wk=TE.ind(d0.iloc[max(0,i-500):i+1].resample('W-FRI').agg(AG).dropna())
            for s in TE.setup(dd,TE.trend(wk),2.0,'günlük'):
                if s['side']!='LONG' or s.get('t1') is None or s.get('t2') is None: continue
                if pz=='kripto' and s['type']=='Geri çekilme': continue
                if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
                if s['t2']/s['entry']-1<0.10: continue
                for w in ('haftalik','aylik'):
                    r=kos(d0,d,i,s,w)
                    if r: out.append(dict(pz=pz,t=t,yil=idx[i].year,w=w,yeni=r[0],eski=r[1],bozuldu=r[2]))
                mesgul=i+10; break
    except Exception as ex: print('hata',t,ex)
    return out
if __name__=='__main__':
    import yfinance as yf, bist_kaynak, pazar
    L=[]
    T=list(bist_kaynak.tv_evren())[:130]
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
    with mp.Pool(4) as p: R=sum(p.map(varlik,L),[])
    D=pd.DataFrame(R); print('işlem:',len(D))
    for (pz,w),x in D.groupby(['pz','w']):
        for ad,c in (('YENİ (tek kural)','yeni'),('ESKİ (bozulma çıkışı)','eski')):
            v=x[c].dropna()
            print(f"  {pz:6s} {w:8s} {ad:22s} n={len(v):4d} ort {v.mean():+.3f}R · toplam {v.sum():+.0f}R · kazanan %{(v>0).mean()*100:3.0f} · 2017-21 {x[x.yil<=2021][c].mean():+.3f} · 2022-25 {x[x.yil>2021][c].mean():+.3f}")
        print(f"  {pz:6s} {w:8s} bozulma çıkışı olan kayıt %{x.bozuldu.mean()*100:.0f}")
