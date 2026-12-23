"""secfix_etki 2. koşusunun teşhisi (Motor-ABD, 23 Ara 2026): bayat kalem düşürülünce borcu/nakdi azalan hisselerde şirketin HANGİ güncel
etiketi kullandığını bulmak için. Her hisse için adında Debt / Borrowings / NotesPayable / Cash / Investments / MarketableSecurities geçen
us-gaap anlık etiketlerinin son tarihi ve değeri. Çıktı sonuc_secfix_etiket.json (yalnız rapor)."""
import os, sys, json, time, re
import pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.dirname(HERE))
import sec_fund as S
D=pd.read_csv(os.path.join(HERE,'secfix_etki.csv.gz'))
T=sorted(set(D[(D.borc_yeni<D.borc_eski)|(D.nakit_yeni<D.nakit_eski)].t))
PAT=re.compile(r'Debt|Borrowing|NotesPayable|CommercialPaper|CashAndCashEquivalents|ShortTermInvestments|MarketableSecurities',re.I)
out={}
for t in T:
    c=S.CIK.get(t)
    if not c: continue
    j=None
    for i in range(3):
        j=S._get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
        if j: break
        time.sleep(5*(i+1))
    if not j: out[t]='okunamadı'; continue
    g=j['facts'].get('us-gaap',{}); r={}
    for n,v in g.items():
        if not PAT.search(n): continue
        fs=[f for f in v.get('units',{}).get('USD',[]) if 'start' not in f and f.get('form') in ('10-K','10-Q','20-F','40-F')]
        if not fs: continue
        f=max(fs,key=lambda f:(f['end'],f['filed']))
        if f['end']>='2023-01-01': r[n]=[f['end'],round(f['val']/1e9,3)]
    out[t]=dict(sorted(r.items(),key=lambda kv:kv[1][0],reverse=True))
    time.sleep(0.2)
json.dump(out,open(os.path.join(HERE,'sonuc_secfix_etiket.json'),'w'),ensure_ascii=False,indent=1)
print(len(out),'hisse')
