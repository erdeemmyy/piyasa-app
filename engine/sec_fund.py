"""SEC EDGAR XBRL companyfacts -> çeyreklik temel veriler (wl_fund ile aynı yapı).
Çeyrek değerleri: doğrudan ~90 günlük kayıtlar + YTD/yıllık farklarından türetilir (10-Q nakit akışı YTD olduğu için)."""
import requests, json, time, pickle, os, sys, numpy as np, pandas as pd, concurrent.futures as cf
from datetime import date
UA={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)','Accept-Encoding':'gzip, deflate'}
CIK={l.split()[0]:int(l.split()[1]) for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cik_map.txt')) if l.strip()}
def _cik_all():  # SEC'in tüm şirket listesi (geniş tarama için); 30 günlük önbellek
    fn=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cik_all.json')
    try:
        if not os.path.exists(fn) or time.time()-os.path.getmtime(fn)>30*86400:
            r=requests.get('https://www.sec.gov/files/company_tickers.json',headers=UA,timeout=40)
            if r.status_code==200: open(fn,'w').write(r.text)
        J=json.load(open(fn))
        for v in J.values(): CIK.setdefault(v['ticker'].upper().replace('.','-'),int(v['cik_str']))
    except Exception: pass
_cik_all()
D=lambda s: date.fromisoformat(s)
def _get(url):
    for i in range(3):
        try:
            r=requests.get(url,headers=UA,timeout=40)
            if r.status_code==200: return r.json()
            if r.status_code in (429,503): time.sleep(2+i*3); continue
            return None
        except Exception: time.sleep(1+i)
    return None
def _facts(g,names,unit='USD'):
    """en güncel kaydı olan kavramı seç (şirketler zamanla kavram değiştirir)"""
    best=[]; bend=''
    for n in names:
        if n in g and unit in g[n]['units']:
            fs=[f for f in g[n]['units'][unit] if f.get('form','').startswith(('10-Q','10-K','20-F','40-F','6-K'))]
            if fs:
                e=max(f['end'] for f in fs)
                if e>bend: best,bend=fs,e
    return best
CAP=['PaymentsToAcquirePropertyPlantAndEquipment','PaymentsToAcquireProductiveAssets','PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities']
CAP_OG=['PaymentsToAcquireOilAndGasPropertyAndEquipment','PaymentsToAcquireOilAndGasProperty']
CAP_DIGER=['PaymentsToAcquireOtherPropertyPlantAndEquipment']
CAP_EK=['PaymentsToDevelopSoftware','PaymentsToAcquireOtherProductiveAssets']   # nakit akışında ayrı satır: PP&E'ye eklenir
CAPV=4   # kayıt okuma sürümü (3: yatırım harcaması; 4: hisse sayısı tarihi + eski bilanço kalemi düzeltmesi, Motor-ABD 22 Ara): değişince önbellekteki SEC kayıtları yenilenir (refresh)
def _secilen(g,names,unit='USD'):
    """_facts'in seçeceği kavramın adı (en güncel kaydı olan)."""
    ad=None; bend=''
    for n in names:
        if n in g and unit in g[n]['units']:
            fs=[f for f in g[n]['units'][unit] if f.get('form','').startswith(('10-Q','10-K','20-F','40-F','6-K'))]
            if fs:
                e=max(f['end'] for f in fs)
                if e>bend: ad,bend=n,e
    return ad
def _hepsi(g,names,unit='USD'):
    """Adlardaki tüm kayıtlar; _facts'in seçeceği kavram başta (aynı dönemde eşit dosyalama tarihinde o kazanır)."""
    s=_secilen(g,names,unit); out=[]
    for n in ([s] if s else [])+[n for n in names if n!=s]:
        if n in g and unit in g[n]['units']:
            out+=[f for f in g[n]['units'][unit] if f.get('form','').startswith(('10-Q','10-K','20-F','40-F','6-K'))]
    return out
def capex(g,fn):
    """Yatırım harcaması {dönem sonu: tutar}. fn = quarterly ya da annual.
    1) Genel PP&E etiketleri birlikte okunur (şirket etiket değiştirince dönem boşluğu kalmasın; eski seçilen etiket önce gelir).
    2) Yazılım geliştirme ve 'diğer üretken varlık' ödemeleri ayrı satırsa eklenir (ana etiket PaymentsToAcquireProductiveAssets ise eklenmez: o toplamdır).
    3) Genel etiketin olmadığı dönemlerde petrol-gaz varlık alımı + diğer PP&E. Şirkete özel (uzantı) etiketler okunamaz: o dönem boş kalır."""
    a=fn(_hepsi(g,CAP)); prod=_secilen(g,CAP)=='PaymentsToAcquireProductiveAssets'
    og=fn(_hepsi(g,CAP_OG)); dg=fn(_hepsi(g,CAP_DIGER)); ek=[fn(_hepsi(g,[n])) for n in CAP_EK]
    r={}
    for e in set(a)|set(og)|set(dg)|set().union(*[set(x) for x in ek]):
        eks=sum(x[e] for x in ek if e in x)
        if e in a: r[e]=a[e]+(0 if prod else eks)
        elif e in og: r[e]=og[e]+dg.get(e,0)+eks
        elif e in dg or any(e in x for x in ek): r[e]=dg.get(e,0)+eks
    return r
def quarterly(fs,derive=True):
    """{end: value} çeyreklik (≈90 gün) seriler"""
    best={}
    for f in fs:
        if 'start' not in f: continue
        k=(f['start'],f['end'])
        if k not in best or f['filed']>best[k]['filed']: best[k]=f
    dur=lambda k:(D(k[1])-D(k[0])).days
    Q={}
    for k,f in best.items():
        if 80<=dur(k)<=100: Q[k[1]]=(k[0],f['val'])
    # türet: aynı başlangıçlı A(s,e2) - B(s,e1), e2-e1 ≈ 90 gün
    for _ in range(3 if derive else 0):
        by_start={}
        for k,f in best.items(): by_start.setdefault(k[0],[]).append((k[1],f['val']))
        for s,L in by_start.items():
            L.sort()
            for i in range(1,len(L)):
                e1,v1=L[i-1]; e2,v2=L[i]
                if 80<=(D(e2)-D(e1)).days<=100 and e2 not in Q: Q[e2]=(e1,v2-v1)
    return {e:v for e,(s,v) in Q.items()}
def annual(fs):
    """{mali yıl sonu: değer} yıllık (≈365 gün) seriler; aynı dönem için en son dosyalanan kayıt"""
    best={}
    for f in fs:
        if 'start' not in f or not f.get('form','').startswith(('10-K','20-F','40-F')): continue
        if 350<=(D(f['end'])-D(f['start'])).days<=380:
            if f['end'] not in best or f['filed']>best[f['end']]['filed']: best[f['end']]=f
    return {e:f['val'] for e,f in best.items()}
def instants(fs):
    """{tarih: değer} bilanço kalemleri (anlık); aynı tarih için en son dosyalanan"""
    best={}
    for f in fs:
        if 'start' in f: continue
        if f['end'] not in best or f['filed']>best[f['end']]['filed']: best[f['end']]=f
    return {e:f['val'] for e,f in best.items()}
def yearly(g):
    """Son 6 mali yıl: gelir tablosu, nakit akışı ve yıl sonu bilanço özeti (liste, en yeni başta)."""
    F=lambda names,unit='USD':_facts(g,names,unit)
    rev=annual(F(['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax','Revenue']))
    if not rev: return []
    gp=annual(F(['GrossProfit'])); oi=annual(F(['OperatingIncomeLoss','ProfitLossFromOperatingActivities'])); ni=annual(F(['NetIncomeLoss','ProfitLoss','ProfitLossAttributableToOwnersOfParent']))
    eps=annual(F(['EarningsPerShareDiluted','EarningsPerShareBasicAndDiluted','EarningsPerShareBasic','DilutedEarningsLossPerShare'],'USD/shares'))
    ocf=annual(F(['NetCashProvidedByUsedInOperatingActivities','NetCashProvidedByUsedInOperatingActivitiesContinuingOperations','CashFlowsFromUsedInOperatingActivities']))
    cap=capex(g,annual)
    c1=instants(F(['CashAndCashEquivalentsAtCarryingValue','CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents','CashAndCashEquivalents'])); c2=instants(F(['ShortTermInvestments','MarketableSecuritiesCurrent','AvailableForSaleSecuritiesDebtSecuritiesCurrent']))
    d1=instants(F(['LongTermDebtNoncurrent','LongTermDebt'])); d2=instants(F(['LongTermDebtCurrent','DebtCurrent']))
    eq=instants(F(['StockholdersEquity','StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest','Equity'])); ta=instants(F(['Assets'])); tl=instants(F(['Liabilities']))
    nz=lambda v: None if v is None or (isinstance(v,float) and v!=v) else float(v)
    ends=sorted(rev,reverse=True)[:6]; out=[]
    for i,e in enumerate(ends):
        r=rev[e]; pv=rev.get(ends[i+1]) if i+1<len(ends) else None; g_=lambda d: d.get(e)
        cs=(c1.get(e) or 0)+(c2.get(e) or 0) if (e in c1 or e in c2) else None; db=(d1.get(e) or 0)+(d2.get(e) or 0) if (e in d1 or e in d2) else None
        out.append(dict(y=e[:7],rev=nz(r),yoy=nz((r/pv-1)*100) if pv and pv>0 else None,gm=nz(gp[e]/r*100) if e in gp and r else None,om=nz(oi[e]/r*100) if e in oi and r else None,
            ni=nz(g_(ni)),eps=nz(g_(eps)),ocf=nz(g_(ocf)),fcf=nz(ocf[e]-cap[e]) if e in ocf and e in cap else None,cash=nz(cs),debt=nz(db),equity=nz(g_(eq)),assets=nz(g_(ta)),liab=nz(g_(tl))))
    return out[:5]
def instant(fs):
    fs=[f for f in fs if 'start' not in f]
    if not fs: return np.nan
    f=max(fs,key=lambda f:(f['end'],f['filed'])); return f['val']
def instant_taze(fs,ref,gun=400):
    """instant gibi; ama kalemin son değeri en güncel bilanço tarihinden (ref) `gun` günden eskiyse NaN. Şirket bir kalemi yazmayı bırakınca
    yıllar önceki değerin toplanmasını önler (uzun vade kolu bulgusu 22 Ara: INCY, HHH). Sınır 400 gün: birçok şirket borç/yatırım kalemini yalnız
    yıllık raporda verir (TMUS, CVS, ABBV ...); 100 günlük sınır bu borçları sıfırlıyordu (secfix_etki 1. koşu, 102 hissede borç düştü)."""
    fs=[f for f in fs if 'start' not in f]
    if not fs: return np.nan
    f=max(fs,key=lambda f:(f['end'],f['filed']))
    if ref and (D(ref)-D(f['end'])).days>gun: return np.nan
    return f['val']
def get(t):
    c=CIK.get(t)
    if not c: return t,None
    sub=_get(f'https://data.sec.gov/submissions/CIK{c:010d}.json')
    if not sub or t not in sub.get('tickers',[]): return t,dict(err='cik doğrulanamadı')
    cf_=_get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
    if not cf_: return t,dict(err='companyfacts yok')
    g=cf_['facts'].get('us-gaap',{}) or cf_['facts'].get('ifrs-full',{}); dei=cf_['facts'].get('dei',{})
    rev=quarterly(_facts(g,['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax','Revenue']))
    if not rev: return t,dict(err='gelir yok (yabancı/IFRS)')
    gp=quarterly(_facts(g,['GrossProfit'])); oi=quarterly(_facts(g,['OperatingIncomeLoss','ProfitLossFromOperatingActivities']))
    ni=quarterly(_facts(g,['NetIncomeLoss','ProfitLoss','ProfitLossAttributableToOwnersOfParent']))
    eps=quarterly(_facts(g,['EarningsPerShareDiluted','EarningsPerShareBasicAndDiluted','EarningsPerShareBasic','DilutedEarningsLossPerShare'],'USD/shares'),derive=True)
    ocf=quarterly(_facts(g,['NetCashProvidedByUsedInOperatingActivities','NetCashProvidedByUsedInOperatingActivitiesContinuingOperations','CashFlowsFromUsedInOperatingActivities']))
    cap=capex(g,quarterly)
    da=quarterly(_facts(g,['DepreciationDepletionAndAmortization','DepreciationAndAmortization','DepreciationAmortizationAndAccretionNet','Depreciation']))
    ends=sorted(rev,reverse=True)[:8]
    def near(d,e):   # aynı çeyrek sonu (±10 gün)
        for k,v in d.items():
            if abs((D(k)-D(e)).days)<=10: return v
        return np.nan
    rows=[]
    for i,e in enumerate(ends[:5]):
        r=rev[e]; prev=next((rev[k] for k in rev if 350<=(D(e)-D(k)).days<=380),np.nan)
        o=near(oi,e); dd=near(da,e); oc=near(ocf,e); cp=near(cap,e)
        rows.append(dict(q=e[:7],rev=r,yoy=(r/prev-1)*100 if prev and pd.notna(prev) and prev>0 else np.nan,
                         gm=near(gp,e)/r*100 if r else np.nan,om=o/r*100 if r and pd.notna(o) else np.nan,ni=near(ni,e),eps=near(eps,e),
                         fcf=oc-cp if pd.notna(oc) and pd.notna(cp) else np.nan,capy=pd.isna(cp),fcf0=oc-(cp if pd.notna(cp) else 0) if pd.notna(oc) else np.nan,ebitda=o+dd if pd.notna(o) and pd.notna(dd) else np.nan))
    Q=pd.DataFrame(rows)
    shf=[f for f in _facts(dei,['EntityCommonStockSharesOutstanding'],'shares') if 'start' not in f]
    sh=np.nan; sh_t=None
    if shf:   # çok sınıflı hisselerde aynı tarihteki tüm sınıfları topla
        le=max(f['end'] for f in shf); lf=max(f['filed'] for f in shf if f['end']==le)
        sh=sum(f['val'] for f in shf if f['end']==le and f['filed']==lf); sh_t=le
    wd=quarterly(_facts(g,['WeightedAverageNumberOfDilutedSharesOutstanding'],'shares'),derive=False)
    if wd:
        w=wd[max(wd)]
        if pd.isna(sh) or sh<0.5*w or sh>2*w or (sh_t and (D(max(wd))-D(sh_t)).days>400): sh=w; sh_t=max(wd)   # dei eksik/tek sınıf/yıllardır güncellenmemiş (CMCSA 2009, ATRO 2023) ise seyreltilmiş ortalama
    # bilanço kalemleri: yalnız en güncel bilanço tarihine yakın (≤400 gün) değerler; şirketin bıraktığı kalemin eski değeri toplanmaz
    bs=[f['end'] for n in ('StockholdersEquity','StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest','Equity','Assets') for f in _facts(g,[n]) if 'start' not in f]
    ref=max(bs) if bs else None
    # aday etiketler: _facts en güncel tarihli etiketi seçer; borcu "LongTermDebtAndCapitalLeaseObligations…" ile bildiren şirketler (RTX, KHC, CVS ...)
    # eski listede yoktu, eski kod bu yüzden yıllar önceki etiketi topluyordu (secfix_etiket teşhisi, 23 Ara)
    cash=np.nansum([instant_taze(_facts(g,['CashAndCashEquivalentsAtCarryingValue','CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents','CashAndCashEquivalents']),ref),
                    instant_taze(_facts(g,['ShortTermInvestments','MarketableSecuritiesCurrent','AvailableForSaleSecuritiesDebtSecuritiesCurrent','DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent']),ref)])
    d1=instant_taze(_facts(g,['LongTermDebtNoncurrent','LongTermDebt','LongTermDebtAndCapitalLeaseObligations']),ref)
    d2=instant_taze(_facts(g,['LongTermDebtCurrent','DebtCurrent','LongTermDebtAndCapitalLeaseObligationsCurrent']),ref)
    if pd.isna(d1) and pd.isna(d2):   # ayrık kalem yoksa güncel toplam borç etiketi (SMCI, SOFI ...)
        d1=instant_taze(_facts(g,['LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities','DebtLongtermAndShorttermCombinedAmount','DebtInstrumentCarryingAmount']),ref)
    debt=np.nansum([d1,d2])
    eq=instant(_facts(g,['StockholdersEquity','StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest','Equity']))
    s4=lambda col: Q[col].iloc[:4].sum() if len(Q)>=4 and Q[col].iloc[:4].notna().all() else np.nan
    try: Y=yearly(g)
    except Exception: Y=[]
    cap_eksik=bool(len(Q)<4 or Q.capy.iloc[:4].any()); fcf0=s4('fcf0'); Q=Q.drop(columns=['capy','fcf0'])   # fcf0 = eski yöntem (yatırım harcaması okunamazsa 0 sayılır)
    return t,dict(t=t,src='SEC',capv=CAPV,cap_eksik=cap_eksik,fcf_ttm_isl=fcf0,sic=sub.get('sicDescription') or '',ad=sub.get('name') or '',Y=Y,Q=Q,shares=sh,shares_ham=sh,shares_t=sh_t,cash=cash,debt=debt,equity=eq,rev_ttm=s4('rev'),ni_ttm=s4('ni'),fcf_ttm=s4('fcf'),ebitda_ttm=s4('ebitda'),eps_ttm=s4('eps'),last=ends[0])
def refresh(T,old,maxage=100,force=False):
    """yalnız eski (son çeyrek sonu > maxage gün) veya SEC dışı kayıtları yeniler"""
    today=date.today(); todo=[]
    for t in T:
        v=old.get(t)
        if t not in CIK: continue
        if force or not v or v.get('src')!='SEC' or 'Y' not in v or v.get('capv')!=CAPV or (today-D(v['last'])).days>maxage: todo.append(t)
    out={}
    def job(t):
        time.sleep(0.15); return get(t)
    with cf.ThreadPoolExecutor(5) as ex:
        for t,v in ex.map(job,todo):
            if v and 'Q' in v and not v['Q'].empty: out[t]=v
    bolunme_uygula({**{t:old[t] for t in T if t in old}, **out})
    return out,len(todo)
def bolunmeler(T):
    """Yahoo'dan son 2 yılın hisse bölünmeleri: {t: [(tarih 'YYYY-MM-DD', oran), ...]}. Hata olursa o hisse boş (düzeltme yapılmaz)."""
    out={}
    try: import yfinance as yf
    except Exception: return out
    for i in range(0,len(T),50):
        part=T[i:i+50]
        try: x=yf.download(part,period='2y',interval='1d',auto_adjust=False,actions=True,group_by='ticker',progress=False,threads=True)
        except Exception as e: print('bölünme indirilemedi',type(e).__name__); continue
        for t in part:
            try:
                s_=(x[t] if len(part)>1 else x)['Stock Splits'].dropna(); s_=s_[s_>0]
                out[t]=[(str(g.date()),float(v)) for g,v in s_.items() if v>=1.5 or v<=2/3]   # gerçek bölünme / birleştirme; Yahoo yan şirket ayrılmasını küçük oranlı 'bölünme' yazabiliyor (CMCSA 1,067)
            except Exception: pass
    return out
def bolunme_uygula(F):
    """Hisse sayısını, sayının tarihinden (shares_t) SONRAKİ bölünmelerle çarpar (uzun vade kolu bulgusu 22 Ara: SITM 3'e bölündükten sonra
    ilk bilançoya kadar eski sayı kalıyordu, piyasa değeri 1/3 okunuyordu). Her çalışmada shares_ham'dan yeniden hesaplanır (iki kez uygulanmaz)."""
    T=[t for t,v in F.items() if v and v.get('src')=='SEC' and v.get('shares_t') and pd.notna(v.get('shares_ham',np.nan))]
    if not T: return 0
    B=bolunmeler(T); n=0
    for t in T:
        v=F[t]; m=1.0
        for g,r in B.get(t,[]):
            if g>v['shares_t']: m*=r
        v['shares']=v['shares_ham']*m; v['bolunme_carpan']=m; n+=m!=1.0
    if n: print('bölünme düzeltmesi:',n,'hisse')
    return n
if __name__=='__main__':
    t=sys.argv[1] if len(sys.argv)>1 else 'AAPL'; r=get(t)[1]; print({k:v for k,v in r.items() if k!='Q'}); print(r['Q'])
