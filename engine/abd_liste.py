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
def sira(s_): return (0 if (s_.get('src') not in ('izleme','tarama') or s_.get('side')!='LONG' or kirilim_mi(s_)) else 1,-s_.get('olusum_puan',s_.get('hacim_kat') or 0),-s_.get('rr',0))   # 19 Ara: kırılım olmayan (İZLEME) kurulumlar sonda

def _sk_eski(s_):
    """Sektör sınırı anahtarı, 25 Ara öncesiyle aynı: yalnız tarama/geniş evren sektörü, yoksa hisse kodu.
    wl_list.SECTOR_EK gösterim etiketidir; sınıra girmez (kural değişikliği sayılır, sınanmadı)."""
    try:
        from wl_list import SCAN_SECTOR, SECTOR
        return SCAN_SECTOR.get(s_['t']) or SECTOR.get(s_['t']) or s_['t']
    except Exception:
        return s_.get('sector') or s_['t']
def _cesitli(L,n,sinir=SEKTOR_SINIR):
    out=[]; say={}
    for s_ in L:
        k=_sk_eski(s_)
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
ODAK_NOT=' · 2 aylık odaklı kural: günün en sıkı tabanlı kırılımı, 60 işlem günü, hedefler 1,5 kat uzak, 1. hedefte satış yok; işlem başına hesabın %2’si risk, tek işlem en çok %50'
ODAK_ALT_NOT=' · SPY 200 altında, 50 günlüğün üstünde: yarım risk (hesabın %1’i)'
ODAK_ANKOR='2026-12-15'   # seçim günleri: bu günden itibaren 3 işlem gününde bir (sınamayla aynı sıklık)
def odak_gunu(cut):
    """cut (analiz günü) seçim günü mü; değilse sıradaki seçim günü. Sınama (odak_sinama.py, 18 Ara): her gün seçmek aynı getiride
    en büyük düşüşü −%30'dan −%55'e çıkarıyor (nakit hep son sinyallere bağlanıyor); 3 günde bir seçim sınanan kural."""
    import numpy as np
    k=int(np.busday_count(ODAK_ANKOR,cut))%3
    return k==0, str(np.busday_offset(np.datetime64(cut,'D'),(3-k)%3,roll='forward'))
def odak_isaretle(TR,rej,cut=None):
    """2 aylık listede AL yalnız günün taban sıkışması sırasındaki 1. kırılım kurulumuna; hedefleri 1,5 kat uzatır, diğerlerini İZLEME yapar.
    19 Ara (erdem "Yani ilki olsun"): SPY 200 altında da AL var, yarım riskle (kirilim_isaretle stopu 1 ATR'ye yaklaştırır).
    Döner: seçilen sembol ya da None."""
    d=TR.get('aylik') or {}
    if not ODAK or not d: return None
    ust=(rej or {}).get('spy200') is not False
    hepsi=[s_ for k in ('long','risk','etf','short') for s_ in (d.get(k) or [])]
    aday=[s_ for k in ('long','risk') for s_ in (d.get(k) or []) if s_.get('side')=='LONG' and s_.get('src') in ('izleme','tarama')
          and not s_.get('pending') and s_.get('type')!='Tetik bekliyor' and kirilim_mi(s_) and not s_.get('izleme')]
    gun,sonraki=odak_gunu(cut) if cut else (True,None)
    _d=spy_alti_durum(rej); sec=max(aday,key=sira_anahtar) if (aday and gun and _d in ('normal','acik')) else None
    for s_ in hepsi:
        if s_.get('t1') is not None and s_.get('t2') is not None and 't1_0' not in s_:
            g=s_['entry']; s_['t1_0'],s_['t2_0']=s_['t1'],s_['t2']; s_['t1']=float(g+ODAK_TK*(s_['t1']-g)); s_['t2']=float(g+ODAK_TK*(s_['t2']-g))
            s_['tp']=abs(s_['t2']/g-1)
        s_['odak']=s_ is sec; s_['izleme']=s_ is not sec; s_['h1sat']=False; s_['sure_gun']=ODAK_N
        if s_ is sec: s_['why']=s_.get('why','')+ODAK_NOT+('' if ust else ODAK_ALT_NOT)
        else:
            s_['izleme_neden']=(izleme_nedeni(s_) if (s_.get('side')=='LONG' and s_.get('src') in ('izleme','tarama') and not kirilim_mi(s_)) else
                               'SPY 200 günlük ortalamanın altında: odaklı kuralda yeni AL yok' if _d=='eski' else
                               SPY50_IZLEME_NOT if _d=='kapali' else
                               'odaklı kural 3 işlem gününde bir seçer; sıradaki seçim '+str(sonraki)+' kapanışında' if not gun else
                               'odaklı kural günün yalnız en sıkı tabanlı 1. kırılımını alır'+('' if s_ in aday else ' (ETF, tetik bekleyen ve açığa satış kurulumları dışarıda)'))
    return sec['t'] if sec else None
