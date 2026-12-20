"""Kâğıt üzerinde işlem (paper trading), Algoritma sınama kolu, 18 Ara 2026 (erdem: "paper trading yaptırmak istiyorum algoritmaya").

Gerçek para yok. Uygulamanın her gün verdiği AL'lardan kullanıcının gerçek kullanımı (her taramada hacim sırasına göre ilk 3)
sanal bir hesapla alınır ve takip.json'daki aynı kaydın sonucuyla (giriş, stop, 1. hedefte yarı satış, çıkış) izlenir.
Amaç: geçmiş veri sınamasının (sinama_abd) bugünden sonra gerçekte tutup tutmadığını görmek.

Kurallar (sınamalarla aynı):
- Pencereler: 'haftalik' (2 haftalık, günlük mum 10 gün) ve 'aylik' (2 aylık, 40 gün). Her pencerenin kendi sanal hesabı vardır.
- Seçim: o gün AL'ı gelen (takip kaydı yeni_tetik) kayıtlar, uygulamadaki liste sırasına (abd_liste.sira = kırılım hacmi) göre; günde en çok 3.
  Listede olmayan (Riskli, ETF) kayıtlar alınmaz.
- Boyut (odaklı hesap): %2, SPY 200 altında ve 50 günlüğün üstünde %1 (canlı kuralın risk_orani'si; denetim A02, 19 Ara).
- Boyut: her işlemde hesap değerinin %1'i riske edilir: adet = floor(risk tutarı / (giriş - stop)). Kaldıraç yok:
  bir işlem hesabın %25'inden büyük olamaz, toplam açık pozisyon nakdi aşamaz (nakit yetmezse işlem atlanır, nedeni yazılır).
- Maliyet: her yön için işlem tutarının %0,1'i (sınamalardaki %0,2 gidiş-dönüş).
- Sonuç: 1. hedef görüldüğü gece yarısı t1'den satılır, parası hemen nakde geçer (19 Ara düzeltmesi, denetim D02: eskiden
  pozisyon kapanana kadar nakde geçmiyor, çıkış komisyonu tüm adetten alınıyordu). Kalan adet takip kaydı kapanınca (R dolu)
  çıkış fiyatıyla satılır. Her satış ayrı kayıt (adet, tutar, komisyon). Açık pozisyon elde kalan adet × son kapanışla değerlenir.
Para hesapları Decimal ile, kuruş (0,01 $) hassasiyetinde, bankacı yuvarlaması (ROUND_HALF_EVEN) ile yapılır.
Aynı gün iki kez çalışırsa aynı işlem ikinci kez açılmaz (anahtar w|t|sinyal), günlük satır üzerine yazılır.

Üçüncü hesap 'odakli' (18 Ara, erdem kartta "Hemen uygulamaya al"): canlıdaki 2 aylık odaklı kuralın birebir aynısı.
Seçim motorda (abd_liste.odak_isaretle): SPY 200 günlük ortalamanın altındayken alım yok; 3 işlem gününde bir (ankor 15 Ara)
2 aylık listeden hacim sırasında 1. kurulum; summary.odak.secilen. Hesap o hissenin takip kaydı AL verdiği gün alır.
Çıkış takip kaydından: 60 işlem günü, hedefler x1,5, 1. hedefte yarı satış yok. İşlem başına %2 risk, tek işlem en çok %50.
Odaklı kural yayındayken 2 aylık hesap yeni alım yapmaz (seçilmeyen kurulumlar izlemedir, takibe girmez); açıkları kapanana kadar izlenir.

Çalıştırma: python paper.py ../docs/data YYYY-AA-GG   (app_build.py'den sonra; takip.json ve summary.json güncel olmalı)
Kayıt: engine/paper.json (depoda kalıcı). Uygulamaya: docs/data/paper.json (özet)."""
import json, os, sys, math, tempfile, datetime as dt
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_FLOOR, InvalidOperation

