# Üye kimlik göçü (bir kez, owner.json 'goc' bayrağı).
# Eski üye karmaları e-postadan türetilmişti (H(topic+':'+eposta)); açık depoda e-posta tahmini doğrulanabiliyordu.
# Telefona bağlı (cihaz) her eski üye, telefon kimliği karmasından türeyen kimliğe çevrilir: yeni = H('id:goc:'+cihaz[eski]).
# Uygulama aynı telefonda yeni kimliği kendisi hesaplar (docs/app.js gate), kimse yeniden kayıt olmaz.
# Önceden kayıtlı davetliler (kodTs) zaten rastgele kimlikli, dokunulmaz. E-posta hiçbir yere yazılmaz.
import hashlib
def goc(O):
    if O.get('goc') or not O.get('topic'): return None
    t=O['topic']; mh=lambda x: hashlib.sha256((t+':'+x.strip().lower()).encode()).hexdigest()[:16]
    C=O.get('cihaz') or {}; pre=set((O.get('kodTs') or {}).keys())
    es={h:mh('id:goc:'+dh) for h,dh in C.items() if h not in pre and isinstance(dh,str) and dh}
    ev=lambda h: es.get(h,h)
    for k in ('uyeler','ok','ban'):
        if isinstance(O.get(k),list): O[k]=list(dict.fromkeys(ev(h) for h in O[k]))
    if isinstance(O.get('kullanilan'),dict): O['kullanilan']={k:ev(h) for k,h in O['kullanilan'].items()}
    O['cihaz']={ev(h):dh for h,dh in C.items()}
    tum=set(O.get('uyeler') or [])|set(O.get('ok') or [])|set((O.get('kullanilan') or {}).values())
    kalan=len([h for h in tum if h not in set(O['cihaz'])|pre])
    O['goc']=1
    return (len(es),kalan)
if __name__=='__main__':
    import json,sys
    O=json.load(open(sys.argv[1])); n=goc(O); json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':')); print(n)
