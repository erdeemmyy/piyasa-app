"""Büyük yatırımcılar: en bilinen 10 fon/yatırımcının 13F bildirimleri (SEC EDGAR) → güncel portföy, alımlar, satışlar + haberler.
13F: çeyrek sonundan ~45 gün sonra açıklanır; yalnız ABD'de işlem gören uzun pozisyonları (ve opsiyonları) gösterir, açığa satışları göstermez.
Çıktı: funds.json (önbellek; yeni bildirim gelince yenilenir). SEC'e ulaşılamazsa NOTES'taki araştırma özeti gösterilir."""
import os, re, json, time, requests
import xml.etree.ElementTree as ET
UA={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)','Accept-Encoding':'gzip, deflate'}
FN='funds.json'
FUNDS=[  # (anahtar, CIK, ad, yönetici, tarz)
 ('berkshire',1067983,'Berkshire Hathaway','Greg Abel (Warren Buffett’in halefi)','Değer yatırımı · az sayıda büyük pozisyon, uzun vade'),
 ('bridgewater',1350694,'Bridgewater Associates','Ray Dalio’nun kurduğu fon','Makro · dünyanın en büyük serbest fonu, geniş dağılım'),
 ('renaissance',1037389,'Renaissance Technologies','Jim Simons’ın kurduğu fon','Kantitatif · bilgisayar modelleriyle binlerce pozisyon'),
 ('appaloosa',1656456,'Appaloosa','David Tepper','Fırsatçı · yoğun teknoloji ve döngüsel bahisler'),
 ('duquesne',1536411,'Duquesne Family Office','Stanley Druckenmiller','Makro + büyüme · hızlı pozisyon değiştirir'),
 ('tiger',1167483,'Tiger Global','Chase Coleman','Büyüme · teknoloji ve internet'),
 ('pershing',1336528,'Pershing Square','Bill Ackman','Yoğun · 8–12 büyük pozisyon, aktivist'),
 ('thirdpoint',1040273,'Third Point','Dan Loeb','Olay odaklı · aktivist'),
 ('ark',1697748,'ARK Invest','Cathie Wood','Yıkıcı inovasyon · yüksek risk, yüksek büyüme'),
 ('coatue',1135730,'Coatue Management','Philippe Laffont','Teknoloji · büyük teknoloji ve yapay zekâ'),
]
# Araştırma özeti (Q3 2026, 30.09.2026 itibarıyla; Kasım 2026'da açıklandı)
NOTES={
 'berkshire':(['Bending Spoons (BSP) yeni pozisyon: ~689 M$','Lennar (LEN) yaklaşık iki katına çıktı; Delta (DAL) +%12'],['Bank of America (BAC) üçüncü çeyrektir azaltılıyor','Capital One (COF) −%62; Kroger (KR) −%10; Nucor (NUE) −%15'],'Çeyrekte net 426 M$ hisse sattı, 9,6 milyar $ kendi hissesini geri aldı. Tema: konut üreticileri ve havayolları; yapay zekâ alımı yok.',[('Berkshire Q3’te ne aldı, ne sattı – Kiplinger','https://www.kiplinger.com/investing/stocks/stocks-berkshire-hathaway-bought-sold-q3-2026')]),
 'bridgewater':(['Micron (MU) iki katından fazla','Qualcomm (QCOM) yüklü alım','SanDisk (SNDK) yeni pozisyon'],['Nvidia (NVDA) ~%30 azaltıldı','Alphabet, Amazon, Microsoft yarıdan fazla azaltıldı','S&P 500 fonları (SPY −%36, IVV yarıya)'],'Büyük platformlardan bellek ve çip tedarikçilerine dönüş.',[('13F öne çıkanlar Q3 2026 – BBAE','https://www.bbae.com/blog/13f-highlights-where-top-investors-moved-in-q3-2026/')]),
 'renaissance':(['Micron (MU) 1,62 milyar $ ile en büyük pozisyon','AMD iki katından fazla (1,21 milyar $)','SpaceX (SPCX) yeni: ~620 M$'],['Nvidia (NVDA) ve Meta (META) neredeyse tamamen satıldı'],'Modeller bellek ve SpaceX’e yöneldi, Nvidia’dan çıktı.',[('13F öne çıkanlar Q3 2026 – BBAE','https://www.bbae.com/blog/13f-highlights-where-top-investors-moved-in-q3-2026/'),('Q3 2026 AI 13F takibi','https://fourweekmba.com/ai-q3-2026-13f-tracker-what-22-big-funds-did-with-ai-stocks/')]),
 'appaloosa':(['Micron (MU) +%28 (1,33 milyar $)','SpaceX (SPCX) ~557 M$','Nvidia (NVDA) +%31','Yeni: Oracle (ORCL), PG&E (PCG), Applied Materials (AMAT)'],['Broadcom (AVGO), AMD, Qualcomm (QCOM), Apple (AAPL) tamamen satıldı','Alphabet (GOOGL) yaklaşık yarıya indirildi'],'Bellek, çip ekipmanı ve elektrik şirketlerine geçiş.',[('13F öne çıkanlar Q3 2026 – BBAE','https://www.bbae.com/blog/13f-highlights-where-top-investors-moved-in-q3-2026/')]),
 'duquesne':(['Natera (NTRA) portföyün %29’u','Seagate (STX) +%180 (%7,1)','Amazon (AMZN) +%43','Yeni: altın madencileri (NEM, B, AEM), Western Digital (WDC), AppLovin (APP), SpaceX (SPCX)'],['TSMC (TSM) −%94','Alphabet (GOOGL), AMD, SanDisk (SNDK), United (UAL), Delta (DAL) tamamen satıldı'],'Pozisyon sayısı 95’ten 65’e indi (4,47 milyar $). Yapay zekâ çiplerinden depolama ve altına dönüş.',[('Duquesne Q3 2026 13F – StockHub','https://stockhub.kr/en/insights/duquesne-13f-2026-q3')]),
 'tiger':(['Nvidia (NVDA) +%7: 2,74 milyar $ ile en büyük pozisyon','Ferrari (RACE) yeni: ~237 M$','Danaher (DHR) yaklaşık 3 katı','Cerebras (CBRS) ve MercadoLibre (MELI) artırıldı'],['Alphabet (GOOGL) −%42','TSMC (TSM) −%36','Meta (META) −%20','Spotify neredeyse tamamen satıldı'],'Nvidia’ya güven sürüyor; diğer devlerde kâr alımı.',[('13F öne çıkanlar Q3 2026 – BBAE','https://www.bbae.com/blog/13f-highlights-where-top-investors-moved-in-q3-2026/')]),
 'pershing':(['Yeni: Alcon (ALC) ve Intercontinental Exchange (ICE)'],['Hertz (HTZ) tamamen satıldı','Microsoft (MSFT) ~1,1 milyar $ azaltıldı'],'Az sayıda yüksek kaliteli şirket; teknolojiden sağlık ve borsa işletmecisine.',[('Q3 13F özeti – Seeking Alpha','https://seekingalpha.com/news/4673604-q3-13f-roundup-big-bets-on-spacex-ai-and-major-portfolio-exits')]),
 'thirdpoint':(['Yeni: Meta (META, +475 M$), Nvidia (NVDA, +343 M$), Microsoft (MSFT, +231 M$), Unum (UNM)'],['Amazon (AMZN) tamamen satıldı'],'Yapay zekâ düşüşü öncesinde büyük teknolojiye yeni girişler.',[('Q3 13F özeti – Seeking Alpha','https://seekingalpha.com/news/4673604-q3-13f-roundup-big-bets-on-spacex-ai-and-major-portfolio-exits')]),
 'ark':(['Nvidia (NVDA) +269 M$','Rocket Lab (RKLB): Ağustos–Eylül’de ~45 M$','Meta (META): Eylül’de ~28 M$','Gen düzenleme (BEAM, TWST, NTLA) artırıldı'],['AMD −453 M$'],'ARKK’da en büyükler (12.11.2026): Tesla %11,4 · SpaceX %7,7 · Tempus AI %6,3 · Circle %4,3 · CRISPR %4,1.',[('ARKK pozisyonları','https://stockanalysis.com/etf/arkk/holdings/'),('Cathie Wood’un indirimden aldıkları – Motley Fool','https://www.fool.com/investing/2026/09/11/2-stocks-cathie-wood-snapping-up-discount/')]),
 'coatue':(['Microsoft (MSFT) +1,81 milyar $','Meta (META) +1,44 milyar $'],[],'Büyük teknoloji platformlarına yüklü ekleme.',[('Q3 2026 AI 13F takibi','https://fourweekmba.com/ai-q3-2026-13f-tracker-what-22-big-funds-did-with-ai-stocks/')]),
}
_SUF=set("INC CORP CORPORATION CO COMPANY LTD LIMITED PLC HOLDINGS HOLDING HLDGS GROUP GRP NV SA AG SE LP LLC THE CL CLASS A B C COM NEW ADR SPONSORED SHS ORD TR TRUST DEL".split())
def _norm(s): return ' '.join(w for w in re.sub(r'[^A-Z0-9 ]',' ',s.upper().replace('&',' AND ')).split() if w not in _SUF)
def _get(url,js=True):
    for i in range(3):
        try:
            r=requests.get(url,headers=UA,timeout=40)
            if r.status_code==200: return r.json() if js else r.content
            if r.status_code in (429,503): time.sleep(2+3*i); continue
            return None
        except Exception: time.sleep(1+i)
    return None
