"""Şirket tanıtımı (ne iş yapar): Yahoo Finance şirket profili (assetProfile: iş özeti, sektör, alt sektör, çalışan sayısı, web sitesi, merkez).
Kullanım: python profil.py <docs/data> [dakika]
- Önbellek: profil.json (hisse başına bir kez çekilir, 180 günde bir yenilenir). Her çalışmada süre yettiği kadar yeni hisse eklenir:
  önce ABD ana liste, sonra BIST, sonra kripto, sonra diğer ABD hisseleri.
- Sonuç her hissenin/coinin detay dosyasına (t/<KOD>.json) 'prof' alanı olarak yazılır (ABD, BIST, kripto). Kriptoda Yahoo metninin eskiyen sayıları atılır.
- Özet Yahoo'da İngilizcedir; uygulama Türkçe modda açılışta çevirir. Günlüğe sembol yazılmaz, yalnızca sayılar.
- Yahoo yoğun indirmeden sonra yanıt vermeyebilir: ilk 24 istek boş dönerse 20 sn ve 60 sn bekleyip daha az iş parçacığıyla yeniden dener.
- Önbellek dosyası satır başına bir hisse yazılır (geçerli JSON), böylece günlük küçük değişiklikler git'te küçük fark üretir.
Tohumlama: python profil.py --tohum [dakika] → detay dosyası beklemeden SEC şirket listesindeki tüm ABD hisseleri ve BIST evreni önbelleğe alınır."""
import os, sys, re, json, time, glob, datetime as dt
KRIPTO_ESKI=re.compile(r'(?i)current supply|last known price|traded over the last|active market|circulating supply|market cap|more information can be found')
HERE=os.path.dirname(os.path.abspath(__file__)); FN=os.path.join(HERE,'profil.json')
def cek(t):
    import yfinance as yf
    i=yf.Ticker(t).info or {}
    oz=(i.get('longBusinessSummary') or i.get('description') or '').strip()
    if i.get('quoteType')=='CRYPTOCURRENCY':      # Yahoo'nun kripto metnindeki eskiyen sayıları (arz, son fiyat, hacim) at
        oz=' '.join(c for c in re.split(r'(?<=[.!?])\s+(?=[A-Z])',oz) if not KRIPTO_ESKI.search(c)).strip()
    if not oz and not i.get('sector') and not i.get('longName') and not i.get('shortName'): raise ValueError('boş yanıt')
    g=lambda k:(str(i.get(k)).strip() if i.get(k) not in (None,'') else None)
    c=i.get('fullTimeEmployees')
    if len(oz)>1200: oz=oz[:1200].rsplit('. ',1)[0]+'.'     # ilk cümleler: ne iş yapar, ürünleri
    ad=g('longName') or g('shortName')
    if ad and i.get('quoteType')=='CRYPTOCURRENCY': ad=re.sub(r' USD$','',ad)
    return dict(oz=oz or None,ad=ad,sek=g('sector'),alt=g('industry') or g('category'),cal=int(c) if isinstance(c,(int,float)) and c==c else None,
                web=g('website'),yer=', '.join(x for x in (g('city'),g('country')) if x) or None,tur=g('quoteType'))
def kaydet(C):
    """Satır başına bir hisse; sıralı. Geçerli JSON."""
    try:
        with open(FN+'.tmp','w') as f:
            f.write('{\n'+',\n'.join(json.dumps(t,ensure_ascii=False)+':'+json.dumps(C[t],ensure_ascii=False,separators=(',',':'),sort_keys=True) for t in sorted(C))+'\n}\n')
        os.replace(FN+'.tmp',FN)
    except Exception as e: print('  profil önbelleği yazılamadı',type(e).__name__)
