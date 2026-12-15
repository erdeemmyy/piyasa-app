"""Analist ve fon favorileri (kol/analist).

İki adım:
  python analist.py cek            Yahoo'dan analist verisini çeker, engine/analist.json önbelleğine yazar (ağır taramalardan önce).
  python analist.py yaz ../docs/data   Önbellek + teknik analiz + 13F (funds.json) + takip -> docs/data/analist.json (ABD)
                                       ve docs/data/bist/analist.json (BIST). Tüm piyasa taramasından SONRA çalışır.

Kaynaklar (ücretsiz):
  ABD  : Yahoo (tavsiye dağılımı, ortalama hedef, kurum kurum not/hedef değişiklikleri) + SEC 13F (funds.py, 10 büyük fon, çeyreklik, ~45 gün gecikmeli).
  BIST : Yahoo (tavsiye dağılımı ve ortalama hedef). Kurum adıyla hedef değişikliği Yahoo'da BIST için YOK; bu yüzden
         "güncellenen hedef" BIST'te ortalama hedefin günden güne değişimidir (kurum: 'Analist ortalaması').
         BIST fon (TEFAS/KAP) pozisyonları erişilebilir ücretsiz bir kaynaktan gelmiyor; fon bölümü BIST'te yok, uydurulmaz.
Bilgi amaçlıdır: analist/fon favorisi bir al sinyali değildir (sınanmamış kural tavsiye olmaz).
"""
import os, sys, re, json, time, datetime as dt, concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FN='analist_cache.json'                 # önbellek (depoya kaydedilir)
NOW=time.time(); BUGUN=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d')
QS='https://query2.finance.yahoo.com/v10/finance/quoteSummary/'
QT='https://query1.finance.yahoo.com/v7/finance/quote'
BUTCE=int(os.environ.get('ANALIST_BUTCE','1800'))   # çalışma başına en çok quoteSummary isteği
SURE_SN=float(os.environ.get('ANALIST_SN','300'))   # çekme adımının üst süresi
ABD_MCAP=5e9                                         # ABD aday evreni: piyasa değeri >= 5 milyar $
MIN_N={'abd':10,'bist':5}                            # favori listesine girmek için en az analist sayısı
GUN_HEDEF=14                                         # bildirimlerde gösterilen hedef değişikliği penceresi (gün)

def _yf():
    from yfinance.data import YfData
    return YfData()

def _sf(x):
    try:
        x=float(x); return x if x==x else None
    except Exception: return None

# ---------------- çekme ----------------
def toplu_quote(Y, syms):
    """v7 quote: 150'lik gruplarla piyasa değeri + ortalama analist notu (ucuz ön eleme)."""
    out={}
    for i in range(0,len(syms),150):
        g=syms[i:i+150]
        for dene in range(3):
            try:
                j=Y.get(QT,params={'symbols':','.join(g)}).json()
                for q in (j.get('quoteResponse') or {}).get('result') or []:
                    r=q.get('averageAnalystRating'); m=re.match(r'\s*([\d.]+)',r or '')
                    out[q['symbol']]=dict(mcap=_sf(q.get('marketCap')),rt=float(m.group(1)) if m else None,qt=q.get('quoteType'),ad=q.get('shortName') or q.get('longName') or '')
                break
            except Exception: time.sleep(2+3*dene)
        time.sleep(0.25)
    return out

