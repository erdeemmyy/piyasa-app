"""Canlı algoritmanın sürekli sınaması ve raporları (Algoritma sınama kolu, 19 Ara 2026).
erdem: "var olan algoritmayı sürekli güncel verilerle test et" + "haftalıklar kapandıkça rapor ver, aylıklar kapandıkça rapor ver,
portföy uzun vade raporu ver, kurulumlar ne kadar işe yaramış rapor ver".

Her gece analizinden sonra (run_all.sh, paper.py'den sonra) çalışır. Kural DEĞİŞTİRMEZ, yalnız ölçer ve engine/izleme.json yazar.
1) Kapanan işlemler: takip.json'da bu çalışmada yeni kapanan 2 haftalık / 2 aylık kayıtlar (giriş, çıkış, %, R, neden).
2) Kurulum türüne göre canlı sonuç: canlı kural yürürlüğe girdiğinden beri (KURAL_T) kapanan kayıtların ortalama R'si ve kazanan oranı,
   sınama beklentisinin (izleme_beklenti.json; sinama_abd/islemler_gerkirilim.csv.gz'den) yanında; bootstrap ile "bu kadar kötü sonuç
   beklentiden şans eseri gelir mi" olasılığı (p).
3) Son dönem yeniden sınama: canlı kuralın kurulumları en güncel günlük veriyle (wl_daily.pkl, son ~200 işlem günü, 3 işlem gününde bir
   tarama, Motor ABD'nin ger_kirilim_sinama.hisse fonksiyonu aynen) yeniden üretilir; izleme_kurulum.csv.gz'de birikir. Son 6 ayın
   tamamlanmış işlemleri beklentiyle karşılaştırılır.
4) Uzun vade Ana liste: üyelerin eklendiğinden beri getirisi, aynı dönemde SPY; son 7 günde eklenen/çıkan.
5) Sanal hesaplar (paper.json) özetinden değer ve getiri.
Uyarı şartı: canlı sonuçta n >= CANLI_N ve iid p < UYARI_P (kaba); 6 ay yeniden sınamada n >= UYARI_N ve tarihsel 6 aylık pencerelerin < %5'i daha kötü. Mesaj metinleri hazır yazılır (mesaj_gunluk, mesaj_haftalik); bildirim zamanlanmış
görev tarafından Koordinatör'e iletilir. Ölçüler R (risk birimi) ve % getiridir; para tutarı hesaplanmaz.
Takip R'si maliyetsizdir (gerçek fiyatlarla, takip.py kuralı); sınama R'si %0,2 maliyetlidir. Karşılaştırmada canlı R'den de aynı
maliyet düşülür (r_net, denetim D07); maliyetsiz canlı R yanında gösterilir. Açık işlemlerin anlık R'si maliyetsizdir.

Çalıştırma: python izleme.py YYYY-AA-GG"""
import json, os, sys, tempfile, datetime as dt
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
TAKIP = os.path.join(HERE, 'takip.json')
BEKLENTI = os.path.join(HERE, 'izleme_beklenti.json')
TS_SONUC = os.path.join(HERE, 'sinama_abd', 'sonuc_ts_islem.json')
KURULUM = os.environ.get('IZLEME_KURULUM') or os.path.join(HERE, 'izleme_kurulum.csv.gz')
LONGTERM = os.path.join(HERE, 'longterm.json')
PAPER = os.path.join(HERE, 'paper.json')
CIKTI = os.environ.get('IZLEME_DOSYA') or os.path.join(HERE, 'izleme.json')
VERI = os.environ.get('IZLEME_VERI') or os.path.join(HERE, 'wl_daily.pkl')
# canlı kuralın yürürlük tarihleri (takip kaydı 'acildi' >= bu gün): Motor ABD 3c436f1 / 7997db9 (hacimli kırılım, 19 Ara), 2418df5 (formasyon, 18 Ara)
KURAL_T = {'haftalik': '2026-12-19', 'aylik': '2026-12-19'}
KURAL_AD = 'AL yalnız hacimli kırılımda (20 günlük zirve ya da geri çekilme tepesi; 2 haftada kama/üçgen); 2 aylık: odaklı kural (günün 1. hissesi, 60 gün)'
TIPLER = ('Kırılım', 'Tepe kırılımı', 'Formasyon kırılımı')
TIP_AD = {'Kırılım': '20 günlük kırılım', 'Tepe kırılımı': 'Geri çekilme tepesi kırılımı', 'Formasyon kırılımı': 'Kama/üçgen kırılımı'}
W_AD = {'haftalik': '2 haftalık', 'aylik': '2 aylık'}
NEDEN = {'h2': '2. hedef', 'stop': 'stop', 'h1stop': '1. hedeften sonra stop (yarısı 1. hedefte satıldı)', 'sure': 'süre sonu', 'bozuldu': 'bozuldu'}
POZ_YOK = ('iptal', 'tetiklenmedi')       # pozisyon hiç açılmadı
UYARI_N, UYARI_P, CANLI_N = 30, 0.05, 20
YAKIN_GUN = 182
ODAK_ANKOR = '2026-12-15'


