"""Anlık fiyata göre net aksiyon: (AKSİYON, açıklama, renk)
H1'de yarı satış, stop yerinde kalır (sinama_abd/stop_sinama.py 15 Ara 2026: H1'de stopu girişe çekmek 1990-2026'da aylık +0,153 → +0,141R, kısa vadede fark yok)."""
import pandas as pd, numpy as np
G='#15803D'; R_='#B91C1C'; O='#B45309'; B='#1D4ED8'; Gr='#546E7A'
f2=lambda v: f'{v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')
pc=lambda a,b:(a/b-1)*100
def swing(sw,p):
    E,S,T1,T2=sw['entry'],sw['stop'],sw['t1'],sw['t2']
    if sw['side']=='LONG':
        if p<=S: return 'STOP','Fiyat stopun altında: long pozisyonu kapat, kurgu bozuldu.',R_
        if p>=T2: return 'KÂR AL','H2 hedefi görüldü: pozisyonu kapat.',G
        if p>=T1: return 'KÂR AL (yarı)','H1 görüldü: yarısını sat; kalan için stop yerinde ('+f2(S)+'), hedef H2 '+f2(T2)+'.',G
        d=pc(p,E)
        if abs(d)<=1.5: return 'AL','Fiyat giriş bölgesinde ('+f2(E)+'). Stop '+f2(S)+'.',G
        if d>1.5: return 'BEKLE','Girişin %'+f'{d:.1f}'.replace('.',',')+' üstünde: kovalama, '+f2(E)+' civarına geri çekilmede al.',O
        return 'BEKLE','Girişin %'+f'{-d:.1f}'.replace('.',',')+' altında, stopa %'+f'{pc(p,S):.1f}'.replace('.',',')+': '+f2(E)+' üstü kapanış gelmeden alma.',O
    else:
        if p>=S: return 'STOP','Fiyat stopun üstünde: short pozisyonu kapat.',R_
        if p<=T2: return 'KÂR AL','H2 hedefi görüldü: short pozisyonu kapat.',G
        if p<=T1: return 'KÂR AL (yarı)','H1 görüldü: yarısını kapat; kalan için stop yerinde ('+f2(S)+'), hedef H2 '+f2(T2)+'.',G
        d=pc(p,E)
        if abs(d)<=1.5: return 'SHORT AÇ','Fiyat short giriş bölgesinde ('+f2(E)+'). Stop '+f2(S)+'.',R_
        if d<-1.5: return 'BEKLE','Girişin %'+f'{-d:.1f}'.replace('.',',')+' altında: kovalama, '+f2(E)+' civarına tepkide short.',O
        return 'BEKLE','Girişin %'+f'{d:.1f}'.replace('.',',')+' üstünde, stopa yakın: '+f2(E)+' altı kapanış gelmeden açma.',O
def pattern(q,p):
    T=q.get('trigger'); S=q.get('stop'); Tg=q.get('target')
    if T is None or S is None: return 'İZLE','Kırılım yönü belli değil; sınır çizgilerinin kapanışla kırılmasını izle.',Gr
    done=('KIRILDI' in q['name'] or 'TAMAMLANDI' in q['name'])
    if q.get('bull'):
        if p<=S: return 'UZAK DUR','Formasyon bozuldu: fiyat formasyon stopunun ('+f2(S)+') altında.',R_
        if Tg and p>=Tg: return 'KÂR AL','Formasyon hedefi ('+f2(Tg)+') görüldü.',G
        if p>=T: return ('TUT / AL' if done else 'AL (teyit kapanışla)'),('Kırılım geçerli' if done else 'Kırılım seviyesi '+f2(T)+' seans içinde aşıldı; günlük kapanış üstünde kalırsa teyit')+('; hedefe %'+f'{pc(Tg,p):.1f}'.replace('.',',')+' kaldı.' if Tg else '.'),G
        lv=T/1.01
        if done and p>=lv*0.985: return 'AL (geri test)','Kırılan seviye ('+f2(lv)+') artık destek ve test ediliyor: alım bölgesi, '+f2(S)+' altı kapanışta çık.',G
        if done: return 'BEKLE','Kırılım başarısız olabilir, fiyat '+f2(lv)+' seviyesinin altına döndü: '+f2(T)+' üstü kapanış gelirse al, '+f2(S)+' altı kapanışta iptal.',O
        return 'BEKLE','Kırılıma %'+f'{pc(T,p):.1f}'.replace('.',',')+' kaldı: '+f2(T)+' üstü günlük kapanışta al, stop '+f2(S)+'.',O
    else:
        if p>=S: return 'İPTAL','Düşüş formasyonu bozuldu: fiyat '+f2(S)+' üstünde.',G
        if Tg and p<=Tg: return 'HEDEF','Düşüş hedefi ('+f2(Tg)+') görüldü; short kâr al.',G
        if p<=T: return 'SAT / ALMA',('Düşüş teyitli' if done else f2(T)+' seans içinde kırıldı; kapanış altında kalırsa teyit')+(f'; hedef {f2(Tg)}.' if Tg else '.'),R_
        lv=T/0.99
        if done and p<=lv*1.015: return 'SAT / SHORT (geri test)','Kırılan seviye ('+f2(lv)+') artık direnç ve test ediliyor: short bölgesi, '+f2(S)+' üstü kapanışta çık.',R_
        if done: return 'DİKKAT','Fiyat kırılan seviyenin ('+f2(lv)+') üstüne döndü: düşüş zayıfladı, '+f2(S)+' üstü kapanışta formasyon iptal.',O
        return 'DİKKAT','Düşüş kırılımına %'+f'{pc(p,T):.1f}'.replace('.',',')+' var: '+f2(T)+' altı kapanışta sat / alma.',O
