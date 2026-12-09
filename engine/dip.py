"""Dip göstergeleri: piyasa genişliği ve put/call oranı. Piyasa yönü algoritmasından bağımsızdır; onun durumunu değiştirmez.

Genişlik: taranan hisselerin yüzde kaçı 200 (ve 50) günlük ortalamasının üstünde (wl_daily.pkl).
  DÖNÜŞ TEYİDİ = oran son 60 günde %30'un altını görmüş VE şimdi %45'in üstünde.
  DİP BÖLGESİ  = oran şu an %30'un altında (dönüş henüz teyit edilmedi).
Put/call: CBOE toplam put/call oranının 10 günlük ortalaması, son bir yıldaki değerlerinin en yüksek %5'indeyse AŞIRI KORUNMA.
  Günlük değerler cboe.com günlük istatistik sayfasından okunur ve putcall.json'da biriktirilir.

Sınama (9 Ara 2026, S&P 500 sonraki getirileri; parantez içi herhangi bir gün):
  Genişlik dönüş teyidi, 1998–2026, 474 gün: 3 ay +%6,2 (+%3,1), %83 artı; 6 ay +%9,6 (+%6,2), %93 artı. 2012 öncesi ve sonrasında aynı yönde.
  Genişlik dip bölgesi, 601 gün: 12 ay +%17,7 (+%12,4) ama 1–3 ayda 2012 öncesi ortalamanın altında -> tek başına erken çalar.
  Put/call aşırı korunma, 2003–2019, 284 gün: 3 ay +%4,0 (+%2,5), %79 artı; 6 ay +%8,0 (+%4,8), %84 artı. 2011 öncesi ve sonrasında aynı yönde.
  Kısıtlar: genişlik bugünkü hisse listesiyle hesaplandı (aradan çıkan şirketler yok -> iyimser yanlılık); eşikler veriye bakılarak seçildi;
  put/call geçmişi 2019'da bitiyor."""
import os, re, json, time, datetime as dt
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); PC=os.path.join(HERE,'putcall.json')
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'}
TEST=dict(tarih='2026-12-09',
    donus=dict(n=474,donem='1998–2026',a3=0.062,b3=0.031,p3=0.83,a6=0.096,b6=0.062,p6=0.93),
    dip=dict(n=601,donem='1998–2026',a12=0.177,b12=0.124,p12=0.79),
    putcall=dict(n=284,donem='2003–2019',a3=0.040,b3=0.025,p3=0.79,a6=0.080,b6=0.048,p6=0.84))

def genislik(D,syms=None):
    C=pd.DataFrame({t:d['Close'] for t,d in D.items() if (syms is None or t in syms) and len(d)>=210})
    if C.shape[1]<100: return None
    def frac(n):
        m=C.rolling(n).mean(); ok=C.notna()&m.notna()
        return (((C>m)&ok).sum(axis=1)/ok.sum(axis=1)*100)[ok.sum(axis=1)>=100]
    b200,b50=frac(200),frac(50)
    if len(b200)<70: return None
    now=float(b200.iloc[-1]); mn=float(b200.iloc[-60:].min())
    return dict(tarih=str(b200.index[-1].date()),n=int(C.shape[1]),b200=round(now,1),b50=round(float(b50.reindex(b200.index).iloc[-1]),1),min60=round(mn,1),
        donus=bool(mn<30 and now>45),dip=bool(now<30),gecmis=[round(float(x)) for x in b200.iloc[-250:].iloc[::3]])

def _gun(d):
    import requests
    r=requests.get('https://www.cboe.com/us/options/market_statistics/daily/?dt='+d,headers=UA,timeout=20)
    if r.status_code!=200: return None
    txt=re.sub(r'<[^>]+>',' ',r.text)
    def g(lab):
        m=re.search(re.escape(lab)+r'[^0-9]{0,80}?(\d+\.\d+)',txt); return float(m.group(1)) if m else None
    t,e=g('TOTAL PUT/CALL RATIO'),g('EQUITY PUT/CALL RATIO')
    return dict(t=t,e=e) if t and 0.2<t<3 else None

def putcall(today=None,max_istek=120,sure=150):
    """Eksik işlem günlerini (en yeniden eskiye) indirir, önbelleğe ekler, bugünkü durumu döner."""
    try: H=json.load(open(PC))
    except Exception: H={}
    t=pd.Timestamp(today or dt.date.today()).normalize(); t0=time.time(); n=0; bos=0
    for d in pd.bdate_range(t-pd.Timedelta(days=400),t)[::-1]:
        k=str(d.date())
        if k in H: continue
        if n>=max_istek or time.time()-t0>sure or bos>=8: break
        try: v=_gun(k)
        except Exception: v=None
        n+=1
        if v: H[k]=v; bos=0
        elif d<t-pd.Timedelta(days=3): H[k]=None; bos+=1      # tatil ya da veri yok: tekrar deneme
        else: bos+=1
        time.sleep(0.25)
    if n: json.dump(H,open(PC,'w'))
    s=pd.Series({pd.Timestamp(k):v['t'] for k,v in H.items() if v}).sort_index()
    if len(s)<15: return None
    a10=s.rolling(10).mean().dropna(); yuz=float((a10.iloc[-252:]<=a10.iloc[-1]).mean()) if len(a10)>=120 else None
    return dict(tarih=str(s.index[-1].date()),v=round(float(s.iloc[-1]),2),ort10=round(float(a10.iloc[-1]),2),yuzdelik=yuz,asiri=bool(yuz is not None and yuz>=0.95),gun=int(len(s)))

def build(today=None,daily=None,indir=True):
    out=dict(genislik=None,putcall=None,test=TEST)
    try:
        import wl_list as w
        U=set(w.WL)|set(sum([v if isinstance(v,list) else v.split() for v in w._SECT.values()],[]))
        out['genislik']=genislik(pd.read_pickle(daily or os.path.join(HERE,'wl_daily.pkl')),U)
    except Exception as e: print('  genişlik hesaplanamadı:',type(e).__name__,e)
    if indir:
        try: out['putcall']=putcall(today)
        except Exception as e: print('  put/call alınamadı:',type(e).__name__,e)
    return out
