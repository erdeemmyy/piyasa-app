"""#31 "Geleceğin Şirketleri Radarı v1" sınaması, sürüm 9 (27 Ara; sürüm 8 = 72a5d218)
Sürüm 9: 31 Mart açık pozisyon sınırı düzeltildi (f4_ayir: giriş kapanışı j ≤ 31 Mart → açık); blok oranı
ham değerle eşiğe vurulur (yuvarlama yalnız gösterimde); 31 Mart sepetinin günlük serisi + kıyası ayrı dosyada.

Sürüm 8 (sürüm 7 = da85d882)
Sürüm 8: Form 4 sonrası yeni sinyal / gerçekleşen giriş ayrı; 31 Mart sepetinin getirisi ayrı; 45 günlük blok
takvim duyarlılığı (başlangıç 0-44 gün kaydırma).

Sürüm 7 (sürüm 6 = 421a57a8)
Sürüm 7: ortak kapsamda kıyas = girişleri pencereyle kısıtlı evren (blok ve aynı dönem sütunları); bilinmeyen payı
pencereyle sınırlı; Form 4 sonrası açık pozisyon takibi; günlük kıyas serileri dosyalarda.

Sürüm 6 (sürüm 5 = 7b7056eb)
Sürüm 6: üç değerli mantık (bilinmeyen ≠ yanlış; VE/VEYA bilinmeyeni yayar); her kuralın kapsam başlangıç/sonu;
ortak kapsam (RPO başlangıcı..Form 4 sonu) tablosu sonuc_v9_ortak_kapsam.csv; eksik veri dönemi kesim_v9.json'da.

Sürüm 5 (sürüm 4 = b96e0dd9)
Sürüm 5: portföy getirisi ortak dönemde (2011-02-01..son, nakit=0); ilk işlemden itibaren getiri ayrı sütun
(tarih, seans); evren aynı dönemde kıyas.

Sürüm 4 (sürüm 3 = 77aa6b6d)
Sürüm 4: devir işlem öncesi kaymış ağırlıktan (günlük eşit ağırlığa dönüş modeli); blok45 sabit ortak takvim,
yalnız tam bloklar; günlük net seri + kıyas dosyası (gunluk_v9.csv.gz).

Sürüm 3 (sürüm 2 = a5c391ef)
Sürüm 3: kimliği eksik Form 4 hariç, ortak bildirimde tüm kişiler; portföyde nakit günü ve çıkış maliyeti,
başlangıç sermayesi zirvede; 45 günlük blok testi (evren portföyüne karşı). İçeriden alım VEKİLdir:
yönetici rolü ve açık piyasa/özel yerleştirme ayrımı doğrulanmadı.

Sürüm 2 (27 Ara 2026, ChatGPT denetimi sonrası).

Değişiklikler (sürüm 1 = 11c3a11c):
- Maliyet TOPLAM %0,2 (giriş+çıkış birlikte; olay getirisinde (1+r)*(1-0,002)-1, portföyde yön başına %0,1).
- İçeriden alım: Form 4 sayısı yerine AYRI KİŞİ (RPTOWNERCIK) sayısı; kişi başına 90 günde alım tutarı > satış tutarı = net alıcı.
- RPO stok artışı "vekil deney" (net yeni sipariş değildir).
- Hem olay ortalaması hem aylık kohort ortalaması (t bunun üstünde) raporlanır.

Girdi (.cache/): panel_birlesik.csv.gz, px_daily.pkl, rpo_pit.pkl; form4_owner.csv.gz yoksa SEC'ten indirilir.
Çıktı: sonuc_v9.csv (özet), olaylar_v9.csv.gz (anonim olay bazlı akran farkları; kişi adı yok).
Çalıştır: python radar_v1_sinama.py <cache_klasoru> <cikti_klasoru> <cik_all.json>
"""
import io, json, os, pickle, sys, time, zipfile
import numpy as np, pandas as pd, requests

C = sys.argv[1] if len(sys.argv) > 1 else '.cache/'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
CIK = sys.argv[3] if len(sys.argv) > 3 else 'engine/cik_all.json'
UA = {'User-Agent': 'Mozilla/5.0 research-bot admin@example.com'}
MALIYET = 0.002          # toplam (gidiş-dönüş)
BOL = '2017-01-01'       # A/B bölme


