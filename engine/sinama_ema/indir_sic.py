import json,gzip,time,urllib.request,pandas as pd
S=pd.read_csv('/tmp/ma/engine/sinama_abd/sektor_sic.csv.gz').set_index('t').sic.to_dict(); cik={v['ticker']:v['cik_str'] for v in json.load(open('/tmp/ma/engine/cik_all.json')).values()}
T=[t for u in ('u2','u3b') for t in pd.read_pickle(f'/tmp/sd/{u}.pkl') if t not in S]; n=0
for t in T:
    c=cik.get(t) or cik.get(t.replace('.','-'))
    if not c: continue
    try:
        r=urllib.request.urlopen(urllib.request.Request(f'https://data.sec.gov/submissions/CIK{int(c):010d}.json',headers={'User-Agent':'Mozilla/5.0 (research-bot)','Accept-Encoding':'gzip'}),timeout=20).read()
        r=gzip.decompress(r) if r[:2]==b'\x1f\x8b' else r; s=json.loads(r).get('sic')
        if s: S[t]=int(s)
    except Exception as e: n+=1; print(t,type(e).__name__)
    time.sleep(.12)
pd.Series(S).to_pickle('/tmp/sd/sic.pkl'); print('bitti',len(T),len(S),n)
