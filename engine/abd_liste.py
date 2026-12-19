"""ABD trade listeleri: filtre, puan ve sınama sabitleri (Motor-ABD kolu, 13 Ara 2026'da app_build.py'den taşındı).
Liste kuralı değişiklikleri bu dosyada yapılır; app_build.py yalnız çağırır. Dayanak sınamalar: engine/sinama_abd/ ve docs/notlar/motor-abd.md."""
import pandas as pd
def riskp(t,r):   # yüksek risk profili: oynaklık / küçük şirket / zarar
    d=r.get('fd') or {}; a=r['atrp']; mc=d.get('mcap'); nm=d.get('nm'); why=[]
    small=mc is not None and pd.notna(mc) and mc<5e9; loss=nm is not None and pd.notna(nm) and nm<0
    if a>=4.5: why.append(f'yüksek oynaklık (ATR %{a:.1f})'.replace('.',','))
    if small: why.append(f'küçük şirket ({mc/1e9:.1f} Mr$)'.replace('.',','))
    if loss: why.append('zarar ediyor')
    ok=r['src'] in ('izleme','tarama') and (a>=4.5 or (a>=3 and (small or loss)))
    return (' · '.join(why) or 'yüksek oynaklık') if ok else None
# --- işlem filtresi: en az hedef getirisi, hız (beta / oynaklık) ve sektör çeşitliliği
MIN_HEDEF={'gunluk':0.10,'haftalik':0.10,'aylik':0.10}   # günlük (kısa vade) 15 Ara'dan beri günlük mumda: tf_sinama ile aynı %10     # son hedefin (H2) girişe uzaklığı
MIN_BETA=1.0; HIZLI_ATR=3.5; MIN_ATR=2.0                    # beta >= 1 ya da günlük oynaklık >= %3,5; her durumda oynaklık >= %2
# --- kurulum puanı: uygulamanın kendi kurulumlarının geçmiş sınamasına dayanır (9 Ara 2026).
# Sınama: 535 ABD hissesi, günlük grafik, Ara 2022 – Eki 2026, 38.095 kurulum; giriş sonrası 40 işlem günü izlendi, her işlemde %0,2 maliyet.
#   Alım kurulumları: ortalama +0,19R, %42 kazanan; her yıl artıda.   Açığa satış kurulumları: ortalama −0,14R; her yıl ekside -> hisse listelerinden çıkarıldı.
#   Eski puan (üst zaman dilimi uyumu, mum teyidi vb.) sonucu sıralayamadı. Aşağıdaki etkenler iki ayrı dönemde (<=2024, 2025+) aynı yönde çalıştı:
BEKLENTI0=0.18
ETKEN=dict(hacim=0.056,rsi65=0.067,m6neg=0.12,m6yuk=-0.078,stopgenis=0.062,atr23=-0.074)
BANT=[(0.28,'güçlü',0.28,0.47),(0.20,'iyi',0.27,0.455),(0.12,'orta',0.15,0.40),(-9,'zayıf',0.05,0.35)]   # (eşik, ad, sınamadaki ort. R, kazanma oranı)
TRADE_TEST=dict(tarih='2026-12-09',n=38095,hisse=535,donem='Ara 2022 – Eki 2026',long_R=0.185,long_kazan=0.417,short_R=-0.136,short_kazan=0.339,
    bant={b[1]:dict(R=b[2],kazan=b[3]) for b in BANT})