def form4_indir(U):
    fn = C + 'form4_owner2.csv.gz'   # sürüm 3: ortak bildirimde TÜM kişiler
    if os.path.exists(fn):
        return pd.read_csv(fn, dtype=str)
    ca = json.load(open(CIK))
    cik2t = {int(v['cik_str']): v['ticker'] for v in ca.values() if v['ticker'] in U}
    out = []
    for y in range(2010, 2027):
        for q in range(1, 5):
            u = f'https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip'
            r = None
            for k in range(4):
                r = requests.get(u, headers=UA, timeout=180)
                if r.status_code in (200, 404):
                    break
                time.sleep(3 + 3 * k)
            if r.status_code != 200:
                continue
            z = zipfile.ZipFile(io.BytesIO(r.content))
            S = pd.read_csv(z.open('SUBMISSION.tsv'), sep='\t', dtype=str,
                            usecols=['ACCESSION_NUMBER', 'FILING_DATE', 'ISSUERCIK', 'DOCUMENT_TYPE'])
            S = S[S.DOCUMENT_TYPE.isin(['4', '4/A'])]
            S['cik'] = pd.to_numeric(S.ISSUERCIK, errors='coerce')
            S = S[S.cik.isin(cik2t)]
            O = pd.read_csv(z.open('REPORTINGOWNER.tsv'), sep='\t', dtype=str, usecols=['ACCESSION_NUMBER', 'RPTOWNERCIK'])
            N = pd.read_csv(z.open('NONDERIV_TRANS.tsv'), sep='\t', dtype=str,
                            usecols=['ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES', 'TRANS_PRICEPERSHARE'])
            N = N[N.TRANS_CODE.isin(['P', 'S'])].merge(S, on='ACCESSION_NUMBER').merge(O, on='ACCESSION_NUMBER', how='left')
            N['t'] = N.cik.map(cik2t)
            out.append(N[['t', 'FILING_DATE', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES', 'TRANS_PRICEPERSHARE',
                          'ACCESSION_NUMBER', 'RPTOWNERCIK']])
            print(y, q, len(N), flush=True)
            time.sleep(0.5)
    F = pd.concat(out)
    F.to_csv(fn, index=False)
    return F


def nw(s, lag):
    s = pd.Series(s).dropna().values
    n = len(s)
    if n < 10:
        return np.nan, np.nan, n
    m = s.mean(); e = s - m; v = e @ e / n
    for k in range(1, min(lag, n - 1) + 1):
        v += 2 * (1 - k / (lag + 1)) * (e[k:] @ e[:-k]) / n
    return m, m / np.sqrt(v / n), n


def portfoy(E, rd, idx, maliyet, bas, h=504):
    """Her olay ertesi seanstan h seans tutulur; portföy HER GÜN eşit ağırlığa yeniden dengelenir (sürüm 4 seçimi).
    Devir, İŞLEM ÖNCESİ (fiyatla kaymış) ağırlıktan hesaplanır: kayan_t = w_(t-1)·(1+r_(t-1)) / toplam,
    devir_t = Σ|w_t − kayan_t|; maliyet = devir × maliyet/2 (giriş+çıkış = maliyet). Nakit günleri seride kalır.
    Düşüş başlangıç sermayesi (1,0) dahil zirveye göre. Dönüş: YBG %, en büyük düşüş %, günlük seri."""
    pxi = rd.index
    w = pd.DataFrame(0.0, index=pxi, columns=rd.columns)
    for t, d in zip(E.t, E.tarih):
        j = idx[d]; w.iloc[j + 1:j + 1 + h, w.columns.get_loc(t)] += 1
    n = w.sum(axis=1)
    wn = w.div(n.replace(0, np.nan), axis=0).fillna(0)
    brut = (rd * wn).sum(axis=1)
    kay = wn.shift(1).fillna(0) * (1 + rd.shift(1).fillna(0))
    ks = kay.sum(axis=1)
    kay = kay.div(ks.replace(0, np.nan), axis=0).fillna(0)
    devir = (wn - kay).abs().sum(axis=1)
    r = brut - maliyet / 2 * devir
    aktif = n > 0
    ilk_gun = max(aktif.idxmax(), bas) if aktif.any() else pxi[0]
    r = r[r.index >= ilk_gun]
    v = pd.concat([pd.Series([1.0]), (1 + r).cumprod().reset_index(drop=True)])
    y = len(r) / 252
    return (round((v.iat[-1] ** (1 / y) - 1) * 100, 2), round((v / v.cummax() - 1).min() * 100, 2), r)


