"""Sınama 54 (tespit denetimi, 25 Ara): fincan–kulp ve boğa bayrağı bizim kodda doğru bulunuyor mu?
erdem 25 Ara: "Bence yanlış tarama yapıyorsun fincan kulp boğa bayrağı iyi sonuç vermesi lazım". Genel Müdür: önce tespiti denetle.

ÖN KAYIT (sonuç görülmeden yazıldı)
Bizim kod: Teknik analiz kolunun son ts_formasyon.py'si (claude/project-thread-bqrvor 13e3ad3f, kopyası girdi/ts_formasyon_ta_13e3ad3f.py):
  ts_fincan (fincan–kulp / yuvarlak dip), bayrak (boğa bayrağı), flama (boğa flaması). Her 5 işlem gününde son 430 mumla çağrılır (ts_sinama yöntemi),
  olay = son 5 mumda kırılım; aynı ad 10 mum içinde tekrar sayılmaz.
Klasik tanım (kaynak): ChartSchool cup-with-handle ve flag/pennant, IBD/O'Neil (LuxAlgo özeti), Bulkowski flags (thepatternsite.com/flags.html).
  Fincan–kulp:
    - önceki yükseliş: sol kenarın son 130 mumdaki dibe göre en az %20 / %30 (IBD ~%30; 130 mum benim seçimim)
    - fincan süresi (sol kenar → kulp tepesi) 35-325 mum (IBD en az 7 hafta, en çok 65 hafta)
    - derinlik %12-33 (IBD normal piyasa) / %12-50 (ChartSchool: oynak piyasada yarıya kadar)
    - U biçimi: kaynakta sayı yok; fincan mumlarının en az %25'i alt yarıda (benim seçimim, V'yi eler)
    - sağ kenar: fiyat derinliğin %85'ini geri alır (kaynakta sayı yok, benim seçimim); sol kenarın %5'inden fazla üstüne çıkmaz
    - kulp 5-25 mum (ChartSchool 1-4 hafta ideal, IBD en az 1 hafta), kulp dibi fincanın üst yarısında (IBD), kulp derinliği ≤ %12 / ≤ %15 (IBD "%10-15'i aşmasın")
    - kırılım: kapanış kulp tepesinin üstünde (IBD alım noktası); hacimli = kırılım günü hacmi ≥ 1,4 × 50 günlük ortalama (IBD %40-50 üstü)
    - kulpta hacim kuruması (kulp ortalaması < 50 g ortalama) ayrıca raporlanır, tanım şartı değil
    → 2 × 2 × 2 = 8 biçim tanımı × (hacimsiz, hacimli) = 16
  Boğa bayrağı:
    - direk: son 20 mumdaki dipten bayrak tepesine en az %10 / %15, en az 3 mum (Bulkowski "dik, birkaç gün"; sayı benim seçimim)
    - bayrak 5-15 / 5-20 mum (Bulkowski < 3 hafta; ChartSchool 1-4 hafta ideal), kapanışların eğimi ≤ 0 (trende ters ya da yatay), bayrak tepesi direk tepesini aşmaz
    - geri çekilme direğin en çok %50'si (kaynakta sayı yok, benim seçimim)
    - kırılım: yatay (kapanış bayrak tepesinin üstünde) / eğik (kapanış direk tepesinden çıkan, bayrak tepelerini üstten saran çizginin üstünde)
    - hacimli = kırılım hacmi ≥ 1,3 × 50 g ortalama (canlı kural eşiği); bayrakta hacim düşüşü (bayrak ort. < direk ort.) ayrıca raporlanır
    → 2 × 2 × 2 = 8 × (hacimsiz, hacimli) = 16
Toplam denenen tanım: 32 klasik + 3 bizim (fincan, bayrak, flama) × 2 hacim = 38.
Ölçüler (olay ölçümü, portföy değil; portföy sınaması 3. adımda EA/YD ile):
  - yıl ve on yıl başına olay sayısı, hacimli payı, bizim ↔ klasik örtüşme (aynı hisse ±10 mum)
  - ileri getiri r10/r20/r60 (kırılım kapanışından) ve aynı gün evren ortalamasına fark x10/x20/x60 (puan)
  - örnekler: erdem'in TrendSpider hisseleri (APP NVDA MSFT SOFI MCD SHOP INTC) ve SPY son 520 mum, her türden 10 rastgele olay (tohum 7) → grafikler yerelde çizilir
Evren: sabit fiyat kopyası gunluk_1989.pkl (bugünkü izleme+tarama listesi; hayatta kalma yanlılığı var, fark ölçüsü kısmen dengeler).
Çıktı: sonuc_tespit_denetim.json, tespit_olay.csv.gz, tespit_ornek.csv.gz (örnek pencerelerin fiyatları)."""
import os, sys, json, time, importlib.util, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE); os.chdir(ENG)
from tarihsel_sinama import veri