def tohum(DK):
    """Detay dosyası olmadan tüm ABD (SEC listesi) + BIST evreni için profili önbelleğe al."""
    son=time.time()+60*DK; bugun=str(dt.date.today())
    try: C=json.load(open(FN))
    except Exception: C={}
    T=[]; sys.path.insert(0,HERE)
    for pz in ('bist','kripto'):        # BIST: Yahoo tarayıcısından tüm hisseler (GitHub'da ~600), kripto: evren
        try: import pazar; E=list(pazar.evren(pz,HERE)[0]); T+=E; print(' ',pz,'evreni',len(E))
        except Exception as e: print(' ',pz,'evreni alınamadı',type(e).__name__)
    J=json.load(open(os.path.join(HERE,'cik_all.json')))
    T+=[v['ticker'].upper().replace('.','-') for _,v in sorted(J.items(),key=lambda x:int(x[0]))]
    T=[t for t in dict.fromkeys(T) if t not in C]; print('tohum: önbellekte',len(C),'· çekilecek',len(T))
    from concurrent.futures import ThreadPoolExecutor
    def bir(t):
        for d in range(3):
            try: return t,cek(t)
            except ValueError: return t,None          # Yahoo'da profili yok
            except Exception: time.sleep(5*(d+1))
        return t,None
    n=0; k=0; dur=0
    with ThreadPoolExecutor(3) as ex:
        while k<len(T) and time.time()<son:
            R=list(ex.map(bir,T[k:k+60])); iyi=sum(1 for _,p in R if p)
            if iyi<len(R)*0.3 and dur<6:      # Yahoo kısıtladı (Invalid Crumb / 401): bekle, aynı grubu yeniden dene
                dur+=1; print(f'  kısıtlama, {120*dur} sn bekleniyor',flush=True); time.sleep(120*dur); continue
            dur=0
            for t,p in R:
                if p is not None: p['t']=bugun; C[t]=p; n+=1
            k+=60
            if k%600==0: kaydet(C); print(f'  {k}/{len(T)} · yeni {n}',flush=True)
    kaydet(C); print('tohum bitti: önbellekte',len(C))
def main():
    if len(sys.argv)>1 and sys.argv[1]=='--tohum': return tohum(float(sys.argv[2]) if len(sys.argv)>2 else 60)
    KOK=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '../docs/data'); DK=float(sys.argv[2]) if len(sys.argv)>2 else 4; son=time.time()+60*DK; bugun=dt.date.today()
    try: C=json.load(open(FN))
    except Exception: C={}
    dos={}      # sembol -> detay dosyası
    for kl in ('','bist','kripto'):
        for f in glob.glob(os.path.join(KOK,kl,'t','*.json')): dos[os.path.basename(f)[:-5]]=f
    ana=[]
    try: ana=[r['t'] for r in json.load(open(os.path.join(KOK,'summary.json')))['rows']]
    except Exception: pass
    eski=lambda t:(t not in C) or (bugun-dt.date.fromisoformat(C[t].get('t','2000-01-01'))).days>(180 if C[t].get('oz') else 30)
    kr=lambda t:t.endswith('-USD')
    sira=[t for t in ana if t in dos]+sorted(t for t in dos if t.endswith('.IS'))+sorted(t for t in dos if kr(t))+sorted(t for t in dos if not t.endswith('.IS') and not kr(t) and t not in set(ana))
    sira=[t for t in dict.fromkeys(sira) if eski(t)]
    yeni=hata=0
    if sira:
        from concurrent.futures import ThreadPoolExecutor
        def bir(t):
            if time.time()>son: return t,None,'sure'
            try: return t,cek(t),None
            except Exception as e: return t,None,type(e).__name__
        k=0; is_=6; bekle=[20,60]
        while k<len(sira) and time.time()<son:
            with ThreadPoolExecutor(is_) as ex: R=list(ex.map(bir,sira[k:k+24]))
            iyi=sum(1 for _,p,_ in R if p is not None)
            if iyi==0 and not yeni and bekle:       # Yahoo şu an yanıt vermiyor: bekle, yavaşla, aynı grubu yeniden dene
                b=bekle.pop(0)
                if time.time()+b>son: break
                print(f'  şirket profili: ilk istekler boş döndü ({sorted({h for _,_,h in R if h})[:3]}), {b} sn sonra yeniden denenecek'); time.sleep(b); is_=2; continue
            if iyi==0 and not yeni: print('  şirket profili çekilemedi (yeniden denemeler de başarısız):',sorted({h for _,_,h in R if h})[:3]); hata+=len(R); break
            for t,p,h in R:
                if p is not None: p['t']=str(bugun); C[t]=p; yeni+=1
                elif h!='sure': hata+=1
            k+=24
        if yeni: kaydet(C)
    yaz=0
    for t,f in dos.items():
        p=C.get(t)
        if not p or not (p.get('oz') or p.get('sek')): continue
        try:
            j=json.load(open(f)); j['prof']={k:v for k,v in p.items() if v is not None and k!='t'}; json.dump(j,open(f,'w'),ensure_ascii=False,separators=(',',':')); yaz+=1
        except Exception: pass
    print(f'şirket profili: önbellekte {len(C)} · bu çalışmada yeni {yeni} · hata {hata} · bekleyen {max(0,len(sira)-yeni-hata)} · detay dosyasına yazılan {yaz}')
if __name__=='__main__': main()
