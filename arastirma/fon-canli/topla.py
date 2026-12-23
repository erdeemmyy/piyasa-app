"""Canlı fon takibi ön çalışması (kol/analist, geçici; erdem onayı 23 Ara 2026 "Yönetici alımlarına da bak").
GitHub Actions'ta bir kez çalışır (www.sec.gov bulut oturumundan kapalı). Genel istemci adı; kişisel bilgi gönderilmez.
1) Son 10 iş gününün EDGAR günlük form dizini: Form 4, 13D/13G, 13F sayıları.
2) Son 5 günün Form 4 XML'leri: açık piyasa alım/satım (P/S), işlem tarihi, bildirim anı.
3) Son 5 günün 13D/13G belgeleri: olay tarihi, oran, başvuran.
4) ARK günlük pozisyon CSV erişimi.
5) Sınama için SEC içeriden işlem veri setleri (2016q1-2025q4): P (açık piyasa alım) satırları."""
import os, io, re, json, time, zipfile, datetime as dt, csv, gzip
import requests, xml.etree.ElementTree as ET
UA={'User-Agent':'Mozilla/5.0 (WatchlistResearch; research-bot) research-bot@users.noreply.github.com','Accept-Encoding':'gzip, deflate'}
OUT=os.path.dirname(os.path.abspath(__file__))+'/veri'; os.makedirs(OUT,exist_ok=True)
S=requests.Session(); S.headers.update(UA)
LOG=[]

def get(u,bin=False,tries=4):
    for i in range(tries):
        try:
            time.sleep(0.12)
            r=S.get(u,timeout=120)
            if r.status_code==200: return r.content if bin else r.text
            LOG.append((u,r.status_code))
            if r.status_code in (429,503,403): time.sleep(3+5*i); continue
            return None
        except Exception as e: LOG.append((u,str(e)[:80])); time.sleep(2+i)
    return None

def tx(e,path):
    x=e.find(path); return (x.text or '').strip() if x is not None and x.text else ''

# ---------- 1) günlük dizin ----------
gun=[]; d=dt.date.today()
while len(gun)<10:
    d-=dt.timedelta(days=1)
    if d.weekday()<5: gun.append(d)
idx={}; sayim={}
for g in gun:
    q=(g.month-1)//3+1
    t=get(f'https://www.sec.gov/Archives/edgar/daily-index/{g.year}/QTR{q}/form.{g:%Y%m%d}.idx')
    if not t: sayim[str(g)]=None; continue
    rows=[]
    for ln in t.splitlines():
        m=re.match(r'^(\S[\S ]*?)\s{2,}(.+?)\s{2,}(\d+)\s{2,}(\d{8})\s{2,}(\S+)\s*$',ln)
        if m: rows.append(dict(form=m.group(1).strip(),co=m.group(2).strip(),cik=m.group(3),date=m.group(4),fn=m.group(5)))
    idx[str(g)]=rows; c={}
    for r in rows:
        f=r['form']
        k='4' if f in('4','4/A') else '13D' if ('13D' in f and ('SC' in f or 'SCHEDULE' in f)) else '13G' if ('13G' in f and ('SC' in f or 'SCHEDULE' in f)) else '13F' if f.startswith('13F-HR') else None
        if k: c[k]=c.get(k,0)+1
    sayim[str(g)]=c
json.dump(sayim,open(OUT+'/gunluk_sayim.json','w'),indent=1)
print('günlük dizin',sayim)
son5=[str(g) for g in gun if idx.get(str(g))][:5]

# ---------- 2) Form 4 ----------
f4=[]; gor=set()
for g in son5:
    for r in idx[g]:
        if r['form']!='4' or r['fn'] in gor: continue
        gor.add(r['fn']); f4.append(r)
print('form4 dosya',len(f4))
F4=[]; t0=time.time()
for r in f4:
    if time.time()-t0>900: break
    t=get('https://www.sec.gov/Archives/'+r['fn'])
    if not t: continue
    m=re.search(r'<XML>(.*?)</XML>',t,re.S); acc_t=re.search(r'<ACCEPTANCE-DATETIME>(\d+)',t)
    if not m: continue
    try: x=ET.fromstring(m.group(1).strip())
    except Exception: continue
    tk=tx(x,'issuer/issuerTradingSymbol').upper(); iss=tx(x,'issuer/issuerName')
    own=[tx(o,'reportingOwnerId/rptOwnerName') for o in x.findall('reportingOwner')]
    rel=x.find('reportingOwner/reportingOwnerRelationship')
    rl=dict(dir=tx(rel,'isDirector') in('1','true'),off=tx(rel,'isOfficer') in('1','true'),ten=tx(rel,'isTenPercentOwner') in('1','true'),title=tx(rel,'officerTitle')) if rel is not None else {}
    for n in x.findall('nonDerivativeTable/nonDerivativeTransaction'):
        code=tx(n,'transactionCoding/transactionCode')
        if code not in('P','S'): continue
        try: sh=float(tx(n,'transactionAmounts/transactionShares/value') or 0); px=float(tx(n,'transactionAmounts/transactionPricePerShare/value') or 0)
        except Exception: continue
        F4.append(dict(t=tk,iss=iss,own=own[:2],rel=rl,code=code,sh=sh,px=px,usd=round(sh*px),td=tx(n,'transactionDate/value')[:10],fd=r['date'],acc=acc_t.group(1) if acc_t else '',fn=r['fn']))