def sira_anahtar(s_): return (s_.get('olusum_puan',s_.get('hacim_kat') or 0),s_.get('rr',0))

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

# ---- Yalnız kırılımda AL + SPY 200 altında yarım risk (erdem 19 Ara) ----
# erdem: "Geri çekilimden sonra kırılım yaparsa orda aldır işte · Yine kırılım" → sinama_abd/ger_kirilim_sinama.py (1990-2026, 3 günde bir tarama):
# seçilen tetik = hacimli 20 günlük zirve kırılımı YA DA hacimli geri çekilme tepesi kırılımı (hacim > 1,3 × 20 g ort.); geri çekilme / tetik bekleyen
# kurulumlar İZLEME. 2 hafta ilk 3: +0,083R → +0,077R, portföy %15,7/−45 → %15,4/−45 (aynı); 2 aylık odaklı: %30,5/−30 → %26,5/−28,5
# (1993-2009 %34,7/−20 → %24,9/−26; 2010-2026 %26,6/−30 → %27,6/−28,5). Denenen diğerleri: yalnız 20g kırılım (2 ay %25,4/−35), boşluk doldurma
# sonrası (2 ay %7,6), geri çekilme tepesi tek başına (%18,5/−41), önce geri çekilme + 20g kırılım (2 hafta en iyi +0,086R ama 2 ay %24,3/−39,5).
# erdem 19 Ara "Yani ilki olsun" (sinama_abd/yakin_stop_sinama.py): SPY 200 altında iki listede de AL var, risk yarıya iner; 2 aylıkta stop girişin
# en çok 1 ATR altı. 2 ay: SPY<200'de AL yok %29,1/−30 → AL + 1 ATR + yarım risk %31,8/−37; 2 hafta: tam riskle AL %8,9/−65 → yarım risk %10,4/−42.
KIRILIM_TIP=('Kırılım','Tepe kırılımı')
KIRILIM_TEST=dict(kaynak='sinama_abd/ger_kirilim_sinama.py + yakin_stop_sinama.py',donem='1993-2026',
                  hafta=dict(once=(15.7,-45),sonra=(15.4,-45),R=(0.083,0.077)),ay=dict(once=(30.5,-30.0),sonra=(26.5,-28.5)),
                  spy_alti=dict(kural='SPY<200: AL yalnız SPY>50g, 2 ayda yarım risk',ay=((26.5,-24.8),(30.2,-26.3)),hafta=((15.5,-62),(15.7,-34))))
SPY_ALTI_AL=True   # 19 Ara erdem "Listeye ekle": SPY 200 altında AL yalnız SPY 50 günlük ortalamanın ÜSTÜNDEYKEN; 2 aylıkta yarım risk, 2 haftalıkta tam.
                   # Sınama (yalnız-kırılımla birlikte, 1993-2026): 2 ay AL yok %26,5/−24,8 → %30,2/−26,3 (4 on yılda getiri ↑; SMA 20/75/100 de iyi);
                   # 2 hafta her zaman AL %15,5/−62 → %15,7/−34. SPY<200 & >50g kırılımlar +0,45R, <50g +0,11R (2 ay). False: SPY<200'de 2 ay AL yok, 2 hafta AL.
SPY50_IZLEME_NOT='AL bekliyor: SPY 200 ve 50 günlük ortalamasının altında; AL SPY 50 günlüğün üstüne dönünce verilir'
def spy_alti_durum(rej):
    """'normal' (SPY>200) · 'acik' (SPY<200 ama >50g: AL var) · 'kapali' (SPY<200 ve <50g: AL yok) · bayrak kapalıysa SPY<200 → 'eski'."""
    r=rej or {}
    if r.get('spy200') is not False: return 'normal'
    if not SPY_ALTI_AL: return 'eski'
    return 'acik' if r.get('spy50') else 'kapali'
