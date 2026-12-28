"""İşlem takibi (tek kural, 14 Ara 2026): bir pencerede çıkan her kurulum ilk çıktığı günkü giriş, stop ve hedefleriyle kaydedilir
ve süresi dolana kadar takipte kalır; ertesi gün listeden düşse de takip sürer, yeni kurulumlar eklenir. Pencereler ve süreler (tutma.py):
günlük 3, haftalık 10, aylık 40 işlem günü. Her analizde (gün sonu) günlük mumlarla durum yeniden hesaplanır.
Kayıt dosyası: takip.json (depoda kalıcı).

Tavsiye: BEKLE (giriş gelmedi) → AL (giriş bugün tetiklendi; stop ve hedefler kayıttaki gibi) → TUT (pozisyon açık) → KAPANDI.
AL anı (sinama_abd/takip2_sinama.py): aylıkta kırılım/geri çekilme sinyal mumunun kapanışında hemen AL (+0,23 → +0,25R, iki dönemde);
'Tetik bekliyor' günlük kapanış girişi geçince. Günlükte (kısa vade, 15 Ara'dan beri günlük mum, 10 gün) de hemen AL (tf_sinama +0,10R). Haftalıkta hemen AL kötüleştirdi (haftalık +0,065 → +0,021R): AL, fiyat sonraki
günlerde giriş seviyesine dönünce (dokunuş) gelir. Gece haberi için açılış boşluğu çıkışı sınandı, üç pencerede kötüleştirdi; eklenmedi.
Stop açılışta boşlukla geçilirse çıkış açılış fiyatından sayılır (gerçekçi).
Tetiklenen kayıt bir daha BEKLE'ye dönmez; fiyat geri düşse de stop görülene kadar TUT kalır.

Değerlendirme kuralları:
- Giriş: sinyal gününden sonraki bir günlük mum giriş seviyesine değerse (ya da boşlukla üzerinden geçerse açılış fiyatından) tetiklenmiş sayılır.
- Giriş tetiklenmeden stop görülürse kurulum İPTAL olur (sonuca sayılmaz).
- Aynı mumda hem stop hem hedef görülürse stop sayılır.
- Sonuç R cinsindendir (R = giriş ile stop arası mesafe). 1. hedef görülmüşse pozisyonun yarısı orada kapatılmış varsayılır.
- Süre dolduğunda kârdaki pozisyonun stopu girişe çekilir ve bir süre daha izlenir (UZAT); zarardaki pozisyon son kapanıştan kapatılır.
- Teknik bozulma çıkışı YOK (ABD): sınamada (sinama_abd/takip_sinama.py) bozulmada çıkmak üç pencerede de sonucu kötüleştirdi
  (aylık +0,26R → +0,21R). Stop tek çıkış kuralıdır. BIST/kripto defterleri (TAKIP_DOSYA ile çalışan piyasa2.py) kendi sınamaları
  yapılana dek eski kuralla (haftalık/aylık, bozulma çıkışı) kalır; TAKIP_KURAL=tek ile yeni kurala geçer.
- Sonuçlanan kayıt bir gün daha listede görünür, ertesi günkü analizde "listeden çıkanlar"a taşınır."""
import json, os, datetime as dt
HERE=os.path.dirname(os.path.abspath(__file__)); DOSYA=os.environ.get('TAKIP_DOSYA') or os.path.join(HERE,'takip.json')
from tutma import TUTMA, bitis as _bitis0, bitis_n
def _bitis(d,w,n=None): return bitis_n(d,n) if n else _bitis0(d,w)   # kayda özel süre (k['n'], 2 aylık odaklı kural 60)
TEK=(os.environ.get('TAKIP_KURAL')=='tek') or not os.environ.get('TAKIP_DOSYA')   # ABD: tek kural; BIST/kripto: sınanana dek eski kural
SURE={w:TUTMA[w] for w in ('haftalik','aylik')}   # işlem günü. ABD 'gunluk' (kısa vade, günlük mum, 10 gün) 15 Ara'da 'haftalik' adına taşındı (kullanıcı: Günlük bölümü kapansın)
BOZULMA=not TEK
KAPALI_NOT='tetik SPY 200 ve 50 günlük ortalamasının altındayken geldi: AL verilmedi (bekleyen kayıt kapandı)'
DUZELT={('haftalik','QQQ','LONG','2026-12-18')}   # 20 Ara erdem kararı: makro kaynağın kural dışı AL'ı (hacimsiz, SPY<200&<50g) bir kez kapatılır; AL Cmt verildi, o günden beri işlem olmadı → giriş fiyatından, 0R
DUZELT_NOT='kural düzeltmesi (20 Ara): bu kurulum hacimli kırılım ve SPY 50 kuralının dışındaydı; işlem görmeden giriş fiyatından kapatıldı'
MAKRO=('QQQ','SPY','GLD','SLV','BTC-USD')
def _kapali():
    """ABD defterinde bugünkü SPY durumu 'kapali' mı (abd_liste.kirilim_isaretle yazar). BIST/kripto defterinde hep False."""
    if os.environ.get('TAKIP_DOSYA'): return False
    try:
        import abd_liste; return abd_liste.SON_DURUM=='kapali'
    except Exception: return False