HERE = os.path.dirname(os.path.abspath(__file__))
DOSYA = os.environ.get('PAPER_DOSYA') or os.path.join(HERE, 'paper.json')
TAKIP = os.path.join(HERE, 'takip.json')
PENCERE = ('haftalik', 'aylik')
AD = {'haftalik': '2 haftalık', 'aylik': '2 aylık', 'odakli': 'Odaklı kural (sınama önerisi)'}
OD = dict(kaynak='aylik', n=1, risk=Decimal('0.02'), maks_pay=Decimal('0.50'))   # 60 gün, hedef x1,5, yarı satış yok: takip kaydında (abd_liste.odak_isaretle)
SERMAYE0 = Decimal('100000.00')
RISK = Decimal('0.01')          # işlem başına hesap değerinin %1'i
MAKS_PAY = Decimal('0.25')      # tek işlem en çok hesabın %25'i
MALIYET = Decimal('0.001')      # her yön %0,1
GUNLUK_N = 3                    # kullanıcı: "puanı yüksek 3-5 tanesini alıyorum" → alt sınır 3
KURUS = Decimal('0.01')


def para(x):
    return x.quantize(KURUS, rounding=ROUND_HALF_EVEN)


def dec(x):
    """float/str → Decimal; geçersizse None (NaN, sonsuz, None)."""
    if x is None:
        return None
    try:
        if isinstance(x, float) and not math.isfinite(x):
            return None
        d = Decimal(str(x))
        return d if d.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def anahtar(k):
    return f"{k['w']}|{k['t']}|{k.get('sinyal')}"


def yukle():
    try:
        with open(DOSYA) as f:
            P = json.load(f)
        if not isinstance(P, dict) or 'hesap' not in P:
            raise ValueError('biçim')
        return P
    except FileNotFoundError:
        return None
    except (ValueError, json.JSONDecodeError) as e:
        # bozuk dosyanın üzerine yazma: yedekle, yeniden başlama kararı insana kalsın
        raise SystemExit(f'paper.json okunamadı ({type(e).__name__}); dosyaya dokunulmadı')


