"""Uzun vade alım listesi: nadir güncellenir (haftada bir aday değerlendirmesi), çıkarma her çalışmada kontrol edilir.
Ekleme: temel skor ≥ 60 (veya ≥ 50 ve gelir büyümesi ≥ %20), uzun vadeli trend korunuyor (fiyat ≥ 0,85 × SMA200),
fiyat alım kademesinde (A1–A3, ±%3) veya ALIM BÖLGESİNDE sınıfında, aktif/teyitli ayı formasyonu yok. En fazla 25 hisse.
Çıkarma: günlük kapanış stopun altında (kurgu bozuldu), en üst hedefe ulaştı (kâr al), temel skor < 40 (temel bozuldu)."""
import json, os, datetime as dt, numpy as np, pandas as pd
P='longterm.json'
def load():
    return json.load(open(P)) if os.path.exists(P) else dict(members={},log=[],last_eval=None)
def save(L): json.dump(L,open(P,'w'),ensure_ascii=False,indent=1)
def _num(v): return None if v is None or (isinstance(v,float) and np.isnan(v)) else float(v)
def update(R,EXT,today=None,force=False,maxn=25):
    L=load(); today=today or dt.date.today().isoformat(); M=L['members']
    # 1) çıkarma kontrolü (her çalışma)
    for t in list(M):
        r=R.get(t); m=M[t]
        if not r: continue
        p=r['price']; why=None
        if p<m['stop']: why=f"stop ({m['stop']:.2f}) altında kapanış – kurgu bozuldu"
        elif m['targets'] and p>=max(m['targets']): why=f"en üst hedefe ({max(m['targets']):.2f}) ulaştı – kâr al"
        elif r.get('fs') is not None and not (isinstance(r['fs'],float) and np.isnan(r['fs'])) and r['fs']<40: why='temel skor 40 altına düştü'
        if why:
            L['log'].insert(0,dict(date=today,t=t,action='ÇIKARILDI',reason=why,price=p)); del M[t]
    # 2) ekleme (haftada bir)
    due=force or not L['last_eval'] or (dt.date.fromisoformat(today)-dt.date.fromisoformat(L['last_eval'])).days>=7
    if due:
        cands=[]
        for t,r in R.items():
            if r['src'] not in ('izleme','tarama') or t in M: continue
            fs=r.get('fs'); fs=None if fs is None or (isinstance(fs,float) and np.isnan(fs)) else fs
            y=(r.get('fd') or {}).get('yoy')
            if fs is None or not (fs>=60 or (fs>=50 and y is not None and y==y and y>=20)): continue
            if pd.isna(r['s200']) or r['price']<0.85*r['s200']: continue
            if any(q.get('bull') is False and ('TAMAMLANDI' in q['name'] or 'KIRILDI' in q['name']) for q in r['pats']): continue
            bs=[x for x,_ in r['buys']]
            inzone=r['cls']=='ALIM BÖLGESİNDE' or any(abs(r['price']/a-1)<=0.03 for a in bs) or (bs and r['price']<bs[0])
            if not inzone or not bs: continue
            cands.append((0.6*fs+0.4*r['tscore'],t))
        cands.sort(reverse=True)
        for sc,t in cands[:max(0,maxn-len(M))]:
            r=R[t]; e=EXT.get(t) or {}
            tg=sorted(set([round(x,2) for x,_ in r['sells']]+([round(r['pattern']['target'],2)] if r['pattern'] and r['pattern'].get('bull') and r['pattern'].get('target') else [])+([round(e['pt'],2)] if e.get('pt') else [])))
            tg=[x for x in tg if x>r['price']*1.03]
            M[t]=dict(added=today,price_add=r['price'],zones=[[round(x,2),lab] for x,lab in r['buys']],targets=tg[:4],stop=round(r['stop'],2),fs_add=r['fs'],score=round(sc,1),
                      why=f"temel skor {r['fs']:.0f}, sınıf {r['cls']}, fiyat alım kademesinde")
            L['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',reason=M[t]['why'],price=r['price']))
        L['last_eval']=today
    L['log']=L['log'][:80]; save(L); return L
