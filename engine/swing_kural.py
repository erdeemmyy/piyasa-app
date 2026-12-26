"""Swing kuralları katmanı — kullanıcının "Swing trade: hisse taraması, long/short kuralları ve beta" raporundaki kurallar.
Mevcut kurulum motoruna ve puanlamaya DOKUNMAZ; her kuruluma bir "kural uyumu" kaydı ekler ve rapordaki elemeyi şöyle uygular:
- Piyango profili (son 21 günün en yüksek tek günlük getirisi MAX ya da hisseye özgü oynaklık, evrenin en üst %20'sinde) olan long kurulum
  normal listeden çıkarılır, silinmez: nedeniyle birlikte "Riskli" listesine taşınır.
- Diğer kurallar (piyasa rejimi, hissenin 200 günlük ortalaması, vadeye uygun sinyal, beta aralığı, bilanço tarihi) kontrol listesi olarak gösterilir.
- Pozisyon boyutu: (sermaye × %0,5–1) / stop mesafesi.
Ölçüler: beta = 252 günlük günlük getirilerle SPY'ye karşı; özgül oynaklık = son 63 günde piyasa modelinden artan getirinin standart sapması;
momentum = 12-1 ay getirisi; RSI(2); 52 hafta zirvesine uzaklık.
Tek hisse short'u: raporun ve uygulamanın kendi sınamasının sonucu aynı (destek yok); listede zaten yer almıyor."""
import os, json, datetime as dt
import numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__))

def _rsi2(c):
    d=c.diff(); u=d.clip(lower=0).ewm(alpha=0.5,adjust=False).mean(); a=(-d.clip(upper=0)).ewm(alpha=0.5,adjust=False).mean()
    return float((100-100/(1+u/a.replace(0,np.nan))).iloc[-1]) if len(c)>5 else float('nan')

def olcum(D,CUT,T,olcut='SPY'):
    """T'deki hisseler için ölçüler + evren içi yüzdelik sıralar."""
    spy=D[olcut].Close[D[olcut].index<CUT].pct_change() if olcut in D else None; M={}
    for t in T:
        try:
            c=D[t].Close; c=c[c.index<CUT].dropna()
            if len(c)<130: continue
            r=c.pct_change(); m=dict(max21=float(r.iloc[-21:].max())*100,ust200=bool(c.iloc[-1]>c.iloc[-200:].mean()) if len(c)>=200 else None,rsi2=_rsi2(c),
                                     d52=float(c.iloc[-1]/c.iloc[-252:].max()-1)*100,mom=float(c.iloc[-22]/c.iloc[-253]-1)*100 if len(c)>=253 else None,beta=None,ivol=None)
            if spy is not None:
                x=pd.concat([r,spy],axis=1).dropna(); x.columns=['h','m']
                if len(x)>=120:
                    y=x.iloc[-252:]; b=float(y.h.cov(y.m)/y.m.var()); m['beta']=b; z=x.iloc[-63:]; m['ivol']=float((z.h-b*z.m).std())*100
            M[t]=m
        except Exception: pass
    for k in ('max21','ivol'):
        v=pd.Series({t:m[k] for t,m in M.items() if m.get(k) is not None}).rank(pct=True)
        for t,p in v.items(): M[t][k+'_p']=float(p)
    return M

def rejim(D,CUT):
    """SPY 200 gün durumu + piyasa yönü algoritmasının SPY için durumu (NORMAL / AYI / FIRSAT …)."""
    R=dict(spy200=None,durum=None)
    try:
        c=D['SPY'].Close; c=c[c.index<CUT].dropna(); R['spy200']=bool(c.iloc[-1]>c.iloc[-200:].mean()); R['spy50']=bool(c.iloc[-1]>c.iloc[-50:].mean())   # spy50: abd_liste.spy_alti_durum (19 Ara)
    except Exception: pass
    try:
        y=json.load(open(os.path.join(HERE,'yon.json'))); v=next((x for x in (y.get('varliklar') or []) if x.get('sembol')=='SPY'),None)
        if v: R['durum']=str(v.get('durum') or '').upper() or None
    except Exception: pass
    d=R['durum'] or ''
    R['mod']='firsat' if 'FIRSAT' in d else 'ayi' if ('AYI' in d or R['spy200'] is False) else 'normal'
    R['beta_aralik']={'normal':[0.5,1.2],'ayi':[0.0,0.5],'firsat':[1.2,1.8]}[R['mod']]
    return R


