import json,urllib.request
U='https://erdeemmyy.github.io/piyasa-app/data/'
S=json.load(urllib.request.urlopen(U+'summary.json?x=2'))
def find(o,path,hits):
    if isinstance(o,dict):
        if o.get('t') in ('SQQQ','SPXU','SDS','QID'): hits.append(path+' '+o.get('t')+' '+str(o.get('src',''))+' '+str(o.get('w',o.get('win','')))); return
        for k,v in o.items(): find(v,path+'/'+k,hits)
    elif isinstance(o,list):
        for i,v in enumerate(o): find(v,path+f'[{i}]',hits)
h=[];find(S,'',h);print('B',h[:20])
T=S['takip']
for w in ('gunluk','haftalik','aylik'):
    a=[k for k in T[w]['acik'] if k.get('tavsiye')=='AL'][:6]
    print('B',w,[(k['t'],k.get('tarih'),k.get('giris_t'),k.get('son_t'),k.get('saatlik')) for k in a])
print('B tetiklenen pencere',{w:sum(1 for k in T['tetiklenen'] if k['w']==w) for w in ('gunluk','haftalik','aylik')})
print('B gunluk_al',S.get('gunluk_al'),[k for k in S.keys() if 'spy' in k.lower() or 'rejim' in k.lower()])