RISK_ORANI={'haftalik':'0.01','aylik':'0.02'}   # işlem başına hesabın payı; ondalık metin (uygulama Decimal ile okur, float değil)
RISK_YARIM={'haftalik':'0.01','aylik':'0.01'}   # SPY<200 & >50g: 2 aylıkta yarım; 2 haftalık tam riskle sınandı
KIRILIM_IZLEME_NOT='kırılım değil (geri çekilme): AL fiyat kırılım yapınca verilir'
HACIM_IZLEME_NOT='kırılım hacimsiz (hacim 20 günlük ortalamanın 1,3 katından az): AL hacimli kırılımda verilir'
TETIK_IZLEME_NOT='henüz kırılmadı: AL kırılım kapanışında verilir'
def izleme_nedeni(s_):
    if s_.get('type') in KIRILIM_TIP and not s_.get('pending'): return HACIM_IZLEME_NOT
    if s_.get('pending') or s_.get('type')=='Tetik bekliyor': return TETIK_IZLEME_NOT
    return KIRILIM_IZLEME_NOT
_TUM=None
def _tum_kurulumlar():
    """trade_engine.setup ile aynı mantık, ama her tür kurulumu döndürür (setup yalnız en yüksek puanlıyı verir; geri çekilme puanı yüksekse
    aynı gündeki kırılım kayboluyordu). Kaynak koddan türetilir, böylece setup değişirse bu da değişir."""
    global _TUM
    if _TUM is None:
        import inspect, trade_engine as TE
        src=inspect.getsource(TE.setup).replace('def setup(','def _hepsi(').replace('    best={}\n','    return out\n    best={}\n')
        if 'return out\n    best={}' not in src: raise RuntimeError('trade_engine.setup yapısı değişmiş')
        ns=dict(TE.__dict__); exec(src,ns); _TUM=ns['_hepsi']
    return _TUM
def _hacimli(df):
    try: return float(df.Volume.iloc[-1])>1.3*float(df.VMA.iloc[-1])
    except Exception: return False
def tepe_kirilimi(df):
    """Geri çekilme tepesi kırılımı: son 10 mumda yükselen trendde EMA20/50'ye değen geri çekilme; tepe = geri çekilme dibinden önceki 10 mumun
    en yükseği; bugün kapanış tepenin üstüne ilk kez çıktı. Stop geri çekilme dibinin 0,2 ATR altı (en az 0,6 ATR); hedefler trade_engine ile aynı."""
    import trade_engine as TE
    try:
        L,H,C=df.Low.values,df.High.values,df.Close.values; E20,E50=df.EMA20.values,df.EMA50.values; n=len(df)
        if n<80 or not (E50[-1]>E50[-11] and TE.trend(df.iloc[:-1])>0): return None
        dok=[j for j in range(n-10,n-1) if L[j]<=max(E20[j],E50[j])*1.004]
        if not dok: return None
        p=min(dok,key=lambda j:L[j])
        if p<1: return None
        h=float(H[max(0,p-10):p].max())
        if not (C[-1]>h and C[-2]<=h): return None
        a=float(df.ATR.iloc[-1]); e=float(C[-1]); st=float(L[p])-0.2*a
        if e-st<0.6*a: st=e-0.6*a
        R=e-st; piv=TE._pivots(df); res=sorted([y for i,k,y in piv if k=='H' and y>e*1.003])
        t1=next((y for y in res if y>e+0.8*R),e+1.5*R); t2=max(e+2.5*R,next((y for y in res if y>t1*1.002),e+2.5*R))
        rr=(t2-e)/R
        if rr<2.0: return None
        hv=_hacimli(df)
        return dict(side='LONG',type='Tepe kırılımı',entry=e,stop=float(st),t1=float(t1),t2=float(t2),rr=float(rr),score=50.0,
                    why=f'geri çekilmeden sonra kısa vadeli tepe ({h:,.2f}) kırıldı'+(' · hacimli' if hv else ''),pending=False,atr=a,label='günlük')
    except Exception: return None
def kurulum_sec(df,htf,min_rr,label):
    """Liste kurulumu: LONG tarafta önce hacimli kırılım (20 günlük zirve), sonra hacimli geri çekilme tepesi kırılımı; ikisi de yoksa
    trade_engine'in en iyi LONG kurulumu (geri çekilme vb.) gelir ve kirilim_mi() yanlış olduğu için İZLEME işaretlenir. SHORT aynen."""
    import trade_engine as TE
    best=TE.setup(df,htf,min_rr,label); sh=[s for s in best if s['side']=='SHORT']; lg=[s for s in best if s['side']=='LONG']
    try: tum=[s for s in _tum_kurulumlar()(df,htf,min_rr,label) if s['side']=='LONG']
    except Exception: tum=lg
    k=[s for s in tum if s['type']=='Kırılım' and 'hacimli' in s['why']]
    if not k:
        tp=tepe_kirilimi(df)
        if tp and 'hacimli' in tp['why']: k=[tp]
    return (k[:1] or lg[:1])+sh
