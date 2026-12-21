import json,re,urllib.request,time,pandas as pd,xml.etree.ElementTree as ET
from indir import get,UA
U=pd.read_pickle('/home/user/cache/U.pkl');B=U[(U.ay==U.ay.max())&U.D7&~U.yazilim];O=[];hata=0
import concurrent.futures as cf
from indir import bekle
def bir(r):
    global hata
    j=get(f'https://data.sec.gov/submissions/CIK{r.cik:010d}.json',.12)
    if not isinstance(j,dict): hata+=1;return
    f=j['filings']['recent'];ki={};top=0
    for a,d,ac,doc in zip(f['form'],f['filingDate'],f['accessionNumber'],f['primaryDocument']):
        if a!='4' or d<'2026-06-21': continue
        u=f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{ac.replace('-','')}/{doc.split('/')[-1]}"
        bekle(.125)
        try: x=ET.fromstring(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA['User-Agent']}),timeout=30).read())
        except Exception: hata+=1;continue
        pass
        if not any((x.findtext('.//'+k) or '').strip().lower() in('1','true') for k in('isDirector','isOfficer')): continue
        for t in x.iter('nonDerivativeTransaction'):
            if t.findtext('.//transactionCode')=='P' and t.findtext('.//transactionAcquiredDisposedCode/value')=='A':
                v=float(t.findtext('.//transactionShares/value') or 0)*float(t.findtext('.//transactionPricePerShare/value') or 0)
                if v>0: n=x.findtext('.//rptOwnerCik');ki[n]=ki.get(n,0)+v;top+=v
    O.append(dict(t=r.t,D7=r.D7,fs2=round(r.fs2,2),pd=round(r.pd/1e9,2),z5y=round(r.z5y,2),gq=round(r.gq,2),kisi=len(ki),alim_bin=round(top/1e3)))
list(cf.ThreadPoolExecutor(8).map(bir,[r for _,r in B.iterrows()]))
D=pd.DataFrame(O);D.to_csv('guncel_iceriden.csv',index=False);print('bakilan',len(D),'hata',hata);print(D[(D.kisi>=2)&(D.alim_bin>=100)].sort_values('fs2',ascending=False).to_string())
