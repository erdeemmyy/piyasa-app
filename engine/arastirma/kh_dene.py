"""Geçici: kripto haber süzgecini canlı dener; geçen ve elenen başlıkları yazar."""
import os, sys, urllib.parse
E=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,E); os.chdir(E)
import pazar, news as NW, kripto_haber as KH
EV,AD=pazar.evren('kripto',E); print('evren:',len(EV))
T=[t for t in ('BTC-USD','ETH-USD','SOL-USD','XRP-USD','BNB-USD','DOGE-USD','ADA-USD','LINK-USD','AVAX-USD','SUI-USD','TON11419-USD','NEAR-USD','PEPE24478-USD','HYPE32196-USD')]
M,C=KH.topla(T,AD,pazar.ad)
print('\n== PİYASA',len(M))
for x in M: print('  ',x['src'],'|',x['title'])
for t,L in C.items():
    print('\n==',t,AD.get(t))
    for x in L: print('  ',x['src'],'|',x['title'])
print('\n== ELENENLER (piyasa, EN)')
u='https://news.google.com/rss/search?q='+urllib.parse.quote('bitcoin OR ethereum OR crypto OR stablecoin OR "crypto ETF" when:7d')+'&hl=en-US&gl=US&ceid=US:en'
for x in NW._rss(u,80):
    s=(x.get('src') or '').lower(); g=any(k in s for k in KH.GUV_EN); kk=bool(KH.KARA_KAYNAK.search(s)); sc=KH.SCAM.search(x['title'])
    if not g or kk or sc: print('  ',('güvensiz' if not g else 'kara' if kk else 'scam:'+sc.group(0)),'|',x['src'],'|',x['title'][:110])
print('\n== HABERSİZ COİNLER (ham)')
for t in T:
    if t in C: continue
    nm=(AD.get(t) or pazar.ad(t)); u='https://news.google.com/rss/search?q='+urllib.parse.quote('"%s" crypto when:7d'%nm)+'&hl=en-US&gl=US&ceid=US:en'
    R=NW._rss(u,25); print(' ',t,repr(nm),len(R),[x['src'] for x in R[:8]])