def parse_table(xml):
    """13F bilgi tablosu XML → {(cusip, putCall): dict(name, value, shares)}"""
    out={}
    root=ET.fromstring(xml)
    for it in root.iter():
        if not it.tag.endswith('infoTable'): continue
        g={c.tag.split('}')[-1]:c for c in it}
        name=(g['nameOfIssuer'].text or '').strip() if 'nameOfIssuer' in g else ''
        cusip=(g['cusip'].text or '').strip() if 'cusip' in g else name
        pc=(g['putCall'].text or '').strip() if 'putCall' in g else ''
        try: val=float(g['value'].text)
        except Exception: val=0.0
        sh=0.0
        if 'shrsOrPrnAmt' in g:
            for c in g['shrsOrPrnAmt']:
                if c.tag.endswith('sshPrnamt'):
                    try: sh=float(c.text)
                    except Exception: pass
        k=(cusip,pc); o=out.setdefault(k,dict(name=name,value=0.0,shares=0.0,pc=pc)); o['value']+=val; o['shares']+=sh
    return out
def holdings(cik,acc):
    a=acc.replace('-',''); base=f'https://www.sec.gov/Archives/edgar/data/{cik}/{a}/'
    idx=_get(base+'index.json')
    if not idx: return None
    names=[x['name'] for x in idx.get('directory',{}).get('item',[]) if x['name'].lower().endswith('.xml') and 'primary_doc' not in x['name'].lower()]
    for n in names:
        raw=_get(base+n,js=False)
        if raw and b'infoTable' in raw:
            try: return parse_table(raw)
            except Exception: pass
    return None
