"""Büyüme Radarı (Uzun vade alt sekmesi, erdem onayı 20 Ara 2026; tanım GitHub issue #4).

Satışı hızlanan ABD şirketleri: son iki çeyreğin her biri bir önceki yılın aynı çeyreğiyle karşılaştırılır.
  ivme = son çeyrek yıllık satış büyümesi − önceki çeyrek yıllık satış büyümesi (uzun_secim'deki qyoy − TTM ile karıştırma)
  Eşikler: son büyüme %20–100 ve ivme ≥ 5 puan.
    önceki büyüme %0–20 (20 hariç) → "Eşiği yeni geçti" (yeni)
    önceki büyüme ≥ %20            → "İki çeyrek güçlü" (guclu); son 12 ay serbest nakit marjı > 0 ve yıllık hisse artışı ≤ %5 ise rozet
    son büyüme > %100              → baz etkisi incelemesi (ayrı liste)
  Eksik, bayat (son çeyrek 6 aydan eski) ya da karşılaştırılamayan veri sıfırla doldurulmaz; gerekçesi yazılır.
Ölçülemeyen hisse (SEC yanıtı yok, kimlik yok, hesap hatası, boş ya da kısmi veri, bayat çeyrek) çıkmış sayılmaz: 'olculemedi' listesinde son geçerli kaydıyla
gösterilir, listedeki yeri ve ilk görülme tarihi korunur; OLC_GUN günden uzun ölçülemezse çıkar (tam kesinti günü süre elemesi yapılmaz).
Böyle çıkan hisse cikan listesinde tip='veri_yok' (gerçek çıkış: tip='esik') ve durumda 'veri_yok' altında saklanır, taranmaya devam eder; verisi
dönünce ilk görülme tarihiyle 'devam' eder ve veri_donus alanı döndüğü günü gösterir.
Durum dosyası yazılmayan tarama gecici=True döner ve kesin olay üretmez: cikan boştur (adaylar cikan_gecici'de), yeni giriş ve dönüş tarihi verilmez. Hiçbir hisse ölçülemezse ya da evren boşsa durum dosyası yazılmaz.
Otomatik AL YOK. Geriye dönük sınama (engine/sinama_uzun/radar/RAPOR.md): bu gruplar sonraki 12 ayda aynı sektör
ve büyüklükteki şirketleri geçmedi → ekranda "bilgi, geçmişte üstünlük yok" diye yazılır.
Veri: SEC companyfacts (ilk bildirilen değerler, bildirim tarihi ve rapor kimliği ile). Ön eleme sec_fund (F) çeyrekleriyle.
"""
import json, os, time, datetime as dt
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DURUM = os.path.join(HERE, 'uzun_radar.json')     # ilk görülme / önceki liste (run_all.sh durum dosyaları arasında)
OLC_GUN = 90                                       # bu kadar gün üst üste ölçülemeyen hisse listeden çıkar (bir çeyrek)
D = dt.date.fromisoformat
REV = ['RevenueFromContractWithCustomerExcludingAssessedTax', 'Revenues', 'SalesRevenueNet', 'RevenueFromContractWithCustomerIncludingAssessedTax', 'Revenue']
OCF = ['NetCashProvidedByUsedInOperatingActivities', 'NetCashProvidedByUsedInOperatingActivitiesContinuingOperations']
CAP = ['PaymentsToAcquirePropertyPlantAndEquipment', 'PaymentsToAcquireProductiveAssets', 'PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities',
       'PaymentsToAcquireOilAndGasPropertyAndEquipment', 'PaymentsToAcquireOilAndGasProperty', 'PaymentsToAcquireOtherPropertyPlantAndEquipment']
SH = ['WeightedAverageNumberOfDilutedSharesOutstanding', 'WeightedAverageNumberOfSharesOutstandingBasic']
GRUP_AD = dict(yeni=('Eşiği yeni geçti', 'Just crossed the threshold'), guclu=('İki çeyrek güçlü', 'Two strong quarters'),
               baz=('Baz etkisi incelemesi (%100 üstü)', 'Base-effect review (above 100%)'))
