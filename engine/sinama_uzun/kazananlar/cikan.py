from indir import *
C_='/home/user/cache/'
FL={}
for y in range(2009,2025):
    for q in (1,2,3,4):
        j=get(f'https://data.sec.gov/api/xbrl/frames/dei/EntityPublicFloat/USD/CY{y}Q{q}I.json',0.13)
        if isinstance(j,dict):
            for d in j['data']: FL.setdefault(d['cik'],[]).append((d['end'],d['val'],d['entityName']))
pickle.dump(FL,open(C_+'float.pkl','wb'))
L={c for c in live().values() if c}
K=[c for c,v in FL.items() if c not in L and max(x[1] or 0 for x in v)>=1e8]
print('float',len(FL),'cikan >=100M',len(K),flush=True)
kos('sub',sub,K); kos('facts_x',facts,K)
