"""İş Yatırım mali tabloları (yıllık, 2006'dan bugüne): BIST şirketleri için uzun geçmişli, TL cinsinden (USD raporlayanlar dahil TL'ye çevrilmiş) kaynak.
Uç: isyatirim.com.tr/_layouts/15/IsYatirim.Website/Common/Data.aspx/MaliTablo (sitenin kendi kullandığı; resmi API değil). Sanayi: financialGroup=XI_29, banka: UFRS.
Kullanım: python isy_mali.py <çıkış.csv> [en_çok_hisse]   → her satır: t, yil, alanlar (aşağıda). Kod listesi TradingView'den (bist_kaynak.tv_evren).
Alanlar: rev (satış / bankada faiz gelirleri), gp (brüt kâr), op (faaliyet kârı), ni (ana ortaklık net kârı), assets, equity (ana ortaklık özkaynakları), cash, findebt (finansal borç),
         ocf (işletme nakit akışı), capex (sabit sermaye yatırımı, eksi), fcf (serbest nakit akımı), cap (ödenmiş sermaye = nominal 1 TL'lik pay sayısı), banka (1/0)."""
import sys, os, time, json, requests
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
U='https://www.isyatirim.com.tr/_layouts/15/IsYatirim.Website/Common/Data.aspx/MaliTablo'
H={'Accept':'*/*','Accept-Language':'tr-TR,tr;q=0.9','X-Requested-With':'XMLHttpRequest','User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36',
   'Referer':'https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx'}
SANAYI={'1BL':'assets','2O':'equity','2OA':'cap','1AA':'cash','3C':'rev','3D':'gp','3DF':'op','3Z':'ni','4C':'ocf','4CAI':'capex','4CB':'fcf'}
YIL_GRUP=[[2025,2024,2023,2022],[2021,2020,2019,2018],[2017,2016,2015,2014],[2013,2012,2011,2010],[2009,2008,2007,2006]]

def _f(v):
    try: return float(str(v).replace(',','')) if v not in (None,'','None') else None
    except Exception: return None

def _al(kod,grup,yillar,s):
    p=dict(companyCode=kod,exchange='TRY',financialGroup=grup,_=int(time.time()*1000))
    for i,y in enumerate(yillar,1): p[f'year{i}']=y; p[f'period{i}']=12
    for den in range(3):
        try:
            r=s.get(U,params=p,headers=H,timeout=30)
            if r.status_code==200:
                j=r.json(); return j.get('value') or [] if j.get('ok') else []
            time.sleep(1+2*den)
        except Exception: time.sleep(1+2*den)
    return []

def _banka_satir(v):
    """UFRS kalemleri: kod yerine açıklamaya göre."""
    o={}
    for x in v:
        d=(x.get('itemDescTr') or '').strip(); c=x.get('itemCode') or ''
        if c=='1Z' or d.startswith('AKTİF TOPLAMI'): o.setdefault('assets',x)
        elif c=='2O' or 'ÖZKAYNAKLAR' in d and d.startswith('XVI'): o.setdefault('equity',x)
        elif c=='2OA': o.setdefault('cap',x)
        elif c=='3A' or d.startswith('I. FAİZ GELİRLERİ'): o.setdefault('rev',x)
        elif 'NET DÖNEM KARI' in d.upper() and ('XXIII' in d or 'XXV' in d or 'XVII.' in d): o['ni']=x      # en sondaki net kâr satırı
    return o

def sirket(kod,s=None):
    s=s or requests.Session(); satir={}
    grup='XI_29'; v=_al(kod,grup,YIL_GRUP[0],s)
    if not v: grup='UFRS'; v=_al(kod,grup,YIL_GRUP[0],s)
    if not v: return []
    for k,yl in enumerate(YIL_GRUP):
        if k: v=_al(kod,grup,yl,s)
        if not v: break
        if grup=='XI_29':
            m={x.get('itemCode'):x for x in v}; sec={ad:m.get(c) for c,ad in SANAYI.items()}
        else: sec=_banka_satir(v)
        for i,y in enumerate(yl,1):
            o=dict(t=kod+'.IS',yil=y,banka=int(grup=='UFRS'))
            for ad,x in sec.items(): o[ad]=_f(x.get(f'value{i}')) if x else None
            if grup=='XI_29':
                o['findebt']=sum(_f(x.get(f'value{i}')) or 0 for x in v if x.get('itemCode') in ('2AA','2BA'))
                # GYO: yatırım amaçlı gayrimenkul değer artışı (gelir tablosunda; nakit değil). Satır adı şirkete göre değişebilir.
                o['yag']=sum(_f(x.get(f'value{i}')) or 0 for x in v if str(x.get('itemCode','')).startswith('3') and 'gayrimenkul' in (x.get('itemDescTr') or '').lower() and ('değer' in (x.get('itemDescTr') or '').lower() or 'deger' in (x.get('itemDescTr') or '').lower()))
            if o.get('assets'): satir[y]=o
        if not any(y in satir for y in yl): break      # bu dört yılda hiç veri yoksa daha eskiye gidilmez
    return list(satir.values())

if __name__=='__main__':
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    import bist_kaynak
    out=sys.argv[1] if len(sys.argv)>1 else 'isy_mali.csv'; n=int(sys.argv[2]) if len(sys.argv)>2 else 10**6
    K=[t[:-3] for t in bist_kaynak.tv_evren()][:n]; t0=time.time(); print('şirket:',len(K))
    def job(k):
        try: return sirket(k,requests.Session())
        except Exception: return []
    R=[]
    with ThreadPoolExecutor(6) as ex:
        for i,L in enumerate(ex.map(job,K)):
            R+=L
            if i%100==0: print(' ',i,len(R),'satır',round(time.time()-t0),'sn',flush=True)
    D=pd.DataFrame(R); D.to_csv(out,index=False)
    print('yazıldı:',len(D),'satır ·',D.t.nunique() if len(D) else 0,'şirket · yıllar',D.yil.min() if len(D) else '-', '–',D.yil.max() if len(D) else '-',round(time.time()-t0),'sn')
