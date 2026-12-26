"""Büyüme Radarı sınaması için SEC companyfacts indirme (gelir, sulandırılmış hisse, nakit akışı) — filed + accn ile."""
import sys, os, json, time, gzip, pickle, urllib.request, concurrent.futures as cf
ENG='/home/user/piyasa-app/engine'
UA={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot)','Accept-Encoding':'gzip'}
REV=['RevenueFromContractWithCustomerExcludingAssessedTax','Revenues','SalesRevenueNet','RevenueFromContractWithCustomerIncludingAssessedTax','Revenue']
OCF=['NetCashProvidedByUsedInOperatingActivities','NetCashProvidedByUsedInOperatingActivitiesContinuingOperations']
CAP=['PaymentsToAcquirePropertyPlantAndEquipment','PaymentsToAcquireProductiveAssets','PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities',
     'PaymentsToAcquireOilAndGasPropertyAndEquipment','PaymentsToAcquireOilAndGasProperty','PaymentsToAcquireOtherPropertyPlantAndEquipment']
SH=['WeightedAverageNumberOfDilutedSharesOutstanding','WeightedAverageNumberOfSharesOutstandingBasic']
KEEP=set(REV+OCF+CAP+SH)
def get(url):
    for i in range(4):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=40); b=r.read()
            if r.headers.get('Content-Encoding')=='gzip': b=gzip.decompress(b)
            return json.loads(b)
        except urllib.error.HTTPError as e:
            if e.code in (429,503): time.sleep(2+3*i); continue
            return None
        except Exception: time.sleep(1+i)
    return None
def job(a):
    t,c=a; time.sleep(0.12)
    j=get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
    if not j: return t,None
    g=j['facts'].get('us-gaap',{})
    return t,{k:{u:[{x:f.get(x) for x in ('start','end','val','filed','form','accn','fp','fy')} for f in L if str(f.get('form','')).startswith(('10-Q','10-K'))]
                 for u,L in v['units'].items()} for k,v in g.items() if k in KEEP}
def indir(TC,fn):
    C=pickle.load(open(fn,'rb')) if os.path.exists(fn) else {}
    todo=[(t,c) for t,c in TC if t not in C]
    with cf.ThreadPoolExecutor(4) as ex:
        for t,v in ex.map(job,todo):
            if v is not None: C[t]=v
    pickle.dump(C,open(fn,'wb')); return C