_sp = importlib.util.spec_from_file_location('tsf_ta', os.path.join(HERE, 'girdi', 'ts_formasyon_ta_13e3ad3f.py'))
T = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(T)

ADIM = 5; PEN = 430; UFUK = (10, 20, 60); ORNEK = ['APP', 'NVDA', 'MSFT', 'SOFI', 'MCD', 'SHOP', 'INTC', 'SPY']
F_DERIN = (0.33, 0.50); F_KULP = (0.12, 0.15); F_ONCE = (0.20, 0.30); F_HACIM = 1.4
B_DIREK = (0.10, 0.15); B_UZUN = (15, 20); B_KIRILIM = ('yatay', 'egik'); B_HACIM = 1.3


def _vk(V, j):
    """Kırılım günü hacmi / önceki 50 günün ortalaması (veri yoksa nan)."""
    if j < 50: return float('nan')
    m = float(np.mean(V[j - 50:j]))
    return float(V[j] / m) if m > 0 else float('nan')


def fincan_klasik(H, L, C, V):
    """Her sol kenar (5 mumluk tepe) için tek aday kırılım. Ölçüler kaydedilir, eşikler varyantlarda uygulanır (yalnız en gevşek sınırlar burada)."""
    n = len(C); out = []
    for a in range(130, n - 41):
        Ah = H[a]
        if Ah < H[a - 5:a + 6].max(): continue                      # sol kenar 5 mumluk tepe
        e = min(n, a + 351)
        hh = H[a + 1:e]; ust = np.nonzero(hh > Ah * 1.05)[0]
        if len(ust): e = a + 1 + int(ust[0])                        # sol kenarın %5 üstü: yapı bozuldu
        if e - a < 41: continue
        rm = np.minimum.accumulate(L[a + 1:e]); der = Ah - rm
        ok = (H[a + 1:e] >= Ah - 0.15 * der) & (der / Ah >= 0.12)
        k = np.nonzero(ok)[0]
        if not len(k): continue
        R = a + 1 + int(k[0]); b = a + 1 + int(np.argmin(L[a + 1:R + 1])); lo = float(L[b])
        if b > a + 1 and H[a + 1:b].max() > Ah: continue           # solda daha yüksek kenar var: bu kenar değil
        rmax = np.maximum.accumulate(H[R:e])
        jj = R + 1 + np.nonzero(C[R + 1:e] > rmax[:-1])[0]          # kapanış o ana kadarki en yüksek tepenin üstünde
        j = None
        for q in jj:                                                 # kulp tepesinden < 5 mum sonra gelen yeni tepe = sağ kenarın devamı, kırılım değil
            h = R + int(np.argmax(H[R:q]))
            if q - h > 25: break                                     # kulp 25 mumu aştı: yapı bayatladı
            if q - h >= 5: j = int(q); break
        if j is None: continue
        piv = float(rmax[j - 1 - R]); kl = j - h
        cl = h - a
        if not (35 <= cl <= 325): continue
        dp = (Ah - lo) / Ah
        if not (0.12 <= dp <= 0.50): continue
        klo = float(L[h + 1:j].min())
        if klo < lo + 0.5 * (Ah - lo): continue                     # kulp üst yarıda
        m130 = float(L[max(0, a - 130):a].min())
        v50 = float(np.mean(V[j - 50:j])) if j >= 50 else float('nan')
        out.append(dict(j=j, bas=a, seviye=piv, derin=dp, kulp_der=(piv - klo) / piv, once=Ah / m130 - 1 if m130 > 0 else 0.0,
                        u_pay=float(np.mean(L[a:h + 1] <= lo + 0.5 * (Ah - lo))), fincan_mum=cl, kulp_mum=kl, vk=_vk(V, j),
                        kuruma=bool(v50 > 0 and float(np.mean(V[h + 1:j])) < v50)))
    return out