SINAMA = dict(   # sinama_uzun/radar/RAPOR.md, 20 Ara 2026 (2011–2025, 585 hisse, SEC bildirim tarihli, 12 ay, %0,2 maliyet)
    tr='Geçmişte (2011–2025, 585 ABD hissesi, SEC bildirim tarihinden sonraki ilk seans) bu gruplar sonraki 12 ayda aynı sektör ve büyüklükteki '
       'şirketleri geçmedi: medyan fark eşiği yeni geçenlerde −5,6, iki çeyrek güçlülerde −6,7, rozetlilerde −7,4 puan; hiçbiri anlamlı değil. '
       'Satış büyümesi çoğunlukla sürdü (6 ay sonra hâlâ ≥%20: yeni geçenlerde %58, iki çeyrek güçlülerde %83). Bu yüzden AL sinyali değil, bilgi ekranıdır.',
    en='In the past (2011–2025, 585 US stocks, first session after the SEC filing date) these groups did not beat companies of the same sector and size '
       'over the next 12 months: median gap −5.6 points for just-crossed, −6.7 for two strong quarters, −7.4 for badge holders; none significant. '
       'Sales growth usually continued (still ≥20% six months later: 58% and 83%). So this is an information screen, not a buy signal.')

GERI = 'SEC yanıtı eksik: daha önce görülen son çeyrek yok'


EN = {   # ekrandaki uyarı/neden metinlerinin İngilizcesi
    'yatırım harcaması verisi eksik: nakit marjı hesaplanmadı': 'capital spending data missing: cash margin not computed',
    'nakit akışı verisi eksik': 'cash flow data missing',
    'hisse sayısı bir yılda çok değişti (bölünme olabilir): seyrelme hesaplanmadı': 'share count changed sharply in a year (possible split): dilution not computed',
    'hisse sayısı verisi eksik': 'share count data missing',
    'büyüme %100 üstü: düşük baz etkisi olabilir': 'growth above 100%: may be a low-base effect',
    'çeyreklik gelir verisi yok': 'no quarterly revenue data', 'SEC kimliği yok': 'no SEC identifier', 'SEC verisi alınamadı': 'SEC data could not be fetched',
    'geçen yılın aynı çeyreği yok (karşılaştırılamıyor)': 'no same quarter last year (not comparable)',
    'geçen yılın geliri sıfır ya da eksi (büyüme hesaplanamaz)': 'last year\'s revenue zero or negative (growth not computable)',
    GERI: 'incomplete SEC response: previously seen latest quarter is missing',
    f'{OLC_GUN} günden uzun süredir ölçülemiyor': f'could not be measured for more than {OLC_GUN} days',
    'eşiklerin dışına çıktı': 'moved outside the thresholds',
}


def _en(m):
    import re
    if m in EN: return EN[m]
    x = re.match(r"son çeyrek (\d{4}-\d{2}): 6 aydan eski \(bayat\)", m)
    if x: return f'latest quarter {x.group(1)}: older than 6 months (stale)'
    x = re.match(r"son çeyrek büyümesi %(-?\d+) \(eşik %20\)", m)
    if x: return f'latest-quarter growth {x.group(1)}% (threshold 20%)'
    x = re.match(r"ivme ([+-]?\d+) puan \(eşik \+5\)", m)
    if x: return f'acceleration {x.group(1)} pts (threshold +5)'
    x = re.match(r"önceki çeyrek büyümesi eksi \(%(-?\d+)\)", m)
    if x: return f'previous-quarter growth negative ({x.group(1)}%)'
    x = re.match(r"hesap hatası \((\w+)\)", m)
    if x: return f'calculation error ({x.group(1)})'
    return m


def ceyrek(g, names, unit='USD', turet=True):
    """{bitiş: (değer, ilk_bildirim, rapor_kimliği)}; aynı dönemin en erken bildirimi; mükerrer bitiş günleri (±7 gün) birleşir."""
    best = {}
    for n in names:
        for f in (g.get(n) or {}).get('units', {}).get(unit, []):
            if not str(f.get('form', '')).startswith(('10-Q', '10-K')) or not f.get('start') or f.get('val') is None: continue
            k = (f['start'], f['end'])
            if k not in best or f['filed'] < best[k][1]: best[k] = (f['val'], f['filed'], f.get('accn'))
    Q = {}
    for (s, e), (v, fd, ac) in best.items():
        if 80 <= (D(e) - D(s)).days <= 100 and (e not in Q or fd < Q[e][1]): Q[e] = (v, fd, ac)
    if turet:
        bys = {}
        for (s, e), (v, fd, ac) in best.items(): bys.setdefault(s, []).append((e, v, fd, ac))
        for L in bys.values():
            L.sort()
            for (e1, v1, f1, _), (e2, v2, f2, a2) in ((x, y) for i, x in enumerate(L) for y in L[i + 1:]):
                fd2 = max(f1, f2)
                if 80 <= (D(e2) - D(e1)).days <= 100 and (e2 not in Q or fd2 < Q[e2][1]): Q[e2] = (v2 - v1, fd2, a2)
    out = {}
    for e in sorted(Q):
        k = next((x for x in out if abs((D(x) - D(e)).days) <= 7), None)
        if k is None: out[e] = Q[e]
        elif Q[e][1] < out[k][1]: del out[k]; out[e] = Q[e]
    return out


