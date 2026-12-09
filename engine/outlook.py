"""Piyasa görünümü: korku/açgözlülük göstergesi, VIX, faizler, FOMC takvimi ve geçmiş benzer dönemlere dayalı öngörü.

Algoritma (her çalışmada baştan hesaplanır, önbellek: outlook.json):
 1) Göstergeler: S&P 500, VIX, 3 ay/5/10/30 yıl faiz, dolar endeksi, yüksek getirili tahvil/devlet tahvili oranı.
 2) Korku–açgözlülük (0–100): 5 bileşenin 1 yıllık yüzdelik sırası (momentum, 52 hafta konumu, VIX, güvenli liman, kredi).
 3) Benzer dönemler: bugünkü 8 özelliğe en yakın geçmiş günler (1990'dan beri) -> sonraki 1/3/6/12 ayın dağılımı.
 4) Geriye dönük test: her ay sonunda yalnızca o güne kadarki veriyle aynı hesap yapılır, gerçekleşenle kıyaslanır.
 5) Bugünün şartları: Fed yönü (3 aylık faizdeki değişimden), faiz şoku, FOMC'ye kalan gün -> kısa vade notu.
Hiçbiri kesin tahmin değildir; geçmiş istatistiktir."""
import os, json, sys, datetime as dt, warnings, logging
import numpy as np, pandas as pd
warnings.filterwarnings('ignore'); logging.getLogger('yfinance').setLevel(logging.CRITICAL)
HERE=os.path.dirname(os.path.abspath(__file__)); CACHE=os.path.join(HERE,'outlook.json')
TICK={'spx':'^GSPC','vix':'^VIX','y10':'^TNX','y3m':'^IRX','y5':'^FVX','y30':'^TYX','dxy':'DX-Y.NYB','hyg':'HYG','ief':'IEF','ndx':'^NDX'}
HZ={'1a':21,'3a':63,'6a':126,'12a':252}

# FOMC karar günleri (toplantının 2. günü, karar 14:00 ET). Kaynak: federalreserve.gov, 12 Kas 2026 duyurusu.
FOMC=['2026-12-09','2027-01-27','2027-03-17','2027-04-28','2027-06-09','2027-07-28','2027-09-15','2027-11-17','2028-01-26']
FOMC_SEP={'2026-12-09','2027-03-17','2027-06-09','2027-09-15'}   # ekonomik projeksiyon + nokta grafiği olan toplantılar
# Elle derlenen, tarihli bilgi notları (algoritmanın sayısal çıktısına bağlam). 'until' geçince gösterilmez.
INFO=dict(asof='2026-12-09',until='2027-01-28',items=[
 dict(t='Fed sıkılaşma döngüsünde',d='9 Aralık toplantısı öncesinde politika faizi %3,75–4,00 idi; piyasa 25 baz puanlık artışı (üç toplantıda ikinci) tamamen fiyatlamıştı. Başkan Kevin Warsh. Nokta grafiğinin 2027 için iki artış daha göstermesi bekleniyordu.',u='https://kpmg.com/us/en/articles/2026/december-2026-fed-primer.html',s='KPMG, 7 Ara 2026'),
 dict(t='Enflasyon ve istihdam',d='Kasım TÜFE beklentisi yıllık %3,7 (çekirdek %2,9); kasım istihdamı −6 bin, işsizlik %4,0. 11 Aralık ABD bütçe (hükümetin kapanması) son tarihi.',u='https://pro.thestreet.com/market-commentary/the-week-ahead-the-bounce-and-the-chop-came-on-schedule-now-the-fed-broadcom-and-cpi-get-their-say',s='TheStreet, 6 Ara 2026'),
 dict(t='Kasım satışı ve toparlanma',d='S&P 500 6 Ekim zirvesinden (7.819) 20 Kasım dibine (6.910) %11,6 düştü; VIX 20 Kasım’da 35,9’a çıkıp 1 Aralık’ta 19,3’e indi. Kasım, 2008’den beri en kötü kasım oldu.',u='https://247wallst.com/investing/2026/12/02/fear-is-draining-out-of-the-stock-market-at-a-pace-rarely-seen-in-36-years/',s='24/7 Wall St., 2 Ara 2026'),
 dict(t='Kurum görüşü: Yardeni',d='S&P 500 için 2026 sonu 7.500, 2027 sonu 8.500–9.000. Riskler: yapay zekâ harcaması kaygısı, Fed artışları, bütçe krizi, Orta Doğu.',u='https://www.foreks.com/haber/detay/6b155b295623134edb2d7255/PICNEWS/tr/yardeni-den-wall-street-tahmini-yil-sonu-rallisi-sinirli-kalacak-2027-de-yeni-zirveler-gorulecek-06-12-26/',s='Foreks, 6 Ara 2026'),
])
VOICES=['Bora Özkent','Cuma Çevik','Kaya Finance','Market Maestro','TrendSpider']

