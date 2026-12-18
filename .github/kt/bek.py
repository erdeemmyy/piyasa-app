import json, urllib.request
S=json.load(urllib.request.urlopen('https://erdeemmyy.github.io/piyasa-app/data/summary.json',timeout=60)); print('built',S.get('built'),'odak',S.get('odak',{}).get('secilen'),S.get('odak',{}).get('spy200'))
for w in ('haftalik','aylik'):
    A=(S.get('takip') or {}).get(w,{}).get('acik',[])
    from collections import Counter; print(w,len(A),Counter((k.get('durum'),k.get('tavsiye')) for k in A))
    for k in A:
        if k.get('durum')=='bekliyor' or k.get('giris_t','') >= '2026-12-17': print('  ',w,k['t'],k.get('tip'),k.get('durum'),k.get('tavsiye'),'acildi',k.get('acildi'),'giris_t',k.get('giris_t'),'entry',k.get('entry'),'son',k.get('son'),'bitis',k.get('bitis'),'odak',k.get('odak'))