def _once(Q, e, lo=350, hi=380):
    return next((k for k in Q if lo <= (D(e) - D(k)).days <= hi), None)


def sinif(g0, g1):
    if g0 is None or g1 is None or not np.isfinite(g0) or not np.isfinite(g1): return None
    if g0 > 100 and g0 - g1 >= 5: return 'baz'
    if not (20 <= g0 <= 100) or g0 - g1 < 5: return None
    if 0 <= g1 < 20: return 'yeni'
    if g1 >= 20: return 'guclu'
    return None


def olcum(g, bugun=None):
    """Son çeyrek için radar ölçümü. dict; ölçüm yoksa 'neden' dolu. Neden veri eksikliğiyse (yanıt kısmi olabilir) 'olculemedi' de True."""
    bugun = bugun or dt.date.today()
    R = ceyrek(g, REV)
    if len(R) < 3: return dict(neden='çeyreklik gelir verisi yok', olculemedi=True)
    ends = sorted(R); e = ends[-1]; v0, f0, ac = R[e]
    o = dict(son=e, bildirim=f0, accn=ac, egri=[[k[:7], R[k][0]] for k in ends[-4:]])
    if (bugun - D(e)).days > 183: o.update(neden=f'son çeyrek {e[:7]}: 6 aydan eski (bayat)', olculemedi=True); return o
    py = _once(R, e); e1 = next((k for k in reversed(ends[:-1]) if 80 <= (D(e) - D(k)).days <= 100), None); py1 = _once(R, e1) if e1 else None
    if not py or not e1 or not py1: o.update(neden='geçen yılın aynı çeyreği yok (karşılaştırılamıyor)', olculemedi=True); return o
    if R[py][0] <= 0 or R[py1][0] <= 0: o['neden'] = 'geçen yılın geliri sıfır ya da eksi (büyüme hesaplanamaz)'; return o
    g0 = (v0 / R[py][0] - 1) * 100; g1 = (R[e1][0] / R[py1][0] - 1) * 100
    o.update(g0=round(g0, 1), g1=round(g1, 1), ivme=round(g0 - g1, 1), grup=sinif(g0, g1), on_ceyrek=e1[:7])
    uy = []
    s4 = ends[-4:]
    if len(s4) == 4 and (D(s4[-1]) - D(s4[0])).days <= 300:
        Oc = ceyrek(g, OCF); Cp = ceyrek(g, CAP); oc = [Oc.get(k) for k in s4]; cp = [Cp.get(k) for k in s4]; rv = sum(R[k][0] for k in s4)
        if all(x is not None for x in oc) and all(x is not None for x in cp) and rv > 0:
            o['fcfm'] = round((sum(x[0] for x in oc) - sum(x[0] for x in cp)) / rv * 100, 1)
        elif all(x is not None for x in oc): uy.append('yatırım harcaması verisi eksik: nakit marjı hesaplanmadı')
        else: uy.append('nakit akışı verisi eksik')
    Sh = ceyrek(g, SH, 'shares', turet=False); sh0 = Sh.get(e) or (Sh[max(Sh)] if Sh and abs((D(max(Sh)) - D(e)).days) <= 7 else None)
    ps = _once(Sh, e) if Sh else None
    if sh0 and ps and Sh[ps][0]:
        r = sh0[0] / Sh[ps][0]
        if r > 1.8 or r < 0.55: uy.append('hisse sayısı bir yılda çok değişti (bölünme olabilir): seyrelme hesaplanmadı')
        else: o['seyrelme'] = round((r - 1) * 100, 1)
    else: uy.append('hisse sayısı verisi eksik')
    if g0 > 100: uy.append('büyüme %100 üstü: düşük baz etkisi olabilir')
    o['uyari'] = uy
    return o