def fetch():
    import yfinance as yf
    x=yf.download(list(TICK.values()),period='max',interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
    D=pd.DataFrame({k:x[v]['Close'] for k,v in TICK.items()})
    D.index=pd.to_datetime(D.index).tz_localize(None)
    D=D[D.spx.notna()]
    return D.ffill(limit=5)

def _pr(s,w=252):   # son w gün içindeki yüzdelik sıra (0–100)
    return s.rolling(w,min_periods=w//2).rank(pct=True)*100

def features(D):
    s=D.spx; F=pd.DataFrame(index=D.index)
    F['d200']=s/s.rolling(200).mean()-1
    F['d50']=s/s.rolling(50).mean()-1
    F['r1']=s.pct_change(21); F['r3']=s.pct_change(63); F['r12']=s.pct_change(252)
    F['dd']=s/s.rolling(252,min_periods=120).max()-1
    F['vix']=np.log(D.vix)
    F['vixch']=D.vix/D.vix.rolling(21).mean()-1
    F['y10ch']=D.y10-D.y10.shift(63)
    F['curve']=D.y10-D.y3m
    F['y3mch']=D.y3m-D.y3m.shift(126)
    return F

def feargreed(D):
    """CNN göstergesine benzer, kendi verimizle: 5 bileşenin 1 yıllık yüzdelik sırasının ortalaması."""
    s=D.spx; C=pd.DataFrame(index=D.index)
    C['mom']=_pr(s/s.rolling(125).mean()-1)
    lo=s.rolling(252,min_periods=120).min(); hi=s.rolling(252,min_periods=120).max()
    C['pos']=(s-lo)/(hi-lo)*100
    C['vol']=100-_pr(D.vix/D.vix.rolling(50).mean()-1)
    bond=-(D.y10-D.y10.shift(20))*8/100          # 10 yıllık tahvilin yaklaşık 20 günlük getirisi (süre≈8)
    C['safe']=_pr(s.pct_change(20)-bond)
    C['junk']=_pr((D.hyg/D.ief).pct_change(20))
    return C.mean(axis=1,skipna=True).where(C[['mom','pos','vol','safe']].notna().all(axis=1)), C

FCOLS=['d200','d50','r1','r3','r12','dd','vix','vixch','y10ch','curve']
def _fwd(s):
    return pd.DataFrame({k:s.shift(-n)/s-1 for k,n in HZ.items()})

def analog(F,FW,when,k=80,gap=10):
    """when gününe en yakın k geçmiş gün (yalnızca sonucu when'den önce belli olanlar). Aynı döneme yığılmayı azaltmak için gap gün arayla."""
    X=F[FCOLS].dropna();
    if when not in X.index: return None
    hist=X[X.index<when]; hist=hist.iloc[:-63] if len(hist)>63 else hist
    if len(hist)<1500: return None
    mu,sd=hist.mean(),hist.std()
    z=(hist-mu)/sd; z0=(X.loc[when]-mu)/sd
    dist=np.sqrt(((z-z0)**2).sum(axis=1)).sort_values()
    pos={d:i for i,d in enumerate(F.index)}; taken=[]; tp=[]
    for d in dist.index:
        p=pos[d]
        if all(abs(p-q)>=gap for q in tp):
            taken.append(d); tp.append(p)
            if len(taken)>=k: break
    out={}; wp=pos[when]
    for h,n in HZ.items():
        ok=[d for d in taken if pos[d]+n<=wp]          # ileri getirisi when günü itibarıyla gerçekleşmiş olanlar
        v=FW.loc[ok,h].dropna()
        if len(v)<25: out[h]=None; continue
        out[h]=dict(n=int(len(v)),med=float(v.median()),avg=float(v.mean()),pos=float((v>0).mean()),p10=float(v.quantile(.1)),p90=float(v.quantile(.9)))
    return dict(h=out,dates=[str(d.date()) for d in taken[:6]],dist=float(dist.loc[taken].mean()))

def backtest(F,FW,start='1998-01-01',k=80):
    """Yürüyen test: her ay sonunda o güne kadarki veriyle benzer dönem hesabı -> gerçekleşenle kıyas."""
    X=F[FCOLS].dropna(); me=X.groupby([X.index.year,X.index.month]).tail(1).index
    rows=[]
    for d in me:
        if d<pd.Timestamp(start): continue
        a=analog(F,FW,d,k)
        if not a: continue
        r=dict(d=d)
        for h in HZ:
            if a['h'][h] is None or pd.isna(FW.at[d,h]): continue
            r['p_'+h]=a['h'][h]['pos']; r['m_'+h]=a['h'][h]['med']; r['a_'+h]=FW.at[d,h]
        rows.append(r)
    B=pd.DataFrame(rows).set_index('d'); res={}
    for h in HZ:
        b=B[['p_'+h,'m_'+h,'a_'+h]].dropna()
        if len(b)<60: continue
        base=float((FW[h].dropna()>0).mean())
        hi=b[b['p_'+h]>=b['p_'+h].quantile(2/3)]; lo=b[b['p_'+h]<=b['p_'+h].quantile(1/3)]
        # olasılık kalibrasyonu: model %X dediğinde gerçekte ne oldu
        res[h]=dict(n=int(len(b)),base=float((b['a_'+h]>0).mean()),
            hi_pos=float((hi['a_'+h]>0).mean()),hi_avg=float(hi['a_'+h].mean()),
            lo_pos=float((lo['a_'+h]>0).mean()),lo_avg=float(lo['a_'+h].mean()),
            corr=float(b['m_'+h].corr(b['a_'+h],method='spearman')),
            hit=float(((b['p_'+h]>=.5)==(b['a_'+h]>0)).mean()))
    return res,B

RULES=[  # (anahtar, açıklama, koşul)
 ('above200','S&P 500, 200 günlük ortalamasının üstünde',lambda F:F.d200>0),
 ('below200','S&P 500, 200 günlük ortalamasının altında',lambda F:F.d200<0),
 ('dd5','Zirveden %5–10 geri çekilme',lambda F:(F['dd']<-.05)&(F['dd']>=-.10)),
 ('dd10','Zirveden %10’dan fazla düşüş',lambda F:F['dd']<-.10),
 ('vix30','VIX 30’un üstünde (panik)',lambda F:F.vixl>30),
 ('vixfade','VIX son bir ayda 30’u gördü, şimdi 24’ün altında (panik sönüyor)',lambda F:(F.vixpk>30)&(F.vixl<24)),
 ('vixlow','VIX 14’ün altında (aşırı rahatlık)',lambda F:F.vixl<14),
 ('fear','Korku–açgözlülük 25’in altında (aşırı korku)',lambda F:F.fg<25),
 ('greed','Korku–açgözlülük 75’in üstünde (aşırı açgözlülük)',lambda F:F.fg>75),
 ('hike','Fed faiz artırıyor (3 aylık faiz 3 ayda +0,15 puandan fazla)',lambda F:F.y3mch3>.15),
 ('cut','Fed faiz indiriyor (3 aylık faiz 3 ayda −0,15 puandan fazla)',lambda F:F.y3mch3<-.15),
 ('yup','10 yıllık faiz 3 ayda 0,5 puandan fazla yükseldi',lambda F:F.y10ch>.5),
 ('ydown','10 yıllık faiz 3 ayda 0,5 puandan fazla geriledi',lambda F:F.y10ch<-.5),
 ('inv','Getiri eğrisi ters (10 yıl < 3 ay)',lambda F:F.curve<0),
]
SPLIT='2009-01-01'
def rule_frame(D,F,FG):
    G=F.copy(); G['fg']=FG; G['vixl']=D.vix; G['vixpk']=D.vix.rolling(21).max(); G['y3mch3']=D.y3m-D.y3m.shift(63)
    M=pd.DataFrame({k:f(G).fillna(False) for k,_,f in RULES}); 
    return M[M.index>='1990-06-01']

def rule_stats(M,FW,upto=None):
    """Her kural için: koşul geçerliyken sonraki getiriler ile tüm günlerin farkı; iki alt dönemde ayrı ayrı. upto verilirse yalnızca o güne kadar sonucu belli olan günler."""
    out={}; pos=np.arange(len(FW)); 
    for h,n in HZ.items():
        fw=FW[h].reindex(M.index)
        if upto is not None: fw=fw[(M.index<=upto)]; fw=fw.iloc[:-n] if len(fw)>n else fw.iloc[:0]
        fw=fw.dropna(); m=M.reindex(fw.index)
        e=fw.index<SPLIT; 
        for k in M.columns:
            a=fw[m[k]]; 
            if len(a)<60: continue
            d=out.setdefault(k,{})
            x=dict(n=int(len(a)),avg=float(a.mean()),base=float(fw.mean()),pos=float((a>0).mean()),bpos=float((fw>0).mean()))
            a1,a2=fw[m[k]&e],fw[m[k]&~e]
            if len(a1)>=40 and len(a2)>=40:
                x['e1']=float(a1.mean()-fw[e].mean()); x['e2']=float(a2.mean()-fw[~e].mean()); x['stable']=bool(x['e1']*x['e2']>0)
            else: x['stable']=False
            d[h]=x
    return out

def composite(active,st,h='3a'):
    """Geçerli kurallardan, iki alt dönemde de aynı yönde çalışanların ortalama getiri farklarının toplamı (puan = yüzde puan)."""
    sc=0.0
    for k in active:
        x=st.get(k,{}).get(h)
        if x and x.get('stable'): sc+=x['avg']-x['base']
    return sc

def rule_backtest(M,FW,start='2000-01-01'):
    """Yürüyen test: her ay sonunda kural istatistikleri yalnızca o güne kadarki veriyle hesaplanır, bileşik puan sonraki gerçekleşen getiriyle kıyaslanır."""
    me=M.groupby([M.index.year,M.index.month]).tail(1).index; rows=[]
    for d in me:
        if d<pd.Timestamp(start): continue
        st=rule_stats(M,FW,upto=d); act=[k for k in M.columns if M.at[d,k]]
        r=dict(d=d)
        for h in HZ:
            r['s_'+h]=composite(act,st,h); r['a_'+h]=FW.at[d,h]
        rows.append(r)
    B=pd.DataFrame(rows).set_index('d'); res={}
    for h in HZ:
        b=B[['s_'+h,'a_'+h]].dropna()
        if len(b)<60: continue
        up,dn,mid=b[b['s_'+h]>0.005],b[b['s_'+h]<-0.005],b[b['s_'+h].abs()<=0.005]
        f=lambda x:dict(n=int(len(x)),avg=float(x['a_'+h].mean()),pos=float((x['a_'+h]>0).mean())) if len(x)>=12 else None
        res[h]=dict(n=int(len(b)),frm=str(b.index[0].date())[:4],all=f(b),up=f(up),mid=f(mid),dn=f(dn),corr=float(b['s_'+h].corr(b['a_'+h],method='spearman')))
    return res,B

def fg_stats(FG,FW):
    """Korku–açgözlülük bölgelerine göre geçmişte sonraki getiriler (1991'den beri, tüm günler)."""
    z=pd.cut(FG,[-1,25,45,55,75,101],labels=['asiri_korku','korku','notr','acgozluluk','asiri_acgozluluk'])
    out={}
    for lab in z.cat.categories:
        m=z==lab; out[lab]={}
        for h in ('1a','3a','12a'):
            v=FW.loc[m,h].dropna()
            if len(v)>50: out[lab][h]=dict(avg=float(v.mean()),pos=float((v>0).mean()),n=int(len(v)))
    return out

def _cnn():
    """CNN Fear & Greed (ulaşılabilirse). Ulaşılamazsa None; uygulama kendi göstergemizi kullanır."""
    try:
        import requests
        r=requests.get('https://production.dataviz.cnn.io/index/fearandgreed/graphdata',timeout=15,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36','Accept':'application/json','Referer':'https://edition.cnn.com/'})
        j=r.json()['fear_and_greed']
        return dict(v=round(float(j['score']),1),w=round(float(j['previous_1_week']),1),m=round(float(j['previous_1_month']),1),y=round(float(j['previous_1_year']),1))
    except Exception: return None

def _voices(today):
    """İsteğe bağlı: takip edilen yorumcuların son 10 gündeki haber başlıkları (Google Haberler). Bulunamazsa boş."""
    out=[]
    try:
        import news, urllib.parse as up
        for v in VOICES:
            try:
                L=news._rss('https://news.google.com/rss/search?q='+up.quote('"%s"'%v)+'&hl=tr&gl=TR&ceid=TR:tr',4)
            except Exception: L=[]
            for n in L:
                try: age=(pd.Timestamp(today)-pd.Timestamp(n.get('ts'),unit='s')).days
                except Exception: age=99
                if age<=10: out.append(dict(who=v,title=n.get('title',''),url=n.get('url'),src=n.get('src',''),ts=n.get('ts'))); break
    except Exception: pass
    return out

def _zone(v):
    return 'Aşırı korku' if v<25 else 'Korku' if v<45 else 'Nötr' if v<=55 else 'Açgözlülük' if v<75 else 'Aşırı açgözlülük'

def build(today=None,D=None,quick=False):
    D=fetch() if D is None else D
    today=pd.Timestamp(today or dt.date.today())
    D=D[D.index<=today]
    F=features(D); FW=_fwd(D.spx); FG,C=feargreed(D)
    last=D.index[-1]; L=D.iloc[-1]; P=D.iloc[-2]
    def chg(c,n):
        v=D[c].dropna(); return float(v.iloc[-1]-v.iloc[-1-n]) if len(v)>n else None
    def pct(c,n):
        v=D[c].dropna(); return float(v.iloc[-1]/v.iloc[-1-n]-1) if len(v)>n else None
    s=D.spx
    par=dict(
        spx=dict(v=float(L.spx),d1=pct('spx',1),m1=pct('spx',21),d200=float(F.d200.iloc[-1]),d50=float(F.d50.iloc[-1]),dd=float(F.dd.iloc[-1]),hi=float(s.rolling(252).max().iloc[-1])),
        ndx=dict(v=float(L.ndx),d1=pct('ndx',1),m1=pct('ndx',21)),
        vix=dict(v=float(L.vix),d1=chg('vix',1),avg1y=float(D.vix.iloc[-252:].mean()),pr=float(_pr(D.vix).iloc[-1]),hi1m=float(D.vix.iloc[-21:].max())),
        y3m=dict(v=float(L.y3m),m3=chg('y3m',63)),y5=dict(v=float(L.y5),m3=chg('y5',63)),
        y10=dict(v=float(L.y10),m1=chg('y10',21),m3=chg('y10',63)),y30=dict(v=float(L.y30),m3=chg('y30',63)),
        curve=float(L.y10-L.y3m),dxy=dict(v=float(L.dxy),m1=pct('dxy',21)))
    fg=dict(v=round(float(FG.iloc[-1]),1),zone=_zone(float(FG.iloc[-1])),w=round(float(FG.iloc[-6]),1),m=round(float(FG.iloc[-22]),1),
        lo1m=round(float(FG.iloc[-22:].min()),1),comp={k:(None if pd.isna(C[k].iloc[-1]) else round(float(C[k].iloc[-1]))) for k in C.columns},
        hist=[round(float(x),1) for x in FG.iloc[-130:].iloc[::2]],cnn=None if quick else _cnn())
    an=analog(F,FW,last)
    # geri test pahalı: haftada bir yenile
    old={}
    try: old=json.load(open(CACHE))
    except Exception: pass
    M=rule_frame(D,F,FG); st=rule_stats(M,FW)
    bt=old.get('bt'); rbt=old.get('rbt')
    if not bt or not rbt or old.get('bt_date','')<str((today-pd.Timedelta(days=7)).date()):
        bt,_=backtest(F,FW); rbt,_=rule_backtest(M,FW); old['bt_date']=str(today.date())
    fgs=fg_stats(FG,FW)
    # --- bugünün şartları
    fed_dir='artırım' if par['y3m']['m3'] is not None and par['y3m']['m3']>0.15 else 'indirim' if par['y3m']['m3'] is not None and par['y3m']['m3']<-0.15 else 'bekleme'
    nxt=[d for d in FOMC if pd.Timestamp(d)>=today.normalize()]
    cal=[dict(d=d,days=int((pd.Timestamp(d)-today.normalize()).days),sep=d in FOMC_SEP) for d in nxt[:4]]
    # --- algoritma: bugün geçerli kurallar + geçmiş karşılıkları; puan = iki alt dönemde de tutarlı kuralların getiri farkı toplamı
    act=[k for k in M.columns if M.iloc[-1][k]]; name={k:n for k,n,_ in RULES}
    rules=[dict(k=k,t=name[k],h={h:dict(ex=round(x['avg']-x['base'],4),pos=round(x['pos'],3),bpos=round(x['bpos'],3),n=x['n'],stable=x['stable'],e1=x.get('e1'),e2=x.get('e2')) for h,x in st.get(k,{}).items()}) for k in act]
    comp={h:round(composite(act,st,h),4) for h in HZ}
    base={h:dict(avg=float(FW[h].reindex(M.index).mean()),pos=float((FW[h].reindex(M.index).dropna()>0).mean())) for h in HZ}
    def bucket(v): return 'up' if v>0.005 else 'dn' if v<-0.005 else 'mid'
    sig={h:bucket(comp[h]) for h in HZ}
    sc=comp['3a']
    lab={'up':'Olumlu eğilim','mid':'Nötr','dn':'Zayıf'}[sig['3a']]
    days=cal[0]['days'] if cal else None
    note=[]
    if days is not None and days<=7: note.append('Fed kararına %d gün var; karar öncesi ve sonrası 1–2 gün oynaklık artar.'%days if days>0 else 'Bugün Fed karar günü (TSİ 22:00); karar sonrası sert hareket olabilir.')
    info=INFO if str(today.date())<=INFO['until'] else None
    out=dict(asof=str(last.date()),built=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),par=par,fg=fg,fgs=fgs,analog=an,bt=bt,bt_date=old.get('bt_date'),
        fed=dict(dir=fed_dir,cal=cal),score=sc,label=lab,rules=rules,comp=comp,sig=sig,base=base,rbt=rbt,note=note,info=info,voices=[] if quick else _voices(today))
    json.dump(out,open(CACHE,'w'),ensure_ascii=False,default=lambda x:None)
    return out

def export():
    try: return json.load(open(CACHE))
    except Exception: return None

if __name__=='__main__':
    o=build(sys.argv[1] if len(sys.argv)>1 else None)
    print('görünüm:',o['label'],round(o['score']*100,1),'· korku/açgözlülük',o['fg']['v'],'· VIX',round(o['par']['vix']['v'],1))