def _hisse(k):
    """Hisse kaydı mı (kaldıraçlı ETF ve makro değil). Yeni kayıtlarda src, eskilerde ETF evreni ile."""
    if k.get('src'): return k['src'] in ('izleme','tarama')
    try: from etf_map import ETF_UNIV
    except Exception: ETF_UNIV={}
    return k.get('grp') in ('long','risk') and k['t'] not in ETF_UNIV and k['t'] not in MAKRO
HEMEN=('gunluk','haftalik','aylik') if TEK else ()   # AL anı: kırılım kapanışında hemen (haftalıkta yalnız 'kv' kayıtları; eski 4 saatlik haftalık kayıtlarda fiyat giriş seviyesine dönünce) (sinama_abd/takip2_sinama.py, gunluk_sinama.py, 14 Ara 2026)
HEMEN_T='2026-12-15'   # haftalıkta (eski 4 saatlik kayıtlar 15 Ara'dan önce açıldı, eski kuralla biter) ve aylıkta; bu kural bu tarihten sonra açılan kayıtlara uygulanır (eski kayıtlar açıldıkları kuralla biter)
SAATLIK=os.environ.get('SAATLIK_DOSYA') or os.path.join(HERE,'saatlik.json')   # gece çalışmasında 'saatlik' dalından alınır
DEVAM=True; DEVAM_T='2026-12-16'   # hedefte ivme sürüyorsa devam (yalnız bu tarihten sonra açılan ABD kayıtları)
GUNLUK_AL=True   # app_build ayarlar: günlük AL yalnız SPY 200 günlük ortalamanın altındayken (abd_liste.gunluk_al)
UZAT=True   # süre sonunda kârdaki pozisyon: stop girişe, bir süre daha (sinama_abd/uzatma_sinama.py, 13 Ara 2026)
SURE_SONU_METIN='Süre doldu ama kârdaysan: stopu giriş fiyatına çek, 2. hedefe ya da bir süre daha bekle (sınamada kapatmaktan daha iyi: haftalık +0,10R / aylık +0,25R).'
BITTI=('h2','stop','h1stop','iptal','sure','tetiklenmedi','bozuldu')
OLUMSUZ=('ZAYIF / BEKLE','SWING SHORT'); OLUMLU=('TEKNİK OLUMLU','ALIM BÖLGESİNDE','SWING LONG')

def _gun(s): return dt.date.fromisoformat(s)


def _hacim_kat(df, gun):
    """Sinyal (kırılım) günü hacmi / o güne kadarki 20 günlük ortalama (abd_liste.hacim_kat ile aynı tanım; VMA = 20 g basit ortalama, o gün dahil).
    25 Ara (Tasarım, erdem "açıkta yalnız hacimli AL'lar"): takip kaydında kırılım hacmi yoktu; eski kayıtlar için de sinyal tarihinden hesaplanır.
    Veri yoksa ya da ortalama 0 ise None."""
    try:
        v=df.Volume[df.index<=str(gun)].iloc[-20:].astype(float)
        if len(v)<20 or str(df.index[df.index<=str(gun)][-1].date())!=str(gun): return None
        m=float(v.mean())
        return round(float(v.iloc[-1])/m,2) if m>0 else None
    except Exception: return None

def _ust50(r,df,side):
    """Kayıt açılırken fiyat 50 günlük ortalamanın doğru tarafında mı (LONG: üstünde)."""
    try:
        s50=float(df.Close.iloc[-50:].mean()); c=float(df.Close.iloc[-1]); return bool(c>=s50) if side=='LONG' else bool(c<=s50)
    except Exception: return False

