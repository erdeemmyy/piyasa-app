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
    if j.get('event')=='message' and j['id'] not in ids and len(j.get('message',''))>60 and not j.get('message','').lstrip().startswith('{'):
        new.append(dict(id=j['id'],time=j['time'],c=j['message'])); ids.add(j['id'])
if new:
    with open(MJ,'a') as f:
        for x in new: f.write(json.dumps(x)+'\n')
    try:
        tp=json.loads(os.environ.get('PORTFOLIO') or '{}').get('topic')
        if tp: requests.post('https://ntfy.sh/',json={'topic':tp,'title':'Phantom Finance','message':f'{len(new)} yeni üye kaydı/girişi. Ayarlar → Üyeler.','tags':['bust_in_silhouette']},timeout=15)
    except Exception: pass
print('yeni kayıt:',len(new))
# Davet kodu kullanım bildirimleri (yalnız karmalar: {"t":"kod","k":kod_karmasi,"h":eposta_karmasi}).
# İlk kullanan kodu alır; kod tek kullanımlık olur. Kişisel veri yazılmaz.
from datetime import datetime, timezone
try:
    r2=requests.get(f'https://ntfy.sh/{topic}/json',params={'poll':'1','since':'12h'},timeout=30)
    cl=[]
    for l in r2.text.splitlines():
        try:
            j=json.loads(l); c=json.loads(j.get('message','')) if j.get('event')=='message' else None
        except Exception: continue
        if isinstance(c,dict) and c.get('t')=='kod' and isinstance(c.get('k'),str) and isinstance(c.get('h'),str) and len(c['k'])==16 and len(c['h'])==16:
            cl.append((j['time'],c['k'],c['h']))
    O=json.load(open(OJ)); kul=O.setdefault('kullanilan',{}); now=datetime.now(timezone.utc).isoformat(); deg=0
    for t,k,h in sorted(cl):
        son=(O.get('kodSon') or {}).get(k)
        if k in (O.get('kodlar') or []) and k not in kul and not (son and son<now) and h not in (O.get('ban') or []):
            kul[k]=h; deg+=1
            if 'uyeler' in O and h not in O['uyeler']: O['uyeler'].append(h)
    if deg:
        json.dump(O,open(OJ,'w'),ensure_ascii=False,separators=(',',':'))
    print('kullanılan davet:',deg)
except Exception as e: print('davet kontrolü atlandı:',e)