def bayrak_klasik(H, L, C, V):
    """Her yeni 20 mum tepesi (p) direk tepesi adayı; yatay ve eğik kırılım ayrı aranır (en çok 20 mum)."""
    n = len(C); out = []
    for p in range(60, n - 6):
        if H[p] < H[p - 20:p + 1].max(): continue
        s = p - 20 + int(np.argmin(L[p - 20:p + 1])); direk = H[p] - L[s]
        if p - s < 3 or not L[s] > 0 or direk / L[s] < 0.10: continue
        for tur in B_KIRILIM:
            mu = -np.inf; j = None
            for k in range(p + 1, min(n, p + 22)):
                if H[k] > H[p] and not (C[k] > H[p] and k - p - 1 >= 5): break     # bayrak tepesi direği aştı (kırılım değilse) → bayrak değil
                if k - p - 1 >= 5:
                    lv = H[p] if tur == 'yatay' else H[p] + mu * (k - p)
                    if C[k] > lv: j = k; break
                mu = max(mu, (H[k] - H[p]) / (k - p))
            if j is None: continue
            m = j - p - 1; fl = slice(p + 1, j)
            retr = (H[p] - float(L[fl].min())) / direk
            if retr > 0.5: continue
            egim = float(np.polyfit(np.arange(m), C[fl], 1)[0])
            if egim > 0: continue
            out.append(dict(j=j, bas=s, seviye=float(H[p] if tur == 'yatay' else H[p] + mu * (j - p)), kirilim=tur, direk=direk / L[s],
                            direk_mum=p - s, bayrak_mum=m, geri=retr, vk=_vk(V, j),
                            hacim_dus=bool(np.mean(V[fl]) < np.mean(V[s + 1:p + 1]))))
    return out


def bizim(d, A):
    """Bizim kod: ts_fincan, bayrak, flama; her 5 günde son 430 mum, son 5 mumda kırılım."""
    n = len(d); out = []; gor = {}
    for i in range(300, n, ADIM):
        a = max(0, i - PEN + 1); B = T.dilim(A, a, i + 1); w = i + 1 - a
        for ad, f in (('bizim_fincan', T.ts_fincan), ('bizim_bayrak', T.bayrak), ('bizim_flama', T.flama)):
            try: R = f(B)
            except Exception: R = []
            for r in R:
                if r.get('durum') != 'kırılım' or r['gun'] < w - ADIM: continue
                j = a + int(r['gun'])
                if any(abs(j - q) <= 10 for q in gor.get(ad, [])): continue
                gor.setdefault(ad, []).append(j)
                out.append(dict(kaynak=ad, j=j, bas=a + int(r.get('bas', r['gun'])), seviye=float(r['seviye']), alt=r['ad'], vk=_vk(A['V'], j)))
    return out


def hisse(args):
    t, d = args
    try:
        d = d[d.index >= '1989-01-01']
        if len(d) < 400: return t, [], None
        A = T.diziler(d); H, L, C, V = A['H'], A['L'], A['C'], A['V']; idx = d.index
        E = []
        for r in fincan_klasik(H, L, C, V): E.append(dict(kaynak='klasik_fincan', **r))
        for r in bayrak_klasik(H, L, C, V): E.append(dict(kaynak='klasik_bayrak', **r))
        E += bizim(d, A)
        n = len(C)
        for r in E:
            j = r['j']; r['t'] = t; r['tarih'] = str(idx[j].date()); r['bas_tarih'] = str(idx[r['bas']].date()); r['yil'] = idx[j].year
            for h in UFUK: r[f'r{h}'] = (C[j + h] / C[j] - 1) * 100 if j + h < n else np.nan
        cs = pd.Series(C, index=idx)
        fr = {h: (cs.shift(-h) / cs - 1) * 100 for h in UFUK}
        return t, E, fr
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex); return t, [], None


def varyant_fincan(E):
    """8 biçim × 2 hacim; aynı kırılım gününe birden çok sol kenar → en geniş fincan."""
    Y = []
    f = E[E.kaynak == 'klasik_fincan']
    for dmax in F_DERIN:
        for kmax in F_KULP:
            for omin in F_ONCE:
                x = f[(f.derin <= dmax) & (f.kulp_der <= kmax) & (f.once >= omin) & (f.u_pay >= 0.25)]
                x = x.sort_values('fincan_mum', ascending=False).drop_duplicates(['t', 'j'])
                ad = f'klasik_fincan d{int(dmax*100)} k{int(kmax*100)} o{int(omin*100)}'
                Y.append((ad, x)); Y.append((ad + ' hacimli', x[x.vk >= F_HACIM]))
    return Y


