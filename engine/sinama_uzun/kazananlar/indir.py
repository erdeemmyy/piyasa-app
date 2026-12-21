import sys,json,time,gzip,pickle,urllib.request,urllib.error,concurrent.futures as cf,threading,os
C='/home/user/cache/'; ENG='/home/user/piyasa-app/engine/'
UA={'User-Agent':'Mozilla/5.0 (research-bot)','Accept-Encoding':'gzip'}
lock=threading.Lock(); son=[0.0]
def bekle(d):
    with lock:
        w=son[0]+d-time.time()
        if w>0: time.sleep(w)
        son[0]=time.time()
def get(u,d):
    for i in range(5):
        bekle(d)
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60);b=r.read()
            if b[:2]==b'\x1f\x8b': b=gzip.decompress(b)
            return json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code==404: return 404
            time.sleep(5*(i+1))
        except Exception: time.sleep(2+i)
    return None
def live():
    a=json.load(open(ENG+'all_syms.json'));c=json.load(open(ENG+'cik_all.json'))
    m={v['ticker']:v['cik_str'] for v in c.values()}
    return {x['t']:m.get(x['t'].replace('.','-'),m.get(x['t'])) for x in a if not x['etf']}
TAG={'REV':['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax','SalesRevenueGoodsNet','SalesRevenueServicesNet','Revenue','RevenuesNetOfInterestExpense'],
'GP':['GrossProfit'],'COGS':['CostOfRevenue','CostOfGoodsAndServicesSold','CostOfGoodsSold','CostOfSales'],
'OP':['OperatingIncomeLoss','ProfitLossFromOperatingActivities'],'NI':['NetIncomeLoss','ProfitLoss'],
'OCF':['NetCashProvidedByUsedInOperatingActivities','NetCashProvidedByUsedInOperatingActivitiesContinuingOperations','CashFlowsFromUsedInOperatingActivities'],
'CAP':['PaymentsToAcquirePropertyPlantAndEquipment','PaymentsToAcquireProductiveAssets','PaymentsToAcquireOilAndGasPropertyAndEquipment','PaymentsToAcquireOtherPropertyPlantAndEquipment','PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities'],
'RD':['ResearchAndDevelopmentExpense','ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost'],
'CASH':['CashAndCashEquivalentsAtCarryingValue','CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents','CashAndCashEquivalents'],'STI':['ShortTermInvestments','MarketableSecuritiesCurrent','AvailableForSaleSecuritiesDebtSecuritiesCurrent'],
'DEBT':['LongTermDebtNoncurrent','LongTermDebt','ConvertibleNotesPayableNoncurrent','LongTermBorrowings'],'DEBTC':['LongTermDebtCurrent','DebtCurrent','ShortTermBorrowings'],
'AST':['Assets'],'EQ':['StockholdersEquity','StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest','Equity'],
'INV':['InventoryNet','Inventories'],'RPO':['RevenueRemainingPerformanceObligation'],
'DR':['ContractWithCustomerLiabilityCurrent','DeferredRevenueCurrent','ContractWithCustomerLiability','DeferredRevenue'],
'SH':['WeightedAverageNumberOfDilutedSharesOutstanding','WeightedAverageNumberOfSharesOutstandingBasic','WeightedAverageNumberOfShareOutstandingBasicAndDiluted','AdjustedWeightedAverageShares','WeightedAverageShares'],
'SO':['EntityCommonStockSharesOutstanding','CommonStockSharesOutstanding','NumberOfSharesOutstanding'],'FLOAT':['EntityPublicFloat'],'SBC':['ShareBasedCompensation'],'BUYB':['PaymentsForRepurchaseOfCommonStock']}
INV={t:(k,i) for k,L in TAG.items() for i,t in enumerate(L)}
def facts(c):
    j=get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json',0.13)
    if j==404: return c,{}
    if not j: return c,None
    o=[]
    for ns,g in j.get('facts',{}).items():
        for t,v in g.items():
            if t not in INV: continue
            k,i=INV[t]
            for u,L in v['units'].items():
                if u not in('shares',) and not(len(u)==3 and u.isupper()): continue
                # yalniz ilk bildirilen (start,end) degeri
                il={}
                for f in L:
                    if not str(f.get('form','')).startswith(('10-','20-F','40-F','6-K','8-K')): continue
                    q=(f.get('start'),f['end'])
                    if q not in il or f['filed']<il[q][1]: il[q]=(f['val'],f['filed'],f['form'])
                o+=[(k,i,u,q[0],q[1],*r) for q,r in il.items()]
    return c,{'ad':j.get('entityName'),'f':o}