# Pencere bazında sınama (uygulamadaki filtrelerle: en az hedef, zayıf bant yok; yalnızca alım). kazan = maliyet sonrası artıda kapanan işlem oranı.
#   günlük: 1 saatlik mum, kapanışta AL, 10 işlem günü, yalnız SPY<200 (14 Ara 2026; önceki: 3 gün, her rejim, −0,002R).  haftalık: 4 saatlik mum, 10 işlem günü, 219 hisse.  aylık: günlük mum, 40 işlem günü, 535 hisse.
# 13 Ara 2026 Motor-ABD yeniden sınaması (engine/sinama_abd/kisa_sinama.py), uygulamadaki filtrelerle: 'orta'/'zayıf' bant yok, günlük/haftalıkta 'Tetik bekliyor' yok.
TRADE_TEST['pencere']=dict(
    gunluk=dict(n=10068,hisse=480,donem='Ara 2022 – Ara 2026',R=0.103,kazan=0.345,h1=None,h2=None,stop=None,yil={'2023': 0.08, '2024': 0.092, '2025': 0.171, '2026': 0.061},sure='10 işlem günü',
                mum='günlük'),   # sinama_abd/tf_sinama.py (15 Ara 2026), günlük mum, kapanışta AL; 27 yılda (tarihsel_sinama) +0,044R
    haftalik=dict(n=10068,hisse=480,donem='Ara 2022 – Ara 2026',R=0.103,kazan=0.345,h1=None,h2=None,stop=None,yil={'2023': 0.08, '2024': 0.092, '2025': 0.171, '2026': 0.061},sure='10 işlem günü',
                mum='günlük'),   # 15 Ara: kısa vade artık 'Haftalık' adıyla (Günlük bölümü kapalı); sinama_abd/tf_sinama.py (15 Ara 2026), günlük mum, kapanışta AL; 27 yılda (tarihsel_sinama) +0,044R
    aylik=dict(n=4869,hisse=446,donem='Şub 2023 – Eki 2026',R=0.204,kazan=0.499,h1=0.422,h2=0.221,stop=0.455,yil={'2023': 0.178, '2024': 0.206, '2025': 0.29, '2026': 0.12}))
MIN_STOP_GUNLUK=0.027     # 1 saatlik kurulumlarda stop %2,7'den yakınsa maliyet kazancı yiyor (sınamada üç yılda da ekside)
def _beklenti(s_,df,dd,atrp,gunluk):
    """Alım kurulumu için sınamaya dayalı beklenen R ve bant."""
    e=BEKLENTI0; ned=[]
    if 'hacimli' in s_['why']: e+=ETKEN['hacim']; ned.append('hacim teyidi')
    if float(df.RSI.iloc[-1])>65: e+=ETKEN['rsi65']; ned.append('güçlü momentum (RSI 65+)')
    m6=float(dd.Close.iloc[-1]/dd.Close.iloc[-127]-1) if len(dd)>127 else None
    if m6 is not None and m6<0: e+=ETKEN['m6neg']; ned.append('6 aylık düşüşten dönüş')
    elif m6 is not None and m6>0.2: e+=ETKEN['m6yuk']; ned.append('6 ayda çok yükselmiş (−)')
    if gunluk and abs(s_['entry']-s_['stop'])/s_['entry']>=0.07: e+=ETKEN['stopgenis']; ned.append('geniş stop')
    if 2<atrp<=3: e+=ETKEN['atr23']; ned.append('orta oynaklık (−)')
    b=next(x for x in BANT if e>=x[0])
    return e,b,ned
SEKTOR_SINIR=3                                              # bir listede aynı sektörden en çok 3 hisse
# Sıralama (topn_sinama 15 Ara 2026, 1990-2026, 27.365 kurulum, her tarama günü en iyi 3/5):
# kırılım günü hacmi / 20 gün ortalaması yüksek olanlar 4 on yılın hepsinde, hem 10 hem 40 günde
# günün ortalamasından iyi; eski puan 4 on yılın hepsinde kötü. Liste bu sırayla dizilir.
def hacim_kat(df):
    try:
        v=float(df.Volume.iloc[-1]); m=float(df.VMA.iloc[-1])
        return round(v/m,2) if m>0 else None
    except Exception: return None
def sira(s_): return (-(s_.get('hacim_kat') or 0),-s_.get('rr',0))

def _cesitli(L,n,sinir=SEKTOR_SINIR):
    out=[]; say={}
    for s_ in L:
        k=s_.get('sector') or s_['t']
        if say.get(k,0)>=sinir: continue
        say[k]=say.get(k,0)+1; out.append(s_)
        if len(out)>=n: break
    return out
def elendi(s_,bant,win):
    """Sınamaya dayalı liste elemesi (True = listeye girmez).
    'zayıf' bant: beklenti sıfıra yakın. 'orta' bant: üç pencerede, iki dönemde ortalamayı düşürdü (sinama_abd/kisa_sinama.py, 12 Ara 2026).
    1s/4s 'Tetik bekliyor': iki dönemde de başa baş/ekside (−0,05R / −0,01R); aylıkta sorun yok."""
    if bant in ('zayıf','orta'): return True
    if win!='aylik' and s_.get('type')=='Tetik bekliyor': return True
    return False