def buyzone(r,p):
    bs=[x for x,_ in r['buys']]; S=r['stop']; W=["%40","%35","%25"]
    if p<=S: return 'STOP','Fiyat stopun ('+f2(S)+') altında: alım planı iptal.',R_
    if not bs: return 'İZLE','Kademe yok.',Gr
    for k,a in enumerate(bs):
        if abs(pc(p,a))<=1.5: return f'AL (A{k+1})',f'A{k+1} bölgesinde ({f2(a)}): {W[k]} kademe al, stop {f2(S)}.',G
    if p>bs[0]: return 'BEKLE',f"A1'e ({f2(bs[0])}) %"+f"{pc(p,bs[0]):.1f}".replace('.',',')+' var: o seviyeye gelmeden alma.',O
    k=max(i for i,a in enumerate(bs) if p<a)
    nxt=bs[k+1] if k+1<len(bs) else None
    alin=' + '.join(f'A{i+1}' for i in range(k+1))
    return f'AL ({alin})',f'Fiyat A{k+1} altında: {alin} kademe'+('leri' if k else 'si')+' alınabilir'+(f'; sıradaki A{k+2} {f2(nxt)} (%'+f'{pc(p,nxt):.1f}'.replace('.',',')+' aşağıda)' if nxt else '')+f', stop {f2(S)}.',G
def swing_r(r,p):
    sw=r['swing']; a=swing(sw,p); q=r['pattern']
    if q and sw['why'].startswith(q['name'][:10]):
        b=pattern(q,p)
        if not a[0].startswith(('STOP','KÂR AL')): return b
    return a
def general(r,p):
    if r['swing']: return swing_r(r,p)
    if r['cls']=='ALIM BÖLGESİNDE': return buyzone(r,p)
    if r['pattern']: return pattern(r['pattern'],p)
    s1=r['sells'][0][0] if r['sells'] else None; a1=r['buys'][0][0] if r['buys'] else None
    if r['cls']=='TEKNİK OLUMLU':
        if a1 and p<=a1*1.015: return 'AL (A1)','Trend olumlu ve fiyat A1 geri çekilme bölgesinde ('+f2(a1)+').',G
        return 'BEKLE','Trend olumlu ama fiyat yukarıda: A1 '+f2(a1)+' civarına geri çekilmede al.' if a1 else 'Trend olumlu; geri çekilme bekle.',O
    if r['cls']=='ZAYIF / BEKLE': return 'ALMA','Haftalık trend aşağı'+(': '+f2(s1)+' üstü kapanış ve dip oluşumu olmadan alma.' if s1 else '.'),R_
    return 'BEKLE',(f'{f2(a1)} desteği ile {f2(s1)} direnci arasında: hangi yöne kapanışla kırarsa o yönde işlem.' if a1 and s1 else 'Yön belirsiz.'),Gr
