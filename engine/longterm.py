"""Uzun vade alım listesi: nadir güncellenir (haftada bir aday değerlendirmesi), çıkarma her çalışmada kontrol edilir.
Temel skor v2 (fs2, temel2.py) varsa o kullanılır: ekleme fs2 ≥ 70, çıkarma fs2 < 40 (Motor-ABD sınaması, 13 Ara 2026). kademe_sart=False ise alım kademesi aranmaz (ABD). fs2 yoksa (ör. BIST) eski kural:
Ekleme: temel skor ≥ 60 (veya ≥ 50 ve gelir büyümesi ≥ %20), uzun vadeli trend korunuyor (fiyat ≥ 0,85 × SMA200),
fiyat alım kademesinde (A1–A3, ±%3) veya ALIM BÖLGESİNDE sınıfında, aktif/teyitli ayı formasyonu yok. En fazla 25 hisse.
Çıkarma: günlük kapanış stopun altında (kurgu bozuldu), en üst hedefe ulaştı (kâr al), temel skor < 40 (temel bozuldu)."""
import json, os, datetime as dt, numpy as np, pandas as pd
P='longterm.json'
ROT_FARK=10; ROT_AZAMI=3
def load():
    return json.load(open(P)) if os.path.exists(P) else dict(members={},log=[],last_eval=None)
