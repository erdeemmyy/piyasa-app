"""Şirket tanıtımı (ne iş yapar): Yahoo Finance şirket profili (assetProfile: iş özeti, sektör, alt sektör, çalışan sayısı, web sitesi, merkez).
Kullanım: python profil.py <docs/data> [dakika]
- Önbellek: profil.json (hisse başına bir kez çekilir, 180 günde bir yenilenir). Her çalışmada süre yettiği kadar yeni hisse eklenir:
  önce ABD ana liste, sonra BIST, sonra diğer ABD hisseleri.
- Sonuç her hissenin detay dosyasına (t/<KOD>.json) 'prof' alanı olarak yazılır. Kripto için profil çekilmez.
- Özet Yahoo'da İngilizcedir; uygulama Türkçe modda açılışta çevirir. Günlüğe sembol yazılmaz, yalnızca sayılar."""
import os, sys, json, time, glob, datetime as dt
HERE=os.path.dirname(os.path.abspath(__file__)); FN=os.path.join(HERE,'profil.json')
def cek(t):
    import yfinance as yf
    i=yf.Ticker(t).info or {}
    oz=(i.get('longBusinessSummary') or i.get('description') or '').strip()
    if not oz and not i.get('sector') and not i.get('longName') and not i.get('shortName'): raise ValueError('boş yanıt')
    g=lambda k:(str(i.get(k)).strip() if i.get(k) not in (None,'') else None)
    c=i.get('fullTimeEmployees')
    return dict(oz=oz[:2400] or None,ad=g('longName') or g('shortName'),sek=g('sector'),alt=g('industry') or g('category'),cal=int(c) if isinstance(c,(int,float)) and c==c else None,
                web=g('website'),yer=', '.join(x for x in (g('city'),g('country')) if x) or None,tur=g('quoteType'))
def main():
    KOK=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '../docs/data'); DK=float(sys.argv[2]) if len(sys.argv)>2 else 4; son=time.time()+60*DK; bugun=dt.date.today()
    try: C=json.load(open(FN))
    except Exception: C={}
    dos={}      # sembol -> detay dosyası
    for kl in ('','bist'):
        for f in glob.glob(os.path.join(KOK,kl,'t','*.json')): dos[os.path.basename(f)[:-5]]=f
    ana=[]
    try: ana=[r['t'] for r in json.load(open(os.path.join(KOK,'summary.json')))['rows']]
    except Exception: pass
    eski=lambda t:(t not in C) or (bugun-dt.date.fromisoformat(C[t].get('t','2000-01-01'))).days>(180 if C[t].get('oz') else 30)
    sira=[t for t in ana if t in dos]+sorted(t for t in dos if t.endswith('.IS'))+sorted(t for t in dos if not t.endswith('.IS') and t not in set(ana))
    sira=[t for t in dict.fromkeys(sira) if eski(t)]
    yeni=hata=0
    if sira:
        from concurrent.futures import ThreadPoolExecutor
        def bir(t):
            if time.time()>son: return t,None,'sure'
            try: return t,cek(t),None
            except Exception as e: return t,None,type(e).__name__
        with ThreadPoolExecutor(6) as ex:
            for k in range(0,len(sira),24):
                if time.time()>son: break
                R=list(ex.map(bir,sira[k:k+24])); iyi=0
                for t,p,h in R:
                    if p is not None: p['t']=str(bugun); C[t]=p; yeni+=1; iyi+=1
                    elif h!='sure': hata+=1
                if k==0 and iyi==0: print('  şirket profili çekilemedi (ilk 24 isteğin hepsi başarısız):',sorted({h for _,_,h in R if h})[:3]); break
        try: json.dump(C,open(FN,'w'),ensure_ascii=False,separators=(',',':'))
        except Exception as e: print('  profil önbelleği yazılamadı',type(e).__name__)
    yaz=0
    for t,f in dos.items():
        p=C.get(t)
        if not p or not (p.get('oz') or p.get('sek')): continue
        try:
            j=json.load(open(f)); j['prof']={k:v for k,v in p.items() if v is not None and k!='t'}; json.dump(j,open(f,'w'),ensure_ascii=False,separators=(',',':')); yaz+=1
        except Exception: pass
    print(f'şirket profili: önbellekte {len(C)} · bu çalışmada yeni {yeni} · hata {hata} · bekleyen {max(0,len(sira)-yeni-hata)} · detay dosyasına yazılan {yaz}')
if __name__=='__main__': main()