def compare(cur,prev,tick):
    tot=sum(v['value'] for v in cur.values()) or 1
    scale=1
    def lab(v):
        t=tick(v['name']); return dict(name=v['name'].title(),t=t,pc=v['pc'])
    top=[dict(lab(v),w=round(v['value']/tot*100,2),value=v['value']*scale) for k,v in sorted(cur.items(),key=lambda x:-x[1]['value'])[:15]]
    buys=[]; sells=[]
    for k,v in cur.items():
        p=prev.get(k) if prev else None
        px=v['value']/v['shares'] if v['shares'] else 0
        if prev is None: continue
        if not p or not p['shares']: buys.append(dict(lab(v),kind='yeni',chg=None,usd=v['value']*scale,w=round(v['value']/tot*100,2)))
        elif v['shares']>p['shares']*1.05: buys.append(dict(lab(v),kind='artırdı',chg=round((v['shares']/p['shares']-1)*100),usd=(v['shares']-p['shares'])*px*scale,w=round(v['value']/tot*100,2)))
        elif v['shares']<p['shares']*0.95: sells.append(dict(lab(v),kind='azalttı',chg=round((v['shares']/p['shares']-1)*100),usd=(p['shares']-v['shares'])*px*scale,w=round(v['value']/tot*100,2)))
    if prev:
        for k,p in prev.items():
            if k not in cur: sells.append(dict(lab(p),kind='tamamen sattı',chg=-100,usd=p['value']*scale,w=0))
    buys.sort(key=lambda x:-x['usd']); sells.sort(key=lambda x:-x['usd'])
    return dict(total=tot*scale,n=len(cur),top=top,buys=buys[:10],sells=sells[:10])
