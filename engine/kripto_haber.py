"""Kripto haberleri (14 Ara 2026, erdem: "Kripto haberleri boş olmasın ama haberler de scam haber olmasın mantıklı haberleri yayınla").
Kaynak: Google Haberler RSS (İngilizce + Türkçe), YALNIZ güvenilir yayıncılar (haber ajansları, büyük finans basını, editoryal kripto basını).
Süzgeç: tanıtım / sponsorlu içerik, basın bülteni, ön satış (presale), airdrop, "100x" pompalama, fiyat tahmini tıklama tuzakları, "en iyi alınacak coin" listeleri elenir.
Coin haberi: başlıkta coinin adı ya da kodu geçmeli (alakasız haber girmesin). Aynı başlık iki kez girmez.
Arayüz BIST haberleriyle aynı biçimi okur: market=[{title,tt,url,src,ts}], stocks=[{t,title,tt,url,src,ts}], t/<T>.json 'news'."""
import re, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor

GUV_EN=('reuters','bloomberg','cnbc','coindesk','the block','theblock','decrypt','blockworks','dl news','financial times','ft.com','wall street journal','wsj',
        'associated press','ap news','axios','fortune','barron','marketwatch','the economist','forbes','business insider','the guardian','bbc','new york times','cnn')
GUV_TR=('anadolu ajansı','aa.com','bloomberg ht','bloomberght','reuters','dünya','dunya','ekonomim','ntv','habertürk','haberturk','cnbc-e','cnbce','trt','ekonomist','hürriyet','milliyet','sözcü','bbc')
# yayıncı adında bunlar varsa (ör. "Forbes Advisor" listeleri, basın bülteni dağıtıcıları) girmez
KARA_KAYNAK=re.compile(r'(?i)press release|globenewswire|prnewswire|business wire|accesswire|newsbtc|bitcoinist|coinpedia|crypto-economy|zycrypto|u\.today|coingape|finbold|cryptopolitan|ambcrypto|watcher\.guru|benzinga|ibtimes|analytics insight|techbullion|outlook india|times of india|cryptonews|coinspeaker|blockonomi|investing\.com|motley fool|fxstreet|forbes advisor')
# sayfa / veri sayfası (haber değil)
SAYFA=re.compile(r'(?i)price chart|blockworks intel|current price of|\| research, news|price today|live price|price index|to usd converter')
SCAM=re.compile(r'(?i)\b(pre-?sale|presale|ico\b|ido\b|airdrop|giveaway|\d{2,5}x\b|\d+\s*kat|to the moon|moonshot|next (bitcoin|shiba|pepe|dogecoin)|could (explode|soar|skyrocket)|'
                r'millionaire|get rich|best (crypto|coins?|altcoins?|meme ?coins?) to buy|top \d+ (crypto|coins?|altcoins?)|which crypto|should you buy|buy now|'
                r'price prediction|price forecast|will .{0,30} reach \$|can .{0,30} hit \$|could .{0,30} hit \$|sponsored|partner content|promoted|'
                r'ön ?satış|fiyat tahmini|kaç (dolar|lira) olacak|zengin|uçacak|patlayacak|reklam)')

SIRADAN={'near','link','sui','ton','pepe','hype','sei','sand','one','gas','core','beam','flow','mask','rose','ankr','celo','dash','neo','ondo','pendle','render','jupiter','aptos','stacks','arbitrum','optimism','polygon','cosmos','algorand','tron','celestia','injective','sonic','bonk','floki','pump','trump','virtual','ethena','aave','uniswap','maker','sky','kaspa','monero','zcash','stellar','hedera','internet computer','immutable','theta','graph','filecoin','fantom','cronos','vechain','toncoin','avalanche','polkadot'}

def _g(NW,q,n,dil):
    u='https://news.google.com/rss/search?q='+urllib.parse.quote(q+' when:7d')+('&hl=en-US&gl=US&ceid=US:en' if dil=='en' else '&hl=tr&gl=TR&ceid=TR:tr')
    G=GUV_EN if dil=='en' else GUV_TR; out=[]
    for x in NW._rss(u,n):
        s=(x.get('src') or '').lower()
        t_=x.get('title') or ''
        if not any(g in s for g in G) or KARA_KAYNAK.search(s) or SCAM.search(t_) or SAYFA.search(t_): continue
        out.append(dict(x,tt=x['title']))
    return out

def _tekil(L):
    gor=set(); o=[]
    for x in sorted(L,key=lambda x:-(x.get('ts') or 0)):
        k=re.sub(r'\W+','',(x.get('title') or '').lower())[:60]
        if k in gor: continue
        gor.add(k); o.append(x)
    return o

def topla(coinler,ADLAR,ad,son=None,n_coin=40):
    """coinler: sıralı sembol listesi (önce kurulum listesindekiler). ad(t): kısa kod (BTC). Döner: (market, {t: [haber]})."""
    import news as NW
    son=son or time.time()+600; M=[]
    for q,dil in (('bitcoin OR ethereum OR crypto OR stablecoin OR "crypto ETF"','en'),('bitcoin OR "kripto para" OR kripto','tr')):
        try: M+=_g(NW,q,80,dil)
        except Exception as ex: print('  kripto piyasa haberi alınamadı:',dil,type(ex).__name__)
    M=_tekil(M)[:40]
    def bir(t):
        if time.time()>son-30: return t,[]
        k=ad(t); tam=(ADLAR.get(t) or '').strip() or k; nm=re.sub(r'(?i)\s+(token|coin|network|protocol)$','',tam) or k
        q='"%s" crypto'%nm
        L=[]
        for den in range(2):
            try: L=_g(NW,q,25,'en'); break
            except Exception: time.sleep(2)
        # ad (tam hali, büyük/küçük harf duyarsız; adı sıradan kelime olan coinler için "NEAR Protocol" gibi) ya da büyük harfli kod (NEAR, LINK)
        tek=nm.lower() in SIRADAN
        rx=re.compile(r'(?i:\b%s\b)|\b%s\b'%(re.escape(tam if tek else nm),re.escape(k)))
        return t,_tekil([x for x in L if rx.search(x['title'])])[:6]
    with ThreadPoolExecutor(4) as ex_: C=dict(ex_.map(bir,coinler[:n_coin]))
    return M,{t:v for t,v in C.items() if v}
