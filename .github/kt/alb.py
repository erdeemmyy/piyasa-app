import json, urllib.request
B='https://erdeemmyy.github.io/piyasa-app/data/'
S=json.load(urllib.request.urlopen(B+'summary.json',timeout=60))
for w in ('haftalik','aylik'):
    for s in S['trades'][w]['long']:
        if not s.get('izleme'): print('AL',w,s['t'],s.get('type'),s.get('src'),s.get('etf'),s.get('under'))
T=S['takip']
for w in ('haftalik','aylik'):
    A=T[w]['acik']; print('TAKIP',w,'acik',len(A),'tavsiye',{k:sum(1 for x in A if x.get('tavsiye')==k) for k in set(x.get('tavsiye') for x in A)})
    print('  son AL kayıtları',[(x['t'],x.get('acildi'),x.get('tavsiye')) for x in A if (x.get('acildi') or '')>='2026-12-17'])
    G=T[w]['gecmis']; print('  gecmis son',[(x['t'],x.get('cikis_t'),x.get('durum')) for x in G if (x.get('cikis_t') or '')>='2026-12-17'])