json.dump(F4,open(OUT+'/form4_son5gun.json','w'))
print('form4 P/S satır',len(F4),round(time.time()-t0),'sn')

# ---------- 3) 13D/13G ----------
uniq={}
for g in son5:
    for r in idx[g]:
        f=r['form']
        if ('13D' in f or '13G' in f) and ('SC' in f or 'SCHEDULE' in f): uniq.setdefault(r['fn'],dict(form=f,co=r['co'],fd=r['date'],fn=r['fn']))
DG=list(uniq.values()); print('13D/G dosya',len(DG))
DGO=[]; t0=time.time()
for r in DG[:700]:
    if time.time()-t0>600: break
    t=get('https://www.sec.gov/Archives/'+r['fn'])
    if not t: continue
    acc_t=re.search(r'<ACCEPTANCE-DATETIME>(\d+)',t)
    subj=re.search(r'SUBJECT COMPANY:.*?COMPANY CONFORMED NAME:\s*(.+?)\n',t,re.S)
    filer=re.search(r'FILED BY:.*?COMPANY CONFORMED NAME:\s*(.+?)\n',t,re.S)
    ev=re.search(r'<(?:\w+:)?dateOfEvent>([^<]+)<',t) or re.search(r'<(?:\w+:)?eventDateRequiresFilingThisStatement>([^<]+)<',t)
    pct=re.findall(r'<(?:\w+:)?percentOfClass>([^<]+)<',t)
    DGO.append(dict(form=r['form'],subj=subj.group(1).strip() if subj else r['co'],filer=filer.group(1).strip() if filer else '',
                    ev=ev.group(1).strip() if ev else '',pct=pct[0].strip() if pct else '',fd=r['fd'],acc=acc_t.group(1) if acc_t else '',fn=r['fn']))
json.dump(DGO,open(OUT+'/13dg_son5gun.json','w'))
print('13D/G okundu',len(DGO))

# ---------- 4) ARK ----------
ark={}
for f in ('ARK_INNOVATION_ETF_ARKK_HOLDINGS',):
    u=f'https://assets.ark-funds.com/fund-documents/funds-etf-csv/{f}.csv'
    try:
        r=requests.get(u,timeout=40,headers={'User-Agent':'Mozilla/5.0'})
        ark[f]=dict(url=u,status=r.status_code,head=r.text[:400])
        if r.status_code==200: open(OUT+f'/{f}.csv','w').write(r.text)
    except Exception as e: ark[f]=dict(url=u,err=str(e)[:200])
json.dump(ark,open(OUT+'/ark.json','w'),indent=1); print('ark',{k:v.get('status') for k,v in ark.items()})

# ---------- 5) içeriden işlem veri setleri ----------
P=[]
for y in range(2016,2026):
    for q in (1,2,3,4):
        u=f'https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip'
        b=get(u,bin=True)
        if not b: print('yok',u); continue
        z=zipfile.ZipFile(io.BytesIO(b))
        def tab(n):
            nm=[x for x in z.namelist() if x.upper().endswith(n)][0]
            return csv.DictReader(io.TextIOWrapper(z.open(nm),encoding='utf-8',errors='replace'),delimiter='\t')
        sub={r['ACCESSION_NUMBER']:(r['FILING_DATE'],r['ISSUERTRADINGSYMBOL'],r['DOCUMENT_TYPE']) for r in tab('SUBMISSION.TSV')}
        own={}
        for r in tab('REPORTINGOWNER.TSV'): own.setdefault(r['ACCESSION_NUMBER'],r.get('RPTOWNER_RELATIONSHIP','')+'|'+r.get('RPTOWNER_TITLE',''))
        n=0
        for r in tab('NONDERIV_TRANS.TSV'):
            if r.get('TRANS_CODE')!='P': continue
            a=r['ACCESSION_NUMBER']; s=sub.get(a)
            if not s or s[2]!='4': continue
            try: sh=float(r.get('TRANS_SHARES') or 0); px=float(r.get('TRANS_PRICEPERSHARE') or 0)
            except Exception: continue
            P.append([a,s[0],r.get('TRANS_DATE',''),s[1],own.get(a,''),round(sh),round(px,4)]); n+=1
        print(y,q,'P satır',n,flush=True)
with gzip.open(OUT+'/insider_P_2016_2025.csv.gz','wt') as f:
    w=csv.writer(f); w.writerow(['acc','filing','trans','ticker','rel','shares','px']); w.writerows(P)
json.dump(LOG[:200],open(OUT+'/hatalar.json','w'))
print('bitti; hata',len(LOG))