def ozet(Y, t, ud=True):
    mods='financialData,recommendationTrend'+(',upgradeDowngradeHistory' if ud else '')
    for dene in range(3):
        try:
            j=Y.get_raw_json(QS+t,params={'modules':mods,'formatted':'false'})
            res=((j or {}).get('quoteSummary') or {}).get('result')
            if not res: return {}
            q=res[0]; fd=q.get('financialData') or {}; tr=(q.get('recommendationTrend') or {}).get('trend') or []
            o=dict(ts=int(NOW),px=_sf(fd.get('currentPrice')),tm=_sf(fd.get('targetMeanPrice')),th=_sf(fd.get('targetHighPrice')),tl=_sf(fd.get('targetLowPrice')),
                   rm=_sf(fd.get('recommendationMean')),no=fd.get('numberOfAnalystOpinions'))
            def say(p):
                x=next((z for z in tr if z.get('period')==p),None)
                return None if x is None else [int(x.get(k) or 0) for k in ('strongBuy','buy','hold','sell','strongSell')]
            o['r0']=say('0m'); o['r1']=say('-1m'); o['r3']=say('-3m')
            if ud:
                H=(q.get('upgradeDowngradeHistory') or {}).get('history') or []
                sinir=NOW-45*86400; L=[]
                for h in H:
                    e=h.get('epochGradeDate') or 0
                    if e<sinir: continue
                    L.append(dict(d=time.strftime('%Y-%m-%d',time.gmtime(e)),f=h.get('firm',''),to=h.get('toGrade',''),fr=h.get('fromGrade',''),a=h.get('action',''),
                                  pt=_sf(h.get('currentPriceTarget')) or None,ppt=_sf(h.get('priorPriceTarget')) or None,pa=h.get('priceTargetAction','')))
                o['ud']=L[:25]
            return o
        except Exception as e:
            if '404' in str(e): return {}
            time.sleep(2+4*dene)
    return None

def cek():
    import pickle
    C=json.load(open(FN)) if os.path.exists(FN) else {}
    C.setdefault('abd',{}); C.setdefault('bist',{}); C.setdefault('bist_olay',[]); C.setdefault('evren',{})
    Y=_yf(); t0=time.time()
    # ABD evreni (günde bir ön eleme)
    ev=C['evren']
    if ev.get('abd_t',0)<NOW-20*3600 or not ev.get('abd'):
        try:
            S=[x['t'] for x in json.load(open('all_syms.json')) if not x.get('etf')]
            Q=toplu_quote(Y,S)
            ev['abd']=sorted(t for t,v in Q.items() if v['qt']=='EQUITY' and (v['mcap'] or 0)>=ABD_MCAP and v['rt'] is not None)
            ev['abd_ad']={t:Q[t]['ad'] for t in ev['abd']}; ev['abd_t']=int(NOW)
            print(f'ABD ön eleme: {len(Q)} sembol, aday {len(ev["abd"])}')
        except Exception as e: print('ABD ön eleme yapılamadı',type(e).__name__,e)
    if ev.get('bist_t',0)<NOW-20*3600 or not ev.get('bist'):
        try:
            S=json.load(open('bist_syms.json'))
            Q=toplu_quote(Y,S)
            ev['bist']=sorted(Q); ev['bist_ad']={t:Q[t]['ad'] for t in Q}; ev['bist_t']=int(NOW)
            print(f'BIST evren: {len(Q)}')
        except Exception as e: print('BIST evren okunamadı',type(e).__name__,e)
    # analiz listesindeki ABD hisseleri de (hedef değişiklikleri için)
    R=pickle.load(open('wl_res.pkl','rb')) if os.path.exists('wl_res.pkl') else {}
    izle=[t for t,r in R.items() if r.get('src') in ('izleme','tarama')]
    abd=sorted(set(ev.get('abd') or [])|set(izle))
    # öncelik: hiç çekilmemiş > en eski; kapsamı olmayan (analist yok) BIST hisseleri 7 günde bir
    def yas(pz,t):
        v=C[pz].get(t);
        if not v: return 1e12
        a=NOW-v.get('ts',0)
        return a if (v.get('r0') or v.get('tm')) else (a-6*86400)
    is_=[('abd',t) for t in abd if yas('abd',t)>18*3600]+[('bist',t) for t in (ev.get('bist') or []) if yas('bist',t)>18*3600]
    is_.sort(key=lambda x:-yas(*x)); is_=is_[:BUTCE]
    ok=bos=hata=0
    with cf.ThreadPoolExecutor(4) as ex:
        def is1(pz,t):
            if time.time()-t0>SURE_SN: return 'sure'
            return ozet(Y,t,pz=='abd')
        fut={ex.submit(is1,pz,t):(pz,t) for pz,t in is_}
        for f in cf.as_completed(fut):
            pz,t=fut[f]
            try: o=f.result()
            except Exception: o=None
            if o=='sure': continue
            if o is None: hata+=1; continue
            if not o: o=dict(ts=int(NOW)); bos+=1
            else: ok+=1
            if pz=='bist': bist_olay(C,t,C['bist'].get(t),o)
            C[pz][t]=o
    C['bist_olay']=[e for e in C['bist_olay'] if e['tarih']>=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=45)).strftime('%Y-%m-%d')][-400:]
    C['cekildi']=int(NOW)
    kaydet(C)
    print(f'analist: {ok} güncellendi, {bos} kapsam yok, {hata} hata · istek {len(is_)} · {time.time()-t0:.0f} sn')