def short_acik(rej):
    """Short listesi açık mı? Kullanıcının swing raporu: fırsat rejiminde (dip sonrası toparlanma) short yok.
    Hisse short'ları zaten her rejimde listede değil (sınamada her yıl zarar); bu kural kalan makro (SPY, QQQ, GLD, SLV, BTC) short'larını da kapatır."""
    return (rej or {}).get('mod')!='firsat'
# --- kaldıraçlı ETF'ler (sinama_abd/etf_sinama.py, 14 Ara 2026; 83 ETF, Tem 2022 – Ara 2026, günlük mumlar) ---
# Ters (-1x/-2x/-3x) ETF kurulumları aylık pencerede iki dönemde de zarar etti (−0,40R / −0,11R); çıkarınca aylık ETF ortalaması +0,15 → +0,24R.
# Haftalıkta fark küçük ve karışık (+0,09 / −0,005R): haftalıkta kalır.
# Erime: dayanak yatay/testereyken (verimlilik < 0,2) 2x ETF 40 günde kaldıraç × dayanak getirisinin medyan %3,1 gerisinde; trendde önde.
# Aynı gün dayanakta da kurulum varsa dayanak hisse risk başına daha iyi: aylık +0,27R / ETF +0,22R, haftalık +0,11R / +0,08R (iki dönemde).
ETF_NOT=' · kaldıraçlı ETF: yatay/testere piyasada günlük yeniden dengeleme yüzünden eriyor (2x, 40 günde medyan −%3,1); düşüşten sonra eski yere dönmek için dayanaktan çok daha fazla yükseliş gerekir. Dayanakta da kurulum varsa sınamada dayanak hisse risk başına daha iyi çıktı'
def ters_etf(t):
    try:
        from etf_map import ETF_UNIV
        return '-' in (ETF_UNIV.get(t) or '').rsplit(' ',1)[-1]
    except Exception: return False
def etf_elendi(t,win):
    """True = ETF bu pencerede listeye girmez (ters ETF aylıkta)."""
    return win=='aylik' and ters_etf(t)
# --- günlük pencere (sinama_abd/gunluk_sinama.py, 14 Ara 2026; kullanıcı kararı "Evet, 10 gün tut") ---
# 1 saatlik kurulumlar SPY 200 günlük ortalamanın üstündeyken 18 seçeneğin hepsinde zarar etti; altındayken hepsinde kâr
# (kapanışta AL + 10 işlem günü: +0,29R, 2025 ve 2026'da artı). Bu yüzden günlük AL yalnız SPY<200; diğer zamanlarda liste yalnız izleme.
GUNLUK_IZLEME_NOT=' · İZLEME: SPY 200 günlük ortalamanın üstünde; sınamada günlük kurulumlar bu piyasada zarar etti, AL verilmez'
def gunluk_al(rej):
    # 15 Ara 2026: kısa vade günlük muma geçti; 27 yıllık sınamada (tarihsel_sinama) SPY<200 daha kötü çıktı, rejim şartı kaldırıldı (kullanıcı kararı).
    return True
def gunluk_isaretle(TR,rej):
    """SPY 200 üstündeyse günlük listedeki kurulumlara izleme işareti koyar. Döner: AL açık mı."""
    al=gunluk_al(rej)
    for k,L in (TR.get('gunluk') or {}).items():
        for s_ in L:
            s_['izleme']=not al
            if not al and GUNLUK_IZLEME_NOT not in s_.get('why',''): s_['why']=s_.get('why','')+GUNLUK_IZLEME_NOT
    return al
# --- risk etiketi (kullanıcı, 15 Ara 2026: "2x ETF'ler risk göz önünde alınarak puanlansın") ---
# Betimleyicidir, getiri tahmini değildir: stop olursa kayıp yüzdesi, kaldıraç ve şirket riski. Puan sınamada sıralamadığı için (sinama: takip2
# işlemleri, yüksek puanlı üçte bir haftalık/aylıkta en kötü) kullanıcı seçimini bu etiket ve pencerenin sınanmış ortalamasıyla yapar.
RISK_AD=('Düşük','Orta','Yüksek','Çok yüksek')
def risk_etiketi(s_,src,rk,t):
    stp=abs(s_['entry']-s_['stop'])/s_['entry']*100 if s_.get('entry') else 0
    sev=0 if stp<5 else 1 if stp<10 else 2; ned=['stop olursa kayıp %'+('%.1f'%stp).replace('.',',')]
    lev=None
    if src=='etf':
        try:
            from etf_map import ETF_UNIV
            lev=float((ETF_UNIV.get(t) or '').rsplit(' ',1)[-1].rstrip('x'))
        except Exception: lev=None
        if lev is not None and abs(lev)>=2:
            sev+=1 if abs(lev)<3 else 2; ned.append('%gx kaldıraç: yatay piyasada erir'%abs(lev))
        if lev is not None and lev<0: ned.append('ters ETF: dayanakta düşüşe oynar')
    if rk: sev+=1; ned.append(str(rk))
    return dict(risk_seviye=RISK_AD[min(sev,3)],risk_sev=min(sev,3),risk_neden=' · '.join(ned),stop_yuzde=round(stp,2))

