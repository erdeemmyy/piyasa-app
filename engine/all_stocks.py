"""Tüm ABD piyasası (2. kademe): izleme/tarama listesi dışındaki NASDAQ, NYSE ve AMEX hisseleri ile ETF'leri.
Her sembol için aynı teknik analiz (wl_analyze + el kitabı + formasyonlar) ve temel veri (SEC) hesaplanır;
işlem kurulumu, gün içi mum ve haber üretilmez (onlar yalnızca ana listede).

Çıktılar: docs/data/t/<T>.json (ana listeyle aynı yapı + 'row'), docs/data/mtf/<T>.json (günlük mumlar), docs/data/all.json (seçici dizini).
Süre: iş akışının zaman sınırına göre kendini sınırlar (RUN_T0 + .github/workflows/piyasa.yml içindeki timeout-minutes − 9 dk).
  Süre yetmezse işlem hacmi en yüksek hisseler önce işlenir, kalanlar o çalıştırmada dizine 'analiz yok' olarak girer.
Temel veri: SEC'ten çekilir, engine/fundcache/<T>.json içinde saklanır; her çalıştırmada sınırlı sayıda yenilenir (birkaç günde tamamlanır).
Elek: en az 210 günlük mum, fiyat >= 1 $, 20 günlük ortalama işlem hacmi >= 300 bin $ (analiz anlamsızlaşmasın diye)."""
import sys, os, re, json, time, math, types, pickle, warnings, datetime as dt
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); os.chdir(HERE)
_cap={}
tv=types.ModuleType('tvchart'); tv.render=lambda v,spec,out,*a,**k: _cap.update(v=v,spec=spec); tv.close=lambda:None; sys.modules['tvchart']=tv
import wl_chart, ts_feat, wl_status as WS, hb_ta, patterns2, tf_an
from wl_engine import ind
from wl_fund import fscore
from wl_analyze import analyze
_pp=wl_chart.pick_pats
import pat_fix
wl_chart.pick_pats=lambda r:pat_fix.secim(r,_pp)
OUT=sys.argv[1] if len(sys.argv)>1 else '../docs/data'
CUT=sys.argv[2] if len(sys.argv)>2 else (dt.datetime.utcnow()-dt.timedelta(hours=1)).strftime('%Y-%m-%d')
FC=os.path.join(HERE,'fundcache'); SYMS=os.path.join(HERE,'all_syms.json')
UA={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)'}
LONGCATS=('SWING LONG','ALIM BÖLGESİNDE','TEKNİK OLUMLU'); SHORTCAT=('SWING SHORT','ZAYIF / BEKLE')
MIN_BAR=210; MIN_FIYAT=1.0; MIN_HACIM=3e5

def bitis():
    """Bu adımın bitmesi gereken an (epoch)."""
    t0=float(os.environ.get('RUN_T0') or time.time()); lim=50
    try:
        m=re.search(r'timeout-minutes:\s*(\d+)',open(os.path.join(HERE,'..','.github','workflows','piyasa.yml')).read())
        if m: lim=int(m.group(1))
    except Exception: pass
    if os.environ.get('TUM_DK'): return time.time()+60*float(os.environ['TUM_DK'])
    return t0+60*(lim-9)