def kaydet(C):
    """Satır başına bir hisse: günlük git farkı küçük kalsın."""
    d=lambda o:json.dumps(o,ensure_ascii=False,separators=(',',':'),sort_keys=True)
    P=[]
    for k in sorted(C):
        v=C[k]
        if k in ('abd','bist'): P.append(d(k)+':{\n'+',\n'.join(d(t)+':'+d(v[t]) for t in sorted(v))+'\n}')
        else: P.append(d(k)+':'+d(v))
    open(FN,'w').write('{\n'+',\n'.join(P)+'\n}\n')

def bist_olay(C,t,eski,yeni):
    """BIST'te kurum bazlı veri yok: ortalama hedef %1'den fazla değişince olay kaydı."""
    if not eski or not yeni: return
    a,b=eski.get('tm'),yeni.get('tm')
    if not a or not b or abs(b/a-1)<0.01 or abs(b/a-1)>0.35: return   # >%35 tek günde: bölünme/bedelsiz düzeltmesi, olay değil
    n=sum(yeni['r0']) if yeni.get('r0') else yeni.get('no')
    C['bist_olay'].append(dict(t=t,kurum='Analist ortalaması',eski=round(a,2),yeni=round(b,2),tav=tav_ort(yeni.get('rm')),tarih=BUGUN,n=n))

# ---------------- yazma ----------------
AL_G=('strong buy','buy','outperform','overweight','positive','accumulate','add','market outperform','sector outperform','moderate buy','long-term buy','top pick','conviction buy','speculative buy','strong-buy','outperformer')
SAT_G=('sell','underperform','underweight','reduce','negative','strong sell','market underperform','sector underperform','moderate sell')
TUT_G=('hold','neutral','equal-weight','equal weight','market perform','sector perform','in-line','peer perform','perform','sector weight','mixed','fair value','market weight')
def tav(g):
    s=(g or '').strip().lower()
    if s in SAT_G: return 'Sat'
    if s in AL_G: return 'Al'
    if s in TUT_G: return 'Tut'
    return g or None
def tav_ort(rm):
    if rm is None: return None
    return 'Al' if rm<=2.5 else ('Tut' if rm<=3.5 else 'Sat')

def teknik(OUT,pz,t,ROW,TK):
    """Motorun mevcut analizinden kısa teknik durum (bilgi; al sinyali değil)."""
    base=os.path.join(OUT,'' if pz=='abd' else pz)
    r=ROW.get(t); info=None
    try:
        j=json.load(open(os.path.join(base,'t',t+'.json'))); info=j.get('info'); r=r or j.get('row')
    except Exception: pass
    if not r: return None
    px=_sf(r.get('close')); s50=_sf((info or {}).get('s50')); s200=_sf((info or {}).get('s200'))
    o=dict(cls=r.get('cls'),wt=r.get('wtrend'),rsi=round(r['rsi']) if _sf(r.get('rsi')) is not None else None,c5=round(r['chg5'],1) if _sf(r.get('chg5')) is not None else None,
           px=px,u50=(px>s50) if px and s50 else None,u200=(px>s200) if px and s200 else None,risk=bool(r.get('risk')))
    if t in TK: o['takip']=TK[t]
    # tek cümlelik özet + üç kademeli durum (yeşil/turuncu/kırmızı)
    p=[]
    if o['u50'] is not None and o['u200'] is not None:
        p.append('50 ve 200 günlük ortalamanın üstünde' if o['u50'] and o['u200'] else '50 ve 200 günlük ortalamanın altında' if not o['u50'] and not o['u200'] else
                 '200 günlüğün üstünde, 50 günlüğün altında' if o['u200'] else '50 günlüğün üstünde, 200 günlüğün altında')
    if o['wt'] in ('↑','↓','→'): p.append({'↑':'haftalık trend yukarı','↓':'haftalık trend aşağı','→':'haftalık trend yatay'}[o['wt']])
    if o['rsi'] is not None: p.append(f"RSI {o['rsi']}"+(' (aşırı alım)' if o['rsi']>=70 else ' (aşırı satım)' if o['rsi']<=30 else ''))
    o['oz']=', '.join(p)
    cls=o['cls'] or ''
    if cls in ('SWING SHORT','ZAYIF / BEKLE') or (o['u200'] is False and o['wt']=='↓'): d='zayif'
    elif cls in ('SWING LONG','ALIM BÖLGESİNDE','TEKNİK OLUMLU') or (o['u50'] and o['u200'] and o['wt']=='↑'): d='olumlu'
    else: d='notr'
    o['d']=d
    return o

