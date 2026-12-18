import os,urllib.request
B='https://erdeemmyy.github.io/piyasa-app/'
def get(p):
    try: d=urllib.request.urlopen(B+p+'?x=2',timeout=30).read()
    except Exception as e: print('yok',p,e); return
    os.makedirs(os.path.dirname('out/'+p),exist_ok=True); open('out/'+p,'wb').write(d)
get('data/opsiyon.json')
for t in open('liste.txt').read().split():
    for w in ('haftalik','aylik'): get(f'data/tf/{w}_{t}.json')
