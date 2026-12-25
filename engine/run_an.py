import pandas as pd, numpy as np, pickle, sys; sys.path.insert(0,'.')
import pat_fix
from wl_analyze import analyze; from etf_map import ETF_UNIV; from wl_list import WL, SCAN, SCAN_SECTOR, MACRO, SECTOR, KEYPF
CUT=sys.argv[1]
D=pd.read_pickle('wl_daily.pkl'); q=D['QQQ'].dropna(); q=q[q.index<CUT]; q3=q.Close.iloc[-1]/q.Close.iloc[-64]-1
R={}
for t in WL+SCAN+[m for m in MACRO if m not in WL]+[e for e in ETF_UNIV if e not in WL]:
    if t not in D: continue
    d=D[t]; d=d[d.index<CUT]
    if t in ETF_UNIV and t not in WL:   # kaldıraçlı ETF: ≥150 bar, 20g ort. işlem hacmi ≥ 5M$
        if len(d)<150 or (d.Close*d.Volume).iloc[-20:].mean()<5e6: continue
    elif t in SCAN and t not in MACRO and t not in KEYPF:   # likidite filtresi: fiyat > 5$, 20g ort. işlem hacmi > 20M$
        if len(d)<200 or d.Close.iloc[-1]<5 or (d.Close*d.Volume).iloc[-20:].mean()<2e7: continue
    try:
        r=pat_fix.duzelt(analyze(t,D[t],CUT,q3)); r['src']='izleme' if t in WL else ('makro' if t in MACRO else 'etf' if t in ETF_UNIV else 'tarama'); r['sector']=SCAN_SECTOR.get(t) or SECTOR.get(t,''); r['under']=ETF_UNIV.get(t,''); R[t]=r
    except Exception as e: print('ERR',t,e)
pickle.dump(R,open('wl_res.pkl','wb'))
from collections import Counter
print('izleme',Counter(r['cls'] for r in R.values() if r['src']=='izleme'))
print('tarama',Counter(r['cls'] for r in R.values() if r['src']=='tarama'))
print('etf',Counter(r['cls'] for r in R.values() if r['src']=='etf'))
