"""Uzun vade deneme sepetleri · aylık ileri izleme raporu (Algoritma sınama kolu).

Ne ölçer (ölçüt izlemeden önce yazıldı, 21 Ara 2026):
- Başlangıç = anlik/ altındaki İLK anlık görüntü (dondurulmuş içerik). Giriş: görüntünün veri kapanışından (close)
  sonraki ilk seansın kapanışı. 10.000 $ kâğıt hesap, ücret ve vergi yok, nakit faizsiz.
- Portföyler:
    sepet_base_without_news, sepet_score, sepet_same_news_universe_without_news: her hisse %5, kalan nakit (PR #16 kuralı)
    ana_liste: o günkü Uzun vade ana liste üyeleri eşit ağırlık, tam yatırım
    SPY: tam yatırım
  İki biçim: 'donuk' = ilk görüntü alınıp tutulur; 'kural' = her yeni aylık görüntüde (dondurulmuş kodla) sepet yeniden kurulur.
- Fiyat: Yahoo günlük düzeltilmiş kapanış (temettü dahil). Veri kesilen hisse son fiyatında tutulur ve raporda yazılır.
Para: Decimal, adet 6 ondalık aşağı, tutar kuruş ROUND_HALF_EVEN. Getiri yüzdesi ölçüdür.

Kullanım: python izle.py [--rapor <md yolu>]
"""
import argparse
import json
import math
import sys
import time
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_DOWN, ROUND_HALF_EVEN, InvalidOperation
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
ANLIK = HERE / 'anlik'
SERMAYE = Decimal('10000.00')
KURUS, ADET = Decimal('0.01'), Decimal('0.000001')
SEPETLER = ('base_without_news', 'score', 'same_news_universe_without_news')
AD = {'sepet_base_without_news': 'Sepet · habersiz', 'sepet_score': 'Sepet · haberli',
      'sepet_same_news_universe_without_news': 'Sepet · habersiz (haberli evren)',
      'ana_liste': 'Uzun vade ana liste', 'SPY': 'SPY'}
YAHOO = 'https://query1.finance.yahoo.com/v8/finance/chart/{}'


def para(x):
    return x.quantize(KURUS, rounding=ROUND_HALF_EVEN)


def dec(x):
    try:
        if x is None or not math.isfinite(float(x)) or float(x) <= 0:
            return None
        return Decimal(repr(float(x)))
    except (InvalidOperation, ValueError, TypeError):
        return None


def yahoo_sembol(t):
    return t.replace('.', '-')


def fiyat_cek(t, bas, oturum, deneme=3):
    p1 = int(datetime.combine(bas - timedelta(days=7), datetime.min.time(), timezone.utc).timestamp())
    p2 = int(time.time()) + 86400
    for i in range(deneme):
        try:
            r = oturum.get(YAHOO.format(yahoo_sembol(t)), params=dict(period1=p1, period2=p2, interval='1d', events='div,splits'),
                           timeout=30)
            if r.status_code == 404:
                return {}
            r.raise_for_status()
            res = (r.json().get('chart') or {}).get('result') or []
            if not res:
                return {}
            ts = res[0].get('timestamp') or []
            adj = ((res[0].get('indicators') or {}).get('adjclose') or [{}])[0].get('adjclose') or []
            out = {}
            for s, v in zip(ts, adj):
                d = dec(v)
                if d is not None:
                    out[datetime.fromtimestamp(s, timezone.utc).date().isoformat()] = d
            return out
        except (requests.RequestException, ValueError) as e:
            if i == deneme - 1:
                print(f'uyarı: {t} fiyatı alınamadı ({type(e).__name__})', file=sys.stderr)
                return {}
            time.sleep(2 * (i + 1))
    return {}


def goruntuler():
    dosyalar = sorted(ANLIK.glob('*.json'))
    if not dosyalar:
        raise SystemExit('anlik/ boş: önce anlık görüntü alınmalı')
    return [json.loads(p.read_text(encoding='utf8')) for p in dosyalar]


def hedefler(g):
    h = {f'sepet_{k}': {t: Decimal('0.05') for t in g['sepetler'][k]['hisseler']} for k in SEPETLER}
    al = [m['t'] for m in g['ana_liste']]
    h['ana_liste'] = {t: Decimal(1) / Decimal(len(al)) for t in al} if al else {}
    h['SPY'] = {'SPY': Decimal(1)}
    return h


def son_fiyat(seri, gun):
    """gun ve öncesindeki son fiyat (veri kesilen hisse son fiyatında tutulur)."""
    adaylar = [d for d in seri if d <= gun]
    return seri[max(adaylar)] if adaylar else None


def oyna(gunler, F, kurulumlar):
    """kurulumlar: [(giriş günü, {sembol: ağırlık})] · her girişte tüm değer yeniden dağıtılır."""
    nakit, adet, seri, kesik = SERMAYE, {}, [], set()
    k = 0
    for g in gunler:
        if k < len(kurulumlar) and g >= kurulumlar[k][0]:
            deger = nakit + sum(a * son_fiyat(F[t], g) for t, a in adet.items())
            nakit, adet = para(deger), {}
            for t, w in kurulumlar[k][1].items():
                p = F.get(t, {}).get(g)
                if p is None:
                    kesik.add(t)          # giriş günü fiyatı yok: o pay nakitte kalır
                    continue
                tutar = para(deger * w)
                a = (tutar / p).quantize(ADET, rounding=ROUND_DOWN)
                if a > 0:
                    adet[t] = a
                    nakit -= para(a * p)
            k += 1
        if adet or k:
            toplam = nakit
            for t, a in adet.items():
                p = F[t].get(g)
                if p is None:
                    kesik.add(t)
                    p = son_fiyat(F[t], g)
                toplam += a * p
            seri.append((g, para(toplam)))
    return seri, sorted(kesik)