def save(L): json.dump(L,open(P,'w'),ensure_ascii=False,indent=1)
def _num(v): return None if v is None or (isinstance(v,float) and np.isnan(v)) else float(v)
def _fs2(r): return _num(r.get('fs2')) if r.get('fs2') is not None else None
SECENEK='hibrit'   # kol/uzun-vade (16 Ara 2026): 'hibrit' = mevcut kural + G1/G4/G2 yerleri (uzun_secim.py); 'eski' = yalnız mevcut kural, 25 hisse
LISTE_N=20; SEKTOR_AZAMI=3   # erdem 16 Ara: "hisse sayısını biraz azalt, iyiler ve sektörler kalsın" → hibritte 20 hisse; ana kural bir sektörden en çok 3 ekler
def update(R,EXT,today=None,force=False,maxn=None,kademe_sart=True,F=None,D=None):
    """kademe_sart=False: fiyatın alım kademesinde olması aranmaz (A1–A3 yine kaydedilir ve kademeli alım seviyesi olarak gösterilir).
    ABD (app_build.py) SPY 200 günlük ortalamanın üstündeyken False, altındayken True geçer (sinama_abd/kademe_sinama.py + rejim_kademe_sinama.py; kullanıcı onayı 13 Ara 2026)."""
    L=load(); today=today or dt.date.today().isoformat(); M=L['members']
    hib=SECENEK=='hibrit' and F is not None and D is not None
    if maxn is None: maxn=LISTE_N if hib else 25
    # 1) çıkarma kontrolü (her çalışma)
    # o gün listeden çıkan (stop, hedef, skor, rotasyon) aynı gün geri alınmaz; aynı günün önceki çalışmaları günlükten okunur (ChatGPT #4, 1 Oca 2027)
    cikan_bugun={x['t'] for x in L['log'] if x.get('date')==today and x.get('action')=='ÇIKARILDI'}
    TEZ=set()
    if hib:
        try:
            import uzun_secim as US; TEZ=US.tez_uyeleri(R) if US.TEZ_FS2=='muaf' else set()
        except Exception as ex: print('tez üyeleri hatası',type(ex).__name__,ex)
    for t in list(M):
        r=R.get(t); m=M[t]
        if not r: continue
        p=r['price']; why=None
        try:
            import uzun_secim as US; yz=hib and US.yazilim(t)
        except Exception: yz=False
        if yz: why='yazılım şirketi: uzun vadede yalnız siber güvenlik yazılımı değerlendiriliyor (erdem kararı, 16 Ara 2026)'
        elif p<m['stop']: why=f"stop ({m['stop']:.2f}) altında kapanış – kurgu bozuldu"
        elif m['targets'] and p>=max(m['targets']): why=f"en üst hedefe ({max(m['targets']):.2f}) ulaştı – kâr al"
        elif _fs2(r) is not None:
            if _fs2(r)<40: why='temel skor v2 (makul fiyatlı büyüme) 40 altına düştü'
        elif r.get('fs') is not None and not (isinstance(r['fs'],float) and np.isnan(r['fs'])) and r['fs']<40: why='temel skor 40 altına düştü'
        # uzun vade kolu (1 Oca 2027): tez hisseleri (G2/G5) temel skor çıkışından muaf, yoksa aynı gün çık-gir döngüsü (uzun_secim.TEZ_FS2)
        if why and why.startswith('temel skor') and hib:
            try:
                if US.TEZ_FS2=='muaf' and t in TEZ: why=None
            except Exception: pass
        if why:
            L['log'].insert(0,dict(date=today,t=t,action='ÇIKARILDI',reason=why,price=p)); del M[t]; cikan_bugun.add(t)
    # 2) ekleme (haftada bir)
    due=force or not L['last_eval'] or (dt.date.fromisoformat(today)-dt.date.fromisoformat(L['last_eval'])).days>=7
    if due:
        cands=[]
        for t,r in R.items():
            if r['src'] not in ('izleme','tarama') or t in M or t in cikan_bugun: continue
            if hib:
                try:
                    import uzun_secim as US
                    if US.yazilim(t): continue   # erdem 16 Ara: yazılım değerlendirilmez, siber güvenlik hariç
                except Exception: pass
            fs=r.get('fs'); fs=None if fs is None or (isinstance(fs,float) and np.isnan(fs)) else fs
            y=(r.get('fd') or {}).get('yoy')
            f2=_fs2(r)
            if f2 is not None:
                if f2<70: continue
            elif fs is None or not (fs>=60 or (fs>=50 and y is not None and y==y and y>=20)): continue
            if pd.isna(r['s200']) or r['price']<0.85*r['s200']: continue
            if any(q.get('bull') is False and ('TAMAMLANDI' in q['name'] or 'KIRILDI' in q['name']) for q in r['pats']): continue
            bs=[x for x,_ in r['buys']]
            inzone=r['cls']=='ALIM BÖLGESİNDE' or any(abs(r['price']/a-1)<=0.03 for a in bs) or (bs and r['price']<bs[0])
            if not bs or (kademe_sart and not inzone): continue
            cands.append((0.6*(f2 if f2 is not None else fs)+0.4*r['tscore'],t))
        cands.sort(reverse=True)
        # rotasyon: liste doluysa, puanı en zayıf üyeden ≥ ROT_FARK yüksek aday en zayıfın yerine geçer (haftada en çok ROT_AZAMI).
        # Dayanak: fs2'nin beşte birlik dilimleri getiriyi tekdüze sıralıyor (sinama_abd/temel_sinama.py); yalnız fs2'li (ABD) üyeler değiştirilir.
        if len(M)>=maxn and cands:
            def _uye(t):
                r=R.get(t); f2=_fs2(r) if r else None
                return None if f2 is None else 0.6*f2+0.4*r['tscore']
            zayif=sorted([(v,t) for t in M for v in [_uye(t)] if v is not None])
            k=0
            for sc,t in list(cands):
                if k>=ROT_AZAMI or not zayif or sc<zayif[0][0]+ROT_FARK: break
                v,u=zayif.pop(0); p_=R[u]['price']
                L['log'].insert(0,dict(date=today,t=u,action='ÇIKARILDI',reason=f'rotasyon: {t} daha güçlü aday (puan {sc:.0f} > {v:.0f})',price=p_)); del M[u]; cikan_bugun.add(u); k+=1
        sek=lambda t:(R.get(t) or {}).get('sector') or ''
        sec=[]
        for sc,t in cands:
            if len(M)+len(sec)>=maxn: break
            if hib and sek(t) and sum(1 for u in list(M)+[x for _,x in sec] if sek(u)==sek(t))>=SEKTOR_AZAMI: continue
            sec.append((sc,t))
        for sc,t in sec:
            r=R[t]; e=EXT.get(t) or {}
            tg=sorted(set([round(x,2) for x,_ in r['sells']]+([round(r['pattern']['target'],2)] if r['pattern'] and r['pattern'].get('bull') and r['pattern'].get('target') else [])+([round(e['pt'],2)] if e.get('pt') else [])))
            tg=[x for x in tg if x>r['price']*1.03]
            M[t]=dict(added=today,price_add=r['price'],zones=[[round(x,2),lab] for x,lab in r['buys']],targets=tg[:4],stop=round(r['stop'],2),fs_add=r['fs'],fs2_add=_fs2(r),score=round(sc,1),
                      why=(f"temel skor v2 {_fs2(r):.0f} (ucuz + büyüyen)" if _fs2(r) is not None else f"temel skor {r['fs']:.0f}")+f", sınıf {r['cls']}"+(", fiyat alım kademesinde" if kademe_sart else ", trend sağlam; A1–A3 kademeli alım seviyeleri"))
            L['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',reason=M[t]['why'],price=r['price']))
        # sağlam hisse + ucuz yenilikçi + araştırma seçimi + robotik yerleri (uzun_secim.py, sınama ve gerekçe orada): G1 (en yüksek fs2'li sağlam adaylar) G1_YER'e,
        # G2 (KEY araştırmasının ileriye dönük tezleri, her temadan biri) G2_YER'e kadar eklenir; liste doluysa bu iki grupta olmayan en zayıf üye çıkar.
        # Trend/kademe şartı aranmaz; teyitli ayı formasyonu yine engeller.
        if hib:
            try:
                import uzun_secim as US
                O=US.ozellik(R,F,D)
                ayi=lambda t:any(q.get('bull') is False and ('TAMAMLANDI' in q['name'] or 'KIRILDI' in q['name']) for q in R[t]['pats'])
                ad1=sorted([t for t,o in O.items() if o.get('G1') and not ayi(t)],key=lambda t:-(O[t]['fs2'] or 0))
                ad2=[t for t in US.g2_adaylar(R) if t in O and not ayi(t)]
                ad5=[t for t in O if O[t].get('G5') and not ayi(t)]
                ad4=sorted([t for t,o in O.items() if o.get('G4') and not ayi(t)],key=lambda t:-(O[t].get('ivme') or 0))
                why={'G1':'sağlam hisse: kârlı, büyüyen, makul fiyatlı ve son 2 yılda piyasa düşerken az düştü',
                     'G2':'geleceğe dönük seçim: geleceğe dönük teze göre seçildi, geçmiş sınamaya dayanmıyor',
                     'G4':'ucuz yenilikçi: yenilikçi sektörde, satışlarına göre ucuz ve son çeyrekte hızlı büyüyor',
                     'G5':'robotik: yapay zekâ ajanlarının robot filolarını yönetmesinden fayda görmesi beklenen hisse (tahmin, sınanmadı)'}
                for g,yer,ad in (('G1',US.G1_YER,ad1),('G4',US.G4_YER,ad4),('G2',US.G2_YER,ad2),('G5',US.ROBOT_YER,ad5)):
                  var=[t for t in M if (O.get(t) or {}).get(g)]
                  for t in [x for x in ad if x not in M and x not in cikan_bugun][:max(0,yer-len(var))]:
                    if len(M)>=maxn:
                        def _sc(u):
                            f2=_fs2(R[u]) if u in R else None; return 0.6*(f2 if f2 is not None else (R[u].get('fs') or 0))+0.4*R[u]['tscore'] if u in R else -1
                        zay=sorted([u for u in M if not any((O.get(u) or {}).get(x) for x in ('G1','G2','G4','G5'))],key=_sc)
                        if not zay: break
                        u=zay[0]; L['log'].insert(0,dict(date=today,t=u,action='ÇIKARILDI',reason=f"{dict(G1='sağlam hisse',G2='geleceğe dönük seçim',G4='ucuz yenilikçi',G5='robotik')[g]} yeri: {t} eklendi",price=R[u]['price'] if u in R else None)); del M[u]
                    r=R[t]; e=EXT.get(t) or {}
                    tg=sorted(set([round(x,2) for x,_ in r['sells']]+([round(e['pt'],2)] if e.get('pt') else []))); tg=[x for x in tg if x>r['price']*1.03]
                    M[t]=dict(added=today,price_add=r['price'],zones=[[round(x,2),lab] for x,lab in r['buys']],targets=tg[:4],stop=round(r['stop'],2),fs_add=r.get('fs'),fs2_add=_fs2(r),score=None,why=why[g])
                    L['log'].insert(0,dict(date=today,t=t,action='EKLENDİ',reason=M[t]['why'],price=r['price']))
            except Exception as ex: print('sağlam hisse yeri hatası',type(ex).__name__,ex)
        # liste LISTE_N'e iner: fazlalık, gruplarda olmayan en zayıf üyelerden çıkar (aynı sektörde fazla olan önce)
        if hib and len(M)>maxn:
            try:
                import uzun_secim as US; O=US.ozellik(R,F,D)
                sk=lambda u:(R.get(u) or {}).get('sector') or ''
                def _sc2(u):
                    if u not in R: return -1
                    f2=_fs2(R[u]); return 0.6*(f2 if f2 is not None else (R[u].get('fs') or 0))+0.4*R[u]['tscore']
                while len(M)>maxn:
                    ad=[u for u in M if not any((O.get(u) or {}).get(x) for x in ('G1','G2','G4','G5'))]
                    if not ad: break
                    say={s:sum(1 for v in M if sk(v)==s) for s in map(sk,ad)}
                    u=min(ad,key=lambda u:(-say[sk(u)],_sc2(u)))
                    L['log'].insert(0,dict(date=today,t=u,action='ÇIKARILDI',reason=f'liste {maxn} hisseye indi (en zayıf)',price=R[u]['price'] if u in R else None)); del M[u]
            except Exception as ex: print('liste küçültme hatası',type(ex).__name__,ex)
        L['last_eval']=today
    if F is not None and D is not None:
        try:
            import uzun_secim as US; US.zenginlestir(M,R,F,D)    # grup, ne yapıyor, neden, düşüş notu (her çalışmada)
        except Exception as ex: print('uzun vade açıklama hatası',type(ex).__name__,ex)
    L['log']=L['log'][:80]; save(L)
    if F is not None:
        try:
            import uzun_secim as US; L['agresif']=US.agresif(R,F)    # ayrı bölüm (listeye girmez), longterm.json'a yazılmaz
        except Exception as ex: print('agresif liste hatası',type(ex).__name__,ex)
    return L
