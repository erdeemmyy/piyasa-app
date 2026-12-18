"""Kâğıt üzerinde işlem (paper trading), Algoritma sınama kolu, 18 Ara 2026 (erdem: "paper trading yaptırmak istiyorum algoritmaya").

Gerçek para yok. Uygulamanın her gün verdiği AL'lardan kullanıcının gerçek kullanımı (her taramada hacim sırasına göre ilk 3)
sanal bir hesapla alınır ve takip.json'daki aynı kaydın sonucuyla (giriş, stop, 1. hedefte yarı satış, çıkış) izlenir.
Amaç: geçmiş veri sınamasının (sinama_abd) bugünden sonra gerçekte tutup tutmadığını görmek.

Kurallar (sınamalarla aynı):
- Pencereler: 'haftalik' (2 haftalık, günlük mum 10 gün) ve 'aylik' (2 aylık, 40 gün). Her pencerenin kendi sanal hesabı vardır.
- Seçim: o gün AL'ı gelen (takip kaydı yeni_tetik) kayıtlar, uygulamadaki liste sırasına (abd_liste.sira = kırılım hacmi) göre; günde en çok 3.
  Listede olmayan (Riskli, ETF) kayıtlar alınmaz.
- Boyut: her işlemde hesap değerinin %1'i riske edilir: adet = floor(risk tutarı / (giriş - stop)). Kaldıraç yok:
  bir işlem hesabın %25'inden büyük olamaz, toplam açık pozisyon nakdi aşamaz (nakit yetmezse işlem atlanır, nedeni yazılır).
- Maliyet: her yön için işlem tutarının %0,1'i (sınamalardaki %0,2 gidiş-dönüş).
- Sonuç: takip.json kaydı kapanınca (R dolu) çıkış fiyatıyla; 1. hedef görülmüşse yarısı 1. hedeften satılmış sayılır.
  Açık pozisyon son kapanışla değerlenir.
Para hesapları Decimal ile, kuruş (0,01 $) hassasiyetinde, bankacı yuvarlaması (ROUND_HALF_EVEN) ile yapılır.
Aynı gün iki kez çalışırsa aynı işlem ikinci kez açılmaz (anahtar w|t|sinyal), günlük satır üzerine yazılır.

Çalıştırma: python paper.py ../docs/data YYYY-AA-GG   (app_build.py'den sonra; takip.json ve summary.json güncel olmalı)
Kayıt: engine/paper.json (depoda kalıcı). Uygulamaya: docs/data/paper.json (özet)."""
import json, os, sys, math, tempfile, datetime as dt
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_FLOOR, InvalidOperation

HERE = os.path.dirname(os.path.abspath(__file__))
DOSYA = os.environ.get('PAPER_DOSYA') or os.path.join(HERE, 'paper.json')
TAKIP = os.path.join(HERE, 'takip.json')
PENCERE = ('haftalik', 'aylik')
AD = {'haftalik': '2 haftalık', 'aylik': '2 aylık'}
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
                hesap={w: dict(nakit=str(SERMAYE0), pozisyon=[], kapanan=[], gunluk=[], atlanan=[]) for w in PENCERE})


def pnl(p, cikis, h1, t1):
    """Brüt kâr/zarar (Decimal): 1. hedef görülmüşse yarısı t1'den."""
    q = Decimal(p['adet']); g = Decimal(p['giris'])
    if h1 and t1 is not None:
        y1 = q // 2; y2 = q - y1
        return y1 * (t1 - g) + y2 * (cikis - g)
    return q * (cikis - g)


def hesap_degeri(H):
    v = Decimal(H['nakit'])
    for p in H['pozisyon']:
        v += Decimal(p['deger'])
    return v


