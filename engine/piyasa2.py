"""Diğer piyasalar için analiz paketi: python piyasa2.py <bist|kripto> <docs/data> <CUT> [dakika]
ABD için kurulu hat ile aynı çıktıyı üretir (uygulama aynı ekranlarla okur), <docs/data>/<piyasa>/ altına yazar:
  summary.json (satırlar, işlem pencereleri, takip, rejim) · all.json (seçici) · t/<T>.json (detay) · mtf/<T>.json (15dk…aylık mumlar + analiz) · tf/<pencere>_<T>.json
Kullanılanlar: aynı teknik analiz (wl_analyze + el kitabı + formasyonlar + zaman dilimi analizi), aynı kurulum motoru (trade_engine), aynı takip defteri.
Kriptoda olmayanlar: temel analiz, haber (istenmiyor), uzun vade listesi. BIST'te haber = KAP bildirimleri + Google Haberler.
Not: işlem puanı kurulum motorunun ham puanıdır; ABD hisselerinde sınanıp ayarlanan beklenti puanı bu piyasalarda sınanmadı."""
import sys, os, json, time, math, warnings, datetime as dt
warnings.filterwarnings('ignore')
PZ=sys.argv[1]; KOK=sys.argv[2] if len(sys.argv)>2 else '../docs/data'
CUT=sys.argv[3] if len(sys.argv)>3 else (dt.datetime.utcnow()+dt.timedelta(hours=3)).strftime('%Y-%m-%d')
DK=float(sys.argv[4]) if len(sys.argv)>4 else float(os.environ.get('PZ_DK','8'))
OUT=os.path.join(os.path.abspath(KOK),PZ); T0=time.time(); SON=T0+60*DK
HERE=os.path.dirname(os.path.abspath(__file__))
os.environ['TAKIP_DOSYA']=os.path.join(HERE,f'takip_{PZ}.json')
os.environ.setdefault('TAKIP_KURAL','tek')      # tek takip kuralı (ABD ile aynı): BIST/kripto sınaması arastirma/bk_takip_sinama.py, 14 Ara 2026 — bozulma çıkışı kalktı
os.environ['SAATLIK_DOSYA']=os.path.join(HERE,f'saatlik_{PZ}.json')      # ABD'nin seans içi saatlik AL kayıtları (saatlik.json) BIST/kripto defterine karışmasın; bu pazarlarda saatlik tarama yok
for d in ('t','mtf','tf'): os.makedirs(os.path.join(OUT,d),exist_ok=True)
sys.argv=[sys.argv[0],OUT,CUT]
import numpy as np, pandas as pd
import all_stocks as A, pazar, trade_engine as TE, tf_an, hb_ta, patterns2, takip
P=pazar.PAZAR[PZ]; EV,ADLAR=pazar.evren(PZ,HERE) if not os.environ.get('PZ_ONLY') else (dict(P['evren']),{}); ONLY=[x for x in os.environ.get('PZ_ONLY','').split(',') if x]
if ONLY: EV={t:EV.get(t,'') for t in ONLY}
EK_ENDEKS=['XU030.IS','XBANK.IS'] if PZ=='bist' else []; ENDEKSLER={P['endeks'],*EK_ENDEKS}; ENDEKS_AD={'XU100.IS':'BIST 100','XU030.IS':'BIST 30','XBANK.IS':'BIST Banka'}
A.MIN_FIYAT=P['min_fiyat']; A.MIN_HACIM=P['min_hacim']; A.MIN_BAR=P['min_bar']
if PZ=='bist': A.FC=os.path.join(HERE,'fundcache_bist')      # BIST temel verisi (bist_fund)
else: A.fund_yukle=lambda t:None

def clean(o):   # küçük fiyatlı kripto paralar için anlamlı basamak korunur
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,(np.floating,float)):
        if math.isnan(o) or math.isinf(o): return None
        x=float(o); return round(x,4) if abs(x)>=1 else float('%.6g'%x)
    if isinstance(o,(np.integer,)): return int(o)
    if isinstance(o,(np.bool_,)): return bool(o)
    if isinstance(o,(pd.Timestamp,dt.date)): return o.strftime('%Y-%m-%d')
    return o
A.clean=clean
AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}

def gunici(T,son,**kw):
    import yfinance as yf
    R={}
    for i in range(0,len(T),100):
        if time.time()>son: break
        try: x=yf.download(T[i:i+100],auto_adjust=True,group_by='ticker',progress=False,threads=True,**kw)
        except Exception: continue
        for t in T[i:i+100]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if len(d)>=60: R[t]=d
            except Exception: pass
    return R