def sub(c):
    j=get(f'https://data.sec.gov/submissions/CIK{c:010d}.json',0.13)
    if j==404: return c,{}
    if not j: return c,None
    r=j['filings']['recent']
    return c,{'sic':j.get('sic'),'sd':j.get('sicDescription'),'ad':j.get('name'),'tk':j.get('tickers'),'eski':j.get('formerNames'),'son':(r['filingDate'] or [None])[0],'ilk':j['filings']['recent']['filingDate'][-1:] ,'ek':[(x['filingFrom'],x['filingTo']) for x in j['filings']['files']],
     'fl':[(a,b,i) for a,b,i in zip(r['form'],r['filingDate'],r['items']) if a in('4','15-12B','15-12G','15-15D','25','25-NSE','DEFM14A','PREM14A','SC TO-T','SC 14D9','S-1','424B4','S-3','SC 13D','SCHEDULE 13D','NT 10-K','NT 10-Q') or (a=='8-K' and any(z in i for z in('1.03','2.01','3.01','5.01')))]}
def px(t):
    j=get(f"https://query1.finance.yahoo.com/v8/finance/chart/{t.replace('.','-')}?period1=1009843200&period2=1797900000&interval=1wk&events=split",0.12)
    if j==404: return t,{}
    if not j: return t,None
    r=j['chart']['result']
    if not r or 'timestamp' not in r[0]: return t,{}
    r=r[0];q=r['indicators']['quote'][0]
    return t,{'ts':r['timestamp'],'c':q['close'],'v':q['volume'],'h':q['high'],'adj':r['indicators']['adjclose'][0]['adjclose'],'sp':[(s['date'],s['numerator'],s['denominator']) for s in r.get('events',{}).get('splits',{}).values()],'cur':r['meta'].get('currency')}
def kos(ad,fn,L):
    p=C+ad+'.pkl'; D=pickle.load(open(p,'rb')) if os.path.exists(p) else {}
    L=[x for x in L if x not in D]; t0=time.time(); print(ad,'kalan',len(L),flush=True)
    with cf.ThreadPoolExecutor(8) as ex:
        for n,(k,v) in enumerate(ex.map(fn,L),1):
            if v is not None: D[k]=v
            if n%1000==0: pickle.dump(D,open(p,'wb')); print(ad,n,int(time.time()-t0),flush=True)
    pickle.dump(D,open(p,'wb')); print(ad,'bitti',len(D),int(time.time()-t0),flush=True)
def frames():
    S={}
    for y in range(2009,2025):
        for t,per in (('Assets','I'),('NetIncomeLoss','')):
            for q in (1,2,3,4):
                j=get(f'https://data.sec.gov/api/xbrl/frames/us-gaap/{t}/USD/CY{y}Q{q}{per}.json',0.15)
                if isinstance(j,dict):
                    for d in j['data']: S.setdefault(d['cik'],[d['entityName'],y,y]); S[d['cik']][2]=y
    pickle.dump(S,open(C+'frames.pkl','wb')); print('frames',len(S),flush=True); return S
if __name__=='__main__':
    w=sys.argv[1]; T=live(); L=sorted({c for c in T.values() if c})
    if w=='px': kos('px',px,['SPY','QQQ','IWM']+list(T))
    if w=='sec':
        S=frames(); kos('facts',facts,L); 
        K=[c for c in S if c not in set(L)]; print('listede olmayan',len(K),flush=True)
        kos('sub',sub,L+K); kos('facts_x',facts,K)
