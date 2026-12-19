"""Motor-ABD sınaması 3: temel skor (wl_fund.fscore) gelecekteki getiriyi sıralıyor mu, hangi temel etkenler işe yarıyor?
Zamanında bilinen veri: SEC companyfacts kayıtları yalnız 'filed' ≤ tarih olanlarla kullanılır (ileriye bakma yok).
Her ay sonu (2019-06 … ) evrendeki her hisse için: mevcut fscore + aday etkenler hesaplanır; sonraki 6 ve 12 ay SPY'ye göre fazla getiri ölçülür.
Değerlendirme: aylık Spearman sıra korelasyonu (IC) ortalaması ve üst %20 – evren farkı; iki dönem (≤2022 / ≥2023).
Uyarı: evren bugünün listesidir (hayatta kalma yanlılığı) — mutlak getiriler şişik, sıralama karşılaştırması daha güvenilir.
Çıktı: sinama_abd/sonuc_temel.json, temel_panel.csv"""
import os, sys, json, time, pickle, datetime as dt, concurrent.futures as cf
import numpy as np, pandas as pd, requests
HERE=os.path.dirname(os.path.abspath(__file__)); ENG=os.path.dirname(HERE); sys.path.insert(0,ENG); os.chdir(ENG)
import sec_fund as SF
from wl_fund import fscore
from wl_list import WL, SCAN, SECTOR, SCAN_SECTOR
ETF={'DRAM','NASA','ARKK','ARKG','GLD'}
REV=['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax','Revenue']
GP=['GrossProfit']; OI=['OperatingIncomeLoss','ProfitLossFromOperatingActivities']; NI=['NetIncomeLoss','ProfitLoss','ProfitLossAttributableToOwnersOfParent']
OCF=['NetCashProvidedByUsedInOperatingActivities','NetCashProvidedByUsedInOperatingActivitiesContinuingOperations','CashFlowsFromUsedInOperatingActivities']
CAP=['PaymentsToAcquirePropertyPlantAndEquipment','PaymentsToAcquireProductiveAssets','PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities']
DA=['DepreciationDepletionAndAmortization','DepreciationAndAmortization','DepreciationAmortizationAndAccretionNet','Depreciation']
C1=['CashAndCashEquivalentsAtCarryingValue','CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents','CashAndCashEquivalents']; C2=['ShortTermInvestments','MarketableSecuritiesCurrent','AvailableForSaleSecuritiesDebtSecuritiesCurrent']
D1=['LongTermDebtNoncurrent','LongTermDebt']; D2=['LongTermDebtCurrent','DebtCurrent']; EQ=['StockholdersEquity','StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest','Equity']
WD=['WeightedAverageNumberOfDilutedSharesOutstanding']
GEREK=set(REV+GP+OI+NI+OCF+CAP+SF.CAP_OG+SF.CAP_DIGER+DA+C1+C2+D1+D2+EQ+WD)

def sec_indir(T):
    fn=os.path.join(HERE,'sec_facts.pkl'); C=pickle.load(open(fn,'rb')) if os.path.exists(fn) else {}
    def job(t):
        c=SF.CIK.get(t)
        if not c: return t,None
        time.sleep(0.15); j=SF._get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
        if not j: return t,None
        g=j['facts'].get('us-gaap',{}) or j['facts'].get('ifrs-full',{}); dei=j['facts'].get('dei',{})
        keep={k:{'units':{u:[{x:f[x] for x in ('start','end','val','filed','form') if x in f} for f in L] for u,L in v['units'].items()}} for k,v in g.items() if k in GEREK}
        sh={'EntityCommonStockSharesOutstanding':dei['EntityCommonStockSharesOutstanding']} if 'EntityCommonStockSharesOutstanding' in dei else {}
        return t,dict(g=keep,dei=sh)
    todo=[t for t in T if t not in C]
    with cf.ThreadPoolExecutor(4) as ex:
        for t,v in ex.map(job,todo):
            if v: C[t]=v
    pickle.dump(C,open(fn,'wb')); return C

def pit(g,asof):
    return {k:{'units':{u:[f for f in L if f['filed']<=asof] for u,L in v['units'].items()}} for k,v in g.items()}