def satir(i,x):
    sig=lambda v:float('%.5g'%v) if v<1 else round(float(v),2 if v>=100 else 4)
    return [int(i.timestamp()),sig(x[0]),sig(x[1]),sig(x[2]),sig(x[3]),int(x[4]) if x[4]==x[4] else 0]

def bars_json(df,intra):
    tf=(lambda i:int(i.timestamp())) if intra else (lambda i:i.strftime('%Y-%m-%d')); v=df.iloc[-160:]
    return dict(bars=[[tf(i),float(x.Open),float(x.High),float(x.Low),float(x.Close),float(x.Volume)] for i,x in v.iterrows()],
                ind={c:[None if pd.isna(z) else float(z) for z in v[c]] for c in ('EMA20','EMA50','RSI','MACD','SIG','HIST')},intraday=intra)

if __name__=='__main__':
    T=list(EV)
    HAC=(lambda d:float(d.Volume.iloc[-20:].mean())) if PZ=='kripto' else (lambda d:float((d.Close*d.Volume).iloc[-20:].mean()))   # Yahoo kripto hacmi zaten dolar cinsinden
    A.MIN_HACIM=0; LIKIT=1e6 if PZ=='kripto' else 1e7      # önceki eşik: kurulum ve uzun vade listeleri için korunur
    D=A.indir(T,T0+0.35*(SON-T0)); D={t:d for t,d in D.items() if HAC(d)>=P['min_hacim']}
    if PZ=='kripto':      # tokenleştirilmiş ABD hisseleri (TSLAX, NVDAON …) kripto listesine girmesin
        US={}
        for fn_,al_ in (('all.json',lambda J:[(x[0],x[2]) for x in J['list']]),('summary.json',lambda J:[(x['t'],x.get('close')) for x in J['rows']])):
            try: US.update(al_(json.load(open(os.path.join(os.path.abspath(KOK),fn_)))))      # all.json tüm piyasa taramasından sonra yazılır; bu aşamada genelde yok
            except Exception as ex: print('  ABD fiyatları okunamadı:',fn_,type(ex).__name__)
        print('  kopya eleği için ABD fiyatı:',len(US))
        ABD=pazar.abd_dizini(HERE); print('  ABD sembol dizini (kopya eleği):',len(ABD))
        kop={t for t,d in D.items() if t not in ENDEKSLER and pazar.hisse_kopyasi(t,float(d.Close.iloc[-1]),US,ADLAR.get(t,''),ABD,P['evren'])}
        if kop: print('  hisse kopyası elendi:',len(kop),sorted(kop)[:12])
        D={t:d for t,d in D.items() if t not in kop}
        try:      # takip defterinde kalmış kopyalar da silinir
            tf_=os.environ['TAKIP_DOSYA']; K=json.load(open(tf_)); n0=len(K.get('kayit',[]))
            K['kayit']=[k for k in K.get('kayit',[]) if k['t'] in D or k['t'] in EV or not pazar.hisse_kopyasi(k['t'],k.get('son') or k.get('entry'),US,'',ABD,P['evren'])]
            if len(K['kayit'])<n0: json.dump(K,open(tf_,'w'),ensure_ascii=False); print('  takipten silinen kopya:',n0-len(K['kayit']))
        except Exception: pass
    try:
        import yfinance as yf
        e=yf.download(P['endeks'],start=(pd.Timestamp(CUT)-pd.Timedelta(days=560)).strftime('%Y-%m-%d'),interval='1d',auto_adjust=True,progress=False)
        if isinstance(e.columns,pd.MultiIndex): e.columns=e.columns.get_level_values(0)
        e=e[['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
        if e.index.tz is not None: e.index=e.index.tz_localize(None)
        if len(e)>=A.MIN_BAR: D[P['endeks']]=e
        for t_ in EK_ENDEKS:      # ek göstergeler (Makro satırları): hacim / fiyat eleğine girmez, kurulum üretmez
            try:
                e2=yf.download(t_,start=(pd.Timestamp(CUT)-pd.Timedelta(days=560)).strftime('%Y-%m-%d'),interval='1d',auto_adjust=True,progress=False)
                if isinstance(e2.columns,pd.MultiIndex): e2.columns=e2.columns.get_level_values(0)
                e2=e2[['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if e2.index.tz is not None: e2.index=e2.index.tz_localize(None)
                if len(e2)>=A.MIN_BAR: D[t_]=e2
            except Exception: pass
    except Exception as ex: print('  endeks indirilemedi:',type(ex).__name__)
    if not D: print(PZ,': veri indirilemedi, atlandı'); sys.exit(0)
    en=D.get(P['endeks']); q3=0.0
    if en is not None:
        q=en[en.index<CUT]; q3=float(q.Close.iloc[-1]/q.Close.iloc[-64]-1) if len(q)>64 else 0.0
    ordr=sorted(D,key=lambda t:-HAC(D[t]))
    WU,MU={},{}
    try: WU,MU=A.indir_uzun(ordr,time.time()+min(300,0.15*(SON-time.time())))
    except Exception as ex: print('  uzun geçmiş indirilemedi:',type(ex).__name__)
    H1=gunici(ordr,time.time()+min(420,0.25*(SON-time.time())),period='60d',interval='1h')
    M15=gunici(ordr[:150],time.time()+min(90,0.10*(SON-time.time())),period='10d',interval='15m')
    nf=nt=0
    if PZ=='bist':
        try:
            import bist_fund; nf,nt=bist_fund.yenile([t for t in ordr if t not in ENDEKSLER],time.time()+min(480,0.25*(SON-time.time())),azami=int(os.environ.get('BIST_FUND_N','700')))      # bütün evren; süre sınırı korur
            bist_fund.tv_duzelt()      # hisse sayısı + dolar/avro raporlayanların TL'ye çevrilmesi (Yahoo .info Actions'ta çalışmıyor)
        except Exception as ex: print('  BIST temel veri yenilenemedi:',type(ex).__name__,ex)
    # ---- hisse / coin başına analiz (ABD 2. kademe ile aynı işlev) ----
    import multiprocessing as mp
    yap=0
    with mp.Pool(min(4,os.cpu_count() or 2)) as pool:
        it=pool.imap(A.bir,((t,D[t],q3,dict(t=t,name=pazar.ad(t),etf=False),WU.get(t),MU.get(t)) for t in ordr),chunksize=1)
        for k,t in enumerate(ordr):
            if time.time()>SON-90: pool.terminate(); print('  analiz süre sınırında durdu:',k,'/',len(ordr)); break
            try: yap+=it.next(timeout=120)[-1]
            except Exception as ex:
                if os.environ.get('TUM_HATA'): print('  hata',t,type(ex).__name__,str(ex)[:150])
    # ---- satırlar + gün içi mumlar ----
    rows=[]; RES={}
    for t in ordr:
        fn=f'{OUT}/t/{t}.json'
        if not os.path.exists(fn): continue
        try:
            j=json.load(open(fn)); r=j.get('row')
            if not r: continue
            r.update(name=ENDEKS_AD.get(t,pazar.ad(t)),sector=EV.get(t,'') or ('Endeks' if t in ENDEKSLER else (r.get('sector') or '')),src='makro' if (t in ENDEKSLER and PZ=='bist') else 'piyasa',pz=PZ); j['row']=r
            json.dump(j,open(fn,'w'),ensure_ascii=False,separators=(',',':')); rows.append(r)
            c=D[t].Close; c=c[c.index<CUT]; RES[t]=dict(cls=r.get('cls'),s50=float(c.iloc[-50:].mean()))
            mf=f'{OUT}/mtf/{t}.json'; m=json.load(open(mf)) if os.path.exists(mf) else {}
            def ek(tf,df,n):
                m[tf]=[satir(i,x) for i,x in zip(df.index[-n:],df[['Open','High','Low','Close','Volume']].values[-n:])]
                try:
                    a=tf_an.analiz(df,tf)
                    if a: m.setdefault('an',{})[tf]=clean(a)
                except Exception: pass
                try:                           # 19 Ara (erdem: "hepsine uygula"): gün içi grafikte formasyon çizimleri (sınanmamış bilgi)
                    import ts_formasyon; x=ts_formasyon.uygulama_i(t,df.dropna(subset=['Close']).iloc[-n:])
                    if x: m['ts_'+tf]=clean(x)
                except Exception: pass
            if t in M15: ek('m15',M15[t],400)
            if t in H1:
                ek('h1',H1[t],500)
                h4=H1[t].resample('4h').agg(AG).dropna(subset=['Close'])
                if len(h4)>=60: ek('h4',h4,300)
            json.dump(m,open(mf,'w'),separators=(',',':'))
        except Exception as ex:
            if os.environ.get('TUM_HATA'): print('  satır hatası',t,type(ex).__name__,ex)
    RW={r['t']:r for r in rows}
    # ---- işlem pencereleri (aynı kurulum motoru; yalnızca LONG) ----
    MIN_HEDEF={'gunluk':0.10,'haftalik':0.10,'aylik':0.10}; W={'gunluk':[],'haftalik':[],'aylik':[]}; ET={'gunluk':'1 saatlik','haftalik':'günlük','aylik':'günlük'}
    for t,r in RW.items():
        if t in ENDEKSLER and PZ=='bist': continue
        if HAC(D[t])<LIKIT: continue      # işlem önerileri yalnızca sınamanın yapıldığı likit evrenden; az işlem görenler listede ve analizde kalır
        try:
            dd=TE.ind(D[t][D[t].index<CUT]); wk=TE.ind(dd.resample('W-FRI').agg(AG).dropna())
            h1=TE.ind(H1[t]) if t in H1 else None; h4=TE.ind(H1[t].resample('4h').agg(AG).dropna(subset=['Close'])) if t in H1 else None
            if h4 is not None and len(h4)<80: h4=None
            tr_d,tr_w=TE.trend(dd),TE.trend(wk); tr_4=TE.trend(h4) if h4 is not None else 0; cand=[]
            # 15 Ara 2026, erdem: "günlük kısmı kapansın haftalık ve aylık gelsin". ABD ile aynı yapı (Motor ABD 81a3f9b): 1 saatlik (eski günlük) ve 4 saatlik kaldırıldı;
            # kısa vade = 'haftalik' anahtarı, GÜNLÜK MUM (yön haftalık), 10 iş günü, kırılım kapanışında AL (takip.HEMEN, kv kaydı); 'gunluk' boş.
            # Sınama (arastirma/bk_tf_sinama.py, son 2 yıl, takip.degerlendir): BIST 4 saatlik +0,12R / işlem başı %+0,49 → günlük mum +0,14R / %+1,88;
            # kripto 4 saatlik −0,06R → günlük mum +0,01R (ikisi de zayıf, günlük mum daha kötü değil). Açık eski takip kayıtları süreleri dolana kadar sürer.
            cand+=[('haftalik',s,dd,False) for s in TE.setup(dd,tr_w,2.0,'günlük')]
            cand+=[('aylik',s,dd,False) for s in TE.setup(dd,tr_w,2.0,'günlük')]
            for win,s,df,intra in cand:
                if s['side']!='LONG' or s.get('t1') is None or s.get('t2') is None: continue
                if win in ('aylik','haftalik') and s.get('type') in P.get('cikar',()): continue      # sınamada her yıl zarar eden kurulum türü
                if s['t2']<s['t1']: s['t1'],s['t2']=s['t2'],s['t1']
                tp=abs(s['t2']/s['entry']-1)
                if tp<MIN_HEDEF[win]: continue
                fm=(lambda i:int(i.timestamp())) if intra else (lambda i:i.strftime('%Y-%m-%d')); hb=None; p2=None
                try: hb=hb_ta.analyze(df.iloc[-160:],fm,ET[win])
                except Exception: pass
                try: p2=patterns2.analyze(df.iloc[-160:],fm)
                except Exception: pass
                if hb:
                    s['score']+=max(-5,min(5,hb['info']['score']/4))
                    if hb['info']['adx']>=25: s['why']+=f" · ADX {hb['info']['adx']:.0f} güçlü trend"
                s.update(t=t,src='piyasa',under='',sector=r.get('sector',''),name=pazar.ad(t),cls=r.get('cls'),close=float(df.Close.iloc[-1]),mtf=r.get('mtf'),risk=False,rk='',tp=float(tp),pz=PZ)
                try: s['hacim_kat']=round(float(df.Volume.iloc[-1])/float(df.VMA.iloc[-1]),2) if float(df.VMA.iloc[-1])>0 else None      # kırılım günü hacmi / 20g ort. (sıralama ölçüsü)
                except Exception: s['hacim_kat']=None
                W[win].append(s)
                bj=bars_json(df,intra)
                if hb:
                    pw=p2 or {'lines':[],'markers':[],'levels':[],'texts':[]}
                    bj['spec']=dict(lines=hb['lines']+pw['lines'],markers=sorted(hb['markers']+pw['markers'],key=lambda m:m['time']),levels=hb['levels']+pw['levels']); bj['hb']=pw['texts']+hb['texts']
                json.dump(clean(bj),open(f"{OUT}/tf/{win}_{t}.json",'w'),separators=(',',':'))
        except Exception as ex:
            if os.environ.get('TUM_HATA'): print('  kurulum hatası',t,type(ex).__name__,ex)
    # ---- kripto: BTC rejim kapısı + coin trendi (kripto_kural.py, sınama arastirma/kripto_algoritma) ----
    KTR=None
    if PZ=='kripto':
        try:
            import kripto_kural
            KTR=kripto_kural.ozet(D,CUT,P['endeks'])
            for t_,r_ in RW.items(): r_['trend50']=kripto_kural.trend(D[t_].Close[D[t_].index<CUT])
            print('  kripto rejim kapısı:','KAPALI' if KTR['rejim_kapali'] else 'açık','· riskli işaretlenen kurulum:',kripto_kural.kapi(W,KTR),'·',{k:v['durum'] for k,v in KTR['coin'].items()})
        except Exception as ex: print('  kripto kuralı uygulanamadı:',type(ex).__name__,ex)
    # ---- piyasa yönü kartı (yon2): merkez bankası faizi + trend + kur / küresel parametreler, dinamik ağırlık ----
    YON2=None
    try:
        import yon2
        ust=[float(d.Close.iloc[-1]>d.Close.iloc[-200:].mean()) for t,d in D.items() if len(d)>=200 and t not in ENDEKSLER and (PZ!='kripto' or HAC(d)>=LIKIT)]      # kriptoda genişlik yalnız likit coinlerden (çöp coinler ölçüyü bozmasın)
        YON2=yon2.kart(PZ,genislik=100*float(np.mean(ust)) if ust else None)
    except Exception as ex: print('  yön kartı hesaplanamadı:',type(ex).__name__,ex)
    # ---- swing kuralları (ABD ile aynı katman; ölçüt endeks BIST 100): kural uyumu, piyango elemesi → Riskli, pozisyon boyutu ----
    REJ={}
    if PZ=='bist':
        try:
            import swing_kural
            SK=swing_kural.olcum(D,CUT,[t for t in RW if t not in ENDEKSLER],olcut=P['endeks']); REJ=swing_kural.rejim_pazar(D,CUT,P['endeks'],P['endeks_ad'],(YON2 or {}).get('rozet'))
            for win,L in W.items():
                for s in L:
                    try:
                        s['kural']=swing_kural.degerlendir(s,SK.get(s['t']),REJ,win,None,CUT)
                        if s['kural']['piyango']: s['risk']=True; s['rk']='piyango profili: '+s['kural']['neden']
                    except Exception: pass
        except Exception as ex: print('  swing kuralları hesaplanamadı:',type(ex).__name__,ex)
    # ---- genel karar ↔ kurulum tutarlılığı (Çelişki 101, ARTMS): hissenin genel kararı ALMA (haftalık trend aşağı / swing short) ya da üç zaman diliminde düşüş (↓↓↓)
    # ise kurulum "En iyi kurulumlar"da gösterilmez, nedeniyle Riskli'ye iner. Sınama (arastirma/bist_kurulum_sinama.py, 2016–2025, 4.667 BIST günlük kurulumu):
    # bu tür kurulumlar seyrek (%0,7) ve çıkarılınca ortalama sonuç değişmiyor (%3,89 → %3,89) → kazanç kaybı yok, çelişki kalkar.
    for L in W.values():
        for s in L:
            ms=(s.get('mtf') or {}).get('score')
            if not s.get('risk') and (s.get('cls') in ('ZAYIF / BEKLE','SWING SHORT') or ms==-3):
                s['risk']=True; s['rk']='genel görünüm ALMA: '+('üç zaman diliminde düşüş (↓↓↓)' if ms==-3 else 'haftalık trend aşağı')+'; kurulum trende karşı'
    def cesitli(L,n):
        sec={}; o=[]
        for s in L:
            if sec.get(s['sector'],0)>=4 or any(x['t']==s['t'] for x in o): continue
            sec[s['sector']]=sec.get(s['sector'],0)+1; o.append(s)
            if len(o)>=n: break
        return o
    TR={}
    for win,L in W.items():
        # sıralama: kırılım günü hacmi / 20 gün ort. (ABD 138 ile aynı). Sınama (arastirma/bk_sira_sinama.py, 2017–2026, her gün ilk 3/5, işlem başı % getiri):
        # eski puanın sıralama gücü yok (BIST aylık ilk 3: %+4,69, sırasız %+5,60); hacim sırası 8 karşılaştırmanın 8'inde eski puandan önde (BIST aylık ilk 3 %+5,50, kripto aylık %+10,89 ↔ %+9,35).
        L.sort(key=lambda s:(-(s.get('hacim_kat') or 0),-s['rr']))
        TR[win]=dict(long=cesitli([s for s in L if not s.get('risk')],15),short=[],etf=[],risk=cesitli([s for s in L if s.get('risk')],12))
    if REJ:      # bilanço tarihi: yalnızca listeye giren hisseler (az sayıda istek)
        try:
            BIL=swing_kural.bilanco(sorted({s['t'] for d in TR.values() for k in ('long','risk') for s in d[k]}))
            for w_,d in TR.items():
                for k in ('long','risk'):
                    for s in d[k]:
                        if s.get('kural'):
                            rk=s.get('risk'); s['kural']=swing_kural.degerlendir(s,SK.get(s['t']),REJ,w_,BIL.get(s['t']),CUT)
        except Exception as ex: print('  bilanço tarihleri alınamadı:',type(ex).__name__)
    keep={f"{w}_{s['t']}.json" for w,d in TR.items() for k in ('long','risk') for s in d[k]}
    for fn in os.listdir(OUT+'/tf'):
        if fn not in keep: os.remove(os.path.join(OUT,'tf',fn))
    try: TAKIP=takip.guncelle(TR,D,CUT,RES)
    except Exception as ex: print('  takip yazılamadı',type(ex).__name__,ex); TAKIP={}
    # ---- haberler (yalnızca BIST): KAP bildirimleri (tüm hisseler) + Google Haberler (kod ve kısa şirket adıyla, güvenilir yayıncılarla sınırlı) ----
    NEWS=dict(market=[],stocks=[])
    if PZ=='bist' and time.time()<SON-40:
        try:
            import news as NW, urllib.parse
            from concurrent.futures import ThreadPoolExecutor
            GUV=('anadolu ajansı','aa.com','bloomberg','reuters','dünya','dunya','ekonomim','investing','foreks','borsagündem','borsagundem','bigpara','hürriyet','ntv','habertürk','haberturk','cnbc','para','midas','kap','trt','ekonomist','finans gündem','finansgundem','paratic','matriks','sözcü','milliyet','sabah')
            G=lambda q,n:[dict(x,tt=x['title']) for x in NW._rss('https://news.google.com/rss/search?q='+urllib.parse.quote(q)+'&hl=tr&gl=TR&ceid=TR:tr',n) if any(g in (x.get('src') or '').lower() for g in GUV)]
            try: NEWS['market']=sorted(G('"Borsa İstanbul" OR "BIST 100" OR TCMB',60),key=lambda x:-(x.get('ts') or 0))[:40]
            except Exception as ex: print('  piyasa haberi alınamadı:',type(ex).__name__)
            hedef=[t for t in ordr if t in RW and t not in ENDEKSLER][:int(os.environ.get('BIST_HABER_N','120'))]
            KAPB={}
            try:
                import bist_kaynak; KAPB=bist_kaynak.kap_bildirim(int(os.environ.get('KAP_GUN','7')))      # şirket açıklamaları: tek istekte tüm hisseler
            except Exception as ex: print('  KAP bildirimleri alınamadı:',type(ex).__name__)
            def sorgu(t):      # kod + kısa şirket adı (ad keşiften gelir; yoksa yalnız kod)
                try: ka=bist_kaynak.kisa_ad(ADLAR.get(t,''))
                except Exception: ka=''
                k=pazar.ad(t); return ('("%s" OR "%s") (hisse OR borsa)'%(k,ka)) if ka else '"%s" hisse'%k
            def hb1(t):
                if time.time()>SON-30: return t,[]
                try: return t,G(sorgu(t),12)[:6]
                except Exception: return t,[]
            lim=dt.datetime.utcnow().timestamp()-7*86400
            with ThreadPoolExecutor(8) as ex_: GN=dict(ex_.map(hb1,hedef))
            for t in [x for x in ordr if x in RW and x not in ENDEKSLER]:
                K_=KAPB.get(pazar.ad(t),[]); L=GN.get(t,[])
                if not K_ and not L: continue
                L=sorted(K_+L,key=lambda x:-(x.get('ts') or 0))[:8]      # KAP + haber, yeniden eskiye
                try:
                    fn=f'{OUT}/t/{t}.json'; j=json.load(open(fn)); j['news']=L; json.dump(j,open(fn,'w'),ensure_ascii=False,separators=(',',':'))
                except Exception: pass
                NEWS['stocks']+=[dict(t=t,**x) for x in (K_[:1]+GN.get(t,[])[:2]) if (x.get('ts') or 0)>lim]
            print('  BIST haber: KAP',sum(1 for t in RW if KAPB.get(pazar.ad(t))),'hisse · Google',sum(1 for v in GN.values() if v),'hisse')
            NEWS['stocks']=sorted(NEWS['stocks'],key=lambda x:-x['ts'])[:120]
        except Exception as ex: print('  haber alınamadı:',type(ex).__name__,ex)
    if PZ=='kripto' and time.time()<SON-40:      # kripto haberleri: güvenilir yayıncılar + scam süzgeci (kripto_haber.py)
        try:
            import kripto_haber as KH
            sira=[s['t'] for d in TR.values() for k in ('long','risk') for s in d[k]]+[t for t in ordr if t in RW and t not in ENDEKSLER and HAC(D[t])>=LIKIT]
            sira=list(dict.fromkeys(sira)); lim=dt.datetime.utcnow().timestamp()-7*86400
            NEWS['market'],KC=KH.topla(sira,ADLAR,pazar.ad,SON,int(os.environ.get('KRIPTO_HABER_N','40')))
            for t,L in KC.items():
                try:
                    fn=f'{OUT}/t/{t}.json'; j=json.load(open(fn)); j['news']=L; json.dump(j,open(fn,'w'),ensure_ascii=False,separators=(',',':'))
                except Exception: pass
                NEWS['stocks']+=[dict(t=t,**x) for x in L[:2] if (x.get('ts') or 0)>lim]
            NEWS['stocks']=sorted(NEWS['stocks'],key=lambda x:-x['ts'])[:120]
            print('  kripto haber: piyasa',len(NEWS['market']),'· coin',len(KC))
        except Exception as ex: print('  kripto haberi alınamadı:',type(ex).__name__,ex)
    # ---- uzun vade alım listesi (yalnızca BIST): kalite skoru, kademe şartı yok (longterm_bist.py; 17 yıllık sınama, 13 Ara 2026) ----
    LTM=dict(members=[],log=[],last_eval='')
    if PZ=='bist':
        try:
            import longterm_bist as LB
            LB.P=os.path.join(HERE,'longterm_bist.json'); Rl={}; FY={}
            for t,r in RW.items():
                if t in ENDEKSLER or r.get('close') is None or HAC(D[t])<LIKIT: continue
                c=D[t].Close; c=c[c.index<CUT]; q=r.get('pattern')
                Rl[t]=dict(price=float(r['close']),fs=r.get('fs'),s200=float(c.iloc[-200:].mean()) if len(c)>=200 else float('nan'),pats=[q] if q else [],
                           buys=[tuple(x) for x in (r.get('buys') or [])],sells=[tuple(x) for x in (r.get('sells') or [])],cls=r.get('cls'),tscore=r.get('tscore') or 0,stop=r.get('stop') or 0,pattern=q)
                try:
                    f=json.load(open(os.path.join(HERE,'fundcache_bist',t+'.json')))
                    if f.get('Y'): FY[t]=f['Y'][0]
                except Exception: pass
            LT,KAL=LB.update(Rl,FY,today=CUT,force=os.environ.get('LT_FORCE')=='1',ADLAR=ADLAR); mem=[]
            for t,m in LT['members'].items():
                r=RW.get(t)
                if not r: continue
                mem.append(dict(t=t,src='piyasa',cls=r.get('cls'),close=r['close'],added=m['added'],price_add=m['price_add'],zones=m['zones'],targets=m['targets'],stop=m['stop'],why=m['why'],fs=r.get('fs'),kal=(KAL.get(t) or (m.get('kal'),))[0],tscore=r.get('tscore'),
                                mtf=r.get('mtf'),yoy=r.get('yoy'),om=None,gm=None,pe=None,ps=None,pfcf=None,mcap=r.get('mcap'),fpe=None,pt=None,cons=None,n=None,fsrc='Yahoo'))
            mem.sort(key=lambda x:-(x['kal'] or 0)); LTM=dict(members=mem,log=LT['log'][:40],last_eval=LT['last_eval'],kural='kalite')
            print('  BIST uzun vade (kalite):',len(mem),'hisse · kalite hesaplanan',len(KAL))
        except Exception as ex: print('  uzun vade listesi yazılamadı:',type(ex).__name__,ex)
    regime=None; macro=[]
    if en is not None:
        q=en[en.index<CUT].Close; regime=dict(qqq=float(q.iloc[-1]),s50=float(q.rolling(50).mean().iloc[-1]),s200=float(q.rolling(200).mean().iloc[-1]) if len(q)>=200 else float(q.mean()))
        macro=[RW[t_] for t_ in [P['endeks']]+EK_ENDEKS if t_ in RW]
    liste=[r for r in rows if not (r['t'] in ENDEKSLER and PZ=='bist')]
    built=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ')
    BMOM=None
    if PZ=='bist':      # kullanıcının BIST raporu: aylık momentum (USD, XU100 USD 200g filtresi) + piyasa uyarıları
        try:
            import bist_kural; BMOM=bist_kural.hesapla(D,CUT,P['endeks'],haric=ENDEKSLER,ad=pazar.ad,sektor=lambda t:EV.get(t,''))
            try:
                dtj=json.load(open(os.path.join(HERE,'bist_dt.json')))
                if (pd.Timestamp(CUT)-pd.Timestamp(dtj['tarih'])).days<=6: BMOM['dt']=dtj
            except Exception: pass
            if REJ and BMOM.get('xu200') is not None:      # swing rejimi de rapordaki gibi USD bazlı endekse göre
                REJ['spy200']=BMOM['acik']; REJ['ad']=P['endeks_ad']+' (USD)'; REJ['mod']='ayi' if (not BMOM['acik'] or REJ.get('durum')=='SAT') else 'normal'; REJ['beta_aralik']={'normal':[0.5,1.2],'ayi':[0.0,0.5]}[REJ['mod']]
        except Exception as ex: print('  BIST momentum hesaplanamadı:',type(ex).__name__,ex)
    RISKL=[]
    if PZ=='bist':      # yüksek risk / yüksek getiri: hızlı büyüyen + oynak + yükselen trend. Gelir büyümesi TL ve nominal olduğu için eşik ABD'deki %25 yerine %60 (enflasyon payı).
        for r in liste:
            try:
                d=D[r['t']]; d=d[d.index<CUT]; c=d.Close; atrp=float(((d.High-d.Low).rolling(14).mean()/c).iloc[-1])*100
                if r.get('yoy') is not None and r['yoy']>=60 and atrp>=4 and len(c)>=200 and c.iloc[-1]>c.iloc[-200:].mean() and HAC(D[r['t']])>=LIKIT: r['risk']=True; RISKL.append(r)
            except Exception: pass
        RISKL=sorted(RISKL,key=lambda r:-(r.get('yoy') or 0))[:12]
    summ=dict(mkt=dict(id=PZ,ad=P['ad'],endeks=P['endeks'],endeks_ad=P['endeks_ad'],para=P['para']),takip=TAKIP,appver=None,trade_test=dict(pencere=P['test']) if P.get('test') else None,yon=None,yon2=YON2,gurus=None,claude_pf=None,news=NEWS,
              built=built,close_date=str(max(d.index[-1] for d in D.values()).date()),regime=regime,macro=macro,rows=liste,trades=TR,longterm=LTM,risk=RISKL,swing=REJ or None,bmom=BMOM,ktrend=KTR)
    json.dump(clean(summ),open(f'{OUT}/summary.json','w'),ensure_ascii=False,separators=(',',':'))
    json.dump(dict(built=built,n=len(rows),not_='',list=clean([[r['t'],r['name'],r['close'],r.get('chg1'),r.get('cls'),r.get('sector',''),2] for r in rows])),open(f'{OUT}/all.json','w'),ensure_ascii=False,separators=(',',':'))
    json.dump(sorted(RW),open(os.path.join(HERE,f'{PZ}_syms.json'),'w'))
    print(f"{P['ad']}: evren {len(T)} · eleği geçen {len(D)} · analiz {len(rows)} · gün içi {len(H1)} · temel veri {nf}/{nt} · haber {len(NEWS['stocks'])} · uzun vade {len(LTM['members'])} · yön {YON2 and YON2['rozet']} · kurulum {dict((w,len(d['long'])) for w,d in TR.items())} · {round(time.time()-T0)} sn")