DEVAM_HATA='devam_hata'   # _devam hesap hatası işareti (kayıt kapanmaz)

def _devam(k,df,CUT,i,c,g,t1,st):
    """2. hedef görüldü ve günün kapanışı 20 günlük üssel ortalamanın üstünde (ivme sürüyor): kapatılmaz. Stop 1. hedefe çekilir, sonra izleyen stop
    (kapanış − 2 ATR); bir tutma süresi daha (tutma.py). sinama_abd/kirilim_sinama.py V1, 15 Ara 2026: kısa vade +0,101 → +0,114R, aylık +0,182 → +0,216R.
    Döner: (durum, çıkış, çıkış günü, son kapanış), None (ivme yok → H2'de kapat) ya da DEVAM_HATA (hesap yapılamadı: kayıt KAPATILMAZ,
    açık kalır, k['devam_hata'] işaretlenir; sonraki gece baştan yeniden değerlendirilir; ChatGPT issue #28 yorum 8153277028)."""
    try:
        import trade_engine as TE
        x=TE.ind(df[df.index<CUT]); j=x.index.get_loc(i)
        if not c>float(x.EMA20.iloc[j]): return None
        stp=max(st,t1,c-2*float(x.ATR.iloc[j])); d0=str(i.date()); bit=_bitis(d0,k['w'],k.get('n'))
        k.update(devam=True,devam_t=d0,bitis3=bit)
        son=c; ct=None
        for o,h,l,cc,ii in zip(x.Open.values[j+1:],x.High.values[j+1:],x.Low.values[j+1:],x.Close.values[j+1:],x.index[j+1:]):
            dd=str(ii.date())
            if dd>bit: break
            if o<=stp: k['stop2']=float(stp); return 'h2',float(o),dd,float(cc)
            if l<=stp: k['stop2']=float(stp); return 'h2',float(stp),dd,float(cc)
            son=float(cc); stp=max(stp,son-2*float(x.ATR.loc[ii]))
        k['stop2']=float(stp)
        if CUT>bit: return 'h2',son,bit,son
        return 'devam',None,ct,son
    except Exception as e:
        k['devam_hata']=f'{str(i.date())}: {type(e).__name__}'
        print('UYARI devam hesabı yapılamadı, kayıt açık bırakıldı',k.get('w'),k.get('t'),str(i.date()),type(e).__name__); return DEVAM_HATA

def _h2_cikis(devam_karari, kapanis, t2):
    """2. hedefte kapanan kaydın çıkış fiyatı. Devam kararı günün kapanışına (EMA20) bakıyorsa satış ancak o kapanışta yapılabilir: çıkış kapanış.
    Devam kararı yoksa (eski kayıt, short) hedefe dokunulduğu anda satılır: çıkış 2. hedef. (ChatGPT issue #28 yorum 8150009604, Sınama 57 B1;
    28 Ara 2026 erdem "Hatayı düzelt". Kilitli/kapanmış eski kayıtlar değişmez.)"""
    return float(kapanis) if devam_karari else float(t2)

