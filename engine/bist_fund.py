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
