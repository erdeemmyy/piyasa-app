"""BIST'e özgü veri kaynakları (Yahoo dışı). Hepsi isteğe bağlı: hata olursa boş döner, motor eski yoldan devam eder.
- tv_evren():   TradingView tarayıcısından Borsa İstanbul'daki bütün hisseler {KOD.IS: ad}. Anahtar istemez.
- kap_evren():  KAP üye listesinden işlem kodu olan şirketler {KOD.IS: unvan} (yedek).
- kap_bildirim(): KAP'taki son N günün şirket bildirimleri, hisse koduna göre {KOD: [haber kaydı, …]} (yeniden eskiye).
KAP'ın resmi açık API'si yok; uçlar sitenin kendi kullandığı /tr/api/ adresleri (kap-client 1.2.0 kütüphanesindeki biçim).
Tarayıcı benzeri başlık ister; sık istek atılmaz (bildirimler tek istekte, tüm şirketler için)."""
import re, json, time, datetime as dt
import requests

UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
KAP='https://www.kap.org.tr'
KAP_H={'Origin':KAP,'Referer':KAP+'/tr/bildirim-sorgu','User-Agent':UA,'Accept':'application/json, text/plain, */*','Accept-Language':'tr-TR,tr;q=0.9','Content-Type':'application/json'}
KOD_RE=re.compile(r'[A-Z][A-Z0-9]{2,5}')

def tv_evren(timeout=30):
    body={'filter':[{'left':'exchange','operation':'equal','right':'BIST'},{'left':'type','operation':'in_range','right':['stock','dr']}],
          'columns':['name','description','volume'],'sort':{'sortBy':'volume','sortOrder':'desc'},'range':[0,1500],'markets':['turkey']}
    try:
        r=requests.post('https://scanner.tradingview.com/turkey/scan',json=body,headers={'User-Agent':UA,'Origin':'https://www.tradingview.com','Referer':'https://www.tradingview.com/'},timeout=timeout)
        if r.status_code!=200: print('  TradingView evreni alınamadı: HTTP',r.status_code); return {}
        out={}
        for x in r.json().get('data') or []:
            d=x.get('d') or []; kod=(d[0] if d else str(x.get('s','')).split(':')[-1]).upper()
            if KOD_RE.fullmatch(kod): out[kod+'.IS']=(d[1] if len(d)>1 else '') or ''
        return out
    except Exception as e: print('  TradingView evreni alınamadı:',type(e).__name__); return {}

def kap_evren(timeout=30):
    out={}
    for mt in ('IGS','HT','YK'):      # IGS: işlem gören şirketler; diğerleri kap-client'ın taradığı gruplar
        try:
            r=requests.get(f'{KAP}/tr/api/company/items/{mt}/A',headers=KAP_H,timeout=timeout)
            if r.status_code!=200: continue
            for x in r.json() or []:
                for kod in str(x.get('stockCodes') or '').replace(' ','').split(','):
                    if KOD_RE.fullmatch(kod.upper()): out.setdefault(kod.upper()+'.IS',x.get('memberTitle') or '')
        except Exception: continue
        if len(out)>=300: break
    if not out: print('  KAP şirket listesi alınamadı')
    return out

def _kap_ts(s):
    s=str(s or '').strip()
    for f in ('%d.%m.%Y %H:%M:%S','%d.%m.%Y %H:%M','%Y-%m-%dT%H:%M:%S','%Y-%m-%d %H:%M:%S'):
        try: return int((dt.datetime.strptime(s[:19],f)-dt.timedelta(hours=3)).replace(tzinfo=dt.timezone.utc).timestamp())   # KAP saati İstanbul (UTC+3)
        except Exception: pass
    return None

def kap_bildirim(gun=7,timeout=40,azami=5):
    """Son 'gun' günün şirket bildirimleri {KOD: [dict(title,url,src='KAP',ts,tur)]}; her hisse için en çok 'azami' kayıt."""
    bugun=(dt.datetime.utcnow()+dt.timedelta(hours=3)).date()
    base=dict(fromDate=str(bugun-dt.timedelta(days=gun)),toDate=str(bugun),memberType='',mkkMemberOidList=[],inactiveMkkMemberOidList=[],disclosureClass='',subjectList=[],isLate='',
              mainSector='',sector='',subSector='',marketOid='',index='',bdkReview='',bdkMemberOidList=[],year='',term='',ruleType='',period='',fromSrc=False,srcCategory='',disclosureIndexList=[])
    rows=[]
    for mt in ('','IGS'):
        try:
            r=requests.post(f'{KAP}/tr/api/disclosure/members/byCriteria',data=json.dumps(dict(base,memberType=mt)),headers=KAP_H,timeout=timeout)
            if r.status_code==200: rows=r.json() or []
            else: print('  KAP bildirimleri: HTTP',r.status_code)
        except Exception as e: print('  KAP bildirimleri alınamadı:',type(e).__name__)
        if rows: break
    out={}
    for x in rows:
        kodlar=[k.strip().upper() for k in str(x.get('stockCodes') or '').split(',') if k.strip()]
        if not kodlar or x.get('disclosureIndex') is None: continue
        konu=(x.get('subject') or '').strip(); oz=re.sub(r'\s+',' ',(x.get('summary') or '').strip())
        title=konu+(' – '+oz if oz and oz.lower()!=konu.lower() else '')
        if not title: continue
        if x.get('isCorrective') in (True,'true','TRUE'): title='(Düzeltme) '+title
        k=dict(title=title[:220],tt=title[:220],url=f"{KAP}/tr/Bildirim/{x['disclosureIndex']}",src='KAP',ts=_kap_ts(x.get('publishDate')),tur=x.get('disclosureClass') or '')
        for kod in kodlar: out.setdefault(kod,[]).append(k)
    for kod in out: out[kod]=sorted(out[kod],key=lambda z:-(z['ts'] or 0))[:azami]
    print('  KAP bildirimleri:',len(rows),'kayıt ·',len(out),'hisse')
    return out

KISA=re.compile(r'(?i)\b(a\.?\s?ş\.?|a\.?\s?o\.?|t\.?\s?a\.?\s?ş\.?|sanayi(i)?|ve|ticaret|tic\.?|san\.?|anonim|şirketi|sirketi|limited)\b.*$')
def kisa_ad(ad):
    """Haber araması için kısa şirket adı: 'TURK HAVA YOLLARI A.O.' → 'Turk Hava Yollari'. İki kelimeden kısa ya da çok genel ise boş."""
    a=re.sub(r'\s+',' ',KISA.sub('',str(ad or '')).strip(' .,-'))
    w=a.split()
    if len(w)<2: return ''
    return ' '.join(w[:3]).title()

if __name__=='__main__':
    tv=tv_evren(); print('TradingView:',len(tv),list(tv.items())[:5])
    kp=kap_evren(); print('KAP şirket:',len(kp),list(kp.items())[:5])
    b=kap_bildirim(3); print('KAP bildirim örnek:',list(b.items())[:2])
    for n in ('TURK HAVA YOLLARI A.O.','Türkiye Garanti Bankası A.Ş.','ASELSAN','Ford Otomotiv Sanayi A.Ş.'): print(n,'→',repr(kisa_ad(n)))