def kirilim_mi(s_):
    """AL verilebilen kurulum: hacimli kırılım / hacimli tepe kırılımı / formasyon kırılımı (kama-üçgen, 18 Ara)."""
    if s_.get('formasyon') or s_.get('type')=='Formasyon kırılımı': return True
    return s_.get('type') in KIRILIM_TIP and 'hacimli' in (s_.get('why') or '') and not s_.get('pending')
SON_DURUM=None
KURAL_SRC=('izleme','tarama','makro')   # kırılım ve SPY 50 kuralının uygulandığı kaynaklar. Makro ayrıca sınanmadı; kuralsız AL vermemesi için hisseyle aynı (Motor-ABD 20 Ara)
def kirilim_isaretle(TR,rej):
    """2 hafta ve 2 ay listelerinde (hisse ve makro kaynakları; kaldıraçlı ETF ayrı kurallı) kırılım olmayan LONG kurulumları İZLEME yapar; risk oranını yazar.
    SPY 200 altında: SPY 50 günlüğün altındaysa hisse AL'ları İZLEME (SPY50_IZLEME_NOT); üstündeyse 2 aylıkta yarım risk. odak_isaretle'den ÖNCE çağrılır."""
    global SON_DURUM
    d=spy_alti_durum(rej); SON_DURUM=d                     # takip.py okur: 'kapali'da bekleyen hisse kaydı tetiklenirse AL verilmez
    for w in ('haftalik','aylik'):
        for k,L in ((TR.get(w) or {}).items()):
            for s_ in L:
                if s_.get('side')!='LONG': continue
                yar=(d=='acik' and w=='aylik'); s_['risk_orani']=(RISK_YARIM if yar else RISK_ORANI)[w]; s_['yarim_risk']=yar
                if s_.get('src') not in KURAL_SRC: continue   # 20 Ara: makro (QQQ, SPY, GLD, SLV, BTC) de aynı kurala tabi (canlı 231 çelişkisi: kapali'da QQQ AL)
                if not kirilim_mi(s_): s_['izleme']=True; s_['izleme_neden']=izleme_nedeni(s_)
                elif d=='kapali': s_['izleme']=True; s_['izleme_neden']=SPY50_IZLEME_NOT

def saglam_olusum(dd):
    """Tamamlanmış günlük mumlar. Bugünkü hacim seçime ve sıraya girmez."""
    import math
    if len(dd)<21 or not dd.index.is_monotonic_increasing or not dd.index.is_unique:
        return []
    bars=dd.iloc[-21:]
    prices=bars[['Low','High','Close']]
    if not all(math.isfinite(x) and x>0 for x in prices.to_numpy().flat):
        return []
    if (bars.Low>bars.Close).any() or (bars.High<bars.Close).any():
        return []
    base=bars.iloc[:-1]
    if not all(math.isfinite(x) and x>0 for x in base.Volume):
        return []
    entry=float(bars.Close.iloc[-1])
    level=float(base.High.max())
    if entry<5 or entry<=level or (base.Volume*base.Close).mean()<20_000_000:
        return []
    spread=(base.High-base.Low)/base.Close
    old,new=spread.iloc[:-5].mean(),spread.iloc[-5:].mean()
    floor=float(base.Low.iloc[-5:].min())
    if not 0<new<old or floor<=base.Low.iloc[:-5].min():
        return []
    atr=float(bars.ATR.iloc[-1])
    if not math.isfinite(atr) or atr<=0:
        return []
    risk=max(atr,entry-floor+0.1*atr)
    if risk>3.5*atr or risk>=entry:
        return []
    quality=float(100*(1-new/old))
    return [dict(side='LONG',type='Formasyon kırılımı',entry=entry,stop=entry-risk,
                 t1=entry+risk,t2=entry+2*risk,rr=2.,score=50.,olusum_puan=quality,
                 why=f'Daralan taban · aralık %{quality:.1f} daraldı · yükselen dip bölgesi · 20 günlük direnç üstü kapanış',
                 pending=False,atr=atr,label='günlük',
                 formasyon=dict(ad='Daralan taban',durum='kırılım',
                                gun=bars.index[-1].strftime('%Y-%m-%d'),seviye=level))]
