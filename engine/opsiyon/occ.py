"""OCC müşteri put/call göstergesi (Pan-Poteshman 2006'nın halka açık karşılığı). SINANMAMIŞ · BİLGİ: AL-SAT'a ve sıralamaya bağlı değil.
Kaynak: marketdata.theocc.com volume-query, günlük tüm hisseler raporu (hesap türü C = müşteri). Açılış/kapanış ayrımı yok.
Her gün: eksik günleri çek (veri/occ/YYYYMMDD.csv.gz: t,c,p), sınamayı yenile, bugünkü listeyi yaz (veri/occ_ozet.json).
Sınama: D günü verisi → D+1 açılışta giriş; piyasadan arındırılmış getiri; put payı en düşük beşli − en yüksek beşli (1/5/20 işlem günü).
erdem 18 Ara: "Sen yine de koy her gün verisiyle test edelim test ettikçe güncellersin"."""
import os,io,glob,json,time,datetime as dt
import numpy as np,pandas as pd,requests,yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__)); V=os.path.join(HERE,'veri','occ'); OZ=os.path.join(HERE,'veri','occ_ozet.json')
URL='https://marketdata.theocc.com/volume-query'
def hisseler():
    try: return {a['t'] for a in json.load(open(os.path.join(HERE,'..','all_syms.json'))) if not a.get('etf')}
    except Exception: return None
def gun_cek(d,HIS):
    for k in range(4):
        try:
            r=requests.get(URL,params=dict(reportDate=f'{d:%Y%m%d}',format='csv',volumeQueryType='O',symbolType='ALL',reportType='D',
                accountType='ALL',productKind='ALL',porc='BOTH'),headers={'User-Agent':'Mozilla/5.0'},timeout=90)
            if r.status_code==200: break
        except Exception as e: print('occ',d.date(),repr(e)[:80])
        time.sleep(10*(k+1))
    else: return None
    if len(r.text)<200: return False                     # tatil / henüz yayımlanmadı
    x=pd.read_csv(io.StringIO(r.text),usecols=range(7))
    x=x[(x.actype=='C')&x.symbol.str.match(r'^[A-Z.]+$')]
    if HIS: x=x[x.underlying.isin(HIS)]
    p=x.pivot_table(index='underlying',columns='porc',values='quantity',aggfunc='sum',fill_value=0).reindex(columns=['C','P'],fill_value=0)
    p=p[p.C+p.P>=100].reset_index(); p.columns=['t','c','p']
    p.to_csv(os.path.join(V,f'{d:%Y%m%d}.csv.gz'),index=False); return True
def cek(geri=10):
    os.makedirs(V,exist_ok=True); HIS=hisseler(); n=0
    for d in pd.bdate_range(dt.date.today()-dt.timedelta(days=geri*7//5+3),dt.date.today()-dt.timedelta(days=1))[-geri:]:
        if os.path.exists(os.path.join(V,f'{d:%Y%m%d}.csv.gz')): continue
        if gun_cek(d,HIS): n+=1
    print('occ yeni gün',n)
def yukle():
    fs=sorted(glob.glob(os.path.join(V,'*.csv.gz')))[-520:]
    return pd.concat([pd.read_csv(f).assign(tarih=pd.Timestamp(os.path.basename(f)[:8])) for f in fs]) if fs else pd.DataFrame()
def hazirla(x):
    x=x.sort_values('tarih').copy(); x['pp']=x.p/(x.c+x.p)
    x['pp20']=x.groupby('t').pp.transform(lambda s:s.rolling(20,min_periods=10).mean().shift(1)); x['ppa']=x.pp-x.pp20
    return x
def sina(x,P=None):
    # 20 Ara: gruplar her gün yalnız ÖNCEKİ 60 seansın ortalama müşteri hacmiyle (eskisi tüm dönem ortalaması = ileriye bakma)
    W=x.assign(v=x.c+x.p).pivot_table(index='tarih',columns='t',values='v',aggfunc='sum').fillna(0)
    rs=W.rolling(60,min_periods=20).mean().shift(1).rank(axis=1,ascending=False).stack().rename('sira').reset_index()
    x=x.merge(rs,on=['tarih','t']); x=x[x.sira<=600]; top=sorted(x.t.unique())
    if P is None: P=yf.download(top,start=str((x.tarih.min()-pd.Timedelta(days=10)).date()),auto_adjust=True,progress=False,threads=True)
    O,C=P['Open'],P['Close']; O.index=pd.to_datetime(O.index).tz_localize(None); C.index=O.index; g=C.index; son=x.tarih.max(); out={}
    for u in (1,5,20):
        R=pd.DataFrame({g[i]:C.iloc[i+u]/O.iloc[i+1]-1 for i in range(len(g)-u)}).T; R=R.sub(R.mean(1),axis=0)
        st=R.stack().rename('r').reset_index(); st.columns=['tarih','t','r']; m=x.merge(st,on=['tarih','t'])
        for s,ad in (('pp','pp'),('ppa','ppa'))+((('ppa','kucuk_ppa'),) if u==1 else ()):
            f={}; mm=m[m.sira>200] if ad.startswith('kucuk') else m
            for d,y in mm.dropna(subset=[s,'r']).groupby('tarih'):
                if len(y)<40: continue
                q=pd.qcut(y[s].rank(method='first'),5,labels=False); f[d]=y.r[q==0].mean()-y.r[q==4].mean()
            f=pd.Series(f)
            def oz(z):
                if len(z)<20: return None
                return dict(gun=len(z),fark_bp=round(float(z.mean())*1e4,1),t=round(float(z.mean()/z.std(ddof=1)*np.sqrt(len(z)/u)),2),arti=round(float((z>0).mean())*100))
            out[f'{ad}_{u}g']=dict(tum=oz(f),son12ay=oz(f[f.index>son-pd.Timedelta(days=365)]),son3ay=oz(f[f.index>son-pd.Timedelta(days=91)]),
                                  bas=str(f.index.min().date()) if len(f) else None,bit=str(f.index.max().date()) if len(f) else None)
    return out
def ozet(x,S):
    d=x.tarih.max(); y=x[(x.tarih==d)].dropna(subset=['pp20'])
    y=y[y.c+y.p>=y.c.add(y.p).quantile(0.5)]           # günün en hacimli yarısı
    sec=lambda z:[dict(t=r.t,pp=round(r.pp*100),pp20=round(r.pp20*100),hacim=int(r.c+r.p)) for r in z.itertuples()]
    a=y.sort_values('ppa'); ok=S.get('ppa_5g',{}).get('tum') or {}
    avantaj=bool(ok and ok['t']>=2 and (S['ppa_5g'].get('son12ay') or {}).get('t',0)>=1.5)
    return dict(tarih=str(d.date()),guncellendi=dt.datetime.now(dt.timezone.utc).isoformat(timespec='minutes'),sinama=S,avantaj=avantaj,
                call_artan=sec(a.head(10)),put_artan=sec(a.tail(10).iloc[::-1]),hisse=len(y))
def main():
    cek()
    x=yukle()
    if x.empty: print('occ veri yok'); return
    x=hazirla(x); S={}
    try: S=sina(x)
    except Exception as e: print('occ sınama',repr(e)[:150]); S=(json.load(open(OZ)).get('sinama') if os.path.exists(OZ) else {}) or {}
    json.dump(ozet(x,S),open(OZ,'w'),ensure_ascii=False,indent=0)
    print('occ',x.tarih.max().date(),{k:(v.get('tum') or {}).get('t') for k,v in S.items()})
if __name__=='__main__': main()