# --- 2 aylık odaklı kural (Algoritma sınama kolu, /mnt/project-files/algoritma-sinama/rapor.md "Ek"; erdem kartı "Hemen uygulamaya al", 18 Ara 2026) ---
# 1993-2026, günlük mum kurulumları: SPY 200 günlük ortalamanın altında yeni AL yok; günün hacim sırasında yalnız 1. kurulum; 60 işlem günü,
# hedefler girişten 1,5 kat uzak, 1. hedefte yarı satış yok (hedefte devam, süre sonu uzatma aynı); işlem başına %2 risk, tek işlem en çok %50.
# Portföy sınaması: yıllık %27,7 / en büyük düşüş −%32 (1993-2009 %28,9, görmediği 2010-2026 %26,6); 300 alternatif geçmişin ortası %20,6 / −%45.
# Batan şirketler veride yok: gerçek getiri büyük olasılıkla ~%20 dolayı. Liste yine görünür; AL yalnız seçilen tek kurulumda, diğerleri İZLEME.
ODAK=True; ODAK_N=60; ODAK_TK=1.5; ODAK_RISK=0.02; ODAK_MAXPAY=0.5
ODAK_TEST=dict(yillik=27.7,dusus=-32,y1993_2009=28.9,y2010_2026=26.6,mc_orta=20.6,mc_dusus=-45,secim='3 işlem gününde bir',kaynak='1993-2026, 564 hisse, portföy: işlem başına %2 risk, tek işlem en çok %50')
ODAK_NOT=' · 2 aylık odaklı kural: günün en hacimli kırılımı, 60 işlem günü, hedefler 1,5 kat uzak, 1. hedefte satış yok; işlem başına hesabın %2’si risk, tek işlem en çok %50'
ODAK_ANKOR='2026-12-15'   # seçim günleri: bu günden itibaren 3 işlem gününde bir (sınamayla aynı sıklık)
def odak_gunu(cut):
    """cut (analiz günü) seçim günü mü; değilse sıradaki seçim günü. Sınama (odak_sinama.py, 18 Ara): her gün seçmek aynı getiride
    en büyük düşüşü −%30'dan −%55'e çıkarıyor (nakit hep son sinyallere bağlanıyor); 3 günde bir seçim sınanan kural."""
    import numpy as np
    k=int(np.busday_count(ODAK_ANKOR,cut))%3
    return k==0, str(np.busday_offset(np.datetime64(cut,'D'),(3-k)%3,roll='forward'))
def odak_isaretle(TR,rej,cut=None):
    """2 aylık listede AL yalnız günün hacim sırasındaki 1. hisse kurulumuna (SPY 200 üstündeyken); hedefleri 1,5 kat uzatır, diğerlerini İZLEME yapar.
    Döner: seçilen sembol ya da None."""
    d=TR.get('aylik') or {}
    if not ODAK or not d: return None
    ust=(rej or {}).get('spy200') is not False
    hepsi=[s_ for k in ('long','risk','etf','short') for s_ in (d.get(k) or [])]
    aday=[s_ for k in ('long','risk') for s_ in (d.get(k) or []) if s_.get('side')=='LONG' and s_.get('src') in ('izleme','tarama')
          and not s_.get('pending') and s_.get('type')!='Tetik bekliyor']
    gun,sonraki=odak_gunu(cut) if cut else (True,None)
    sec=max(aday,key=sira_anahtar) if (aday and ust and gun) else None
    for s_ in hepsi:
        if s_.get('t1') is not None and s_.get('t2') is not None and 't1_0' not in s_:
            g=s_['entry']; s_['t1_0'],s_['t2_0']=s_['t1'],s_['t2']; s_['t1']=float(g+ODAK_TK*(s_['t1']-g)); s_['t2']=float(g+ODAK_TK*(s_['t2']-g))
            s_['tp']=abs(s_['t2']/g-1)
        s_['odak']=s_ is sec; s_['izleme']=s_ is not sec; s_['h1sat']=False; s_['sure_gun']=ODAK_N
        if s_ is sec: s_['why']=s_.get('why','')+ODAK_NOT
        else:
            s_['izleme_neden']=('SPY 200 günlük ortalamanın altında: odaklı kuralda yeni AL yok' if not ust else
                               'odaklı kural 3 işlem gününde bir seçer; sıradaki seçim '+str(sonraki)+' kapanışında' if not gun else
                               'odaklı kural günün yalnız en hacimli 1. kırılımını alır'+('' if s_ in aday else ' (ETF, tetik bekleyen ve açığa satış kurulumları dışarıda)'))
    return sec['t'] if sec else None