def ybg_dd(r):
    """Günlük seriden yıllık getiri % ve başlangıç sermayesi dahil en büyük düşüş %."""
    v = pd.concat([pd.Series([1.0]), (1 + r).cumprod().reset_index(drop=True)])
    y = len(r) / 252
    return round((v.iat[-1] ** (1 / y) - 1) * 100, 2), round((v / v.cummax() - 1).min() * 100, 2)


def blok45(r, ref, bas, son):
    """Sabit ortak takvim: bas'tan başlayan örtüşmeyen 45 takvim günlük bloklar; yalnız TAM bloklar
    (bloğun son günü ≤ son). Kural nakitteyse getirisi 0. Kuralın blok getirisi evrenden büyükse 'geçti'. Pay %."""
    a = r.reindex(ref.index).fillna(0); b = ref
    a, b = a[(a.index >= bas) & (a.index <= son)], b[(b.index >= bas) & (b.index <= son)]
    k = (a.index - bas).days // 45
    tam = int(((son - bas).days + 1) // 45)
    ga = (1 + a).groupby(k).prod(); gb = (1 + b).groupby(k).prod()
    ga, gb = ga[ga.index < tam], gb[gb.index < tam]
    return ((ga - gb) > 0).mean() * 100, len(ga)      # sürüm 9: HAM oran; yuvarlama yalnız gösterimde


def f4_ayir(jj, j0, h=504):
    """Sürüm 9. jj = giriş kapanışı seansı (idx[sinyal günü] = sinyalden sonraki seans); ilk getiri günü jj+1,
    son getiri günü jj+h. j0 = Form 4 sonrası ilk seans (j0-1 = 31 Mart kapanışı).
    açık: 31 Mart kapanışında elde ve j0 günü hâlâ tutuluyor → jj ≤ j0-1 ve j0 ≤ jj+h.
    sonra giriş: giriş kapanışı j0 ya da sonrası → jj ≥ j0."""
    jj = np.asarray(jj)
    return (jj <= j0 - 1) & (j0 <= jj + h), jj >= j0


def main():
    X = pd.read_csv(C + 'panel_birlesik.csv.gz'); X['tarih'] = pd.to_datetime(X.tarih)
    px = pd.read_pickle(C + 'px_daily.pkl'); pxi = px.index
    F = form4_indir(set(X.t))
    F['fd'] = pd.to_datetime(F.FILING_DATE, format='%d-%b-%Y', errors='coerce')
    F['val'] = (pd.to_numeric(F.TRANS_SHARES, errors='coerce') *
                pd.to_numeric(F.TRANS_PRICEPERSHARE, errors='coerce')).clip(upper=5e9).fillna(0)
    F = F.dropna(subset=['fd']).drop_duplicates(['ACCESSION_NUMBER', 'TRANS_DATE', 'TRANS_CODE', 'TRANS_SHARES',
                                                  'TRANS_PRICEPERSHARE', 't', 'RPTOWNERCIK'])
    KIMLIK_EKSIK = int(F.RPTOWNERCIK.isna().sum())
    F = F.dropna(subset=['RPTOWNERCIK'])          # sürüm 3: kimliği eksik bildirim kişi sayılmaz
    F['kisi'] = F.RPTOWNERCIK
    F4_SON = F.fd.max()
    dates = sorted(X.tarih.unique())

    # kişi bazlı net alıcı sayısı (90 gün, bildirim tarihine göre)
    F['isaretli'] = np.where(F.TRANS_CODE == 'P', F.val, -F.val)
    rows = []
    for t, d in F.groupby('t'):
        d = d.sort_values('fd'); fd = d.fd.values; kisi = d.kisi.values; sv = d.isaretli.values; kod = d.TRANS_CODE.values
        for dt in dates:
            d64 = np.datetime64(dt)
            a, b = np.searchsorted(fd, d64 - np.timedelta64(90, 'D'), 'right'), np.searchsorted(fd, d64, 'right')
            if b == a:
                rows.append((t, dt, 0, 0)); continue
            w = pd.DataFrame({'k': kisi[a:b], 'v': sv[a:b], 'p': kod[a:b] == 'P'})
            g = w.groupby('k').agg(v=('v', 'sum'), p=('p', 'any'))
            net = int(((g.v > 0) & g.p).sum())
            rows.append((t, dt, net, int(len(set(w.k[w.p])))))
    I = pd.DataFrame(rows, columns=['t', 'tarih', 'net_alici', 'alici'])
    Z = X.merge(I, on=['t', 'tarih'], how='left').fillna({'net_alici': 0, 'alici': 0})
    Z = Z[Z.tarih >= '2011-01-31'].copy()
    son = Z.tarih > F4_SON
    Z['ic2'] = (Z.net_alici >= 2).astype(float); Z.loc[son, 'ic2'] = np.nan
    Z['ic1'] = (Z.net_alici >= 1).astype(float); Z.loc[son, 'ic1'] = np.nan
    Z['akim'] = ((Z.akis_k >= 1.3) & (Z.upv >= 0.55)).astype(float)
    Z.loc[Z.akis_k.isna() | Z.upv.isna(), 'akim'] = np.nan
    Z = Z.sort_values(['t', 'tarih'])
    Z['ret12'] = Z.groupby('t').px.transform(lambda s: s / s.shift(12) - 1)
    Z['evs_med'] = Z.groupby(['tarih', 'sektor']).evs.transform('median')
    eksik = Z[['seyrelme', 'fcfm', 'evs']].isna().any(axis=1)
    Z['risk'] = ((Z.seyrelme > 5) | (Z.fcfm <= 0) | (Z.ret12 > 0.60) | (Z.evs > 2 * Z.evs_med) | eksik).astype(int)

    # RPO vekil (stok artışı, yıllık), ilk bildirilen değer, bildirim ≤ ay sonu
    R = pickle.load(open(C + 'rpo_pit.pkl', 'rb'))
    g = np.full(len(Z), np.nan)
    for i, (t, d) in enumerate(zip(Z.t.values, Z.tarih.values)):
        r = R.get(t)
        if not r:
            continue
        ds = str(pd.Timestamp(d).date())
        kn = sorted((e, v) for e, (v, f) in r.items() if f <= ds)
        if not kn:
            continue
        e1, v1 = kn[-1]; e1d = pd.Timestamp(e1)
        prev = [(e, v) for e, v in kn if 330 <= (e1d - pd.Timestamp(e)).days <= 400]
        if prev and prev[-1][1] > 0 and (pd.Timestamp(d) - e1d).days <= 200:
            g[i] = v1 / prev[-1][1] - 1
    Z['rpo_g'] = g

    idx = {d: pxi.searchsorted(np.datetime64(d), 'right') for d in Z.tarih.unique()}
    for k, h in {'f24': 504, 'f36': 756}.items():
        Z[k] = [px[t].iat[idx[d] + h] / px[t].iat[idx[d]] - 1
                if (t in px.columns and idx[d] + h < len(pxi) and px[t].iat[idx[d]] > 0) else np.nan
                for t, d in zip(Z.t, Z.tarih)]
        Z[k + 'n'] = (1 + Z[k]) * (1 - MALIYET) - 1
        grp = Z.groupby(['tarih', 'sektor'])[k + 'n']
        Z[k + '_akm'] = Z[k + 'n'] - grp.transform('mean')     # ortalama akrana göre (t için)
        Z[k + '_akd'] = Z[k + 'n'] - grp.transform('median')   # medyan akrana göre (geçme / medyan fark)

    rd = px.pct_change().fillna(0)

    def ilk(sig):
        Zs = Z[sig == 1][['t', 'tarih']].sort_values(['t', 'tarih'])
        keep, last = [], {}
        for t, d in zip(Zs.t, Zs.tarih):
            if t not in last or (d - last[t]).days > 365:
                keep.append((t, d)); last[t] = d
        return pd.DataFrame(keep, columns=['t', 'tarih']).merge(Z, on=['t', 'tarih'])

    bas = pd.Timestamp('2011-02-01')
    EVREN = portfoy(ilk(pd.Series(1, index=Z.index)), rd, idx, MALIYET, bas)[2]
    son = EVREN.index.max()
    GUNLUK = {}
    SEPET = {}

    EV = EVREN[EVREN.index >= bas]

    def port(E, ad, bas_p=bas, kiyas=None):
        """(a) ortak dönem (bas_p..son, nakit=0), (b) ilk işlemden itibaren, (c) kıyas aynı dönemde.
        kiyas: evren portföyünün günlük serisi; ortak kapsamda girişleri pencereyle kısıtlı evren (sürüm 7)."""
        KY = EVREN if kiyas is None else kiyas
        _, _, r = portfoy(E, rd, idx, MALIYET, bas_p)
        GUNLUK[ad] = r
        EVp = EV[EV.index >= bas_p]
        rc = r.reindex(EVp.index).fillna(0)
        a_ybg, a_dd = ybg_dd(rc)
        ilk = r.index.min()
        rb = r[r.index <= son]
        b_ybg, b_dd = ybg_dd(rb)
        KYb = KY.reindex(EVp.index).fillna(0)
        c_ybg, c_dd = ybg_dd(KYb[KYb.index >= ilk])
        oran, nb = blok45(r, KYb, bas_p, son)
        # takvim duyarlılığı: blok başlangıcı 0-44 gün kaydırılır
        kay = [blok45(r, KYb, bas_p + pd.Timedelta(days=g), son)[0] for g in range(45)]
        return {'ortak_ybg': a_ybg, 'ortak_dd': a_dd, 'ortak_seans': len(rc),
                'ilk_islem': str(ilk.date()), 'ilkten_seans': len(rb), 'ilkten_ybg': b_ybg, 'ilkten_dd': b_dd,
                'evren_ayni_donem_ybg': c_ybg, 'evren_ayni_donem_dd': c_dd,
                'blok45_evreni_gecen': round(oran, 1), 'blok45_tam_blok': nb,
                'blok45_kaydirma_70_ustu': int(sum(x >= 70 for x in kay)), 'blok45_kaydirma_min': round(min(kay), 1),
                'blok45_kaydirma_max': round(max(kay), 1)}

    def degerlendir(ad, sig, bas_p=bas, kiyas=None, payda=None):
        """sig: 1 = işaret, 0 = işaret yok, NaN = BİLİNMİYOR (olay üretmez, 'yok' da sayılmaz)."""
        bilinen = Z.tarih[sig.notna()]
        E = ilk(sig); o = {'kural': ad, 'olay': len(E),
                           'kapsam_bas': str(bilinen.min().date()) if len(bilinen) else '',
                           'kapsam_son': str(bilinen.max().date()) if len(bilinen) else '',
                           'bilinmeyen_satir_payi': round(sig[payda if payda is not None else slice(None)].isna().mean() * 100, 1)}
        for k, lag in [('f24', 24), ('f36', 36)]:
            e = E.dropna(subset=[k + '_akm'])
            coh = e.groupby('tarih')[k + '_akm'].mean(); m, tv, nm = nw(coh, lag)
            # olay ağırlıklı: aylık toplam / ortalama olay sayısı (ortalaması = olay ortalaması), NW t
            sm = e.groupby('tarih')[k + '_akm'].agg(['sum', 'size'])
            _, tw, _ = nw(sm['sum'] / sm['size'].mean(), lag)
            o[k + '_olay'] = len(e)
            o[k + '_net_ort'] = round(e[k + 'n'].mean() * 100, 1)
            o[k + '_fark_olay_ort'] = round(e[k + '_akm'].mean() * 100, 1)
            o[k + '_fark_kohort_ort'] = round(m * 100, 1)
            o[k + '_t_kohort'] = round(tv, 2)
            o[k + '_t_olay_agirlikli'] = round(tw, 2)
            o[k + '_kohort_ay'] = nm
            o[k + '_medyan_fark'] = round(e[k + '_akd'].median() * 100, 1)
            o[k + '_gecme'] = round((e[k + '_akd'] > 0).mean() * 100, 0)
            o[k + '_A_olay_ort'] = round(e[e.tarih < BOL][k + '_akm'].mean() * 100, 1)
            o[k + '_B_olay_ort'] = round(e[e.tarih >= BOL][k + '_akm'].mean() * 100, 1)
        o.update(port(E, ad, bas_p, kiyas))
        # Form 4 sonrası (eksik veri dönemi) açık pozisyon takibi
        # j0 = Form 4 sonrası ilk seans. Pozisyon j+1..j+504 seanslarında tutulur (j = sinyal günü).
        j0 = pxi.searchsorted(np.datetime64(F4_SON), 'right')
        jj = np.array([idx[d] for d in E.tarih])
        m_acik, m_sonra = f4_ayir(jj, j0) if len(E) else (np.zeros(0, bool), np.zeros(0, bool))
        acik = E[m_acik] if len(E) else E
        rr = GUNLUK[ad]; rr = rr[rr.index >= pxi[j0]]
        o['f4_sonu_31mart_acik_poz'] = len(acik)
        o['f4_sonu_yeni_sinyal'] = int((E.tarih > F4_SON).sum())
        o['f4_sonu_gerceklesen_giris'] = int(m_sonra.sum())
        o['f4_sonu_tum_portfoy_getiri'] = round(((1 + rr).prod() - 1) * 100, 2) if len(rr) else np.nan
        if len(acik):
            ra = portfoy(acik, rd, idx, MALIYET, bas)[2]; ra = ra[ra.index >= pxi[j0]]
            o['f4_sonu_31mart_sepet_getiri'] = round(((1 + ra).prod() - 1) * 100, 2)
            SEPET[ad] = ra
        else:
            o['f4_sonu_31mart_sepet_getiri'] = np.nan
            SEPET[ad] = pd.Series(dtype=float)
        E['kural'] = ad
        return o, E[['kural', 't', 'tarih', 'sektor', 'f24n', 'f24_akm', 'f24_akd', 'f36n', 'f36_akm', 'f36_akd']]

    # Üç değerli mantık (sürüm 6): bilinmeyen girdi → sonuç bilinmiyor (NaN), "yanlış" sayılmaz.
    def VE(*xs):
        d = pd.concat(xs, axis=1)
        return d.min(axis=1).where(d.notna().all(axis=1))

    def VEYA(*xs):
        d = pd.concat(xs, axis=1)
        return d.max(axis=1).where(d.notna().all(axis=1))

    ic1, ic2, akim, risk0 = Z.ic1, Z.ic2, Z.akim, (Z.risk == 0).astype(float)
    T20 = (Z.rpo_g >= 0.20).astype(float).where(Z.rpo_g.notna())
    S = {
        'evren (tüm hisseler, kıyas)': pd.Series(1.0, index=Z.index),
        'A1 VEKİL içeriden: ≥1 ayrı net alıcı (90g)': ic1,
        'A2 VEKİL içeriden: ≥2 ayrı net alıcı (90g)': ic2,
        'B para akışı (hacim 63/189 ≥1,3, yükselen gün payı ≥%55)': akim,
        'A2 ve B': VE(ic2, akim),
        'A2 veya B': VEYA(ic2, akim),
        'B, risk incelemesine düşenler hariç': VE(akim, risk0),
        'A2, risk hariç': VE(ic2, risk0),
        'VEKİL DENEY: RPO stok artışı yıllık ≥%20 (2018+, net yeni sipariş değil)': T20,
        'VEKİL DENEY: RPO ≥%20 ve (A2 veya B)': VE(T20, VEYA(ic2, akim)),
    }
    # (a) ortak kapsam: tüm girdilerin belgelenmiş kapsamının kesişimi (RPO başlangıcı .. Form 4 sonu)
    RPO_BAS = Z.tarih[Z.rpo_g.notna()].min()
    ORT_BAS, ORT_SON = RPO_BAS, min(F4_SON, Z.tarih[Z.akim.notna()].max())
    bas_ort = pxi[pxi.searchsorted(np.datetime64(ORT_BAS), 'right')]
    pencere = (Z.tarih >= ORT_BAS) & (Z.tarih <= ORT_SON)
    EVREN_O = portfoy(ilk(pd.Series(1.0, index=Z.index).where(pencere)), rd, idx, MALIYET, bas_ort)[2]
    res, ev, res_o, G1, G2, S1, S2 = [], [], [], {}, {}, {}, {}
    for k, v in S.items():
        o, E = degerlendir(k, v); res.append(o); G1[k] = GUNLUK[k]; S1[k] = SEPET[k]
        if not k.startswith('evren'):
            ev.append(E)
        o2, _ = degerlendir(k, v.where(pencere), bas_ort, EVREN_O, pencere); res_o.append(o2); G2[k] = GUNLUK[k]; S2[k] = SEPET[k]
    T = pd.DataFrame(res)
    TO = pd.DataFrame(res_o)
    TO.to_csv(os.path.join(OUT, 'sonuc_v9_ortak_kapsam.csv'), index=False)
    G2['KIYAS: evren, girişler pencereyle kısıtlı'] = EVREN_O
    pd.DataFrame({k: v.reindex(EVREN.index).fillna(0) for k, v in G2.items()}).rename_axis('tarih').to_csv(
        os.path.join(OUT, 'gunluk_v9_ortak_kapsam.csv.gz'), float_format='%.7f')
    T.to_csv(os.path.join(OUT, 'sonuc_v9.csv'), index=False)
    pd.concat(ev).to_csv(os.path.join(OUT, 'olaylar_v9.csv.gz'), index=False, float_format='%.5f')
    # günlük net seriler (maliyet sonrası; nakit = 0) ve kıyas (evren) aynı takvimde
    G1['KIYAS: evren, tüm geçmiş'] = EVREN
    G = pd.DataFrame({k: v.reindex(EVREN.index).fillna(0) for k, v in G1.items()})
    G.index.name = 'tarih'
    G.to_csv(os.path.join(OUT, 'gunluk_v9.csv.gz'), float_format='%.7f')
    # sürüm 9: yalnız 31 Mart'ta açık sepetin günlük net serisi (Form 4 sonrası ilk seanstan); kıyas = evrenin 31 Mart sepeti
    for SS, fn in [(S1, 'gunluk_v9_31mart_sepet.csv.gz'), (S2, 'gunluk_v9_31mart_sepet_ortak_kapsam.csv.gz')]:
        ev_k = [k for k in SS if k.startswith('evren')][0]
        SS = dict(SS); SS['KIYAS: evren 31 Mart sepeti'] = SS.pop(ev_k)
        gi = EVREN.index[EVREN.index > F4_SON]
        pd.DataFrame({k: v.reindex(gi).fillna(0) for k, v in SS.items()}).rename_axis('tarih').to_csv(
            os.path.join(OUT, fn), float_format='%.7f')
    kesim = {'ortak_kapsam_giris': [str(ORT_BAS.date()), str(ORT_SON.date())], 'ortak_kapsam_portfoy_bas': str(bas_ort.date()),
             'eksik_veri_donemi': f'{(F4_SON + pd.Timedelta(days=1)).date()}..{pxi.max().date()}: Form 4 yok → A kurallarında yeni giriş yok (bilinmiyor), açık pozisyonlar süresi dolunca kapanır',
             'form4_kimlik_eksik_satir_haric': KIMLIK_EKSIK, 'form4_son_bildirim': str(F4_SON.date()), 'panel_son_ay': str(X.tarih.max().date()),
             'fiyat_son_gun': str(pxi.max().date()),
             'rpo_son_bildirim': max((f for r in R.values() for (v, f) in r.values()), default=''),
             'f24_son_giris': str(pxi[len(pxi) - 505].date()), 'f36_son_giris': str(pxi[len(pxi) - 757].date())}
    json.dump(kesim, open(os.path.join(OUT, 'kesim_v9.json'), 'w'), ensure_ascii=False, indent=1)
    pd.set_option('display.width', 400)
    print(kesim)
    print(T.to_string()); print(TO.to_string())


if __name__ == '__main__':
    main()