def takip_haritasi(OUT,pz):
    TK={}
    try:
        S=json.load(open(os.path.join(OUT,'' if pz=='abd' else pz,'summary.json')))
        ROW={r['t']:r for r in (S.get('rows') or [])+(S.get('macro') or [])}
        for w,v in (S.get('takip') or {}).items():
            for k in (v or {}).get('acik') or []:
                if k.get('durum') in ('kapandi','stop','hedef'): continue
                TK.setdefault(k['t'],dict(w=w,tav=k.get('tavsiye') or k.get('durum')))
    except Exception: ROW={}
    return ROW,TK

def fav_listesi(pz,C,AD,n_min,adet=30):
    L=[]
    for t,v in (C.get(pz) or {}).items():
        r0=v.get('r0')
        if not r0: continue
        n=sum(r0)
        if n<n_min: continue
        al=r0[0]+r0[1]; tut=r0[2]; sat=r0[3]+r0[4]
        px=v.get('px'); tm=v.get('tm')
        r1=v.get('r1'); onceki=(r1[0]+r1[1])/sum(r1)*100 if r1 and sum(r1) else None
        L.append(dict(t=t,ad=AD.get(t,''),n=n,al=al,tut=tut,sat=sat,oran=round(al/n*100),onceki=round(onceki) if onceki is not None else None,
                      ort=round(v['rm'],2) if v.get('rm') else None,px=px,hedef=round(tm,2) if tm else None,
                      yuksek=v.get('th'),dusuk=v.get('tl'),pot=round((tm/px-1)*100,1) if tm and px else None,gun=time.strftime('%Y-%m-%d',time.gmtime(v.get('ts',0)))))
    # sıralama: "en çok al diyen" = al oranı, eşitlikte daha çok analist, sonra ortalama not
    L.sort(key=lambda x:(-x['oran'],-x['n'],x['ort'] or 9))
    return L[:adet]

def hedef_abd(C,ilgili):
    sinir=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=GUN_HEDEF)).strftime('%Y-%m-%d'); L=[]
    for t in ilgili:
        for h in (C['abd'].get(t) or {}).get('ud') or []:
            if h['d']<sinir or not h.get('pt'): continue
            if h.get('ppt') and abs(h['pt']-h['ppt'])<1e-9 and h.get('a') in ('main','reit'): continue   # hedef aynı, not aynı: değişiklik yok
            L.append(dict(t=t,kurum=h['f'],eski=h.get('ppt'),yeni=h['pt'],tav=tav(h['to']),eski_tav=tav(h['fr']) if h.get('fr') else None,
                          hareket={'up':'yükseltti','down':'düşürdü','init':'yeni','main':None,'reit':None}.get(h.get('a')),tarih=h['d']))
    L.sort(key=lambda x:(x['tarih'],x['t']),reverse=True)
    return L[:200]