def degerlendir(k, df, CUT):
    """k kaydını df (günlük OHLC) ile baştan değerlendirir; kaydı yerinde günceller."""
    L=k['side']=='LONG'; e,st,t1,t2=k['entry'],k['stop'],k['t1'],k['t2']; risk=abs(e-st) or 1e-9
    yon=lambda x:(x-g)/risk if L else (g-x)/risk
    b=df[(df.index>k['sinyal'])&(df.index<CUT)&(df.index<=k['bitis'])]
    g=None; gt=None; h1=False; durum='bekliyor'; cikis=None; ct=None; onceki=k['ref']; son=k['ref']; hata=False; k.pop('devam_hata',None)
    hemen=k['w'] in HEMEN and k.get('acildi','')>=HEMEN_T and (k['w']!='haftalik' or k.get('kv')); bekle=k.get('tip')=='Tetik bekliyor'
    if hemen and not bekle: g=float(e); gt=k['sinyal']; durum='acik'          # kırılım/geri çekilme: sinyal mumunun kapanışında AL
    for i,(o,h,l,c) in zip(b.index,zip(b.Open.values,b.High.values,b.Low.values,b.Close.values)):
        d=str(i.date()); son=float(c); tetik=False
        if g is None and hemen:                                                  # tetik bekleyen: günlük kapanış girişi geçince AL (o kapanıştan)
            if (l<=st if L else h>=st): durum='iptal'; ct=d; break
            if (c>=e) if L else (c<=e): g=float(c); gt=d; durum='acik'
            onceki=float(c); continue
        if g is None:
            if (onceki<e<o) or (onceki>e>o): g=float(o); tetik=True                 # boşlukla geçti: açılıştan
            elif l<=e<=h: g=float(e); tetik=True
            elif (l<=st if L else h>=st): durum='iptal'; ct=d; break
            if tetik: gt=d; durum='acik'
        if g is not None:
            stopta=(l<=st) if L else (h>=st)
            if tetik: stopta=stopta and ((c<g) if L else (c>g))                      # giriş mumunda yalnızca mum girişin tersinde kapandıysa
            if stopta: durum='h1stop' if h1 else 'stop'; cikis=float(min(o,st) if L else max(o,st)) if TEK else float(st); ct=d; break   # stop boşlukla geçildiyse açılıştan
            if (h>=t2) if L else (l<=t2):
                h1=True
                dk=DEVAM and L and TEK and k.get('acildi','')>=DEVAM_T
                dv=_devam(k,df,CUT,i,float(c),g,t1,st) if dk else None
                if dv==DEVAM_HATA: durum='h1'; hata=d; break          # hesap hatası kararmış gibi kayda geçmesin: açık kalır
                if dv: durum,cikis,ct,son=dv; break
                durum='h2'; cikis=_h2_cikis(dk,c,t2); ct=d; break
            if (h>=t1) if L else (l<=t1): h1=True; durum='h1'
        onceki=float(c)
    suredoldu=CUT>k['bitis'] and durum not in ('devam',) and not hata
    if durum in ('bekliyor',) and suredoldu: durum='tetiklenmedi'
    if durum in ('acik','h1') and suredoldu:
        kar=(son>g) if L else (son<g)
        if kar and UZAT:
            # süre sonunda kârda: stop girişe çekilir, 2. hedefe, stopa ya da ikinci bir süre bitene kadar tutulur
            # (sinama_abd/uzatma_sinama.py: üç pencerede, iki dönemde 'kapat'tan iyi; haftalık +0,075 → +0,101R)
            k.setdefault('bitis2',_bitis(k['bitis'],k['w'],k.get('n'))); k['uzatildi']=True; k['stop2']=float(g)
            b2=df[(df.index>k['bitis'])&(df.index<CUT)&(df.index<=k['bitis2'])]
            for i,(o,h,l,c) in zip(b2.index,zip(b2.Open.values,b2.High.values,b2.Low.values,b2.Close.values)):
                d=str(i.date()); son=float(c)
                if (l<=g) if L else (h>=g): durum='h1stop' if h1 else 'stop'; cikis=float(min(o,g) if L else max(o,g)) if TEK else float(g); ct=d; k['basabas']=True; break
                if (h>=t2) if L else (l<=t2):
                    h1=True
                    dk=DEVAM and L and TEK and k.get('acildi','')>=DEVAM_T
                    dv=_devam(k,df,CUT,i,float(c),g,t1,g) if dk else None   # uzatmada da hedefte ivme sürüyorsa devam (sınamayla aynı)
                    if dv==DEVAM_HATA: h1=True; durum='h1'; hata=d; break        # hesap hatası: açık kalır (süre sonu kapanışı da yapılmaz)
                    if dv: durum,cikis,ct,son=dv; break
                    durum='h2'; cikis=_h2_cikis(dk,c,t2); ct=d; break
                if not h1 and ((h>=t1) if L else (l<=t1)): h1=True; durum='h1'
            else:
                if CUT>k['bitis2']: cikis=son; ct=k['bitis2']; durum='sure'
        else: cikis=son; ct=k['bitis']; durum='sure'
    R=None; anlik=None
    if g is not None:
        ys=h1 and k.get('h1sat',True)   # odaklı kural: 1. hedefte yarı satış yok
        yarim=0.5*((t1-g)/risk if L else (g-t1)/risk) if ys else 0.0
        if cikis is not None: R=round((yarim+0.5*yon(cikis)) if ys else yon(cikis),2)
        else: anlik=round((yarim+0.5*yon(son)) if ys else yon(son),2)
    son_t=str(b.index[-1].date()) if len(b) else k['sinyal']
    if durum=='devam' or k.get('devam'):
        bb=df[df.index<CUT]; son_t=str(bb.index[-1].date()) if len(bb) else son_t
    if hata: son_t=hata        # hesap hatası: son = hatalı günün kapanışı, tarihi de o mumun (_veri_kesik 5 gün sınırı kaymasın; denetim 8154939524)
    k.update(durum=durum,giris=g,giris_t=gt,h1=h1,cikis=cikis,cikis_t=ct,R=R,anlik=anlik,son=son,son_t=son_t)
    return k