def guncelle(OUT, CUT, spy=None):
    with open(TAKIP) as f:
        kay = json.load(f).get('kayit', [])
    T = {anahtar(k): k for k in kay}
    try:
        with open(os.path.join(OUT, 'summary.json')) as f:
            TR = json.load(f).get('trades', {})
    except (OSError, json.JSONDecodeError):
        TR = {}
    if os.path.abspath(os.path.join(OUT, 'paper.json')) == os.path.abspath(DOSYA):
        raise SystemExit('defter dosyası ile uygulama özeti aynı yolda olamaz')
    P = yukle() or yeni_hesap(CUT)
    if spy is not None and P.get('spy0') is None:
        P['spy0'] = spy

    for w in PENCERE:
        H = P['hesap'][w]
        # 1) açık pozisyonları takip kaydına göre güncelle / kapat
        kalan = []
        for p in H['pozisyon']:
            k = T.get(p['id'])
            if k is None:                       # takip.json son 800 kaydı tutar; kayıt düştüyse son değerlemeyle kalır
                kalan.append(p); continue
            son = dec(k.get('son')); cik = dec(k.get('cikis')); t1 = dec(k.get('t1')); h1 = bool(k.get('h1'))
            if k.get('R') is not None and cik is not None:
                brut = pnl(p, cik, h1, t1)
                q = Decimal(p['adet'])
                mal = para(q * cik * MALIYET)
                H['nakit'] = str(para(Decimal(H['nakit']) + q * Decimal(p['giris']) + brut - mal))
                net = para(brut - mal - Decimal(p['giris_maliyet']))
                H['kapanan'].append(dict(id=p['id'], t=p['t'], alim_t=p.get('alim_t'), giris_t=p['giris_t'], cikis_t=k.get('cikis_t'), giris=p['giris'], cikis=str(cik),
                                         adet=p['adet'], risk=p['risk'], net=str(net), R=k.get('R'), durum=k.get('durum')))
                continue
            if son is not None:
                p['son'] = str(son)
                p['deger'] = str(para(Decimal(p['adet']) * Decimal(p['giris']) + pnl(p, son, h1, t1)))
                p['anlik_R'] = k.get('anlik')
            p['durum'] = k.get('durum')
            kalan.append(p)
        H['pozisyon'] = kalan

        # 2) bugünün AL'ları: liste sırasıyla ilk GUNLUK_N
        acik_id = {p['id'] for p in H['pozisyon']} | {c['id'] for c in H['kapanan']}
        sira = {s['t']: i for i, s in enumerate((TR.get(w) or {}).get('long', []))}
        aday = [k for k in kay if k['w'] == w and k.get('side') == 'LONG' and not k.get('arsiv') and k.get('yeni_tetik')
                and k.get('giris_t') == k.get('son_t') and k.get('R') is None and anahtar(k) not in acik_id and k['t'] in sira]
        aday.sort(key=lambda k: sira[k['t']])
        alinan_bugun = sum(1 for p in H['pozisyon'] if p.get('alim_t') == CUT) + sum(1 for c in H['kapanan'] if c.get('alim_t') == CUT)
        for k in aday:
            if alinan_bugun >= GUNLUK_N:
                break
            g = dec(k.get('giris')); st = dec(k.get('stop'))
            if g is None or st is None or g <= 0 or st >= g:
                H['atlanan'].append(dict(id=anahtar(k), t=CUT, neden='giriş/stop geçersiz')); continue
            deger = hesap_degeri(H)
            if deger <= 0:
                H['atlanan'].append(dict(id=anahtar(k), t=CUT, neden='hesap değeri sıfır')); break
            risk = para(deger * RISK)
            adet = (risk / (g - st)).to_integral_value(rounding=ROUND_FLOOR)
            ust = ((deger * MAKS_PAY) / g).to_integral_value(rounding=ROUND_FLOOR)
            adet = min(adet, ust)
            tutar = para(adet * g); mal = para(tutar * MALIYET)
            if adet < 1 or tutar + mal > Decimal(H['nakit']):
                H['atlanan'].append(dict(id=anahtar(k), t=CUT, neden='nakit yetmedi' if adet >= 1 else 'adet < 1')); continue
            H['nakit'] = str(para(Decimal(H['nakit']) - tutar - mal))
            # değer: alış tutarı nakitten düşüldü; pozisyon son kapanışla değerlenir (giriş bugünkü kapanışsa ikisi aynı)
            H['pozisyon'].append(dict(id=anahtar(k), t=k['t'], alim_t=CUT, giris_t=k.get('giris_t'), giris=str(g), stop=str(st), t1=k.get('t1'), t2=k.get('t2'),
                                      adet=int(adet), risk=str(para(adet * (g - st))), giris_maliyet=str(mal), deger=str(para(adet * (dec(k.get('son')) or g))), son=str(dec(k.get('son')) or g), durum=k.get('durum')))
            alinan_bugun += 1
        H['atlanan'] = H['atlanan'][-200:]

        # 3) günlük satır (aynı gün tekrar çalışırsa üzerine yazılır)
        deger = para(hesap_degeri(H))
        H['gunluk'] = [g_ for g_ in H['gunluk'] if g_['t'] != CUT] + [dict(t=CUT, deger=str(deger), acik=len(H['pozisyon']), spy=spy)]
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
    yaz_atomik(os.path.join(OUT, 'paper.json'), ozet(P))
    for w, o in ozet(P)['pencere'].items():
        print(w, 'değer', o['deger'], 'getiri %', o['getiri_yuzde'], 'açık', len(o['acik']), 'kapanan', o['kapanan'])
