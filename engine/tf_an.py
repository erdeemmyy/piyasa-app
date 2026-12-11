"""Seçilen zaman dilimine göre teknik analiz: her mum türü (15 dk, 1 sa, 4 sa, günlük, haftalık, aylık) kendi mumlarıyla ayrı analiz edilir.
 - Formasyonlar: patterns2 (kullanıcının "Formasyon Çizimi" belgesi: pivotlar, toleranslar, oluşuyor / teyitli / başarısız, Bulkowski hedefleri)
 - Trend, trend çizgisi, kanal, destek–direnç, hacim, ADX, mumlar: hb_ta (Teknik Analiz El Kitabı kuralları)
 - Karar (AL / BEKLE / ALMA): o zaman dilimindeki puana göre. Puan = el kitabı puanı (−20…+20) + formasyon (teyitli ±15, oluşuyor ±5)
   + fiyatın 50 mumluk ortalamaya göre yeri (±5). >= +15 AL, <= −15 ALMA, arası BEKLE.
   Haftalık / aylık mumlarda formasyon toleransları o mumlara göre ayarlıdır (patterns2.TFP); formasyonun karara etkisi ±6 / ±2 ile sınırlıdır.
   Bu karar kural tabanlı bir okumadır; geçmişte sınanmış bir getiri beklentisi değildir."""
import re, numpy as np, pandas as pd
import trade_engine as TE, patterns2, hb_ta
PENCERE={'m15':260,'h1':300,'h4':200,'d':250,'w':200,'mo':160}
ETIKET={'m15':'15 dakikalık','h1':'1 saatlik','h4':'4 saatlik','d':'günlük','w':'haftalık','mo':'aylık'}
def analiz(df,tf):
    intra=tf in ('m15','h1','h4'); lab=ETIKET[tf]
    df=df.dropna(subset=['Close'])
    if len(df)<(36 if tf=='mo' else 60): return None
    v=TE.ind(df).iloc[-PENCERE[tf]:]
    fm=(lambda i:int(i.timestamp())) if intra else (lambda i:int(pd.Timestamp(i.date()).timestamp()))
    p2=None; hb=None
    try: p2=patterns2.analyze(v,fm,tf,tam=df)
    except Exception: p2=None
    try: hb=hb_ta.analyze(v,fm,lab)
    except Exception: hb=None
    if not p2 and not hb: return None
    p2=p2 or dict(lines=[],markers=[],levels=[],texts=[],pats=[]); hbx=hb or dict(lines=[],markers=[],levels=[],texts=[],info=dict(score=0,struct='',adx=0))
    c=float(v.Close.iloc[-1]); e50=float(v.EMA50.iloc[-1]) if 'EMA50' in v and pd.notna(v.EMA50.iloc[-1]) else None
    puan=float(hbx['info'].get('score',0)); ned=[]
    st=hbx['info'].get('struct')
    if st=='up': ned.append('trend yapısı yukarı')
    elif st=='dn': ned.append('trend yapısı aşağı')
    pat=(p2['pats'] or [None])[0]
    if pat:
        uz=tf in ('w','mo') or pat.get('type') in ('cup','rbot')    # haftalık / aylık formasyonların ve fincan–kulp / çanağın sınamada yön öngörüsü çıkmadı: karara etkisi küçük tutulur
        k=(6 if uz else 15) if pat['state']=='teyitli' else (2 if uz else 5) if pat['state']=='oluşuyor' else 0
        puan+=k if pat['bull'] else -k
        if pat['state']=='başarısız': puan+=(-3 if uz else -8) if pat['bull'] else (3 if uz else 8)
        ned.append('%s %s (%s)'%(pat['name'],pat['state'],'yükseliş yönlü' if pat['bull'] else 'düşüş yönlü'))
    if e50:
        puan+=5 if c>e50 else -5; ned.append('fiyat 50 mumluk ortalamanın '+('üstünde' if c>e50 else 'altında'))
    k='AL' if puan>=15 else 'ALMA' if puan<=-15 else 'BEKLE'
    ek=''
    if pat and pat['state']=='oluşuyor': ek=' Kırılım seviyesi %s: bu seviyenin %s mum kapanışı gelmeden işlem yok.'%(('%.2f'%pat['bp']).replace('.',','),'üstünde' if pat['bull'] else 'altında')
    elif pat and pat['state']=='teyitli': ek=' Hedef %s–%s, geçersizlik %s.'%tuple(('%.2f'%x).replace('.',',') for x in (min(pat['t_lo'],pat['t_hi']),max(pat['t_lo'],pat['t_hi']),pat['inval']))
    T=[re.sub(r'günlük kapanış','mum kapanışı',x) for x in p2['texts']]+list(hbx['texts'])
    return dict(lines=p2['lines']+hbx['lines'],markers=sorted(p2['markers']+hbx['markers'],key=lambda m:m['time']),levels=p2['levels']+hbx['levels'],texts=T,pats=p2['pats'],
                karar=dict(k=k,puan=round(puan,1),neden=(lab.capitalize()+' mumlarda '+', '.join(ned)+'.' if ned else lab.capitalize()+' mumlarda belirgin sinyal yok.')+ek),n=int(len(v)))