def anlik(g,asof,t):
    """sec_fund.get ile aynı yapı, yalnız asof'a kadar dosyalanmış kayıtlarla."""
    g=pit(g,asof); F=lambda n,u='USD':SF._facts(g,n,u)
    rev=SF.quarterly(F(REV))
    if not rev: return None
    ends=sorted(rev,reverse=True)[:9]
    if (dt.date.fromisoformat(asof)-dt.date.fromisoformat(ends[0])).days>200: return None
    gp=SF.quarterly(F(GP)); oi=SF.quarterly(F(OI)); ni=SF.quarterly(F(NI)); ocf=SF.quarterly(F(OCF)); cap=SF.capex(g,SF.quarterly); da=SF.quarterly(F(DA))
    def near(d,e):
        for k,v in d.items():
            if abs((SF.D(k)-SF.D(e)).days)<=10: return v
        return np.nan
    rows=[]
    for e in ends[:5]:
        r=rev[e]; prev=next((rev[k] for k in rev if 350<=(SF.D(e)-SF.D(k)).days<=380),np.nan)
        o=near(oi,e); d_=near(da,e); oc=near(ocf,e); cp=near(cap,e)
        rows.append(dict(q=e[:7],rev=r,yoy=(r/prev-1)*100 if prev and pd.notna(prev) and prev>0 else np.nan,gm=near(gp,e)/r*100 if r else np.nan,
                         om=o/r*100 if r and pd.notna(o) else np.nan,ni=near(ni,e),fcf=oc-(cp if pd.notna(cp) else 0) if pd.notna(oc) else np.nan,ebitda=o+d_ if pd.notna(o) and pd.notna(d_) else np.nan))
    Q=pd.DataFrame(rows)
    wd=SF.quarterly(F(WD,'shares'),derive=False); sh=np.nan; sh4=np.nan
    if wd:
        k=sorted(wd,reverse=True); sh=wd[k[0]]; sh4=next((wd[x] for x in k if 350<=(SF.D(k[0])-SF.D(x)).days<=380),np.nan)
    cash=np.nansum([SF.instant(F(C1)),SF.instant(F(C2))]); debt=np.nansum([SF.instant(F(D1)),SF.instant(F(D2))]); eq=SF.instant(F(EQ))
    s4=lambda col: Q[col].iloc[:4].sum() if len(Q)>=4 and Q[col].iloc[:4].notna().all() else np.nan
    return dict(t=t,Q=Q,shares=sh,sh4=sh4,cash=cash,debt=debt,equity=eq,rev_ttm=s4('rev'),ni_ttm=s4('ni'),fcf_ttm=s4('fcf'),ebitda_ttm=s4('ebitda'))

def fiyatlar(T):
    fn=os.path.join(HERE,'fiyat_8y.pkl')
    if os.path.exists(fn): return pd.read_pickle(fn)
    import yfinance as yf; P={}
    for i in range(0,len(T),50):
        x=yf.download(T[i:i+50],period='8y',interval='1d',auto_adjust=False,actions=True,group_by='ticker',progress=False,threads=True)
        for t in T[i:i+50]:
            try:
                d=x[t][['Close','Adj Close','Stock Splits']].dropna(subset=['Close'])
                if len(d)>250: P[t]=d
            except Exception: pass
    pd.to_pickle(P,fn); return P

def hisse(args):
    t,v,p,spy,tarihler=args; out=[]
    try:
        sp=p['Stock Splits'].replace(0,1.0).fillna(1.0); sonra=sp[::-1].cumprod()[::-1].shift(-1).fillna(1.0)   # o günden sonraki bölünmelerin çarpımı
        ham=p.Close*sonra; adj=p['Adj Close']
        for d in tarihler:
            if d<p.index[0]+pd.Timedelta(days=30) or d>p.index[-1]: continue
            i=p.index.searchsorted(d,side='right')-1; px=float(ham.iloc[i]); a0=float(adj.iloc[i])
            f=anlik(v['g'],str(d.date()),t)
            if not f or pd.isna(f['shares']): continue
            s,fd=fscore(f,px)
            if pd.isna(s): continue
            Q=f['Q']; L=Q.iloc[0]
            def ileri(m):
                j=p.index.searchsorted(d+pd.DateOffset(months=m))
                if j>=len(p): return np.nan
                k0=spy.index.searchsorted(d,side='right')-1; k1=spy.index.searchsorted(p.index[j])
                if k1>=len(spy): return np.nan
                return (float(adj.iloc[j])/a0-1)-(float(spy.iloc[k1])/float(spy.iloc[k0])-1)
            yoy1=Q.yoy.iloc[1] if len(Q)>1 else np.nan
            fcfm=f['fcf_ttm']/f['rev_ttm']*100 if pd.notna(f['fcf_ttm']) and f['rev_ttm'] else np.nan
            out.append(dict(t=t,tarih=str(d.date()),sektor=SCAN_SECTOR.get(t) or SECTOR.get(t,''),fs=s,mcap=fd.get('mcap'),
                yoy=L.yoy,ivme=L.yoy-yoy1 if pd.notna(L.yoy) and pd.notna(yoy1) else np.nan,om=L.om,gm=L.gm,fcfm=fcfm,
                r40=(L.yoy+fcfm) if pd.notna(L.yoy) and pd.notna(fcfm) else np.nan,
                ps=fd.get('ps'),evs=fd.get('evs'),fcfy=(f['fcf_ttm']/fd['mcap']*100) if fd.get('mcap') and pd.notna(f['fcf_ttm']) else np.nan,
                ey=(f['ni_ttm']/fd['mcap']*100) if fd.get('mcap') and pd.notna(f['ni_ttm']) else np.nan,
                seyrelme=(f['shares']/f['sh4']-1)*100 if pd.notna(f['sh4']) and f['sh4'] else np.nan,
                netnakit=(fd['netcash']/fd['mcap']*100) if fd.get('mcap') and pd.notna(fd.get('netcash',np.nan)) else np.nan,
                r6=ileri(6),r12=ileri(12)))
    except Exception as ex: print('hata',t,type(ex).__name__,ex)
    return out

