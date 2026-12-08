# Üye kayıtlarını ntfy önbelleğinden (12 saat) alıp şifreli olarak docs/members.jsonl dosyasına ekler.
# Kayıtlar uygulama sahibinin açık anahtarıyla şifrelidir; depo herkese açık olsa da yalnız sahibi okuyabilir.
import os, json, requests
OJ='docs/owner.json'; MJ='docs/members.jsonl'
if not os.path.exists(OJ): print('üyelik başlatılmamış'); raise SystemExit
O=json.load(open(OJ)); topic=O.get('topic')
old=[json.loads(l) for l in open(MJ) if l.strip()] if os.path.exists(MJ) else []
ids={x['id'] for x in old}; since=str(max([x['time'] for x in old],default=0)+1) if old else '12h'
r=requests.get(f'https://ntfy.sh/{topic}/json',params={'poll':'1','since':since},timeout=30)
new=[]
for l in r.text.splitlines():
    try: j=json.loads(l)
    except Exception: continue
    if j.get('event')=='message' and j['id'] not in ids and len(j.get('message',''))>60:
        new.append(dict(id=j['id'],time=j['time'],c=j['message'])); ids.add(j['id'])
if new:
    with open(MJ,'a') as f:
        for x in new: f.write(json.dumps(x)+'\n')
    try:
        tp=json.loads(os.environ.get('PORTFOLIO') or '{}').get('topic')
        if tp: requests.post('https://ntfy.sh/',json={'topic':tp,'title':'Phantom Finance','message':f'{len(new)} yeni üye kaydı/girişi. Ayarlar → Üyeler.','tags':['bust_in_silhouette']},timeout=15)
    except Exception: pass
print('yeni kayıt:',len(new))