def varyant_bayrak(E):
    Y = []
    b = E[E.kaynak == 'klasik_bayrak']
    for dmin in B_DIREK:
        for um in B_UZUN:
            for kr in B_KIRILIM:
                x = b[(b.direk >= dmin) & (b.bayrak_mum <= um) & (b.kirilim == kr)].sort_values('direk', ascending=False).drop_duplicates(['t', 'j'])
                ad = f'klasik_bayrak p{int(dmin*100)} u{um} {kr}'
                Y.append((ad, x)); Y.append((ad + ' hacimli', x[x.vk >= B_HACIM]))
    return Y


def seyrelt(x, k=10):
    """Aynı hissede 10 mum içinde tekrar eden olayları at (ilk kalır)."""
    keep = []; son = {}
    for i, r in x.sort_values(['t', 'j']).iterrows():
        if r.t in son and r.j - son[r.t] <= k: continue
        son[r.t] = r.j; keep.append(i)
    return x.loc[keep]


def ozet(x):
    o = dict(n=int(len(x)))
    if not len(x): return o
    for a, b_ in (('1990', 1999), ('2000', 2009), ('2010', 2019), ('2020', 2026)):
        o['n_' + a] = int(((x.yil >= int(a)) & (x.yil <= b_)).sum())
    o['hacimli_pay'] = round(float((x.vk >= 1.3).mean()), 3)
    for h in UFUK:
        r = x[f'r{h}'].dropna(); fx = x[f'x{h}'].dropna()
        if len(fx) >= 10:
            o[f'r{h}'] = round(float(r.mean()), 2); o[f'x{h}'] = round(float(fx.mean()), 2)
            o[f'x{h}_se'] = round(float(fx.std() / np.sqrt(len(fx))), 2); o[f'kazan{h}'] = round(float((r > 0).mean()), 3)
    for a, b_ in (('2000', 2009), ('2010', 2019), ('2020', 2026)):
        z = x[(x.yil >= int(a)) & (x.yil <= b_)]['x20'].dropna()
        if len(z) >= 10: o['x20_' + a] = round(float(z.mean()), 2)
    return o


def ortus(a, b, k=10):
    """a olaylarının yüzde kaçında aynı hissede ±k mum içinde b olayı var."""
    if not len(a) or not len(b): return None
    g = {t: np.sort(v.to_numpy()) for t, v in b.groupby('t').j}
    say = 0
    for t, j in zip(a.t, a.j):
        v = g.get(t)
        if v is not None and len(v):
            q = np.searchsorted(v, j)
            if (q < len(v) and v[q] - j <= k) or (q > 0 and j - v[q - 1] <= k): say += 1
    return round(say / len(a), 3)