VERI_YOK_GUN=5      # takvim günü: son değerlendirilen mumdan bu yana 5 günden uzun veri gelmiyorsa
VERI_YOK_NOT='hisse için {g} gündür fiyat gelmiyor (işlemden kalkmış ya da birleşmiş olabilir); kayıt son fiyattan kapatıldı'


def cikis_R(k, fiyat):
    """Elle çıkışta (veri kesildi / bozulma) R: degerlendir ile aynı kural, 1. hedefte yarı satış yalnız h1 VE h1sat iken
    (2 aylık odaklı kural h1sat=False: yarı satış yok). risk = |giriş planı − stop|. (Düzeltme 26 Ara, issue #1 yorum 8088519205.)"""
    L=k['side']=='LONG'; g=k['giris']; risk=abs(k['entry']-k['stop']) or 1e-9
    yon=((fiyat-g) if L else (g-fiyat))/risk
    ys=bool(k.get('h1')) and k.get('h1sat',True)
    if not ys: return round(yon,2)
    yarim=0.5*((k['t1']-g) if L else (g-k['t1']))/risk
    return round(yarim+0.5*yon,2)


def _veri_kesik(k, CUT):
    """Son değerlendirilen mum (son_t, yoksa sinyal) CUT'tan VERI_YOK_GUN takvim gününden DAHA eski mi (5 gün: kapanmaz, 6 gün: kapanır)."""
    try:
        son=k.get('son_t') or k.get('sinyal')
        return bool(son) and (dt.date.fromisoformat(str(CUT)[:10])-dt.date.fromisoformat(str(son)[:10])).days>VERI_YOK_GUN
    except Exception:
        return False


def _veri_yok_kapat(k, CUT):
    """Açık kayıt son bilinen fiyattan kapanır (R bozulma çıkışıyla aynı hesap); bekleyen kayıt girişsiz kapanır."""
    son=k.get('son_t') or k.get('sinyal')
    g_=(dt.date.fromisoformat(str(CUT)[:10])-dt.date.fromisoformat(str(son)[:10])).days
    ned=VERI_YOK_NOT.format(g=g_)
    if k.get('giris') is not None and k.get('son') is not None:
        k.update(cikis=k['son'],R=cikis_R(k,k['son']),anlik=None)
    else:
        k.update(giris=None,giris_t=None,h1=False,cikis=None,R=None,anlik=None)
    k.update(durum='bozuldu',neden=ned,cikis_t=CUT,veri_yok=True)