def rejim_pazar(D,CUT,endeks,ad,rozet=None):
    """ABD dışı piyasa (BIST): endeksin 200 gün durumu + o piyasanın yön kartı rozeti (AL / ZAYIF AL / TUT / SAT). 'Fırsat' durumu yalnız ABD modelinde var."""
    R=dict(spy200=None,durum=rozet,ad=ad)
    try:
        c=D[endeks].Close; c=c[c.index<CUT].dropna(); R['spy200']=bool(c.iloc[-1]>c.iloc[-200:].mean())
    except Exception: pass
    R['mod']='ayi' if (R['spy200'] is False or rozet=='SAT') else 'normal'
    R['beta_aralik']={'normal':[0.5,1.2],'ayi':[0.0,0.5]}[R['mod']]
    return R

def bilanco(T,azami=40):
    """Yaklaşan bilanço tarihleri (önbellekli, 5 günde bir). Alınamazsa boş döner; o zaman kural 'bilinmiyor' görünür."""
    fn=os.path.join(HERE,'bilanco.json'); today=dt.date.today()
    try: C=json.load(open(fn))
    except Exception: C={}
    n=0
    for t in T:
        v=C.get(t)
        if v and (today-dt.date.fromisoformat(v['a'])).days<5: continue
        if n>=azami: break
        n+=1
        try:
            import yfinance as yf
            cal=yf.Ticker(t).calendar or {}; ed=cal.get('Earnings Date') or []
            ed=[x for x in (ed if isinstance(ed,(list,tuple)) else [ed]) if x]
            C[t]=dict(a=str(today),d=str(min(ed)) if ed else None)
        except Exception: C[t]=dict(a=str(today),d=None,h=1)
    try: json.dump(C,open(fn,'w'))
    except Exception: pass
    return {t:(C[t].get('d') if t in C else None) for t in T}

from tutma import TUTMA as SURE                 # elde tutma süresi (işlem günü) — bilanço kontrolü için; tek tanım tutma.py (3/10/40)

def _spy_alti_al():
    try:
        import abd_liste; return bool(abd_liste.SPY_ALTI_AL)
    except Exception: return False

def _spy_durum(R):
    """abd_liste.spy_alti_durum ile aynı karar: 'normal' / 'acik' / 'kapali' / 'eski'. abd_liste yüklenemezse aynı kural burada (bayrak kapalı sayılır)."""
    try:
        import abd_liste; return abd_liste.spy_alti_durum(R)
    except Exception:
        return 'normal' if R.get('spy200') is not False else 'eski'

def _spy_satiri(R):
    """ABD 'Piyasa rejimi' satırı: (uygun mu, metin). Listelerdeki AL / risk kararıyla birebir aynı durumdan yazılır."""
    d=_spy_durum(R)
    if d=='normal': return True,'SPY 200 günlük ortalamanın üstünde → AL var, tam risk'
    if d=='acik': return True,'SPY 200 günlük ortalamanın altında, 50 günlüğün üstünde → AL var, 2 aylıkta yarım risk'
    if d=='kapali': return False,'SPY 200 ve 50 günlük ortalamanın altında → yeni AL yok, kurulumlar İZLEME’de'
    return False,'SPY 200 günlük ortalamanın altında → 2 aylıkta yeni AL yok'