def run(R=None):
    C=json.load(open(FN)) if os.path.exists(FN) else {}
    # şirket adı → hisse kodu (SEC listesi + analiz evreni öncelikli)
    nm={}
    try:
        J=json.load(open('cik_all.json'))
        for v in J.values():
            k=_norm(v['title']); t=v['ticker'].upper().replace('.','-')
            if k and (k not in nm or (R and t in R)): nm[k]=t
    except Exception: pass
    def tick(name):
        k=_norm(name)
        if k in nm: return nm[k]
        w=k.split()
        for n in (3,2):
            if len(w)>=n:
                c=[t for kk,t in nm.items() if kk.split()[:n]==w[:n]]
                if len(c)==1: return c[0]
        return None
    ok=0
    for key,cik,name,mgr,style in FUNDS:
        try:
            sub=_get(f'https://data.sec.gov/submissions/CIK{cik:010d}.json')
            if not sub: continue
            r=sub['filings']['recent']; ix=[i for i,f in enumerate(r['form']) if f=='13F-HR'][:2]
            if not ix: continue
            acc=r['accessionNumber'][ix[0]]
            if C.get(key,{}).get('acc')==acc and C[key].get('top'): ok+=1; continue
            time.sleep(0.3); cur=holdings(cik,acc)
            if not cur: continue
            prev=holdings(cik,r['accessionNumber'][ix[1]]) if len(ix)>1 else None
            d=compare(cur,prev,tick); d.update(acc=acc,period=r['reportDate'][ix[0]],filed=r['filingDate'][ix[0]])
            C[key]=d; ok+=1
        except Exception as e: print('fon hatası',key,e)
    # haberler (Google News) + Türkçe çeviri
    try:
        import news as NW
        TRC=json.load(open(NW.TRFN)) if os.path.exists(NW.TRFN) else {}
        for key,cik,name,mgr,style in FUNDS:
            try:
                q=requests.utils.quote(f'"{name}" 13F OR stake OR buys OR sells')
                L=NW._rss(f'https://news.google.com/rss/search?q={q}+when:30d&hl=en-US&gl=US&ceid=US:en',6)
                if L: C.setdefault(key,{})['news']=sorted(L,key=lambda x:-(x['ts'] or 0))[:5]
            except Exception: pass
        allt=[x['title'] for v in C.values() for x in (v.get('news') or [])]
        NW.translate(allt,TRC)
        for v in C.values():
            for x in (v.get('news') or []):
                if TRC.get(x['title']): x['tt']=TRC[x['title']]
    except Exception as e: print('fon haber hatası',e)
    json.dump(C,open(FN,'w'),ensure_ascii=False,separators=(',',':'))
    print(f'büyük yatırımcılar: {ok}/{len(FUNDS)} 13F okundu')
    return C
def export(R=None):
    C=json.load(open(FN)) if os.path.exists(FN) else {}
    out=[]
    for key,cik,name,mgr,style in FUNDS:
        b,s,note,src=NOTES[key]; d=C.get(key) or {}
        out.append(dict(key=key,name=name,mgr=mgr,style=style,period=d.get('period'),filed=d.get('filed'),total=d.get('total'),n=d.get('n'),top=d.get('top') or [],buys=d.get('buys') or [],sells=d.get('sells') or [],
                        news=d.get('news') or [],note_buys=b,note_sells=s,note=note,sources=[dict(title=a,url=u) for a,u in src],
                        edgar=f'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=13F-HR'))
    # ortak hareketler: en çok fonun aldığı / sattığı hisseler
    from collections import Counter
    cb=Counter(); cs=Counter(); who_b={}; who_s={}
    for f in out:
        for x in f['buys']:
            if x.get('t') and not x.get('pc'): cb[x['t']]+=1; who_b.setdefault(x['t'],[]).append(f['name'])
        for x in f['sells']:
            if x.get('t') and not x.get('pc'): cs[x['t']]+=1; who_s.setdefault(x['t'],[]).append(f['name'])
    common=dict(buys=[dict(t=t,n=n,who=who_b[t]) for t,n in cb.most_common(8) if n>=2],sells=[dict(t=t,n=n,who=who_s[t]) for t,n in cs.most_common(8) if n>=2])
    return dict(asof='Q3 2026 (30.09.2026)',funds=out,common=common)
if __name__=='__main__':
    import pickle
    R=pickle.load(open('wl_res.pkl','rb')) if os.path.exists('wl_res.pkl') else None
    run(R)