def guncelle(TR, D, CUT, RES=None):
    """Yeni kurulumları kaydeder, hepsini değerlendirir, süresi dolanı arşive alır. Uygulamaya gidecek özeti döner."""
    try: K=json.load(open(DOSYA))
    except Exception: K=dict(kayit=[])
    RES=RES or {}
    kay=K.get('kayit',[])
    if TEK:   # 15 Ara: Günlük bölümü kapandı; açık ve kapanmış günlük kayıtlar Haftalık'ta sürer (aynı 10 gün, aynı kural)
        for k in kay:
            if k.get('w')=='gunluk': k['w']='haftalik'; k['w_eski']='gunluk'; k['kv']=True
    aktif={(k['w'],k['t'],k['side']) for k in kay if not k.get('arsiv')}
    f=lambda v: None if v is None else round(float(v),4)
    try:      # seans içi saatlik taramanın AL kayıtları (saatlik.py): gün içinde açılmış sayılır, gece listesinde olmasa da takibe girer
        for k in (json.load(open(SAATLIK)).get('al') or []) if (TEK and GUNLUK_AL and os.path.exists(SAATLIK)) else []:
            key=(k['w'],k['t'],k['side'])
            if key in aktif or any(x['t']==k['t'] and x['w']==k['w'] and x.get('sinyal_saat')==k.get('sinyal_saat') and x['acildi']==k['acildi'] for x in kay): continue
            kay.append({**{x:k[x] for x in ('w','grp','t','side','tip','entry','stop','t1','t2','rr','puan','sinyal','sinyal_saat','acildi','bitis','ref')},'name':'','sector':'','durum':'bekliyor','saatlik':True})
            aktif.add(key)
    except Exception as e: print('saatlik kayıtları okunamadı',type(e).__name__,e)
    for w,gunler in SURE.items():
        for grp in ('long','short','etf','risk'):
            for s in (TR.get(w) or {}).get(grp,[]):
                key=(w,s['t'],s['side'])
                if (w=='gunluk' and not GUNLUK_AL) or s.get('izleme'): continue   # izleme: takibe alınmaz (günlük SPY kuralı; 2 aylık odaklı kuralda seçilmeyenler)
                if key in aktif or s['t'] not in D or s.get('t1') is None or s.get('t2') is None: continue
                df=D[s['t']]; df=df[df.index<CUT]
                if not len(df): continue
                kay.append(dict(w=w,grp=grp,t=s['t'],side=s['side'],name=s.get('name',''),sector=s.get('sector') or s.get('under',''),tip=s.get('type',''),
                    entry=f(s['entry']),stop=f(s['stop']),t1=f(s['t1']),t2=f(s['t2']),rr=f(s.get('rr')),puan=int(round(min(100,s.get('score',0)))),
                    sinyal=str(df.index[-1].date()),acildi=CUT,src=s.get('src'),bitis=_bitis(CUT,w),ref=f(s.get('close') or df.Close.iloc[-1]),durum='bekliyor',
                    neg0=bool((RES.get(s['t']) or {}).get('cls') in (OLUMSUZ if s['side']=='LONG' else OLUMLU)),ust50=_ust50(RES.get(s['t']),df,s['side'])))
                kay[-1]['hacim_kat']=s.get('hacim_kat') if s.get('hacim_kat') is not None else _hacim_kat(df,kay[-1]['sinyal'])   # 25 Ara: kırılım günü hacmi (Tasarım açık AL süzgeci)
                if s.get('odak'): kay[-1].update(n=int(s.get('sure_gun') or 60),h1sat=False,odak=True,bitis=_bitis(CUT,w,int(s.get('sure_gun') or 60)))   # 2 aylık odaklı kural
                if TEK and w=='haftalik': kay[-1]['kv']=True   # kısa vade kuralı (günlük mum); eski 4 saatlik haftalık kayıtlarda yok
                aktif.add(key)
    KAP=_kapali()
    for k in kay:
        if k.get('arsiv'): continue
        if 'hacim_kat' not in k and k['t'] in D and k.get('sinyal'): k['hacim_kat']=_hacim_kat(D[k['t']],k['sinyal'])   # eski kayıtlar bir kez doldurulur
        if not k.get('sector') and not os.environ.get('TAKIP_DOSYA'):   # 25 Ara: boş sektör (eski/saatlik kayıtlar) ABD defterinde wl_list'ten
            try:
                from wl_list import sektor as _sk; k['sector']=_sk(k['t'])
            except Exception: pass
        if not k.get('kilit') and (k['w'],k['t'],k['side'],k.get('sinyal')) in DUZELT:
            k.update(durum='bozuldu',neden=DUZELT_NOT,h1=False,cikis=k.get('giris'),cikis_t=CUT,R=0.0 if k.get('giris') is not None else None,anlik=None)
        elif k['t'] not in D and not k.get('kilit') and k.get('durum') not in BITTI and _veri_kesik(k,CUT):
            _veri_yok_kapat(k,CUT)          # 26 Ara: hisse günlerdir veri vermiyor (işlemden kalktı / birleşme) → kayıt kapanır, sonsuza dek açık AL kalmaz
        elif k['t'] in D and not k.get('kilit'):
            try:
                once=k.get('durum'); degerlendir(k,D[k['t']],CUT); r=RES.get(k['t'])
                if KAP and once=='bekliyor' and k['durum'] not in ('bekliyor',)+BITTI and k['side']=='LONG' and (_hisse(k) or k.get('src')=='makro' or k['t'] in MAKRO):   # 20 Ara: makro da   # 19 Ara: İZLEME kuralıyla çelişen AL (ve bildirimi) çıkmasın
                    k.update(durum='iptal',neden=KAPALI_NOT,giris=None,giris_t=None,h1=False,cikis=None,cikis_t=CUT,R=None,anlik=None)
                if BOZULMA and k['durum'] not in BITTI and r:
                    L=k['side']=='LONG'; ned=None; s50=r.get('s50')
                    if r.get('cls') in (OLUMSUZ if L else OLUMLU) and not k.get('neg0'): ned='teknik görünüm “%s” oldu'%str(r.get('cls')).lower()
                    elif s50 and k.get('ust50') and ((k['son']<s50) if L else (k['son']>s50)): ned='fiyat 50 günlük ortalamanın %s' % ('altına indi' if L else 'üstüne çıktı')
                    if ned:
                        if k.get('giris') is not None:
                            k.update(cikis=k['son'],R=cikis_R(k,k['son']),anlik=None)
                        k.update(durum='bozuldu',neden=ned,cikis_t=CUT)
            except Exception as e: print('takip hatası',type(e).__name__)
        if k.get('durum') in BITTI and not k.get('kilit'): k['kilit']=True; k['bitti_t']=CUT
        d_=k.get('durum'); tt=bool(k.get('giris_t') and k['giris_t']==k.get('son_t') and d_ not in BITTI)
        if tt and not k.get('tetik_cut'): k['tetik_cut']=k['acildi'] if k['giris_t']<k.get('acildi','') and k.get('yeni_tetik') else CUT   # 20 Ara: tetiğin ilk görüldüğü analiz günü (eski kayıtta açılış günü)
        k['yeni_tetik']=tt and k.get('tetik_cut')==CUT   # 20 Ara: hafta sonu/tatilde yeni mum gelmeden AL ve bildirim tekrarlanmaz; ertesi analiz günü TUT
        k['tavsiye']='KAPANDI' if d_ in BITTI else 'BEKLE' if d_=='bekliyor' else 'AL' if k['yeni_tetik'] else 'TUT'
        k['guncellendi']=bool(k.get('devam_t') and k['devam_t']==k.get('son_t') and d_=='devam')   # bildirim: hedef aşıldı, stop yükseltildi
        if CUT>(k.get('bitis3') or k.get('bitis2') or k['bitis']) or (k.get('bitti_t') and CUT>k['bitti_t']): k['arsiv']=True
    kay=kay[-800:]; K['kayit']=kay
    json.dump(K,open(DOSYA,'w'),separators=(',',':'))
    cik={}
    cik['tetiklenen']=[dict(w=k['w'],t=k['t'],side=k['side'],name=k.get('name',''),giris=k['giris'],stop=k['stop'],t1=k['t1'],t2=k['t2'],tarih=k['giris_t'])
                       for k in kay if not k.get('arsiv') and k.get('yeni_tetik')]   # bildirim için: bugün kırılımı/girişi gerçekleşenler
    cik['guncellenen']=[dict(w=k['w'],t=k['t'],t2=k['t2'],stop=k.get('stop2'),bitis=k.get('bitis3')) for k in kay if not k.get('arsiv') and k.get('guncellendi')]   # bildirim: 2. hedef aşıldı, ivme sürüyor, stop yükseltildi
    for w in SURE:
        acik=[k for k in kay if k['w']==w and not k.get('arsiv')]; arsiv=[k for k in kay if k['w']==w and k.get('arsiv')]
        kapali=[k for k in kay if k['w']==w and k.get('R') is not None]
        oz=dict(n=len(kapali),kazan=(sum(1 for k in kapali if k['R']>0)/len(kapali)) if kapali else None,R=(sum(k['R'] for k in kapali)/len(kapali)) if kapali else None,
                iptal=sum(1 for k in kay if k['w']==w and k.get('R') is None and k.get('durum') in ('iptal','tetiklenmedi','bozuldu')),ilk=min((k['acildi'] for k in kay if k['w']==w),default=None))
        acik.sort(key=lambda k:(k['acildi'],k['puan']),reverse=True)
        cik[w]=dict(acik=acik,gecmis=arsiv[::-1][:40],ozet=oz,sure=SURE[w],birim='işlem günü')
    return cik