def degerlendir(s,m,R,win,bil=None,today=None):
    """Bir long kurulum için kural uyumu. Döner: dict(k=[[ad, durum(1 uygun / 0 uymuyor / None bilinmiyor), açıklama]…], uyan, toplam, piyango, neden, boyut)."""
    K=[]; f=lambda v,d=1:('%.*f'%(d,v)).replace('.',',')
    def ek(ad,ok,txt): K.append([ad,None if ok is None else int(bool(ok)),txt])
    if R.get('spy200') is not None:
        if R.get('ad'):   # BIST: endeks 200 gün + yön kartı rozeti birlikte (değişmedi)
            ek('Piyasa rejimi',R['mod']!='ayi',R['ad']+' 200 günlük ortalamanın '+('üstünde' if R['spy200'] else 'altında')+(' · piyasa yönü: '+R['durum'] if R.get('durum') else '')+{'ayi':' → yarı boyut','firsat':' → dip sonrası toparlanma: küçük pozisyon','normal':''}[R['mod']])
        else:             # ABD: satır listelerin kullandığı kuraldan (abd_liste.spy_alti_durum: yalnız SPY 200/50); yön modeli yalnız bilgi (24 Ara, Motor-ABD)
            ok,txt=_spy_satiri(R)
            ek('Piyasa rejimi',ok,txt+(' · piyasa yönü: '+R['durum']+' (bilgi, listeleri değiştirmez)' if R.get('durum') else ''))
    if m:
        ek('Hisse trendi',m.get('ust200'),'kapanış 200 günlük ortalamanın '+('üstünde' if m.get('ust200') else 'altında') if m.get('ust200') is not None else 'veri yetersiz')
        if win=='gunluk' and R.get('ad'): ek('Kısa vadeli sinyal',None,'BIST’te sayılmaz: sınamada kısa vadeli dönüş (RSI2) zarar ettirdi')
        elif win=='gunluk': ek('Kısa vadeli sinyal',m['rsi2']<10 if m['rsi2']==m['rsi2'] else None,'RSI(2) '+f(m['rsi2'],0)+' (kural: 10 altı aşırı satış)')
        else:
            ok=None if m.get('mom') is None else (m['mom']>0 and m['d52']>=-10)
            ek('Momentum ve zirve yakınlığı',ok,('12-1 ay getirisi %'+f(m['mom'],0) if m.get('mom') is not None else '12-1 ay getirisi yok')+' · 52 hafta zirvesine uzaklık %'+f(m['d52'],0)+' (kural: pozitif ve en çok %10)')
        pm=m.get('max21_p'); pi=m.get('ivol_p'); py=(pm is not None and pm>=0.8) or (pi is not None and pi>=0.8); ned=[]
        if pm is not None and pm>=0.8: ned.append('son 21 günde tek günde %'+f(m['max21'],0)+' yükseliş (evrenin en üst %20’si)')
        if pi is not None and pi>=0.8: ned.append('hisseye özgü oynaklık evrenin en üst %20’sinde')
        ek('Piyango elemesi',not py,'; '.join(ned) if ned else 'MAX ve özgül oynaklık en üst %20’de değil')
        if m.get('beta') is not None:
            a,b=R['beta_aralik']; ok=a<=m['beta']<=b
            ek('Beta',ok,'beta '+f(m['beta'],2)+' · bu rejimde önerilen aralık '+f(a,1)+'–'+f(b,1)+('' if ok else (' → küçük pozisyon' if m['beta']>b else '')))
    else: py=False; ned=[]
    if bil is not None or True:
        d=bil
        if d:
            try:
                g=int(np.busday_count(today or str(dt.date.today()),d)); ek('Bilanço tarihi',not (0<=g<=SURE[win]),'bilanço '+'.'.join(d.split('-')[::-1])+(' · elde tutma süresine denk geliyor' if 0<=g<=SURE[win] else ' · süre dışında'))
            except Exception: ek('Bilanço tarihi',None,'tarih okunamadı')
        else: ek('Bilanço tarihi',None,'tarih alınamadı; işlemden önce kontrol et')
    sm=abs(s['entry']-s['stop'])/s['entry'] if s.get('entry') else None; boy=None
    if sm and sm>0:
        atrk=abs(s['entry']-s['stop'])/s['atr'] if s.get('atr') else None
        boy=dict(stop=round(sm*100,1),atr=round(atrk,1) if atrk else None,p1=round(min(100,1/sm),0),p05=round(min(100,0.5/sm),0))
        if atrk: ek('Stop mesafesi',2<=atrk<=3.2,'stop '+f(atrk,1)+' ATR (kural: 2–3 ATR)')
    bil_=[x for x in K if x[1] is not None]
    return dict(k=K,uyan=sum(x[1] for x in bil_),toplam=len(bil_),piyango=bool(py),neden='; '.join(ned),boyut=boy,rejim=R['mod'])