def _likidite(T):
    """Son 20 seans medyan günlük işlem (milyon $). Yahoo toplu indirme; olmazsa boş."""
    if not T: return {}
    try:
        import yfinance as yf
        x = yf.download(T, period='2mo', interval='1d', auto_adjust=False, progress=False, group_by='ticker', threads=True)
        out = {}
        for t in T:
            try:
                d = x[t] if len(T) > 1 else x
                v = (d['Close'] * d['Volume']).dropna().iloc[-20:]
                if len(v) >= 10: out[t] = round(float(v.median()) / 1e6, 1)
            except Exception: pass
        return out
    except Exception as ex:
        print('radar likidite alınamadı:', ex); return {}


def _gun(x):
    """ISO gün metni mi?"""
    try: return isinstance(x, str) and bool(D(x))
    except ValueError: return False


def _kayit_ok(k):
    return isinstance(k, dict) and all(k.get(a) is None or _gun(k[a]) for a in ('son', 'veri_donus'))


def _temizle(d):
    """(temiz durum, kayıpsız mı). Yeniden üretilebilen bozuk kayıt (kayit, olc) atlanır; liste, ilk tarih ya da veri_yok kaydı bozuksa
    sağlam kısım kullanılır ama dosya korunur (kayıpsız=False): ilk görülme tarihi tahminle doldurulmaz."""
    y = {k: dict(d.get(k, {})) for k in ('ilk', 'olc', 'kayit', 'veri_yok')}; bozuk = [str(t) for t in d.get('liste', []) if not isinstance(t, str)]
    atla = [t for t, x in y['kayit'].items() if not _kayit_ok(x)] + [t for t, x in y['olc'].items() if not _gun(x)]
    y['kayit'] = {t: x for t, x in y['kayit'].items() if _kayit_ok(x)}; y['olc'] = {t: x for t, x in y['olc'].items() if _gun(x)}
    bozuk += [t for t, x in y['ilk'].items() if not _gun(x)]; y['ilk'] = {t: x for t, x in y['ilk'].items() if _gun(x)}
    vy = {}
    for t, x in y['veri_yok'].items():
        # ilk None olabilir: ilk tarihi bilinmeyen hisse (yazan kod da böyle yazar); alan yoksa ya da tarih değilse bozuk
        if not isinstance(x, dict) or not all(_gun(x.get(a)) for a in ('cikti', 'baslangic')) or not (_gun(x.get('ilk', '')) or x.get('ilk', '') is None): bozuk.append(t); continue
        if x.get('kayit') is not None and not _kayit_ok(x['kayit']): atla.append(t); x = dict(x, kayit=None)
        vy[t] = x
    y['veri_yok'] = vy; y['liste'] = [t for t in d.get('liste', []) if isinstance(t, str)]
    if atla: print(f'radar durumu: {len(atla)} bozuk ölçüm kaydı atlandı:', ', '.join(sorted(set(atla))[:10]))
    if bozuk: print(f'radar durumu: {len(bozuk)} kayıt bozuk, dosya korunuyor:', ', '.join(sorted(set(bozuk))[:10]))
    return y, not bozuk


def _durum_oku():
    """(durum, yazılabilir). Dosya varsa ama okunamıyorsa üstüne yazılmaz: ilk görülme tarihleri kaybolmasın."""
    if not os.path.exists(DURUM): return {}, True
    try:
        with open(DURUM, encoding='utf-8') as f: d = json.load(f)
        if isinstance(d, dict) and isinstance(d.get('liste', []), list) and all(isinstance(d.get(k, {}), dict) for k in ('ilk', 'olc', 'kayit', 'veri_yok')): return _temizle(d)
        print('radar durumu beklenen biçimde değil, dosya korunuyor')
    except Exception as ex: print('radar durumu okunamadı, dosya korunuyor:', ex)
    return {}, False


def _durum_yaz(d):
    """Önce geçici dosyaya yazar, sonra yer değiştirir: yarıda kesilirse eski dosya durur. Yazıldıysa True."""
    gec = DURUM + '.tmp'
    try:
        with open(gec, 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False, indent=0)
        os.replace(gec, DURUM); return True
    except Exception as ex:
        print('radar durumu yazılamadı:', ex)
        try: os.remove(gec)
        except OSError: pass
        return False


