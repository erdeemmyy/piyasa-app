import json,urllib.request,time
B=set(s.replace('.IS','') for s in json.load(open('engine/bist_syms.json')))
u='https://erdeemmyy.github.io/piyasa-app/data/bist/summary.json?x=%d'%time.time()
try: S=json.load(urllib.request.urlopen(u))
except Exception as e: print('summary alınamadı',e); raise SystemExit
print('anahtarlar',list(S)[:40])
bad={}
def walk(o,path):
    if isinstance(o,dict):
        for k,v in o.items():
            if k in ('t','sym','symbol','ticker') and isinstance(v,str):
                c=v.replace('.IS','')
                if c and c not in B: bad.setdefault(path.split('.')[0],set()).add(v)
            walk(v,path+'.'+str(k))
    elif isinstance(o,list):
        for x in o: walk(x,path)
walk(S,'')
for k,v in bad.items(): print('BIST DIŞI',k,len(v),sorted(v)[:30])
print('bitti, sorunlu bölüm:',len(bad))