# etken yönü: +1 yüksek iyi, -1 düşük iyi (değerleme oranları ve seyrelme)
ETKEN={'fs':1,'yoy':1,'ivme':1,'om':1,'gm':1,'fcfm':1,'r40':1,'ps':-1,'evs':-1,'fcfy':1,'ey':1,'seyrelme':-1,'netnakit':1}
def nw_t(x,lag):
    """Newey-West (Bartlett) t değeri: ortalamanın sıfırdan farkı; çakışan getiriler (6/12 ay) için gecikme = ufuk − 1 (D04, Algoritma sınama 19 Ara)."""
    x=np.asarray(x,float); x=x[np.isfinite(x)]; n=len(x)
    if n<3: return None
    e=x-x.mean(); v=(e@e)/n
    for k in range(1,min(lag,n-1)+1): v+=2*(1-k/(lag+1))*(e[k:]@e[:-k])/n
    return round(float(x.mean()/np.sqrt(v/n)),2) if v>0 else None

def degerlendir(X,col,yon,hedef):
    ic=[]; ust=[]
    for d,g in X.groupby('tarih'):
        g=g[[col,hedef]].dropna()
        if len(g)<40: continue
        ic.append(g[col].rank().corr(g[hedef].rank())*yon)
        q=g[col].rank(pct=True) if yon>0 else (-g[col]).rank(pct=True)
        ust.append(g[hedef][q>=0.8].mean()-g[hedef].mean())
    if not ic: return None
    ic=np.array(ic); ust=np.array(ust)
    return dict(ic=round(float(ic.mean()),4),ic_t=round(float(ic.mean()/(ic.std(ddof=1)/np.sqrt(len(ic)))),2) if len(ic)>2 else None,ic_t_nw=nw_t(ic,{'r6':5,'r12':11}.get(hedef,0)),ust20=round(float(np.nanmean(ust))*100,2),ay=len(ic))   # kararlarda ic_t_nw kullanılır (ic_t çakışmayı yok sayar, şişik)

if __name__=='__main__':
    t0=time.time()
    T=[t for t in dict.fromkeys(WL+SCAN) if t not in ETF]
    C=sec_indir(T); P=fiyatlar(list(C)+['SPY']); spy=P['SPY']['Adj Close']
    print(len(C),'SEC,',len(P),'fiyat',round(time.time()-t0),'sn')
    tarihler=list(pd.date_range('2019-06-30','2026-06-30',freq='ME'))
    with cf.ProcessPoolExecutor() as ex: res=[r for L in ex.map(hisse,[(t,C[t],P[t],spy,tarihler) for t in C if t in P],chunksize=2) for r in L]
    X=pd.DataFrame(res); X.to_csv(os.path.join(HERE,'temel_panel.csv.gz'),index=False)
    # sektör içi yüzdelik (değerleme oranları sektöre göre değişir)
    for c in ('ps','evs','fcfy','ey'):
        X[c+'_sek']=X.groupby(['tarih','sektor'])[c].rank(pct=True)
        ETKEN[c+'_sek']=ETKEN[c]
    pr=lambda c,asc=True: X.groupby('tarih')[c].rank(pct=True,ascending=asc)
    X['fs2']=(pr('evs',False)+pr('yoy'))/2; ETKEN['fs2']=1          # temel2.py ile aynı tanım
    S=dict(tarih=str(dt.date.today()),gozlem=int(len(X)),hisse=int(X.t.nunique()),sure_sn=round(time.time()-t0))
    for h in ('r6','r12'):
        for ad,Y in (('tum',X),('d1',X[X.tarih<'2023-01-01']),('d2',X[X.tarih>='2023-01-01'])):
            S[f'{h}_{ad}']={c:degerlendir(Y,c,y,h) for c,y in ETKEN.items()}
    json.dump(S,open(os.path.join(HERE,'sonuc_temel.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