def tara(R, F, yazilim=None, bugun=None):
    """Radar listesi (summary.longterm.agresif.radar). R: analiz satırları, F: sec_fund verisi."""
    import sec_fund as SF
    bugun = bugun or dt.date.today(); F = F or {}
    onceki, yazilir = _durum_oku()
    ilk = dict(onceki.get('ilk', {})); eski = set(onceki.get('liste', [])); olc = dict(onceki.get('olc', {})); kayit = dict(onceki.get('kayit', {}))
    vyok = dict(onceki.get('veri_yok', {}))   # süresi dolup veri yokluğundan çıkanlar: {t: {ilk, cikti, baslangic, kayit}}
    ilk0 = eski | set(vyok); donus0 = {t: (k or {}).get('veri_donus') for t, k in kayit.items()}   # taramadan önce kayıtlı olanlar
    evren = [t for t, f in F.items() if isinstance(f, dict) and isinstance(f.get('Q'), pd.DataFrame) and len(f['Q']) >= 2 and not (yazilim and yazilim(t))]
    aday = []
    for t in evren:
        Q = F[t]['Q']
        try: g0 = float(Q.iloc[0].yoy); g1 = float(Q.iloc[1].yoy)
        except Exception: continue
        if np.isfinite(g0) and np.isfinite(g1) and g0 >= 18 and g0 - g1 >= 4: aday.append(t)   # ön eleme (kesin hesap SEC bildirimleriyle)
    bak = list(dict.fromkeys(aday + sorted(eski) + sorted(vyok)))
    O = {}
    for t in bak:
        c = SF.CIK.get(t)
        if not c: O[t] = dict(neden='SEC kimliği yok', olculemedi=True); continue
        time.sleep(0.12); j = SF._get(f'https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json')
        if not j: O[t] = dict(neden='SEC verisi alınamadı', olculemedi=True); continue
        try:
            O[t] = olcum(j['facts'].get('us-gaap', {}), bugun); O[t]['cik'] = c
            es = (kayit.get(t) or (vyok.get(t) or {}).get('kayit') or {}).get('son')
            if es and O[t].get('son') and (D(es) - D(O[t]['son'])).days > 7: O[t] = dict(neden=GERI, olculemedi=True)   # bildirim geri alınmaz: yanıt kısmi
        except Exception as ex: O[t] = dict(neden=f'hesap hatası ({type(ex).__name__})', olculemedi=True)
    kesinti = bool(O) and all(o.get('olculemedi') for o in O.values())   # süre elemesi O'yu değiştirmeden önce
    yazilacak = bool(yazilir and evren and O and not kesinti)
    gir = [t for t, o in O.items() if o.get('grup') in ('yeni', 'guclu', 'baz')]
    liq = _likidite(gir)
    liste, cikan, olculemedi, korunan, dolan = [], [], [], [], []
    for t in gir:
        o = O[t]; r = R.get(t) or {}; fd = r.get('fd') or {}
        vy = vyok.pop(t, None)
        if vy and vy.get('ilk'): ilk[t] = vy['ilk']
        if t not in eski and not vy: ilk.setdefault(t, str(bugun))   # eskiden listede olup ilk tarihi bilinmeyene tarih uydurulmaz
        donus = str(bugun) if vy else (kayit.get(t) or {}).get('veri_donus')
        rozet = o['grup'] == 'guclu' and (o.get('fcfm') or -1) > 0 and o.get('seyrelme') is not None and o['seyrelme'] <= 5
        ac = (o.get('accn') or '').replace('-', '')
        liste.append(dict(t=t, ad=(F.get(t) or {}).get('ad') or t, grup=o['grup'], rozet=bool(rozet), durum='devam' if t in eski or vy else 'yeni', veri_donus=donus,
                          ilk=ilk.get(t), son=o['son'], bildirim=o['bildirim'], kaynak=f"https://www.sec.gov/Archives/edgar/data/{o['cik']}/{ac}/" if ac else None,
                          egri=o['egri'], g0=o['g0'], g1=o['g1'], ivme=o['ivme'], on_ceyrek=o.get('on_ceyrek'), fcfm=o.get('fcfm'), seyrelme=o.get('seyrelme'),
                          ps=None if fd.get('ps') is None or not np.isfinite(fd['ps']) else round(float(fd['ps']), 1),
                          mcap=None if fd.get('mcap') is None or not np.isfinite(fd['mcap']) else round(float(fd['mcap']) / 1e9, 2),
                          likidite=liq.get(t), close=r.get('price'), uyari=o.get('uyari', []), uyari_en=[_en(u) for u in o.get('uyari', [])]))
        olc.pop(t, None); kayit[t] = dict(liste[-1], tarih=str(bugun))
    for t in sorted(t for t, o in O.items() if o.get('olculemedi')):
        vy = vyok.get(t) or {}; bas = olc.get(t) or vy.get('baslangic') or str(bugun)
        kay = dict(t=t, neden=O[t]['neden'], neden_en=_en(O[t]['neden']), listede=t in eski, ilk=ilk.get(t) or vy.get('ilk'), baslangic=bas, cikti=vy.get('cikti'),
                   son_gecerli=kayit.get(t) if t in eski else vy.get('kayit'))
        if t in eski:
            if yazilacak and (bugun - D(bas)).days > OLC_GUN:
                O[t] = dict(neden=f'{OLC_GUN} günden uzun süredir ölçülemiyor', veri_yok=True)   # aşağıda çıkar
                vyok[t] = dict(ilk=ilk.get(t), cikti=str(bugun), baslangic=bas, kayit=kayit.get(t)); dolan.append(kay); continue
            olc[t] = bas; korunan.append(t)
        olculemedi.append(kay)
    olculen = {t for t, o in O.items() if not o.get('olculemedi') and not o.get('veri_yok')}
    for t in sorted((eski | (set(vyok) & olculen)) - set(gir) - set(korunan)):
        o = O.get(t) or {}
        if o.get('neden'): nd = o['neden']
        elif o.get('g0') is not None and o['g0'] < 20: nd = f"son çeyrek büyümesi %{o['g0']:.0f} (eşik %20)"
        elif o.get('ivme') is not None and o['ivme'] < 5: nd = f"ivme {o['ivme']:+.0f} puan (eşik +5)"
        elif o.get('g1') is not None and o['g1'] < 0: nd = f"önceki çeyrek büyümesi eksi (%{o['g1']:.0f})"
        else: nd = 'eşiklerin dışına çıktı'
        cikan.append(dict(t=t, tip='veri_yok' if o.get('veri_yok') else 'esik', ilk=ilk.get(t) or (vyok.get(t) or {}).get('ilk'), neden=nd, neden_en=_en(nd), son=o.get('son'), g0=o.get('g0'), ivme=o.get('ivme')))
        ilk.pop(t, None); olc.pop(t, None); kayit.pop(t, None)
        if not o.get('veri_yok'): vyok.pop(t, None)   # ölçülerek çıktı: geri gelirse yeni sayılır
    sira = {'guclu': 0, 'yeni': 1, 'baz': 2}
    liste.sort(key=lambda x: (sira[x['grup']], not x['rozet'], -(x['ivme'] or 0)))
    yazildi = yazilacak and _durum_yaz(dict(tarih=str(bugun), liste=sorted(gir + korunan), ilk=ilk, olc=olc, kayit=kayit, veri_yok=vyok))
    cikan_gecici = []
    if not yazildi:   # kaydedilmeyen olay ertesi taramada yinelenir ya da tarihi kayar: kesin sayılmaz
        cikan_gecici, cikan = [x for x in cikan if x['tip'] == 'esik'], []
        olculemedi = sorted(olculemedi + dolan, key=lambda x: x['t'])   # yazma hatasında süre elemesi geri alınır
        for x in liste:
            if x['t'] not in ilk0: x.update(durum='gecici', ilk=None)
            if x['veri_donus'] == str(bugun): x['veri_donus'] = donus0.get(x['t'])
    if not yazilacak: print('radar durumu yazılmadı: ' + ('hiçbir hisse ölçülemedi' if kesinti else 'evren boş' if not evren else 'ölçülecek hisse yok' if not O else 'dosya okunamıyor'))
    print(f'büyüme radarı: evren {len(evren)}, ön eleme {len(aday)}, listede {len(liste)} (yeni {sum(x["durum"]=="yeni" for x in liste)}), çıkan {len(cikan)} (veri yok {sum(x["tip"]=="veri_yok" for x in cikan)}), ölçülemeyen {len(olculemedi)}{"" if yazildi else ", geçici"}')
    return dict(tarih=str(bugun), evren=len(evren), liste=liste, cikan=cikan, olculemedi=olculemedi, kesinti=kesinti, gecici=not yazildi, cikan_gecici=cikan_gecici, gruplar={k: dict(tr=a, en=b) for k, (a, b) in GRUP_AD.items()}, sinama=SINAMA,
                kapsam=dict(tr=f'Kapsam: uygulamanın ABD temel veri evreni ({len(evren)} hisse, SEC 10-Q/10-K bildirimi olanlar; yabancı/IFRS şirketler ve yazılım şirketleri dışarıda). Değerler ilk bildirilen rakamlardır.',
                            en=f'Coverage: the app\'s US fundamentals universe ({len(evren)} stocks with SEC 10-Q/10-K filings; foreign/IFRS filers and software companies excluded). Values are as first reported.'))
