import json,urllib.request
B='https://erdeemmyy.github.io/piyasa-app/data/'
S=json.load(urllib.request.urlopen(B+'summary.json'))
print('built',S.get('built'),'appver',S.get('appver'))
for k in ('rejim','regime','gunluk_al','odak','yon','sure_sonu'):
    v=S.get(k); print('==',k,json.dumps(v,ensure_ascii=False)[:1500])
rj=S.get('rejim') or {}
T=S.get('trades',{})
for w,d in T.items():
    L=d.get('long',[]); print('##',w,'long',len(L),'risk',len(d.get('risk',[])),'etf',len(d.get('etf',[])))
    for s in L[:40]: print('  ',s.get('t'),s.get('type'),'odak',s.get('odak'),'izleme',s.get('izleme'),'neden',(s.get('izleme_neden') or '')[:80],'pend',s.get('pending'),'bant',s.get('bant'),'hk',s.get('hacim_kat'))
tk=S.get('takip') or {}
for w in ('haftalik','aylik'):
    L=tk.get(w) or []
    if isinstance(L,dict): L=L.get('kayitlar') or L.get('liste') or []
    print('## takip',w,len(L))
    for k in L[:60]: print('  ',k.get('t'),k.get('tarih') or k.get('acilis'),k.get('tavsiye'),k.get('durum'),k.get('odak'),k.get('kv'))
print('takip keys',list(tk.keys())[:20])
for k in S:
    if any(x in k for x in ('ilk','top','ozet','rejim','piyasa','market','spy')): print('KEY',k,json.dumps(S[k],ensure_ascii=False)[:600])