def yaz_atomik(yol, veri):
    d = os.path.dirname(os.path.abspath(yol))
    fd, tmp = tempfile.mkstemp(dir=d, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(veri, f, ensure_ascii=False, separators=(',', ':'))
        os.replace(tmp, yol)
    except Exception:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def yeni_hesap(CUT):
    return dict(baslangic=CUT, kural=dict(risk='%1', gunluk=GUNLUK_N, maliyet='%0,1 her yön', sira='kırılım hacmi (uygulama liste sırası)'),
                hesap={w: bos_hesap() for w in PENCERE + ('odakli',)})


def bos_hesap():
    return dict(nakit=str(SERMAYE0), pozisyon=[], kapanan=[], gunluk=[], atlanan=[])


def sat(H, p, adet, fiyat, t, neden):
    """Bir satış: adet × fiyat nakde hemen geçer; komisyon yalnız satılan adedin tutarından alınır (her satış ayrı kayıt).
    Tutar ve komisyon kuruşa bankacı yuvarlamasıyla (ROUND_HALF_EVEN). Dönüş: net nakit girişi (Decimal)."""
    adet = int(adet)
    kalan = int(p.get('kalan', p['adet']))
    if adet < 1 or adet > kalan or fiyat is None or fiyat <= 0:
        raise ValueError(f"geçersiz satış: adet={adet} kalan={kalan} fiyat={fiyat}")
    tutar = para(Decimal(adet) * fiyat); mal = para(tutar * MALIYET)
    H['nakit'] = str(para(Decimal(H['nakit']) + tutar - mal))
    p.setdefault('satislar', []).append(dict(t=t, adet=adet, fiyat=str(fiyat), tutar=str(tutar), maliyet=str(mal), neden=neden))
    p['kalan'] = kalan - adet
    return tutar - mal


def hesap_degeri(H):
    v = Decimal(H['nakit'])
    for p in H['pozisyon']:
        v += Decimal(p['deger'])
    return v


def odak_risk(sec, TR, odak, kk):
    """Odaklı hesabın işlem başına risk oranı (Decimal), canlı kuralla aynı (abd_liste.kirilim_isaretle, denetim A02):
    1) seçilen kurulumun summary'deki risk_orani'si (SPY 200 altında ve 50 günlüğün üstünde 2 aylıkta yarım: 0.01);
    2) yoksa summary.kirilim_kurali.yarim ise summary.odak.risk_alt; 3) yoksa OD['risk'] (0.02). Geçersiz değer → bir sonrakine geçilir."""
    for s_ in [x for k in ('long', 'risk') for x in (((TR or {}).get('aylik') or {}).get(k) or [])]:
        if s_.get('t') == sec:
            r = dec(s_.get('risk_orani'))
            if r is not None and Decimal('0') < r <= OD['risk']:
                return r
    if (kk or {}).get('yarim'):
        r = dec((odak or {}).get('risk_alt'))
        if r is not None and Decimal('0') < r <= OD['risk']:
            return r
    return OD['risk']


def guncelle_odakli(P, kay, odak, CUT, spy=None, TR=None, kk=None):
    """Odaklı kural hesabı: canlıdaki kuralın birebir aynısı (abd_liste.odak_isaretle, kol/motor-abd 4894a51).
    Kaynak 2 aylık liste; seçilen hisse summary.odak.secilen (SPY 200 üstünde, 3 işlem gününde bir seçim günü, hacim sırasında 1.).
    Sonuç takip.json'daki aynı kayıttan (odak kaydı: 60 gün, hedef x1,5, yarı satış yok). Boyut %2 risk, tek işlem en çok %50."""
    H = P['hesap'].setdefault('odakli', bos_hesap())
    takip_guncelle(H, kay, CUT)
    sec = (odak or {}).get('secilen')
    durum = (kk or {}).get('durum')
    if not (odak or {}).get('acik'):
        atla(H, '-', CUT, 'odaklı kural henüz yayında değil'); sec = None
    elif not sec:
        neden = ('SPY 200 ve 50 günlük ortalamasının altında' if durum == 'kapali' else
                 'SPY 200 günlük ortalamanın altında' if odak.get('spy200') is False and durum not in ('acik', 'normal') else
                 'seçim günü değil (sıradaki: %s)' % odak.get('sonraki_secim') if not odak.get('secim_gunu') else 'uygun kurulum yok')
        atla(H, '-', CUT, neden)
    if sec:
        acik_id = {p['id'] for p in H['pozisyon']} | {c['id'] for c in H['kapanan']}
        aday = [k for k in kay if k['w'] == OD['kaynak'] and k['t'] == sec and k.get('odak') and k.get('side') == 'LONG' and not k.get('arsiv')
                and k.get('yeni_tetik') and k.get('R') is None and anahtar(k) not in acik_id]
        if not aday and not any(i.split('|')[:2] == [OD['kaynak'], sec] for i in acik_id):
            atla(H, sec, CUT, 'seçilen hissenin takip kaydı bugün AL vermedi')
        risk = odak_risk(sec, TR, odak, kk)
        for k in aday[:OD['n']]:
            al(H, k, CUT, risk, OD['maks_pay'])
    H['atlanan'] = H['atlanan'][-200:]
    deger = para(hesap_degeri(H))
    H['gunluk'] = [g_ for g_ in H['gunluk'] if g_['t'] != CUT] + [dict(t=CUT, deger=str(deger), acik=len(H['pozisyon']), spy=spy)]


def atla(H, id_, t, neden):
    """Atlanan kaydı; aynı gün aynı neden ikinci kez yazılmaz (gece + sabah çalışması)."""
    if not any(a.get('id') == id_ and a.get('t') == t and a.get('neden') == neden for a in H['atlanan']):
        H['atlanan'].append(dict(id=id_, t=t, neden=neden))


def takip_guncelle(H, kay, CUT=None):
    """Açık pozisyonları takip.json kaydına göre değerle / kapat.
    1. hedef görüldüyse (kayıt h1sat ise) yarısı o gece t1'den satılır ve parası hemen nakde geçer; kapanışta yalnız kalan adet satılır.
    Takip kaydında 1. hedefin günü yok: satış tarihi, defterin h1'i ilk gördüğü gün (CUT, yoksa kaydın son_t'si); fiyat kaydın t1'i."""
    T = {anahtar(k): k for k in kay}
    kalan_poz = []
    for p in H['pozisyon']:
        k = T.get(p['id'])
        if k is None:
            kalan_poz.append(p); continue
        try:
            if _takip_tek(H, p, k, CUT):
                continue
        except (ValueError, InvalidOperation, TypeError) as e:   # tek kaydın hatası defteri durdurmasın; pozisyon olduğu gibi kalır
            print('sanal hesap: pozisyon güncellenemedi', p.get('id'), type(e).__name__, e)
        kalan_poz.append(p)
    H['pozisyon'] = kalan_poz


def _takip_tek(H, p, k, CUT):
    """Tek pozisyon: True dönerse kapandı (H['kapanan']'a yazıldı)."""
    p.setdefault('kalan', int(p['adet']))
    gun = CUT or k.get('son_t')
    son = dec(k.get('son')); cik = dec(k.get('cikis')); t1 = dec(k.get('t1')); h1 = bool(k.get('h1')) and k.get('h1sat', True)
    if h1 and t1 is not None and not p.get('h1_satildi'):
        y1 = int(p['adet']) // 2
        if 1 <= y1 <= p['kalan']:
            sat(H, p, y1, t1, gun, '1. hedef (yarısı)')
        p['h1_satildi'] = True
    if k.get('R') is not None and cik is not None:
        if p['kalan'] > 0:
            sat(H, p, p['kalan'], cik, k.get('cikis_t') or gun, str(k.get('durum') or 'çıkış'))
        gelir = sum(Decimal(x['tutar']) - Decimal(x['maliyet']) for x in p.get('satislar', []))
        net = gelir - para(Decimal(p['adet']) * Decimal(p['giris'])) - Decimal(p['giris_maliyet'])
        H['kapanan'].append(dict(id=p['id'], t=p['t'], alim_t=p.get('alim_t'), giris_t=p['giris_t'], cikis_t=k.get('cikis_t'), giris=p['giris'], cikis=str(cik),
                                 adet=p['adet'], risk=p['risk'], satislar=p.get('satislar', []), net=str(para(net)), R=k.get('R'), durum=k.get('durum')))
        return True
    if son is not None:
        p['son'] = str(son); p['anlik_R'] = k.get('anlik')
    p['deger'] = str(para(Decimal(p['kalan']) * Decimal(p['son'])))   # yalnız elde kalan adet; satılan yarı nakitte
    p['durum'] = k.get('durum')
    return False


def al(H, k, CUT, risk_oran, maks_pay):
    g = dec(k.get('giris')); st = dec(k.get('stop'))
    if g is None or st is None or g <= 0 or st >= g:
        H['atlanan'].append(dict(id=anahtar(k), t=CUT, neden='giriş/stop geçersiz')); return False
    deger = hesap_degeri(H)
    if deger <= 0:
        H['atlanan'].append(dict(id=anahtar(k), t=CUT, neden='hesap değeri sıfır')); return False
    adet = min((para(deger * risk_oran) / (g - st)).to_integral_value(rounding=ROUND_FLOOR), ((deger * maks_pay) / g).to_integral_value(rounding=ROUND_FLOOR))
    tutar = para(adet * g); mal = para(tutar * MALIYET)
    if adet < 1 or tutar + mal > Decimal(H['nakit']):
        H['atlanan'].append(dict(id=anahtar(k), t=CUT, neden='nakit yetmedi' if adet >= 1 else 'adet < 1')); return False
    H['nakit'] = str(para(Decimal(H['nakit']) - tutar - mal))
    son = dec(k.get('son')) or g
    H['pozisyon'].append(dict(id=anahtar(k), t=k['t'], alim_t=CUT, giris_t=k.get('giris_t'), giris=str(g), stop=str(st), t1=k.get('t1'), t2=k.get('t2'),
                              adet=int(adet), kalan=int(adet), satislar=[], risk=str(para(adet * (g - st))), giris_maliyet=str(mal), deger=str(para(adet * son)), son=str(son), durum=k.get('durum')))
    return True


def guncelle(OUT, CUT, spy=None):
    with open(TAKIP) as f:
        kay = json.load(f).get('kayit', [])
    try:
        with open(os.path.join(OUT, 'summary.json')) as f:
            S = json.load(f)
    except (OSError, json.JSONDecodeError):
        S = {}
    TR = S.get('trades', {}) or {}
    odak = S.get('odak') if isinstance(S.get('odak'), dict) else None
    if os.path.abspath(os.path.join(OUT, 'paper.json')) == os.path.abspath(DOSYA):
        raise SystemExit('defter dosyası ile uygulama özeti aynı yolda olamaz')
    P = yukle() or yeni_hesap(CUT)
    if spy is not None and P.get('spy0') is None:
        P['spy0'] = spy

    for w in PENCERE:
        H = P['hesap'][w]
        takip_guncelle(H, kay, CUT)             # 1) açık pozisyonlar takip kaydına göre değerlenir / kapanır
        # 2) bugünün AL'ları: liste sırasıyla ilk GUNLUK_N. 2 aylık listede odaklı kural yayındaysa seçilmeyenler 'izleme'dir,
        #    takibe alınmaz; tek AL odaklı hesabın işidir, bu hesap yeni alım yapmaz (açıkları kapanana kadar izlenir).
        if w == 'aylik' and odak and odak.get('acik'):
            if not any(a_.get('t') == CUT for a_ in H['atlanan']):
                H['atlanan'].append(dict(id='-', t=CUT, neden='2 aylıkta odaklı kural geçerli: alım odaklı hesapta'))
        else:
            acik_id = {p['id'] for p in H['pozisyon']} | {c['id'] for c in H['kapanan']}
            sira = {s_['t']: i for i, s_ in enumerate((TR.get(w) or {}).get('long', []))}
            aday = [k for k in kay if k['w'] == w and k.get('side') == 'LONG' and not k.get('arsiv') and k.get('yeni_tetik') and not k.get('odak')
                    and k.get('giris_t') == k.get('son_t') and k.get('R') is None and anahtar(k) not in acik_id and k['t'] in sira]
            aday.sort(key=lambda k: sira[k['t']])
            alinan_bugun = sum(1 for p in H['pozisyon'] if p.get('alim_t') == CUT) + sum(1 for c in H['kapanan'] if c.get('alim_t') == CUT)
            for k in aday:
                if alinan_bugun >= GUNLUK_N:
                    break
                if al(H, k, CUT, RISK, MAKS_PAY):
                    alinan_bugun += 1
                elif H['atlanan'] and H['atlanan'][-1].get('neden') == 'hesap değeri sıfır':
                    break
        H['atlanan'] = H['atlanan'][-200:]
        # 3) günlük satır (aynı gün tekrar çalışırsa üzerine yazılır)
        deger = para(hesap_degeri(H))
        H['gunluk'] = [g_ for g_ in H['gunluk'] if g_['t'] != CUT] + [dict(t=CUT, deger=str(deger), acik=len(H['pozisyon']), spy=spy)]
    try:
        guncelle_odakli(P, kay, odak, CUT, spy, TR, S.get('kirilim_kurali') if isinstance(S.get('kirilim_kurali'), dict) else None)
    except Exception as e:   # odaklı hesabın hatası ana defterleri durdurmasın
        print('odaklı hesap güncellenemedi', type(e).__name__, e)
    yaz_atomik(DOSYA, P)
    return P


def ozet(P):
    out = dict(baslangic=P['baslangic'], kural=P['kural'], pencere={})
    for w, H in P['hesap'].items():
        gl = H['gunluk']; d0 = SERMAYE0; d = Decimal(gl[-1]['deger']) if gl else d0
        tepe = d0; mdd = Decimal(0)
        for g_ in gl:
            v = Decimal(g_['deger']); tepe = max(tepe, v)
            if tepe > 0:
                mdd = min(mdd, (v - tepe) / tepe)
        kp = H['kapanan']; kaz = [c for c in kp if Decimal(c['net']) > 0]
        Rs = [c['R'] for c in kp if c.get('R') is not None]
        spy0 = P.get('spy0'); spy1 = gl[-1].get('spy') if gl else None
        out['pencere'][w] = dict(ad=AD[w], deger=str(d), getiri_yuzde=str(para((d / d0 - 1) * 100)), en_buyuk_dusus_yuzde=str(para(mdd * 100)),
                                 spy_getiri_yuzde=(str(para((Decimal(str(spy1)) / Decimal(str(spy0)) - 1) * 100)) if spy0 and spy1 else None),
                                 kapanan=len(kp), kazanan=len(kaz), ort_R=(round(sum(Rs) / len(Rs), 3) if Rs else None),
                                 acik=H['pozisyon'], son_kapanan=kp[-20:][::-1], egri=[[g_['t'], g_['deger']] for g_ in gl][-400:])
    return out


if __name__ == '__main__':
    OUT = sys.argv[1] if len(sys.argv) > 1 else '../docs/data'
    CUT = sys.argv[2] if len(sys.argv) > 2 else str(dt.date.today())
    spy = None
    try:
        import pandas as pd
        D = pd.read_pickle(os.path.join(HERE, 'wl_daily.pkl'))
        s = D['SPY'].Close.dropna(); s = s[s.index < CUT]
        spy = round(float(s.iloc[-1]), 4) if len(s) else None
    except Exception as e:
        print('SPY okunamadı', type(e).__name__)
    P = guncelle(OUT, CUT, spy)
    OZ = ozet(P)
    try:   # 4. hesap: 2 haftalık 20 gün + hedef ×2 ileri sınaması (erdem 20 Ara "Başlat"); hatası ana defterleri durdurmasın
        import ileri_sinama
        with open(TAKIP) as f:
            _kay = json.load(f).get('kayit', [])
        try:
            with open(os.path.join(OUT, 'summary.json')) as f:
                _TR = (json.load(f).get('trades') or {})
        except (OSError, json.JSONDecodeError):
            _TR = {}
        _hp = P['hesap'].get('haftalik') or {}
        _ids = [x['id'] for x in (_hp.get('pozisyon') or []) + (_hp.get('kapanan') or []) if str(x.get('alim_t', '')) >= ileri_sinama.BASLA]
        _k = ileri_sinama.kart(ileri_sinama.guncelle(_kay, _TR, CUT, spy, _ids))
        if _k:
            OZ['pencere']['haftalik_20x2'] = _k
    except Exception as e:
        print('ileri sınama güncellenemedi', type(e).__name__, e)
    yaz_atomik(os.path.join(OUT, 'paper.json'), OZ)
    for w, o in OZ['pencere'].items():
        print(w, 'değer', o['deger'], 'getiri %', o['getiri_yuzde'], 'açık', len(o['acik']), 'kapanan', o['kapanan'])