def anahtar(k):
    return f"{k.get('w')}|{k.get('t')}|{k.get('sinyal')}"


def yaz_atomik(yol, veri):
    d = os.path.dirname(os.path.abspath(yol))
    fd, tmp = tempfile.mkstemp(dir=d, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(veri, f, ensure_ascii=False, separators=(',', ':'), default=str)
        os.replace(tmp, yol)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def oku(yol, bos):
    try:
        with open(yol) as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return bos


def sayi(x):
    try:
        v = float(x)
        return v if np.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def yuzde(k):
    """Pozisyonun % getirisi (1. hedefte yarı satış yapılıyorsa yarısı 1. hedeften). Short için işaret ters."""
    g, c, t1 = sayi(k.get('giris')), sayi(k.get('cikis')), sayi(k.get('t1'))
    if not g or c is None:
        return None
    r = (c / g - 1)
    if k.get('h1') and k.get('h1sat', True) and t1 is not None:
        r = 0.5 * (t1 / g - 1) + 0.5 * r
    if k.get('side') == 'SHORT':
        r = -r
    return round(100 * r, 2)


MALIYET_GD = 0.002   # sınamalarla aynı gidiş-dönüş maliyet (%0,2)


def r_net(k):
    """Takip R'si maliyetsizdir; sınamayla aynı ölçü için %0,2 gidiş-dönüş maliyeti R biriminden düşülür:
    maliyet_R = 0,002 × giriş / |giriş − stop|. Stop ya da giriş geçersizse None (kaba ölçü, para hesabı değil)."""
    R, g, st = sayi(k.get('R')), sayi(k.get('giris')), sayi(k.get('stop'))
    if R is None or g is None or st is None or g <= 0 or abs(g - st) <= 0:
        return None
    return round(R - MALIYET_GD * g / abs(g - st), 3)


def bootstrap_p(gozlem, orneklem, n, tekrar=5000, tohum=7):
    """Beklenti örnekleminden n'lik rastgele ortalamaların gözlenenden küçük ya da eşit çıkma oranı (tek yönlü, kötüleşme)."""
    x = np.asarray(orneklem, float)
    if n < 1 or len(x) < 30:
        return None
    rng = np.random.default_rng(tohum)
    m = rng.choice(x, size=(tekrar, n), replace=True).mean(axis=1)
    return round(float((m <= gozlem).mean()), 3)


def ozet_R(R):
    R = [r for r in R if r is not None]
    if not R:
        return dict(n=0, ort_R=None, kazanan=None)
    a = np.asarray(R, float)
    return dict(n=int(len(a)), ort_R=round(float(a.mean()), 3), kazanan=round(float((a > 0).mean()), 3))


def formasyon_beklenti():
    s = oku(TS_SONUC, {})
    toplam = n = 0
    for ad, v in (s.get('formasyon_hepsi') or {}).items():
        x = (v or {}).get('V1_10') or {}
        if x.get('n') and x.get('R') is not None:
            toplam += x['n'] * x['R']; n += x['n']
    return dict(n=n, ort_R=round(toplam / n, 3), kaynak='sinama_abd/sonuc_ts_islem.json') if n else None


# ---------- 1) kapanan işlemler ----------
def kapananlar(kay, onceki, CUT):
    rap = set(onceki.get('raporlanan') or [])
    ilk = not onceki
    yeni = []
    for k in kay:
        if k.get('w') not in W_AD or k.get('R') is None or k.get('durum') in POZ_YOK or not k.get('giris_t'):
            continue
        a = anahtar(k)
        if a in rap:
            continue
        rap.add(a)
        if ilk and str(k.get('cikis_t') or '') < CUT:   # ilk çalışmada geçmiş kapanışlar rapora dökülmez
            continue
        yeni.append(dict(w=k['w'], t=k['t'], tip=k.get('tip'), side=k.get('side'), odak=bool(k.get('odak')), giris_t=k.get('giris_t'), giris=k.get('giris'),
                         cikis_t=k.get('cikis_t'), cikis=k.get('cikis'), yuzde=yuzde(k), R=round(float(k['R']), 2), R_net=r_net(k), neden=NEDEN.get(k.get('durum'), k.get('durum')),
                         kural=str(k.get('acildi', '')) >= KURAL_T.get(k['w'], '9999')))
    return yeni, sorted(rap)


# ---------- 2) kurulum türüne göre canlı sonuç ----------
def kurulum_canli(kay, B):
    out = {}
    fb = formasyon_beklenti()
    for w in W_AD:
        Kw = [k for k in kay if k.get('w') == w and k.get('side') == 'LONG' and k.get('giris_t') and k.get('durum') not in POZ_YOK]
        yeni = [k for k in Kw if str(k.get('acildi', '')) >= KURAL_T[w]]
        if w == 'aylik':
            yeni = [k for k in yeni if k.get('odak')]
        satir = {}
        for tip in TIPLER + ('diger', 'hepsi'):
            grup = [k for k in yeni if tip == 'hepsi' or k.get('tip') == tip or (tip == 'diger' and k.get('tip') not in TIPLER)]
            kap_brut = [float(k['R']) for k in grup if k.get('R') is not None]
            kap = [r for r in (r_net(k) for k in grup if k.get('R') is not None) if r is not None]   # sınamayla aynı: %0,2 maliyetli
            acik = [sayi(k.get('anlik')) for k in grup if k.get('R') is None]
            acik = [a for a in acik if a is not None]
            if tip == 'hepsi':
                bek = (B.get(w) or {}).get('odak' if w == 'aylik' else 'tum') or {}
            elif tip == 'diger':
                bek = None                      # üç türün dışındaki (eski adlı) kayıtlar: sınama beklentisi yok
            elif tip == 'Formasyon kırılımı':
                bek = fb if w == 'haftalik' else None
            else:
                bek = ((B.get(w) or {}).get('tip') or {}).get(tip)
            o = ozet_R(kap)
            o['ort_R_brut'] = round(float(np.mean(kap_brut)), 3) if kap_brut else None
            o.update(acik=len(acik), acik_ort_R=round(float(np.mean(acik)), 3) if acik else None,
                     bek_ort_R=(bek or {}).get('ort_R'), bek_kazanan=(bek or {}).get('kazanan'), bek_n=(bek or {}).get('n'))
            o['p'] = bootstrap_p(o['ort_R'], (bek or {}).get('R') or [], o['n']) if o['n'] else None
            if tip == 'diger':
                o['turler'] = sorted({str(k.get('tip')) for k in grup})
            satir[tip] = o
        # kural öncesi dahil: takip başladığından beri tüm kayıtlar, türe göre
        once = {}
        for tip in set(k.get('tip') for k in Kw):
            once[tip] = ozet_R([float(k['R']) for k in Kw if k.get('tip') == tip and k.get('R') is not None])
        out[w] = dict(kural_t=KURAL_T[w], tip=satir, tum_takip=once)
    return out


# ---------- 3) son dönem yeniden sınama ----------
def secim(Y, N, col='hacim'):
    """Canlıdaki gibi her gün hacim sırasında ilk N kurulum. Sonucu (R) boş olanlar da sıraya girer; boşlar sonradan atılır (denetim A01)."""
    if not len(Y):
        return Y
    r = Y.groupby('gun')[col].rank(ascending=False, method='first')
    return Y[r <= N]


def yeniden_sinama(CUT, B):
    try:
        D = pd.read_pickle(VERI)
    except Exception as e:
        return dict(durum='veri yok', hata=type(e).__name__)
    try:
        sys.path[:0] = [HERE, os.path.join(HERE, 'sinama_abd')]
        import ger_kirilim_sinama as GK
        from wl_list import WL, SCAN          # sınama evreni (tarihsel_sinama.veri ile aynı): WL+SCAN, ETF'ler hariç
        from wl_analyze import ETF as ETF_SET
        EVREN = set(WL + SCAN) - set(ETF_SET)
    except Exception as e:
        return dict(durum='sınama kodu yüklenemedi', hata=f'{type(e).__name__}: {e}')
    spy = D.get('SPY')
    if spy is None or len(spy) < 300:
        return dict(durum='SPY verisi yetersiz')
    idx = spy.index[spy.index < pd.Timestamp(CUT)]
    gunler = {g for g in idx[-200:] if int(np.busday_count(np.datetime64(ODAK_ANKOR), np.datetime64(g.date(), 'D'))) % 3 == 0}
    rows = []
    for t, d in D.items():
        if t == 'SPY' or t not in EVREN or d is None or len(d) < 320:
            continue
        try:
            rows += GK.hisse((t, d[d.index < pd.Timestamp(CUT)], spy, gunler))
        except Exception as e:
            print('izleme: yeniden sınama atlandı', t, type(e).__name__)
    X = pd.DataFrame(rows)
    if len(X):
        X['gun'] = pd.to_datetime(X.gun)
    try:
        E = pd.read_csv(KURULUM, parse_dates=['gun'])
        X = pd.concat([E, X], ignore_index=True) if len(X) else E
    except (OSError, ValueError):
        pass
    if not len(X):
        return dict(durum='kurulum yok')
    X = X.drop_duplicates(['t', 'gun', 'typ'], keep='last').sort_values('gun')
    X.to_csv(KURULUM, index=False)
    sp = spy.Close
    L = X[X.hacimli.astype(bool) & X.typ.isin(['Kırılım', 'Tepe kırılımı'])].copy()
    L['o'] = (L.typ != 'Kırılım').astype(int)
    L['u200'] = (sp > sp.rolling(200).mean()).reindex(L.gun).values
    L['u50'] = (sp > sp.rolling(50).mean()).reindex(L.gun).values
    L = L.sort_values(['t', 'gun', 'o']).drop_duplicates(['t', 'gun'])
    L = L[(L.u200 == True) | (L.u50 == True)]
    L = L[L.gun >= pd.Timestamp(CUT) - pd.Timedelta(days=YAKIN_GUN)]
    out = dict(durum='tamam', donem=[str(L.gun.min().date()) if len(L) else None, str(L.gun.max().date()) if len(L) else None], toplam_kurulum=int(len(X)))
    # Seçim (hacim sırası) önce, sonucu henüz belli olmayanlar (R boş) SONRA atılır: önce atılırsa yerine yedek aday girer (denetim A01).
    for ad, Y, col, bek in (('haftalik_tum', L, 'R10', B['haftalik']['tum']),
                            ('haftalik_ilk3', secim(L, 3), 'R10', B['haftalik']['ilk3']),
                            ('aylik_odak', secim(L, 1), 'R60', B['aylik']['odak'])):
        bekleyen = int(Y[col].isna().sum())
        Y = Y.dropna(subset=[col])
        o = ozet_R(list(Y[col].astype(float)))
        o['sonucu_bekleyen'] = bekleyen
        o.update(bek_ort_R=bek['ort_R'], bek_kazanan=bek['kazanan'])
        pen = (B.get('pencere_6ay') or {}).get(ad) or []
        # tarihsel 6 aylık pencerelerin kaçta kaçı bugünkünden kötü (işlemler zamanda kümelendiği için iid p yerine bu kullanılır)
        o['yuzdelik'] = round(sum(1 for v in pen if v <= o['ort_R']) / len(pen), 3) if pen and o['ort_R'] is not None else None
        out[ad] = o
    return out


# ---------- 4) uzun vade ----------
def uzun_vade(CUT):
    lt = oku(LONGTERM, {})
    try:
        D = pd.read_pickle(VERI)
    except Exception:
        D = {}
    def fiyat(t, gun=None):
        d = D.get(t)
        if d is None or not len(d):
            return None
        s = d.Close.dropna()
        s = s[s.index <= pd.Timestamp(gun)] if gun else s
        return float(s.iloc[-1]) if len(s) else None
    spy_son = fiyat('SPY')
    uyeler = []
    for t, m in (lt.get('members') or {}).items():
        p0 = sayi(m.get('price_add')); p1 = fiyat(t); s0 = fiyat('SPY', m.get('added'))
        uyeler.append(dict(t=t, eklendi=m.get('added'), getiri=round(100 * (p1 / p0 - 1), 1) if p0 and p1 else None,
                           spy=round(100 * (spy_son / s0 - 1), 1) if spy_son and s0 else None))
    g = [u['getiri'] for u in uyeler if u['getiri'] is not None]
    s = [u['spy'] for u in uyeler if u['getiri'] is not None and u['spy'] is not None]
    hafta = str(pd.Timestamp(CUT).date() - dt.timedelta(days=7))
    ekl = {}; deg = []
    for x in lt.get('log') or []:
        if x.get('action') == 'EKLENDİ':
            ekl[x['t']] = x
    for x in lt.get('log') or []:
        if str(x.get('date', '')) < hafta:
            continue
        if x.get('action') == 'ÇIKARILDI':
            a = ekl.get(x['t']) or {}
            p0, p1 = sayi(a.get('price')), sayi(x.get('price'))
            deg.append(dict(t=x['t'], islem='çıktı', tarih=x['date'], getiri=round(100 * (p1 / p0 - 1), 1) if p0 and p1 else None, neden=x.get('reason')))
        elif x.get('action') == 'EKLENDİ':
            deg.append(dict(t=x['t'], islem='girdi', tarih=x['date'], neden=x.get('reason')))
    return dict(uye=len(uyeler), ort_getiri=round(float(np.mean(g)), 1) if g else None, ort_spy=round(float(np.mean(s)), 1) if s else None,
                spyi_gecen=sum(1 for u in uyeler if u['getiri'] is not None and u['spy'] is not None and u['getiri'] > u['spy']),
                uyeler=sorted(uyeler, key=lambda u: -(u['getiri'] or -1e9)), hafta=deg)


def sanal():
    P = oku(PAPER, {})
    out = {}
    try:
        from paper import ozet as p_ozet
        for w, o in p_ozet(P)['pencere'].items():
            out[w] = dict(ad=o['ad'], getiri=o['getiri_yuzde'], spy=o['spy_getiri_yuzde'], dusus=o['en_buyuk_dusus_yuzde'], kapanan=o['kapanan'], ort_R=o['ort_R'])
    except Exception as e:
        out['hata'] = type(e).__name__
    return out, P.get('baslangic')


# ---------- mesajlar ----------
def f(x, n=2):
    return '-' if x is None else (('%.' + str(n) + 'f') % x).replace('.', ',')


def mesaj_gunluk(kap, uyarilar, CUT):
    if not kap and not uyarilar:
        return None
    s = [f'Kapanan işlemler ({CUT} gece analizi):']
    for w in W_AD:
        L = [k for k in kap if k['w'] == w]
        if not L:
            continue
        s.append(f'{W_AD[w]}:')
        for k in L:
            s.append(f"- {k['t']} ({TIP_AD.get(k['tip'], k['tip'])}): {k['giris_t']} {f(sayi(k['giris']))} → {k['cikis_t']} {f(sayi(k['cikis']))}, "
                     f"%{f(k['yuzde'], 1)}, {f(k['R'])}R (maliyetli {f(k.get('R_net'))}R), {k['neden']}" + ('' if k['kural'] else ' (önceki kuralla açılmıştı)'))
    if uyarilar:
        s.append('UYARI: ' + ' · '.join(uyarilar))
    return '\n'.join(s)


def mesaj_haftalik(K, Y, U, S, sb, CUT):
    s = [f'Haftalık algoritma raporu ({CUT}). R = risk birimi. Canlı ve sınama R\'si ikisi de %0,2 gidiş-dönüş maliyetli; maliyetsiz canlı R parantezde.', '',
         'Kurulumlar, canlı kural yürürlüğe girdiğinden beri (kapanan; açık):']
    for w in W_AD:
        s.append(f"{W_AD[w]} (başlangıç {K[w]['kural_t']}):")
        for tip in TIPLER + ('diger', 'hepsi'):
            o = K[w]['tip'].get(tip)
            if o is None or (tip == 'Formasyon kırılımı' and w == 'aylik'):
                continue
            if tip == 'diger':
                if not o['n'] and not o['acik']:
                    continue
                s.append(f"- Diğer ({', '.join(o.get('turler') or [])}; üç türün dışında, sınama beklentisi yok): {o['n']} kapandı, "
                         f"ort {f(o['ort_R'])}R (maliyetsiz {f(o.get('ort_R_brut'))}R), kazanan %{f(None if o['kazanan'] is None else 100*o['kazanan'],0)}; "
                         f"{o['acik']} açık (anlık {f(o['acik_ort_R'])}R)")
                continue
            ad = 'Toplam' if tip == 'hepsi' else TIP_AD[tip]
            s.append(f"- {ad}: {o['n']} kapandı, ort {f(o['ort_R'])}R (maliyetsiz {f(o.get('ort_R_brut'))}R), kazanan %{f(None if o['kazanan'] is None else 100*o['kazanan'],0)}; "
                     f"{o['acik']} açık (anlık {f(o['acik_ort_R'])}R) · sınama {f(o['bek_ort_R'])}R" + (f", p={f(o['p'],3)}" if o.get('p') is not None else ''))
    s += ['', 'Son 6 ay yeniden sınama (güncel veriyle, tamamlanan işlemler):']
    if Y.get('durum') == 'tamam':
        for ad, et in (('haftalik_tum', '2 haftalık tüm AL'), ('haftalik_ilk3', '2 haftalık ilk 3'), ('aylik_odak', '2 aylık odaklı')):
            o = Y[ad]
            s.append(f"- {et}: {o['n']} işlem" + (f" (+{o['sonucu_bekleyen']} sonucu bekleyen)" if o.get('sonucu_bekleyen') else '') + f", ort {f(o['ort_R'])}R (uzun dönem {f(o['bek_ort_R'])}R), kazanan %{f(None if o['kazanan'] is None else 100*o['kazanan'],0)}"
                     + (f"; 1993'ten beri daha kötü 6 aylık dönem oranı %{f(100*o['yuzdelik'],0)}" if o.get('yuzdelik') is not None else ''))
    else:
        s.append('- yapılamadı: ' + str(Y.get('durum')))
    s += ['', f"Uzun vade Ana liste: {U['uye']} hisse, eklendiğinden beri ort %{f(U['ort_getiri'],1)} (aynı dönemlerde SPY %{f(U['ort_spy'],1)}); "
          f"SPY'yi geçen {U['spyi_gecen']}/{U['uye']}. Yalnız bugünkü üyeler, her biri kendi ekleme tarihinden; listeden çıkanlar sayılmıyor (portföy getirisi değil)."]
    gir = sorted({x['t'] for x in U['hafta'] if x['islem'] == 'girdi'})
    cik = {}
    for x in U['hafta']:
        if x['islem'] == 'çıktı':
            cik[x['t']] = x.get('getiri')
    if gir:
        s.append(f"- Son 7 günde giren ({len(gir)}): " + ', '.join(gir))
    if cik:
        s.append(f"- Son 7 günde çıkan ({len(cik)}): " + ', '.join(t + (f" %{f(g,1)}" if g is not None else '') for t, g in sorted(cik.items())))
    if not gir and not cik:
        s.append('- Son 7 günde değişiklik yok.')
    if S and 'hata' not in S:
        s += ['', f'Sanal hesaplar ({sb}\'den beri):']
        for w, o in S.items():
            s.append(f"- {o['ad']}: %{f(sayi(o['getiri']))} (SPY %{f(sayi(o['spy']))}), en büyük düşüş %{f(sayi(o['dusus']))}, {o['kapanan']} kapanan, ort {f(sayi(o['ort_R']))}R")
    return '\n'.join(s)


def calistir(CUT):
    onceki = oku(CIKTI, {})
    kay = (oku(TAKIP, {}) or {}).get('kayit', [])
    B = oku(BEKLENTI, {})
    if not B:
        raise SystemExit('izleme_beklenti.json yok')
    kap, rap = kapananlar(kay, onceki, CUT)
    K = kurulum_canli(kay, B)
    try:
        Y = yeniden_sinama(CUT, B)
    except Exception as e:
        Y = dict(durum='hata', hata=f'{type(e).__name__}: {e}')
    try:
        U = uzun_vade(CUT)
    except Exception as e:
        U = dict(uye=0, ort_getiri=None, ort_spy=None, spyi_gecen=0, uyeler=[], hafta=[], hata=type(e).__name__)
    S, sb = sanal()
    uyarilar = []
    for w in W_AD:
        o = K[w]['tip']['hepsi']
        if o['n'] >= CANLI_N and o.get('p') is not None and o['p'] < UYARI_P:
            uyarilar.append(f"{W_AD[w]} canlı sonuç beklentinin altında: {o['n']} işlem ort {f(o['ort_R'])}R, sınama {f(o['bek_ort_R'])}R, p={f(o['p'],3)} (kaba)")
    if Y.get('durum') == 'tamam':
        for ad, et in (('haftalik_tum', '2 haftalık'), ('aylik_odak', '2 aylık odaklı')):
            o = Y[ad]
            if o['n'] >= UYARI_N and o.get('yuzdelik') is not None and o['yuzdelik'] < UYARI_P:
                uyarilar.append(f"son 6 ay yeniden sınamada {et} 1993'ten beri en kötü %{f(100*o['yuzdelik'],0)} dilimde: ort {f(o['ort_R'])}R, uzun dönem {f(o['bek_ort_R'])}R")
    yeni_uyari = [u for u in uyarilar if u not in set(onceki.get('uyarilar') or [])]
    out = dict(tarih=CUT, kural=KURAL_AD, kural_t=KURAL_T, kapanan_yeni=kap, kurulum=K, yeniden_sinama=Y, uzun_vade=U, sanal=S,
               uyarilar=uyarilar, yeni_uyari=yeni_uyari, raporlanan=rap[-3000:],
               mesaj_gunluk=mesaj_gunluk(kap, yeni_uyari, CUT), mesaj_haftalik=mesaj_haftalik(K, Y, U, S, sb, CUT),
               not_='canlı ort_R ve R_net %0,2 gidiş-dönüş maliyetli (sınamayla aynı), ort_R_brut ve R maliyetsiz; yüzdelik = 1993ten beri daha kötü 6 aylık dönem oranı; p (kaba) = beklenti örnekleminden aynı sayıda işlemle bu kadar düşük ortalama çıkma olasılığı')
    yaz_atomik(CIKTI, out)
    return out


if __name__ == '__main__':
    CUT = sys.argv[1] if len(sys.argv) > 1 else str(dt.date.today())
    o = calistir(CUT)
    print('izleme:', len(o['kapanan_yeni']), 'yeni kapanan;', 'uyarı', len(o['uyarilar']), ';', 'yeniden sınama', o['yeniden_sinama'].get('durum'))
