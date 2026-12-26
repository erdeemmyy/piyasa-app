"""Açığa satış düşüş uyarısı verisi (erdem onayı 25 Ara 2026). Yalnız bilgi: AL-SAT kuralını ve puanı değiştirmez.
Kullanım: python aciga.py <docs/data>     (all_stocks.py'den sonra, saglik.py son'dan önce)
- Kaynak: FINRA consolidatedShortInterest (anahtarsız, ayda iki rapor). Oran = açık pozisyon / SEC'teki toplam hisse sayısı (wl_fund.pkl).
- Yalnız sınamanın yapıldığı ABD listesi (WL+SCAN). Sınama: engine/sinama_aciga/RAPOR.md. Oran > %20 ise t/<KOD>.json içine
  aciga={oran: yüzde, tarih: takas günü} yazılır; oran > %100 ise veri hatası sayılıp atlanır (sınamadaki gibi).
- Hisse sayısı wl_fund'da bugüne göre bölünme düzeltmelidir; açık pozisyon da takas gününden sonraki bölünmelerle düzeltilir.
  Bölünme bilgisi alınamayan aday atlanır (yanlış uyarı vermektense uyarı yok).
- FINRA'ya ulaşılamazsa son iyi sonuç (aciga.json) kullanılır; rapor 45 günden eskiyse uyarı yazılmaz."""
import os, sys, json, time, pickle, datetime as dt, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); FN = os.path.join(HERE, 'aciga.json')
URL = 'https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest'
ESIK = 0.20; ESKI_GUN = 45; PAY_ESKI_GUN = 200; SINIR = 5000; GRUP = 200


def kod(t): return ''.join(c for c in t if c.isalnum())


def finra(kodlar, bas):
    """kodlar için `bas` gününden sonraki satırlar (sayfalı)."""
    satir = []
    while True:
        govde = json.dumps(dict(fields=['settlementDate', 'symbolCode', 'currentShortPositionQuantity'], limit=SINIR, offset=len(satir),
                                compareFilters=[dict(compareType='GTE', fieldName='settlementDate', fieldValue=bas)],
                                domainFilters=[dict(fieldName='symbolCode', values=kodlar)])).encode()
        for deneme in range(3):
            try:
                istek = urllib.request.Request(URL, govde, {'Content-Type': 'application/json', 'Accept': 'application/json'})
                with urllib.request.urlopen(istek, timeout=45) as y: toplam = int(y.headers.get('record-total') or 0); ham = y.read()
                break
            except OSError:
                if deneme == 2: raise
                time.sleep(3 * 2 ** deneme)
        sayfa = json.loads(ham) if ham.strip() else []; satir += sayfa
        if not sayfa or len(satir) >= toplam: return satir


def paylar(F, bugun):
    """SEC kaynaklı, tarihi bilinen ve 200 günden yeni hisse sayıları (eski sayı, pay artıran şirkette oranı şişirir)."""
    o = {}; sinir = str(bugun - dt.timedelta(days=PAY_ESKI_GUN))
    for t, v in F.items():
        if not v or v.get('src') != 'SEC' or str(v.get('shares_t') or '') < sinir: continue
        try: s = float(v.get('shares'))
        except (TypeError, ValueError): continue
        if 0 < s < float('inf'): o[t] = s
    return o


def hesapla(satir, pay, bolunmeler):
    """(rapor günü, {hisse: yüzde}). Yalnız en yeni rapor; sınır üstündeki adaylarda bölünme düzeltmesi yapılır."""
    if not satir: return None, {}
    gun = max(r['settlementDate'] for r in satir); ad = {kod(t): t for t in pay}; aday = {}
    for r in satir:
        t = ad.get(r['symbolCode']); a = r.get('currentShortPositionQuantity')
        if r['settlementDate'] == gun and t and a and a / pay[t] > ESIK: aday[t] = a
    B = bolunmeler(sorted(aday)) if aday else {}; o = {}
    for t, a in aday.items():
        if t not in B: continue
        for g, k in B[t]:
            if g > gun: a *= k
        oran = a / pay[t]
        if ESIK < oran <= 1: o[t] = round(oran * 100, 1)
    return gun, o


def yaz(kok, gun, O):
    """Detay dosyalarına yazar (dosyalar her analizde yeniden üretildiği için eski uyarı kalmaz)."""
    n = 0
    for t, y in O.items():
        f = os.path.join(kok, 't', t + '.json')
        try:
            with open(f) as h: j = json.load(h)
            j['aciga'] = dict(oran=y, tarih=gun)
            with open(f + '.tmp', 'w') as h: json.dump(j, h, ensure_ascii=False, separators=(',', ':'))
            os.replace(f + '.tmp', f); n += 1
        except (OSError, ValueError): continue
    return n


def main(kok, bugun=None):
    bugun = bugun or dt.date.today()
    try:
        import sec_fund
        with open(os.path.join(HERE, 'wl_fund.pkl'), 'rb') as h: pay = paylar(pickle.load(h), bugun)
        K = sorted({kod(t) for t in pay}); bas = str(bugun - dt.timedelta(days=ESKI_GUN))
        gun, O = hesapla([r for i in range(0, len(K), GRUP) for r in finra(K[i:i + GRUP], bas)], pay, sec_fund.bolunmeler)
        if not gun: raise ValueError('FINRA boş yanıt verdi')
        with open(FN + '.tmp', 'w') as h: json.dump(dict(tarih=gun, oran=dict(sorted(O.items()))), h, separators=(',', ':'))
        os.replace(FN + '.tmp', FN); durum = 'yeni'
    except Exception as e:      # ağ/biçim hatası analizi durdurmaz
        print('  açığa satış verisi alınamadı, son iyi sonuç denenecek:', type(e).__name__)
        with open(FN) as h: c = json.load(h)
        gun, O, durum = c['tarih'], c['oran'], 'önbellek'
    if gun < str(bugun - dt.timedelta(days=ESKI_GUN)): print('açığa satış raporu eski, uyarı yazılmadı:', gun); return 0
    n = yaz(kok, gun, O); print('açığa satış uyarısı:', n, 'hisse, rapor', gun, f'({durum})'); return n


if __name__ == '__main__': main(sys.argv[1])