def olcu(seri):
    if not seri:
        return None
    v = [float(x) for _, x in seri]
    tepe, dd = v[0], 0.0
    for x in v:
        tepe = max(tepe, x)
        dd = min(dd, x / tepe - 1)
    son = seri[-1][1]
    return dict(son_tarih=seri[-1][0], son_deger=str(son), getiri=round(float(son / SERMAYE - 1) * 100, 2),
                en_buyuk_dusus=round(dd * 100, 2))


def aylik(seri):
    ay = {}
    for g, x in seri:
        ay[g[:7]] = x
    out, onceki = {}, SERMAYE
    for a in sorted(ay):
        out[a] = round(float(ay[a] / onceki - 1) * 100, 2)
        onceki = ay[a]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rapor', default=str(HERE / 'izleme_rapor.md'))
    arg = ap.parse_args()
    G = goruntuler()
    bas = date.fromisoformat(G[0]['close'])
    semboller = {'SPY'}
    for g in G:
        for h in hedefler(g).values():
            semboller |= set(h)
    oturum = requests.Session()
    oturum.headers['User-Agent'] = 'Mozilla/5.0'
    F = {t: fiyat_cek(t, bas, oturum) for t in sorted(semboller)}
    eksik = sorted(t for t, s in F.items() if not s)
    gunler = sorted(d for d in F['SPY'] if d > G[0]['close'])
    if not gunler:
        print('Henüz giriş günü yok (ilk görüntünün kapanışından sonra seans kapanmadı).')
        return

    def giris(g):
        sonraki = [d for d in gunler if d > g['close']]
        return sonraki[0] if sonraki else None

    sonuc, kesikler = {}, {}
    for ad in AD:
        for bicim, kaynak in (('donuk', G[:1]), ('kural', G)):
            kur = [(giris(g), hedefler(g)[ad]) for g in kaynak if giris(g)]
            seri, kesik = oyna(gunler, F, kur)
            sonuc[f'{ad}/{bicim}'] = dict(olcu=olcu(seri), aylik=aylik(seri), kurulum=len(kur))
            kesikler[f'{ad}/{bicim}'] = kesik
    cikti = dict(olusturma=datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), baslangic_goruntu=G[0]['close'],
                 giris=giris(G[0]), goruntu_sayisi=len(G), fiyat_yok=eksik, sonuc=sonuc, veri_kesik=kesikler)
    (HERE / 'izle_sonuc.json').write_text(json.dumps(cikti, ensure_ascii=False, indent=1), encoding='utf8')

    sat = [f"# Uzun vade deneme sepetleri · ileri izleme ({cikti['olusturma'][:10]})", '',
           'ChatGPT PR #16 (deney/uzun-vade-coklu) sepetleri, kural 0c163476\'da donduruldu. Yalnız kâğıt ölçüm, uygulamaya bağlı değil.',
           f"Başlangıç görüntüsü {G[0]['close']} verisi, giriş {cikti['giris']} kapanışı. 10.000 $, ücretsiz, nakit faizsiz, Yahoo düzeltilmiş kapanış.",
           f"Aylık görüntü sayısı: {len(G)}. Fiyatı hiç alınamayan: {', '.join(eksik) or 'yok'}.", '',
           '| Portföy | Biçim | Son değer $ | Getiri % | En büyük düşüş % |', '|---|---|---|---|---|']
    for k, v in sonuc.items():
        o = v['olcu']
        if o:
            ad, bicim = k.split('/')
            sat.append(f"| {AD[ad]} | {bicim} | {o['son_deger']} | {o['getiri']} | {o['en_buyuk_dusus']} |")
    sat += ['', 'Aylık getiri % (donuk biçim):', '']
    aylar = sorted({a for v in sonuc.values() for a in v['aylik']})
    sat.append('| Portföy | ' + ' | '.join(aylar) + ' |')
    sat.append('|---|' + '---|' * len(aylar))
    for ad in AD:
        a = sonuc[f'{ad}/donuk']['aylik']
        sat.append(f'| {AD[ad]} | ' + ' | '.join(str(a.get(m, '')) for m in aylar) + ' |')
    kes = {k: v for k, v in kesikler.items() if v}
    sat += ['', 'Verisi kesilen (son fiyatında tutuldu): ' + ('; '.join(f'{k}: {", ".join(v)}' for k, v in kes.items()) or 'yok'),
            '', 'Not: tek dönem, az sayıda ay; birkaç ayda fark istatistik olarak anlamlı sayılmaz.']
    Path(arg.rapor).write_text('\n'.join(sat) + '\n', encoding='utf8')
    print('\n'.join(sat))


if __name__ == '__main__':
    main()