def sira_anahtar(s_): return ((s_.get('hacim_kat') or 0),s_.get('rr',0))

# ---- Formasyon kırılımı kurulumu (2 hafta listesi) ----
# erdem 18 Ara: "formasyonları uygunsa trade'e at öneri olarak". sinama_abd/ts_islem_sinama.py (1990-2026, 3 işlem gününde bir tarama, hacim sırasıyla ilk 3,
# 10 gün, yayındaki çıkış kuralı, %0,2 maliyet): düşen kama / alçalan üçgen / daralan üçgen yukarı kırılımları mevcut kurulumlara eklenince
# ilk 3'ün ortalaması +0,052R → +0,088R; 1990'lar .081→.109, 2000'ler .010→.067, 2010'lar .068→.099, 2020'ler .057→.082.
# Doldurulmamış yukarı boşluk eklenince daha az iyi (+0,077R) → alınmadı. 2 aylık odaklı kuralda (ilk 1, 60 gün) hiçbir formasyon iyileştirmedi → yalnız 2 hafta.
FORMASYON_KAYNAK=('Düşen kama','Alçalan üçgen','Daralan üçgen')
FORMASYON_TEST=dict(kaynak='sinama_abd/ts_islem_sinama.py',donem='1990-2026',once=0.052,sonra=0.088,on={'1990lar':(0.081,0.109),'2000lar':(0.010,0.067),'2010lar':(0.068,0.099),'2020lar':(0.057,0.082)})
def formasyon_kurulumu(dd):
    """dd: günlük mum (TE.ind). Son 3 mumda yukarı kırılan düşen kama / alçalan / daralan üçgen için LONG kurulum (kapanışta AL).
    Sınamadaki gibi: giriş = son kapanış; stop = alt çizgi − 0,1 ATR (risk 1-3,5 ATR); H2 = giriş + max(formasyon yüksekliği, 2R); H1 = yarı yol."""
    try:
        import ts_formasyon as F
        g=dd.iloc[-430:]; A=F.diziler(g); R=F.kama_ucgen(A); n=len(g)
    except Exception: return []
    out=[]
    for r in R:
        if r['ad'] not in FORMASYON_KAYNAK or r['durum']!='kırılım' or r['yon']<=0 or r['gun']<n-3: continue
        e=float(g.Close.iloc[-1]); at=float(A['ATR'][-1])
        if not at>0: continue
        risk=min(max(e-(float(r['alt'])-0.1*at),1.0*at),3.5*at); st=e-risk
        t2=e+max(float(r['yuk'] or 0),2*risk); t1=e+0.5*(t2-e)
        gun=g.index[r['gun']]
        out.append(dict(side='LONG',type='Formasyon kırılımı',entry=e,stop=float(st),t1=float(t1),t2=float(t2),rr=float((t2-e)/risk),score=50.0,
                        why=f"{r['ad']} yukarı kırılımı ({gun.strftime('%d.%m')}) · sınamada (1990-2026) 2 haftalık listeye eklenmesi ilk 3'ü +0,05R'den +0,09R'ye çıkardı",
                        pending=False,atr=at,label='günlük',formasyon=dict(ad=r['ad'],durum='kırılım',gun=gun.strftime('%Y-%m-%d'),seviye=round(float(r['seviye']),4))))
        break
    return out
