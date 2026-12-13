"""BIST temel verisi: Yahoo'nun mali tablo özetlerinden (son 5–6 çeyrek + 4 yıl), ABD tarafındaki SEC kaydıyla aynı biçimde.
Önbellek: engine/fundcache_bist/<KOD>.json (35 günde bir yenilenir; her çalıştırmada sınırlı sayıda hisse).
Dikkat: Türkiye'de enflasyon muhasebesi (TMS 29) uygulandığı için yıllık büyüme oranları ABD şirketleriyle bire bir karşılaştırılamaz.
Bazı şirketler bilançosunu dolar ya da avro ile raporlar; raporlama para birimi alınabildiyse tutarlar TL'ye çevrilir, alınamadıysa kayıt 'para?' ile işaretlenir."""
import os, json, time, math, datetime as dt
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); FC=os.path.join(HERE,'fundcache_bist')

def _row(df,names):
    for n in names:
        if df is not None and n in df.index: return df.loc[n]
    return pd.Series(dtype=float)
def _v(s,e):
    try:
        x=s.get(e); return float(x) if x is not None and x==x else np.nan
    except Exception: return np.nan
def _nz(v): return None if v is None or (isinstance(v,float) and (math.isnan(v) or math.isinf(v))) else float(v)

def get(t,kur=None):
    """kur: {'USD': USDTRY, 'EUR': EURTRY}. Dönen sözlük sec_fund.get ile aynı alanları taşır (Q: kayıt listesi)."""
    import yfinance as yf
    tk=yf.Ticker(t); qi=tk.quarterly_income_stmt; qc=tk.quarterly_cashflow; qb=tk.quarterly_balance_sheet
    REV=['Total Revenue','Operating Revenue','Revenue']
    rev=_row(qi,REV).dropna()
    if rev.empty: return dict(yok=1)
    para=None; sek=''; ad=''
    try:
        inf=tk.info or {}; para=inf.get('financialCurrency'); sek=inf.get('sector') or inf.get('industry') or ''; ad=inf.get('longName') or inf.get('shortName') or ''
    except Exception: pass
    k=1.0
    if para and para!='TRY': k=float((kur or {}).get(para) or 0) or 1.0
    gp=_row(qi,['Gross Profit']); oi=_row(qi,['Operating Income','Total Operating Income As Reported']); ni=_row(qi,['Net Income','Net Income Common Stockholders']); eps=_row(qi,['Diluted EPS','Basic EPS'])
    eb=_row(qi,['EBITDA','Normalized EBITDA']); ocf=_row(qc,['Operating Cash Flow']); cap=_row(qc,['Capital Expenditure']); fcf=_row(qc,['Free Cash Flow'])
    ends=sorted(rev.index,reverse=True); rows=[]
    for e in ends[:5]:
        r=float(rev[e]); prev=next((float(rev[x]) for x in rev.index if 350<=(e-x).days<=380),np.nan)
        f_=_v(fcf,e)
        if f_!=f_ and _v(ocf,e)==_v(ocf,e): f_=_v(ocf,e)+(_v(cap,e) if _v(cap,e)==_v(cap,e) else 0)      # Yahoo'da yatırım harcaması eksi işaretlidir
        rows.append(dict(q=str(e.date())[:7],rev=r*k,yoy=(r/prev-1)*100 if prev==prev and prev>0 else np.nan,gm=_v(gp,e)/r*100 if r else np.nan,om=_v(oi,e)/r*100 if r else np.nan,
                         ni=_v(ni,e)*k,eps=_v(eps,e)*k,fcf=f_*k,ebitda=_v(eb,e)*k))
    Q=pd.DataFrame(rows); s4=lambda c: float(Q[c].iloc[:4].sum()) if len(Q)>=4 and Q[c].iloc[:4].notna().all() else np.nan
    son=lambda names:(lambda s:(float(s.dropna().iloc[0]) if len(s.dropna()) else np.nan))(_row(qb,names).sort_index(ascending=False))
    sh=son(['Ordinary Shares Number','Share Issued']); cash=son(['Cash Cash Equivalents And Short Term Investments','Cash And Cash Equivalents'])*k; debt=son(['Total Debt'])*k; eq=son(['Stockholders Equity','Common Stock Equity'])*k
    if not para: sh=np.nan      # raporlama para birimi bilinmiyorsa piyasa değeri çarpanları hesaplanmaz (dolarla raporlayan şirketlerde yanlış çıkar)
    Y=[]
    try:
        ai=tk.income_stmt; ac=tk.cashflow; ab=tk.balance_sheet; ar=_row(ai,REV).dropna(); ye=sorted(ar.index,reverse=True)[:5]
        A=lambda df,n:_row(df,n)
        for i,e in enumerate(ye):
            r=float(ar[e]); pv=float(ar[ye[i+1]]) if i+1<len(ye) else None; o=_v(A(ac,['Operating Cash Flow']),e); c=_v(A(ac,['Capital Expenditure']),e); f_=_v(A(ac,['Free Cash Flow']),e)
            if f_!=f_ and o==o: f_=o+(c if c==c else 0)
            Y.append(dict(y=str(e.date())[:7],rev=_nz(r*k),yoy=_nz((r/pv-1)*100) if pv and pv>0 else None,gm=_nz(_v(A(ai,['Gross Profit']),e)/r*100) if r else None,om=_nz(_v(A(ai,['Operating Income']),e)/r*100) if r else None,
                ni=_nz(_v(A(ai,['Net Income']),e)*k),eps=_nz(_v(A(ai,['Diluted EPS','Basic EPS']),e)*k),ocf=_nz(o*k),fcf=_nz(f_*k),
                cash=_nz(_v(A(ab,['Cash Cash Equivalents And Short Term Investments','Cash And Cash Equivalents']),e)*k),debt=_nz(_v(A(ab,['Total Debt']),e)*k),equity=_nz(_v(A(ab,['Stockholders Equity']),e)*k),
                assets=_nz(_v(A(ab,['Total Assets']),e)*k),liab=_nz(_v(A(ab,['Total Liabilities Net Minority Interest']),e)*k)))
    except Exception: Y=[]
    return dict(t=t,src='Yahoo',sic=sek,ad=ad,para=para or 'para?',Y=Y,Q=Q.to_dict('records'),shares=sh,cash=cash,debt=debt,equity=eq,rev_ttm=s4('rev'),ni_ttm=s4('ni'),fcf_ttm=s4('fcf'),ebitda_ttm=s4('ebitda'),eps_ttm=s4('eps'),last=str(ends[0].date()))

