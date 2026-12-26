"""BIST fiyat botu (yedek hat): seans boyunca dakikada bir TradingView tarayıcısından bütün BIST hisseleri ve endeksleri.
Uygulama asıl olarak fiyatı telefondan doğrudan TradingView'den çeker (docs/bist-canli.js); bu bot o yol çalışmazsa diye 'fiyat-bist' dalına qb.json yazar.
Veri Borsa İstanbul kuralı gereği 15 dakika gecikmelidir (TradingView: update_mode = delayed_streaming_900).
Kullanım: python bist_canli.py <çıkış klasörü> [tek]   → 'tek' verilirse bir kez yazar ve çıkar (deneme için).
Biçim fiyat dalındaki qb.json ile aynı: {"ts": epoch, "kaynak": "tradingview", "q": {"THYAO.IS": [son fiyat, önceki kapanış, veri zamanı], ...}}"""
import os, sys, json, time, requests
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
H={'User-Agent':UA,'Origin':'https://www.tradingview.com','Referer':'https://www.tradingview.com/','Content-Type':'text/plain'}
URL='https://scanner.tradingview.com/turkey/scan'
COLS=['name','close','change_abs','update_time','update_mode']
ENDEKS={'XU100':'XU100.IS','XU030':'XU030.IS','XBANK':'XBANK.IS'}

def _al(body):
    r=requests.post(URL,data=json.dumps(body),headers=H,timeout=20); r.raise_for_status(); return r.json().get('data') or []

def tv_fiyat():
    q={}; mod=set()
    satir=_al({'filter':[{'left':'exchange','operation':'equal','right':'BIST'},{'left':'type','operation':'in_range','right':['stock','dr']}],'columns':COLS,'range':[0,1500],'markets':['turkey']})
    satir+=_al({'symbols':{'tickers':['BIST:'+k for k in ENDEKS]},'columns':COLS})
    for x in satir:
        d=x.get('d') or []
        if len(d)<5 or not isinstance(d[1],(int,float)) or d[1]<=0: continue
        kod=str(d[0]).upper(); t=ENDEKS.get(kod,kod+'.IS'); pc=round(d[1]-d[2],4) if isinstance(d[2],(int,float)) else None
        q[t]=[round(float(d[1]),4),pc,int(d[3]) if isinstance(d[3],(int,float)) else int(time.time())]; mod.add(str(d[4]))
    return q,sorted(mod)

def yaz(out):
    q,mod=tv_fiyat(); os.makedirs(out,exist_ok=True)
    json.dump(dict(ts=int(time.time()),kaynak='tradingview',mod=mod,q=q),open(os.path.join(out,'qb.json'),'w'),separators=(',',':'))
    return len(q),mod

if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'out'
    n,mod=yaz(out); print('BIST fiyat:',n,'sembol',mod)