def clean(o):
    if isinstance(o,dict): return {str(k):clean(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [clean(v) for v in o]
    if isinstance(o,(np.floating,float)): return None if (math.isnan(o) or math.isinf(o)) else round(float(o),4)
    if isinstance(o,(np.integer,)): return int(o)
    if isinstance(o,(np.bool_,)): return bool(o)
    if isinstance(o,(pd.Timestamp,dt.date)): return o.strftime('%Y-%m-%d')
    return o

KOTU=re.compile(r'warrant|\bunits?\b|\brights?\b|preferred|depositary sh|\bnotes?\b|debenture|%|subordinated|trust preferred|contingent value',re.I)
def symbols():
    """[{t,name,etf}] — NASDAQ Trader sembol dizini; olmazsa önbellek; o da yoksa SEC şirket listesi."""
    out={}
    try:
        import requests
        for url,sym,etfc in (('https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt','Symbol','ETF'),('https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt','ACT Symbol','ETF')):
            r=requests.get(url,headers=UA,timeout=40); r.raise_for_status(); L=r.text.strip().split('\n'); H=L[0].strip().split('|'); ix={h:i for i,h in enumerate(H)}
            for ln in L[1:]:
                c=ln.strip().split('|')
                if len(c)<len(H) or c[0].startswith('File Creation'): continue
                if c[ix['Test Issue']]!='N': continue
                s=c[ix[sym]].strip(); nm=c[ix['Security Name']].strip()
                if not re.fullmatch(r'[A-Z]{1,5}(\.[A-Z])?',s) or KOTU.search(nm): continue
                etf=c[ix[etfc]]=='Y'
                out[s.replace('.','-')]=dict(t=s.replace('.','-'),name=re.split(r' - | Common Stock| Class [A-Z] | Ordinary Shares| American Depositary',nm)[0].strip()[:60],etf=etf)
        if len(out)>3000: json.dump(list(out.values()),open(SYMS,'w'),ensure_ascii=False,separators=(',',':'))
    except Exception as e: print('  sembol dizini indirilemedi:',type(e).__name__)
    if len(out)<3000:
        try: out={x['t']:x for x in json.load(open(SYMS))}; print('  sembol dizini önbellekten:',len(out))
        except Exception: pass
    if len(out)<3000:
        try:
            J=json.load(open(os.path.join(HERE,'cik_all.json')))
            for v in J.values():
                s=v['ticker'].upper().replace('.','-')
                if re.fullmatch(r'[A-Z]{1,5}(-[A-Z])?',s): out.setdefault(s,dict(t=s,name=v.get('title','')[:60].title(),etf=False))
            print('  sembol dizini SEC listesinden:',len(out))
        except Exception: pass
    return out

def sira():
    """SEC şirket listesindeki sıra (piyasa değerine göre) — süre kısıtlıyken büyükler önce."""
    try:
        J=json.load(open(os.path.join(HERE,'cik_all.json'))); return {v['ticker'].upper().replace('.','-'):int(k) for k,v in J.items()}
    except Exception: return {}

def indir(T,son):
    import yfinance as yf
    D={}; bas=(pd.Timestamp(CUT)-pd.Timedelta(days=560)).strftime('%Y-%m-%d')
    for i in range(0,len(T),150):
        if time.time()>son: print('  indirme süre sınırında durdu:',i,'/',len(T)); break
        try: x=yf.download(T[i:i+150],start=bas,interval='1d',auto_adjust=True,group_by='ticker',progress=False,threads=True)
        except Exception: continue
        for t in T[i:i+150]:
            try:
                d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                if d.index.tz is not None: d.index=d.index.tz_localize(None)
                if len(d)>=MIN_BAR and d.Close.iloc[-1]>=MIN_FIYAT and (d.Close*d.Volume).iloc[-20:].mean()>=MIN_HACIM: D[t]=d
            except Exception: pass
    return D

def fund_yukle(t):
    try:
        f=json.load(open(os.path.join(FC,t+'.json')))
        if f.get('yok'): return f
        f['Q']=pd.DataFrame(f.get('Q') or []); return f
    except Exception: return None
def fund_yenile(T,son,azami=1500):
    """Eksik ya da eski (son çeyrek > 100 gün) temel veriyi SEC'ten çeker; süre ve adet sınırlı."""
    import sec_fund, concurrent.futures as cf
    os.makedirs(FC,exist_ok=True); today=dt.date.today(); todo=[]
    for t in T:
        if t not in sec_fund.CIK: continue
        f=fund_yukle(t)
        if f is None: todo.append(t)
        elif f.get('yok'):
            if (today-dt.date.fromisoformat(f['tarih'])).days>30: todo.append(t)
        elif (today-dt.date.fromisoformat(f['last'])).days>100 and (today-dt.date.fromisoformat(f.get('tarih','2000-01-01'))).days>6: todo.append(t)
    todo=todo[:azami]; n=0
    def job(t):
        if time.time()>son: return t,'sure'
        time.sleep(0.12)
        try: return sec_fund.get(t)
        except Exception: return t,None
    with cf.ThreadPoolExecutor(6) as ex:
        for t,v in ex.map(job,todo):
            if v=='sure': continue
            if v and 'Q' in v and not v['Q'].empty:
                v=dict(v); v['Q']=v['Q'].to_dict('records'); v['tarih']=str(today); json.dump(clean(v),open(os.path.join(FC,t+'.json'),'w'),ensure_ascii=False,separators=(',',':')); n+=1
            else: json.dump(dict(yok=1,tarih=str(today)),open(os.path.join(FC,t+'.json'),'w'))
    return n,len(todo)

def indir_uzun(T,son):
    """Haftalık (5 yıl) ve aylık (15 yıl) mumlar: günlük veriden türetilen ~2 yıllık haftalık / aylık mum formasyon ve trend için yetmiyordu.
    Önce aylık, sonra haftalık; süre biterse kalan hisseler eskisi gibi günlükten türetilir."""
    import yfinance as yf
    W={}; M={}
    for hedef,kw in ((M,dict(period='15y',interval='1mo')),(W,dict(period='5y',interval='1wk'))):
        for i in range(0,len(T),150):
            if time.time()>son: break
            try: x=yf.download(T[i:i+150],auto_adjust=True,group_by='ticker',progress=False,threads=True,**kw)
            except Exception: continue
            for t in T[i:i+150]:
                try:
                    d=x[t][['Open','High','Low','Close','Volume']].dropna(subset=['Close'])
                    if d.index.tz is not None: d.index=d.index.tz_localize(None)
                    d=d[d.index<CUT]
                    if len(d)>=30: hedef[t]=d
                except Exception: pass
    return W,M

def bir(a):
    """Tek hisse: analiz + detay dosyası + günlük mum dosyası. Dizin satırını döner."""
    t,d,q3,meta,dw,dm=a
    try:
        r=pat_fix.duzelt(analyze(t,d,CUT,q3)); f=fund_yukle(t); f=None if (not f or f.get('yok')) else f
        r['src']='piyasa'; r['sector']=('ETF' if meta.get('etf') else ((f or {}).get('sic') or '').title()[:40]); r['under']=''
        df=ind(d); df=df[df.index<CUT]; r['ts']=ts_feat.features(df,r)
        s,fd=fscore(f,r['price']) if f else (np.nan,{}); r['fs'],r['fd']=s,fd
        tech=r['tscore']; fs=s if pd.notna(s) else tech; a_=WS.general(r,r['price'])[0]; mt=r['ts']['mtf']['score']
        if r['cls'] in SHORTCAT:
            aS=100 if a_.startswith(('SHORT','SAT')) else 60 if a_.startswith(('BEKLE','DİKKAT','ALMA')) else 40 if a_.startswith('KÂR') else 0
            opp=(0.5*min(100,r['swing']['rr']*25)+0.5*aS) if r['swing'] else aS; puan=0.45*(100-tech)+0.3*(100-fs)+0.2*opp+0.05*((3-mt)/6*100)
        else:
            aS=100 if a_.startswith(('AL','TUT')) else 60 if a_.startswith('BEKLE') else 30 if a_.startswith('DİKKAT') else 0
            opp=(0.5*min(100,r['swing']['rr']*25)+0.5*aS) if r['swing'] else aS; puan=0.45*tech+0.3*fs+0.2*opp+0.05*((mt+3)/6*100)
        q=r['pattern']
        row=dict(t=t,src='piyasa',sector=r['sector'],under='',cls=r['cls'],puan=puan,mtf=r['ts']['mtf'],tscore=tech,fs=r['fs'],close=r['price'],chg1=r['chg1'],chg5=r['chg5'],rsi=r['rsi'],wtrend=r['wtrend'],risk=False,
                 pattern=dict(name=q['name'],bull=q.get('bull'),trigger=q.get('trigger'),target=q.get('target'),stop=q.get('stop')) if q else None,
                 swing=r['swing'],buys=r['buys'],sells=r['sells'],stop=r['stop'],poc=(r['ts']['vp'] or {}).get('poc'),mcap=fd.get('mcap'),yoy=fd.get('yoy'),name=meta.get('name') or '',pt=None)
        _cap.clear(); wl_chart.chart(t,d,r,'x.png',cutoff=CUT,swing_levels=bool(r['swing'])); v=_cap['v']; spec=_cap['spec']
        CN={'Yutan boğa','Yutan ayı','Çekiç','Kayan yıldız','Sabah yıldızı','Akşam yıldızı','Doji'}
        spec['polys']=[p for p in spec.get('polys',[]) if not p.get('dashed')]; spec['markers']=[m for m in spec.get('markers',[]) if m.get('text') not in CN]
        fm=lambda i:i.strftime('%Y-%m-%d'); hb=None; p2=None
        try:
            p2=patterns2.analyze(v,fm,tam=d[d.index<=v.index[-1]])
            if p2: spec['lines']=spec.get('lines',[])+p2['lines']; spec['markers']=spec['markers']+p2['markers']; spec['levels']=spec.get('levels',[])+p2['levels']
        except Exception: pass
        try:
            hb=hb_ta.uzun(d[d.index<CUT],v,fm,'günlük')
            if hb: spec['lines']=[l for l in spec.get('lines',[]) if not (l.get('color') in (wl_chart.UPC,wl_chart.DNC) and not l.get('extend'))]+hb['lines']; spec['markers']=sorted(spec['markers']+hb['markers'],key=lambda m:m['time']); spec['levels']=spec.get('levels',[])+hb['levels']
        except Exception: pass
        bars=[[fm(i),round(float(x.Open),4),round(float(x.High),4),round(float(x.Low),4),round(float(x.Close),4),float(x.Volume)] for i,x in v.iterrows()]
        indc={c:[None if pd.isna(z) else round(float(z),4) for z in v[c]] for c in ('EMA20','SMA50','SMA200','RSI','MACD','SIG','HIST') if c in v}
        Q=(f or {}).get('Q')
        det=dict(t=t,row=row,hb=((p2 or {}).get('texts') or [])+((hb or {}).get('texts') or []),p2=p2 and p2['pats'],hbi=hb and hb['info'],news=None,an=None,sector=r['sector'],bars=bars,ind=indc,spec=spec,texts=ts_feat.texts(r['ts'],r['price']),
                 info=dict(s50=r['s50'],s200=r['s200'],d200=r['d200'],dhi=r['dhi'],atrp=r['atrp'],rs3=r['rs3'],macd_up=r.get('macd_up'),up=r['up'] and r['up']['now'],dn=r['dn'] and r['dn']['now'],pats=[dict(name=p['name'],bull=p.get('bull'),trigger=p.get('trigger'),target=p.get('target')) for p in r['pats'][:3]]),
                 fund=dict(src=(f or {}).get('src'),Y=(f or {}).get('Y') or [],Q=Q.to_dict('records') if isinstance(Q,pd.DataFrame) else [],fd=fd,ext=None,fcf_ttm=(f or {}).get('fcf_ttm')))
        try:                                   # 19 Ara (erdem: "hepsine uygula"): BIST, kripto, ABD 2. kademe ve ETF'lerde de formasyon çizimleri (sınanmamış bilgi)
            import ts_formasyon; det['ts']=ts_formasyon.uygulama(t,d[d.index<=v.index[-1]])[0]
        except Exception as e:
            if os.environ.get('TUM_HATA'): print('  formasyon hatası',t,type(e).__name__)
        json.dump(clean(det),open(f'{OUT}/t/{t}.json','w'),ensure_ascii=False,separators=(',',':'))
        sig=lambda x:float('%.5g'%x) if x<1 else round(float(x),2 if x>=100 else 4)
        m=[[int(pd.Timestamp(i.date()).timestamp()),sig(x[0]),sig(x[1]),sig(x[2]),sig(x[3]),int(x[4]) if x[4]==x[4] else 0] for i,x in zip(d.index,d[['Open','High','Low','Close','Volume']].values)]
        mo_={'d':m}; an={}
        AG={'Open':'first','High':'max','Low':'min','Close':'last','Volume':'sum'}
        def grup(per):
            g=d.groupby(d.index.to_period(per)); x=g.agg(AG); x.index=pd.DatetimeIndex(g.apply(lambda z:z.index[0]).values); return x
        for tf,df_ in (('d',d),('w',dw.iloc[-300:] if dw is not None else grup('W-FRI')),('mo',dm.iloc[-200:] if dm is not None else grup('M'))):
            if tf!='d': mo_[tf]=[[int(pd.Timestamp(i.date()).timestamp()),sig(x[0]),sig(x[1]),sig(x[2]),sig(x[3]),int(x[4]) if x[4]==x[4] else 0] for i,x in zip(df_.index,df_[['Open','High','Low','Close','Volume']].values)]
            try:
                a2=tf_an.analiz(df_,tf)
                if a2: an[tf]=clean(a2)
            except Exception: pass
            if tf!='d':                        # haftalık (ts_w) ve aylık (ts_mo) grafik çizimleri, ABD ana listedeki mtf.py ile aynı tarama
                try:
                    import ts_formasyon; x=(ts_formasyon.uygulama_h if tf=='w' else ts_formasyon.uygulama_a)(t,df_)
                    if x: mo_['ts_'+tf]=clean(x)
                except Exception as e:
                    if os.environ.get('TUM_HATA'): print('  formasyon hatası',t,tf,type(e).__name__)
        if an: mo_['an']=an
        json.dump(mo_,open(f'{OUT}/mtf/{t}.json','w'),separators=(',',':'))
        return [t,meta.get('name') or '',round(float(r['price']),2),round(float(r['chg1']),2) if r['chg1']==r['chg1'] else None,r['cls'],r['sector'],1]
    except Exception as e:
        if os.environ.get('TUM_HATA'): import traceback; traceback.print_exc()
        return [t,meta.get('name') or '',round(float(d.Close.iloc[-1]),2),None,None,'ETF' if meta.get('etf') else '',0]

if __name__=='__main__':
    t0=time.time(); son=bitis(); kalan=son-t0
    os.makedirs(OUT+'/t',exist_ok=True); os.makedirs(OUT+'/mtf',exist_ok=True)
    R=pickle.load(open('wl_res.pkl','rb')) if os.path.exists('wl_res.pkl') else {}
    idx=[[t,'',round(float(r['price']),2),round(float(r['chg1']),2) if r.get('chg1')==r.get('chg1') else None,r.get('cls'),r.get('sector',''),2] for t,r in R.items() if 'price' in r]
    def yaz(ek,not_=''):
        json.dump(dict(built=dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),n=len(idx)+len(ek),not_=not_,list=clean(idx+ek)),open(f'{OUT}/all.json','w'),ensure_ascii=False,separators=(',',':'))
    if kalan<180: yaz([],'süre yetmedi'); print('tüm piyasa: süre yok, atlandı'); sys.exit(0)
    S=symbols(); ONLY=[x for x in os.environ.get('TUM_ONLY','').split(',') if x]
    if ONLY: S={t:S.get(t,dict(t=t,name='',etf=False)) for t in ONLY}
    rk=sira(); T=sorted([t for t in S if t not in R],key=lambda t:(rk.get(t,10**6),t))
    if not T: yaz([],'sembol dizini yok'); print('tüm piyasa: sembol dizini alınamadı'); sys.exit(0)
    D=indir(T,t0+kalan*0.45)
    try: q=pd.read_pickle('wl_daily.pkl')['QQQ'].dropna(); q=q[q.index<CUT]; q3=float(q.Close.iloc[-1]/q.Close.iloc[-64]-1)
    except Exception: q3=0.0
    nf,nt=(0,0)
    try: nf,nt=fund_yenile([t for t in D if not S[t].get('etf')],min(son-150,time.time()+max(60,(son-time.time())*0.30)))
    except Exception as e: print('  temel veri yenilenemedi:',type(e).__name__,e)
    ordr=sorted(D,key=lambda t:-float((D[t].Close*D[t].Volume).iloc[-20:].mean())); ek=[]; yapilan=0
    WU,MU_={},{}
    try: WU,MU_=indir_uzun(ordr,time.time()+min(420,max(30,(son-time.time())*0.15))); print(f'  uzun geçmiş: aylık {len(MU_)} · haftalık {len(WU)} hisse')
    except Exception as e: print('  uzun geçmiş indirilemedi:',type(e).__name__)
    import multiprocessing as mp
    with mp.Pool(min(4,os.cpu_count() or 2)) as pool:
        it=pool.imap(bir,((t,D[t],q3,S[t],WU.get(t),MU_.get(t)) for t in ordr),chunksize=1)
        for k,t in enumerate(ordr):
            if time.time()>son-45:
                pool.terminate(); ek+=[[x,S[x].get('name') or '',round(float(D[x].Close.iloc[-1]),2),None,None,'ETF' if S[x].get('etf') else '',0] for x in ordr[k:]]; print('  analiz süre sınırında durdu:',k,'/',len(ordr)); break
            try: row=it.next(timeout=120)
            except Exception as e:
                if os.environ.get('TUM_HATA'): print('  havuz hatası',t,type(e).__name__,str(e)[:200])
                row=[t,S[t].get('name') or '',round(float(D[t].Close.iloc[-1]),2),None,None,'',0]
            ek.append(row); yapilan+=row[-1]
    yaz(ek); print(f'tüm piyasa: dizin {len(S)} sembol · indirilen/eleği geçen {len(D)} · analiz edilen {yapilan} · temel veri yenilenen {nf}/{nt} · {round(time.time()-t0)} sn')