def _temiz(o):
    if isinstance(o,dict): return {str(k):_temiz(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [_temiz(v) for v in o]
    if isinstance(o,(float,np.floating)): return None if (math.isnan(o) or math.isinf(o)) else float(o)
    if isinstance(o,(np.integer,)): return int(o)
    return o

def yenile(T,son,azami=80,yas=35):
    """Önbelleği olmayan ya da eskiyen hisseleri (en çok 'azami' adet, 'son' anına kadar) yeniler. (yenilenen, denenen) döner."""
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs(FC,exist_ok=True); today=dt.date.today(); todo=[]
    for t in T:
        try:
            v=json.load(open(os.path.join(FC,t+'.json'))); g=(today-dt.date.fromisoformat(v.get('tarih','2000-01-01'))).days
            if g>(yas if not v.get('yok') else 10): todo.append(t)
        except Exception: todo.append(t)
    todo=todo[:azami]; kur={}
    try:
        import yfinance as yf
        for p,s in (('USD','TRY=X'),('EUR','EURTRY=X')):
            c=yf.download(s,period='5d',interval='1d',progress=False,auto_adjust=True)['Close'].dropna(); kur[p]=float(c.values.ravel()[-1])
    except Exception: pass
    def job(t):
        if time.time()>son: return 0
        try:
            v=get(t,kur); v['tarih']=str(today); json.dump(_temiz(v),open(os.path.join(FC,t+'.json'),'w'),ensure_ascii=False,separators=(',',':')); return 0 if v.get('yok') else 1
        except Exception: return 0
    with ThreadPoolExecutor(4) as ex: n=sum(ex.map(job,todo))
    return n,len(todo)

if __name__=='__main__':
    import sys
    v=get(sys.argv[1] if len(sys.argv)>1 else 'THYAO.IS'); print({k:x for k,x in v.items() if k not in ('Q','Y')}); print(pd.DataFrame(v.get('Q') or [])); print(pd.DataFrame(v.get('Y') or []))

# ---- TradingView ile düzeltme (13 Ara 2026): Yahoo'nun şirket bilgisi ucu (.info) GitHub'da 401 verdiği için raporlama para birimi ve hisse sayısı gelmiyordu.
# Sonuç: BIST'te değerleme puanları (fiyat/satış, F/K; en çok 20 puan) hiç verilmiyor, dolarla raporlayan şirketler (ör. THYAO) TL'ye çevrilmiyordu.
# Düzeltme: hisse sayısı TradingView'den; para birimi, son mali yıl gelirinin TradingView'deki TL karşılığıyla oranından (≈ USDTRY → dolar, ≈ EURTRY → avro).
# Tekrar çalıştırmak güvenlidir: çevrilmiş kayıtta oran ≈ 1 çıkar, ikinci kez çevrilmez.
PARA_ALAN=('rev','ni','eps','fcf','ebitda','ocf','cash','debt','equity','assets','liab')
def _olcekle(v,k):
    for r in v.get('Q') or []:
        for a in PARA_ALAN:
            if isinstance(r.get(a),(int,float)): r[a]=r[a]*k
    for r in v.get('Y') or []:
        for a in PARA_ALAN:
            if isinstance(r.get(a),(int,float)): r[a]=r[a]*k
    for a in ('cash','debt','equity','rev_ttm','ni_ttm','fcf_ttm','ebitda_ttm','eps_ttm'):
        if isinstance(v.get(a),(int,float)): v[a]=v[a]*k
def tv_duzelt(kur=None):
    """fundcache_bist kayıtlarına TradingView hisse sayısını yazar, dolar/avro raporlayanları TL'ye çevirir. (düzeltilen, çevrilen) döner."""
    import requests
    try:
        r=requests.post('https://scanner.tradingview.com/turkey/scan',json={'filter':[{'left':'exchange','operation':'equal','right':'BIST'}],'columns':['name','total_shares_outstanding','total_revenue_fy'],'range':[0,1500],'markets':['turkey']},
                        headers={'User-Agent':'Mozilla/5.0','Origin':'https://www.tradingview.com'},timeout=30); r.raise_for_status()
        TV={x['d'][0]+'.IS':(x['d'][1],x['d'][2]) for x in r.json().get('data') or []}
    except Exception as e: print('  TradingView hisse sayısı alınamadı:',type(e).__name__); return 0,0
    if not kur:
        kur={}
        try:
            import yfinance as yf
            for p,s in (('USD','TRY=X'),('EUR','EURTRY=X')):
                c=yf.download(s,period='400d',interval='1d',progress=False,auto_adjust=True)['Close'].dropna(); kur[p]=float(c.values.ravel()[-250:].mean())      # yıllık ortalamaya yakın
        except Exception: pass
    n=nc=0
    for fn in os.listdir(FC) if os.path.isdir(FC) else []:
        t=fn[:-5]
        if t not in TV: continue
        try: v=json.load(open(os.path.join(FC,fn)))
        except Exception: continue
        if v.get('yok'): continue
        sh,trev=TV[t]; deg=False
        Y=v.get('Y') or []
        if trev and Y and isinstance(Y[0].get('rev'),(int,float)) and Y[0]['rev']>0:
            oran=trev/Y[0]['rev']
            for p in ('USD','EUR'):
                k=kur.get(p)
                if k and 0.65*k<oran<1.5*k: _olcekle(v,k); v['para']=p; nc+=1; deg=True; break
            else:      # dolar/avro oranına yakın değilse TL raporlayan (bankalarda Yahoo gelir tanımı farklı olduğu için oran 1'den uzak olabilir)
                if v.get('para') in (None,'para?') and oran<0.65*min([x for x in kur.values() if x] or [30]): v['para']='TRY'; deg=True
        if sh and v.get('para') not in (None,'para?') and v.get('shares')!=sh: v['shares']=float(sh); deg=True
        if deg: json.dump(_temiz(v),open(os.path.join(FC,fn),'w'),ensure_ascii=False,separators=(',',':')); n+=1
    print('  BIST temel veri düzeltme (TradingView): kayıt',n,'· dolar/avrodan TL\'ye çevrilen',nc)
    return n,nc
