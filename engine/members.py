# Üye kayıtlarını ntfy önbelleğinden (12 saat) alıp şifreli olarak docs/members.jsonl dosyasına ekler.
# Kayıtlar uygulama sahibinin açık anahtarıyla şifrelidir; depo herkese açık olsa da yalnız sahibi okuyabilir.
import os, json, requests
OJ='docs/owner.json'; MJ='docs/members.jsonl'
if not os.path.exists(OJ): print('üyelik başlatılmamış'); raise SystemExit
O=json.load(open(OJ)); topic=O.get('topic')
old=[json.loads(l) for l in open(MJ) if l.strip()] if os.path.exists(MJ) else []
ids={x['id'] for x in old}; since=str(max([x['time'] for x in old],default=0)+1) if old else '12h'
r=requests.get(f'https://ntfy.sh/{topic}/json',params={'poll':'1','since':since},timeout=30)
if r.status_code!=200: print('ntfy okuma hatası:',r.status_code)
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
        if tp: requests.post('https://ntfy.sh/',json={'topic':tp,'title':'Key','message':f'{len(new)} yeni üye kaydı/girişi. Ayarlar → Üyeler.','tags':['bust_in_silhouette']},timeout=15)
    except Exception: pass
print('yeni kayıt:',len(new))
# Davet kodu kullanım bildirimleri: {"t":"kod","c":KOD,"h":eposta_karmasi}. Kodun kendisi gelir (kanıt);
# karması owner.json'daki listeyle eşleşirse ilk gelen kodu alır, kod tek kullanımlık olur. Kişisel veri yazılmaz.
import hashlib
from datetime import datetime, timezone
def mh(x): return hashlib.sha256((topic+':'+x.strip().lower()).encode()).hexdigest()[:16]
def kh_of(c): return mh('kod:'+c)
KK=(json.load(open(OJ)).get('kodKanit') or {})
try:
    r2=requests.get(f'https://ntfy.sh/{topic}/json',params={'poll':'1','since':'12h'},timeout=30)
    cl=[]
    for l in r2.text.splitlines():
        try:
            j=json.loads(l); c=json.loads(j.get('message','')) if j.get('event')=='message' else None
        except Exception: continue
        # yeni biçim: kod açık yazılmaz; kanıt p'nin karması owner.json'daki kodKanit ile eşleşmeli
        if isinstance(c,dict) and c.get('t')=='kod' and isinstance(c.get('k'),str) and isinstance(c.get('p'),str) and isinstance(c.get('h'),str) and len(c['h'])==16 and KK.get(c['k']) and KK[c['k']]==mh('kk:'+c['p']):
            cl.append((j['time'],c['k'],c['h'])); continue
        # eski biçim (kanıtı olmayan kodlar): kodun kendisi
        if isinstance(c,dict) and c.get('t')=='kod' and isinstance(c.get('c'),str) and not KK.get(kh_of(c['c'])) and isinstance(c.get('h'),str) and 6<=len(c['c'])<=32 and len(c['h'])==16:
            cl.append((j['time'],kh_of(c['c']),c['h']))
    O=json.load(open(OJ)); kul=O.setdefault('kullanilan',{}); now=datetime.now(timezone.utc).isoformat(); deg=0
    for t,k,h in sorted(cl):
        son=(O.get('kodSon') or {}).get(k)
        tc=datetime.fromtimestamp(t,timezone.utc).isoformat()  # süre, bildirimin gönderildiği ana göre
        if k in (O.get('kodlar') or []) and k not in kul and not (son and son<tc) and h not in (O.get('ban') or []):
            kul[k]=h; deg+=1
            if 'uyeler' in O and h not in O['uyeler']: O['uyeler'].append(h)
    # süresi dolmuş, kullanılmamış kodları listeden düşür
    # süresi dolmuş, kullanılmamış kodlar (geç gelen bildirimler için 1 saat pay)
    pay=datetime.fromtimestamp(datetime.now(timezone.utc).timestamp()-3600,timezone.utc).isoformat()
    eski=[k for k in (O.get('kodlar') or []) if k not in kul and (O.get('kodSon') or {}).get(k,'9')<pay]
    if eski:
        O['kodlar']=[k for k in O['kodlar'] if k not in eski]
        for k in eski: O['kodSon'].pop(k,None); (O.get('kodKanit') or {}).pop(k,None)
        deg+=len(eski)
    if deg:
        json.dump(O,open(OJ,'w'),ensure_ascii=False,separators=(',',':'))
    print('kullanılan davet:',deg)
except Exception as e: print('davet kontrolü atlandı:',e)

# Kimlik göçü (bir kez): e-postadan türetilmiş eski üye karmaları rastgele kimliğe çevrilir (engine/uye_goc.py).
try:
    import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
    from uye_goc import goc
    O=json.load(open(OJ)); n=goc(O)
    if n is not None:
        json.dump(O,open(OJ,'w'),ensure_ascii=False,separators=(',',':')); print('kimlik göçü:',n[0],'üye çevrildi,',n[1],'üye telefona bağlı değil')
except Exception as e: print('kimlik göçü atlandı:',e)