def fon_listesi(OUT):
    """13F (funds.json, 10 büyük fon): bu çeyrek birden çok fonun aldığı/artırdığı ve en büyük pozisyonlarda ortak olan hisseler."""
    try: F=json.load(open('funds.json'))
    except Exception: return None,None
    import funds as FD
    ad={k:n for k,_,n,_,_ in FD.FUNDS}
    al={}; tut={}; per=None
    for k,v in F.items():
        if k not in ad: continue
        per=per or v.get('period')
        for x in v.get('buys') or []:
            if x.get('t') and not x.get('pc'): al.setdefault(x['t'],[]).append(dict(fon=ad[k],tur=x.get('kind'),w=x.get('w')))
        for x in v.get('top') or []:
            if x.get('t') and not x.get('pc'): tut.setdefault(x['t'],[]).append(dict(fon=ad[k],w=x.get('w')))
    T=set(al)|set(tut); L=[]
    for t in T:
        a=al.get(t,[]); h=tut.get(t,[])
        if len(a)<2 and len(h)<3: continue
        L.append(dict(t=t,alan=a,buyuk=h,puan=len(a)*2+len(h)))
    L.sort(key=lambda x:(-x['puan'],-len(x['alan']),x['t']))
    return L[:25],per

def yaz(OUT):
    C=json.load(open(FN)) if os.path.exists(FN) else {}
    if not C: print('analist önbelleği yok'); return
    ev=C.get('evren') or {}
    for pz in ('abd','bist'):
        ROW,TK=takip_haritasi(OUT,pz)
        AD=dict(ev.get(pz+'_ad') or {})
        for t,r in ROW.items():
            if r.get('name'): AD[t]=r['name']
        fav=fav_listesi(pz,C,AD,MIN_N[pz])
        for x in fav: x['tek']=teknik(OUT,pz,x['t'],ROW,TK)
        if pz=='abd':
            fon,per=fon_listesi(OUT)
            if fon:
                for x in fon:
                    x['ad']=AD.get(x['t'],''); x['tek']=teknik(OUT,pz,x['t'],ROW,TK)
                    v=(C['abd'].get(x['t']) or {}); r0=v.get('r0')
                    if r0 and sum(r0): x['an']=dict(n=sum(r0),oran=round((r0[0]+r0[1])/sum(r0)*100),hedef=round(v['tm'],2) if v.get('tm') else None,px=v.get('px'))
            ilgili=set(x['t'] for x in fav)|set(TK)|set(ROW)|set(x['t'] for x in (fon or []))
            hed=hedef_abd(C,ilgili)
            kay=dict(an='Yahoo Finance (analist dağılımı, ortalama hedef, kurum değişiklikleri)',fon='SEC 13F · 10 büyük fon'+(f' · {per} çeyrek sonu' if per else ''))
        else:
            fon=None; per=None
            sinir=(dt.datetime.now(dt.timezone.utc)-dt.timedelta(days=GUN_HEDEF)).strftime('%Y-%m-%d')
            hed=sorted([e for e in C.get('bist_olay') or [] if e['tarih']>=sinir],key=lambda e:(e['tarih'],e['t']),reverse=True)[:200]
            kay=dict(an='Yahoo Finance (analist dağılımı ve ortalama hedef)',fon=None,fon_yok='BIST fonlarının hisse pozisyonları için ücretsiz ve güvenilir bir kaynağa ulaşılamadı; bu bölüm BIST’te gösterilmiyor.',
                     hedef_not='BIST’te kurum adıyla hedef verisi yok; değişiklikler analist ortalamasının günden güne değişimidir.')
        J=dict(tarih=BUGUN,kaynak=kay,min_n=MIN_N[pz],fav=fav,fon=fon,fon_donem=per,hedef=dict(tarih=BUGUN,gun=GUN_HEDEF,liste=hed),
               not_='Bilgi amaçlıdır: analist ve fon favorileri bir al sinyali değildir; uygulamanın sınanmış kurallarından bağımsızdır.')
        d=os.path.join(OUT,'' if pz=='abd' else pz); os.makedirs(d,exist_ok=True)
        json.dump(J,open(os.path.join(d,'analist.json'),'w'),ensure_ascii=False,separators=(',',':'))
        print(f'analist {pz}: favori {len(fav)}, fon {len(fon or [])}, hedef değişikliği {len(hed)}')

if __name__=='__main__':
    a=sys.argv[1] if len(sys.argv)>1 else 'cek'
    if a=='cek': cek()
    else: yaz(sys.argv[2] if len(sys.argv)>2 else '../docs/data')