def main():
    t0 = time.time(); D = veri()
    eks = [t for t in ORNEK if t not in D]
    if eks:
        try:
            import yfinance as yf
            x = yf.download(eks, start='1989-01-01', interval='1d', auto_adjust=True, group_by='ticker', progress=False, threads=True)
            for t in eks:
                try:
                    d = x[t][['Open', 'High', 'Low', 'Close', 'Volume']].dropna(subset=['Close'])
                    if len(d) > 300: D[t] = d
                except Exception as ex: print('örnek indirilemedi', t, type(ex).__name__)
        except Exception as ex: print('örnek indirme hatası', type(ex).__name__, ex)
    print('evren', len(D), 'eksik örnek', [t for t in ORNEK if t not in D])
    E = []; FR = {h: {} for h in UFUK}
    with cf.ProcessPoolExecutor(max_workers=os.cpu_count() or 2) as ex:
        for t, e, fr in ex.map(hisse, list(D.items()), chunksize=4):
            E += e
            if fr is not None and t != 'SPY':
                for h in UFUK: FR[h][t] = fr[h]
    print('hisseler bitti', round(time.time() - t0), 'sn')
    E = pd.DataFrame(E)
    for h in UFUK:
        um = pd.DataFrame(FR[h]).mean(axis=1)
        E[f'x{h}'] = E[f'r{h}'] - E['tarih'].map({str(k.date()): v for k, v in um.items()})
    kat = {}
    for ad in ('bizim_fincan', 'bizim_bayrak', 'bizim_flama'):
        x = E[E.kaynak == ad]; kat[ad] = x; kat[ad + ' hacimli'] = x[x.vk >= B_HACIM]
    for ad, x in varyant_fincan(E) + varyant_bayrak(E): kat[ad] = seyrelt(x)
    S = dict(tanim_sayisi=len(kat), sure_sn=round(time.time() - t0), evren=len(D), olcu={k: ozet(v) for k, v in kat.items()})
    kf = kat['klasik_fincan d50 k15 o20']; kb = kat['klasik_bayrak p10 u20 egik']
    S['ortus'] = {'bizim_fincan→klasik_gevsek': ortus(kat['bizim_fincan'], kf), 'klasik_gevsek→bizim_fincan': ortus(kf, kat['bizim_fincan']),
                  'bizim_bayrak→klasik_gevsek': ortus(kat['bizim_bayrak'], kb), 'klasik_gevsek→bizim_bayrak': ortus(kb, kat['bizim_bayrak']),
                  'bizim_flama→klasik_gevsek': ortus(kat['bizim_flama'], kb)}
    S['kuruma_pay_gevsek'] = round(float(kf.kuruma.mean()), 3) if len(kf) else None
    S['bayrak_hacim_dus_pay'] = round(float(kb.hacim_dus.mean()), 3) if len(kb) else None
    S['bizim_fincan_alt'] = kat['bizim_fincan'].alt.value_counts().to_dict() if len(kat['bizim_fincan']) else {}
    # örnekler: TrendSpider hisselerinde son 520 mum olayları + her türden 10 rastgele olay
    orn = {}
    for t in ORNEK:
        if t not in D: continue
        son = str(D[t].index[-520].date()) if len(D[t]) > 520 else str(D[t].index[0].date())
        z = E[(E.t == t) & (E.tarih >= son)]
        orn[t] = {k: sorted(z[z.kaynak == k].tarih.tolist()) for k in ('bizim_fincan', 'bizim_bayrak', 'bizim_flama', 'klasik_fincan', 'klasik_bayrak')}
        orn[t]['klasik_fincan_gevsek'] = sorted(kf[(kf.t == t) & (kf.tarih >= son)].tarih.tolist())
        orn[t]['klasik_bayrak_gevsek'] = sorted(kb[(kb.t == t) & (kb.tarih >= son)].tarih.tolist())
    S['ornek_olaylar'] = orn
    sec = []
    for ad in ('bizim_fincan', 'klasik_fincan d50 k15 o20', 'klasik_fincan d33 k12 o30', 'bizim_bayrak', 'bizim_flama', 'klasik_bayrak p10 u20 egik', 'klasik_bayrak p15 u15 yatay'):
        x = kat[ad]
        if len(x): sec.append(x.sample(min(10, len(x)), random_state=7).assign(grup=ad))
    sec = pd.concat(sec) if sec else pd.DataFrame()
    P = []
    for t in ORNEK:
        if t in D: P.append(D[t].iloc[-520:].assign(t=t, grup='trendspider'))
    for _, r in sec.iterrows():
        d = D[r.t]; a = max(0, int(r.bas) - 30); b = min(len(d), int(r.j) + 41)
        P.append(d.iloc[a:b].assign(t=r.t, grup=r.grup + ' | ' + r.tarih))
    if P:
        pd.concat(P).reset_index().rename(columns={'index': 'Date'}).round(4).to_csv(os.path.join(HERE, 'tespit_ornek.csv.gz'), index=False)
    E.drop(columns=[c for c in ('j', 'bas') if c in E]).round(4).to_csv(os.path.join(HERE, 'tespit_olay.csv.gz'), index=False)
    sec.drop(columns=[c for c in ('j', 'bas') if c in sec]).to_csv(os.path.join(HERE, 'tespit_ornek_olay.csv.gz'), index=False) if len(sec) else None
    with open(os.path.join(HERE, 'sonuc_tespit_denetim.json'), 'w') as f: json.dump(S, f, ensure_ascii=False, indent=1, default=float)
    print('bitti', round(time.time() - t0), 'sn; olay', len(E))
    for k in ('bizim_fincan', 'klasik_fincan d33 k12 o30', 'klasik_fincan d50 k15 o20', 'bizim_bayrak', 'bizim_flama', 'klasik_bayrak p10 u20 egik'):
        print(k, S['olcu'].get(k))
    print('örtüşme', S['ortus'])


if __name__ == '__main__':
    main()
