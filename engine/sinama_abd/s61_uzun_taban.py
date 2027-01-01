"""Motor-ABD sınaması 61 (erdem 30 Ara "bu tarz oluşumlar uzun vade trade olarak verilebilir"; ön kayıt ONKAYIT_s61.md):
haftalık ve aylık mumda uzun taban / fincan kırılımı, kırılınca al (ertesi seans açılışı), elde tutma 3/6/12 ay; çıkış: süre sonu, tabanın altı, uzun ortalamanın altı.
Kıyas: aynı giriş/çıkış günlerinde SPY ve aynı günün o günkü üyelerinden rastgele 5 hisse (aynı çıkış kuralıyla). Evren: U2 o günkü S&P 500 (batanlar dahil), U0 canlı havuz.
Maliyet gidiş-dönüş %0,4 (2×). Portföy: sinyal başına özsermayenin %10'u, en çok 10 pozisyon, Decimal nakit, günlük değerleme. Yalnız ölçüm."""
import zlib, os, sys, json, time, concurrent.futures as cf, multiprocessing as mp, warnings; warnings.filterwarnings('ignore')
from decimal import Decimal as Dm, ROUND_HALF_EVEN
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
MAL = 0.004
UFUK = {'3a': 63, '6a': 126, '12a': 252}
CIKIS = ('sure', 'taban_alti', 'ortalama_alti')
# aralık → (taban uzunluğu, zirve en az kaç mum önce, derinlik alt-üst, son bölge mum sayısı, uzun ortalama mum sayısı)
AYAR = {'haftalik': (52, 26, 0.15, 0.50, 13, 40), 'aylik': (24, 12, 0.20, 0.60, 3, 10)}
FAZ = {'haftalik': ('W-MON', 'W-WED', 'W-FRI'), 'aylik': (0, 10, 20)}
NRAST = 5


def mumlar(d, aralik, faz):
    """Günlük → haftalık/aylık mum; mumun son işlem günü indeks (kapanışta bilinir)."""
    if aralik == 'haftalik':
        g = d.index.to_series().dt.to_period(faz.replace('W-', 'W-'))   # W-MON: Salı-Pazartesi haftası
    else:
        g = (d.index - pd.Timedelta(days=faz)).to_period('M')
    a = d.groupby(np.asarray(g)).agg(Open=('Open', 'first'), High=('High', 'max'), Low=('Low', 'min'), Close=('Close', 'last'))
    son = d.index.to_series().groupby(np.asarray(g)).max()
    a.index = son.reindex(a.index).values
    return a.iloc[:-1] if len(a) and a.index[-1] == d.index[-1] and aralik == 'aylik' and False else a


def olaylar(B, aralik):
    """B: mumlar. Döner: [(j, tür, taban_alti)]; tür 'taban' ya da 'fincan' (fincan ⊂ taban)."""
    N, zmin, dl, du, son_n, _ = AYAR[aralik]; H, L, C = B.High.to_numpy(), B.Low.to_numpy(), B.Close.to_numpy(); out = []
    for j in range(N + 1, len(B)):
        w = H[j - N:j]; k = int(np.argmax(w)); zirve = w[k]
        if C[j] <= zirve or C[j - 1] > zirve or N - k < zmin: continue          # ilk kapanış zirve üstü; zirve en az zmin mum önce
        dip_i = j - N + k + int(np.argmin(L[j - N + k:j])); dip = L[dip_i]; der = 1 - dip / zirve
        if not (dl <= der <= du): continue
        tab = float(L[j - son_n:j].min())
        uz = j - (j - N + k); sol = dip_i - (j - N + k); sag = j - dip_i
        fincan = sol >= uz / 3 and sag >= uz / 3 and tab > dip + 0.5 * (zirve - dip)   # U biçimi: dip ortada, kulp üst yarıda
        out.append((j, 'fincan' if fincan else 'taban', tab))
    return out


def hedef_gun(g, uf, kesim, takvim):
    """Vade sonu ortak takvimde: giriş seansı + uf takvim seansı, en geç ortak kesim (31 Ara, #33 yorum 8249918142)."""
    p = int(takvim.searchsorted(g, side='left')); pk = int(takvim.searchsorted(kesim, side='right')) - 1
    return takvim[min(p + uf, pk)]


def cikis(d, gi, ufuk, tur, tab, sma, kesim, takvim):
    """d günlük; gi giriş günü indeksi (açılışta). Vade sonu ortak takvimden (hissenin satır sayısından değil): hedef günde ya da
    öncesindeki son veri satırında kapanış. Döner (çıkış indeksi, çıkış fiyatı)."""
    hd = hedef_gun(d.index[gi], ufuk, kesim, takvim)
    son = max(gi, int(d.index.searchsorted(hd, side='right')) - 1); C = d.Close.to_numpy(); O = d.Open.to_numpy()
    if tur != 'sure':
        for i in range(gi, son):
            if (tur == 'taban_alti' and C[i] < tab) or (tur == 'ortalama_alti' and sma is not None and i in sma and C[i] < sma[i]):
                return i + 1, O[i + 1]
    return son, C[son]


# Ortak takvim kesimi (SPY'nin son günü) ve takvim işçilere ARGÜMAN olarak geçer (global değil; fork/spawn aynı sonuç). 31 Ara, #33 yorum 8248666830.


def kirp(d, kesim):
    d = d[['Open', 'High', 'Low', 'Close']].dropna()
    return d[d.index <= kesim]


def ortak_takvim(spy_ix, ixler):
    """SPY'nin seansları + SPY verisi başlamadan önceki seanslar (panelde o yıl veri veren hisselerin yarısından fazlasında satırı olan hafta içi günler).
    31 Ara: SPY Yahoo'da 29 Oca 1993'te başlıyor; 1990-93 olaylarının vadesi yalnız SPY takvimiyle yanlış hesaplanıyordu."""
    tum = pd.Series(np.concatenate([np.asarray(ix[ix < spy_ix[0]], dtype='datetime64[ns]') for ix in ixler]))
    if not len(tum): return spy_ix
    say = tum.value_counts(); yil = pd.Series(say.index.year, index=say.index)
    esik = say.groupby(yil).transform('max') * 0.5
    once = pd.DatetimeIndex(sorted(say.index[(say > esik) & (say.index.dayofweek < 5)]))
    return once.append(spy_ix)


def vade_durum(d, gi, uf, kesim, takvim):
    """Üç ayrı ölçü: eksik = ortak kesime kadar takvimde uf seans yok (sinyal ve eşlerde aynı); erken = hissenin verisi vade sonundan
    (takvimde) önce bitiyor; bosluk = giriş ile vade sonu (ya da verinin bittiği gün) arasında takvimde olup hissede olmayan seans sayısı."""
    g = d.index[gi]
    p = int(takvim.searchsorted(g, side='left')); pk = int(takvim.searchsorted(kesim, side='right')) - 1
    hd = takvim[min(p + uf, pk)]
    erken = bool(d.index[-1] < hd)
    bit = min(hd, d.index[-1])
    tk = takvim[(takvim >= g) & (takvim <= bit)]
    dx = d.index[(d.index >= g) & (d.index <= bit)]
    return dict(eksik=bool(p + uf > pk), erken=erken, bosluk=int((~tk.isin(d.index)).sum()), fazla=int((~dx.isin(takvim)).sum()),
                takvim_disi=bool(g < takvim[0]))


GECMIS = 400   # girişten önce en az bu kadar günlük mum (önceden tüm veri uzunluğuna bakılıyordu: geleceğe bakma)


def uzun_ort(d, aralik, faz, B=None):
    """Tek uzun ortalama tanımı (olay ve rastgele kıyas aynı): sn mumluk kapanış ortalaması (haftalık 40 hafta, aylık 10 ay),
    mum kapanışında bilinen değer günlere ileri taşınır (o mumun son gününden itibaren). Döner {gün indeksi: değer}.
    Değişiklik 31 Ara (ChatGPT #33 yorum 8240430503): rastgele kıyas önceden günlük rolling(sn×5|21) kullanıyordu."""
    if B is None: B = mumlar(d, aralik, faz)
    sn = AYAR[aralik][5]
    sma_g = B.Close.rolling(sn).mean().reindex(d.index, method='ffill')
    return {i: v for i, v in enumerate(sma_g.to_numpy()) if v == v}


def bir(args):
    """Bir hisse, bir aralık, bir faz: olaylar ve getiriler."""
    t, d, aralik, faz, kesim, takvim = args; out = []
    try:
        d = kirp(d, kesim)
        if len(d) < 2: return out
        B = mumlar(d, aralik, faz); sma = uzun_ort(d, aralik, faz, B)
        Ci = {g: i for i, g in enumerate(d.index)}
        for j, tur, tab in olaylar(B, aralik):
            gs = Ci.get(B.index[j]);
            if gs is None or gs + 1 >= len(d) or gs + 1 < GECMIS: continue     # geçmiş şartı giriş gününde (31 Ara, #33 yorum 8245134399)
            gi = gs + 1; e = d.Open.iloc[gi]
            r = {}
            for uk, uf in UFUK.items():
                for ck in CIKIS:
                    ci, cf_ = cikis(d, gi, uf, ck, tab, sma, kesim, takvim); r[f'{uk}_{ck}'] = (float(cf_ / e - 1 - MAL), str(d.index[ci].date()))
            out.append(dict(t=t, gun=d.index[gs], giris=d.index[gi], tur=tur, tab=tab, e=float(e), r=r,
                            eksik={uk: vade_durum(d, gi, uf, kesim, takvim) for uk, uf in UFUK.items()}))
    except Exception as ex:
        print('hata', t, type(ex).__name__, ex, flush=True)
    return out


def rast(args):
    """Rastgele kıyas: hisse t, giriş günleri listesi → aynı kurallarla getiriler (taban altı: sinyal mumu hariç önceki 13 hafta/3 ay mumunun dibi)."""
    t, d, gunler, aralik, faz, kesim, takvim = args; out = []
    try:
        d = kirp(d, kesim); Ci = {g: i for i, g in enumerate(d.index)}
        son_n = AYAR[aralik][4]
        if len(d) < 2: return out
        B = mumlar(d, aralik, faz); sma = uzun_ort(d, aralik, faz, B); BL = B.Low.to_numpy()
        for key, g in gunler:
            gi = Ci.get(g)
            if gi is None or gi < GECMIS: continue     # bir() ve uygun() ile aynı: giriş günü verisi var, ≥ GECMIS gün geçmiş
            # taban: olaylar() ile aynı tanım (31 Ara, ChatGPT #33 yorum 8243993089): girişten önce kapanan son mum (sinyal mumu) hariç,
            # ondan önceki son_n mumun dibi; aynı faz ve mum sınırları
            j = int(B.index.searchsorted(g, side='left')) - 1
            if j < son_n: continue
            tab = float(BL[j - son_n:j].min()); e = d.Open.iloc[gi]; r = {}
            for uk, uf in UFUK.items():
                for ck in CIKIS:
                    ci, cf_ = cikis(d, gi, uf, ck, tab, sma, kesim, takvim); r[f'{uk}_{ck}'] = float(cf_ / e - 1 - MAL)
            r['_eksik'] = {uk: vade_durum(d, gi, uf, kesim, takvim) for uk, uf in UFUK.items()}; out.append((key, r))
    except Exception as ex:
        print('hata r', t, type(ex).__name__, flush=True)
    return out


def portfoy(E, kol, kapan, gunler):
    """Sinyal başına %10, en çok 10 pozisyon; Decimal nakit (ROUND_HALF_EVEN, kuruş); günlük değerleme. Döner (yıllık %, en büyük düşüş %, 45 g dönemlerin artı payı).
    Değişiklik 31 Ara (ChatGPT #33 yorum 8240430503): boyut açılışta bilinen değerle (nakit + açık pozisyonlar önceki kapanışla);
    o günün çıkışlarından gelen nakit ve boşalan yer ancak ertesi günün alımlarında kullanılır (çıkışın gün içi saati bilinmiyor)."""
    E = E.sort_values('giris'); nakit = Dm('100000'); acik = []; nav = []; q2 = Dm('0.01'); mal = Dm(str(MAL / 2))
    ev = {}
    for k in E.itertuples(): ev.setdefault(k.giris, []).append(k)
    for g in gunler:
        oz_ac = nakit + sum((p['q'] * Dm(repr(p['son'])) for p in acik), Dm(0))      # açılışta bilinen: önceki kapanış
        for k in ev.get(g, []):
            if len(acik) >= 10: break
            tut = (oz_ac * Dm('0.10')).quantize(q2, ROUND_HALF_EVEN)
            if tut > nakit or tut <= 0: continue
            e = Dm(repr(k.e)); q = tut / (e * (1 + mal)); nakit -= tut
            rr, ct = getattr(k, 'r')[kol]
            acik.append(dict(t=k.t, q=q, cik=pd.Timestamp(ct), cf=float(k.e * (1 + rr + MAL)), son=k.e))
        for p in [p for p in acik if p['cik'] <= g]:
            px = Dm(repr(p['cf'])); nakit += (p['q'] * px * (1 - mal)).quantize(q2, ROUND_HALF_EVEN); acik.remove(p)
        for p in acik:
            v = kapan[p['t']].get(g)
            if v is not None and v == v: p['son'] = float(v)
        nav.append(float(nakit + sum((p['q'] * Dm(repr(p['son'])) for p in acik), Dm(0))))
    s = pd.Series(nav, index=gunler)
    if len(E):
        # 1 Oca 2027 (ChatGPT #33 yorum 8269961946): taban ve ilk zirve = ilk alımdan ÖNCEKİ sermaye (100.000), ilk alım gününün
        # maliyeti ve hareketi ölçüme girer; 45 g dönemler bu noktadan hizalanır. Önceki sürüm ilk alım gününün kapanışından başlıyordu.
        s = s[s.index >= E.giris.min()]
        s = pd.concat([pd.Series([100000.0], index=[s.index[0] - pd.Timedelta(days=1)]), s])
    if len(s) < 300: return None, None, None, None, None, None, None
    yil = (s.iloc[-1] / s.iloc[0]) ** (252 / (len(s) - 1)) - 1      # len(s)-1 seans getirisi (taban noktası seans değil)
    r45 = s.iloc[::45].pct_change().dropna(); arti, top = int((r45 > 0).sum()), int(len(r45))
    dd = 100 * float((s / s.cummax() - 1).min())
    return round(100 * yil, 1), round(dd, 1), (arti / top if top else None), arti, top, 100 * float(yil), dd   # son ikisi ham (karar bunlarla)


_VERI = {}
U2_KOPYA = os.path.join(HERE, 'u2_fiyat_1989.pkl')   # sabit fiyat kopyası (31 Ara, #33): Actions önbelleğinde tutulur, depoya girmez


def u2_veri(T):
    """U2'nin D0 dışı hisse fiyatları. Kopya varsa yalnız ondan okunur (yeniden indirme yok, koşudan koşuya aynı girdi);
    yoksa bir kez indirilip kopyaya yazılır. Kopyada olmayan hisse istenirse indirilmez, eksik sayısı yazılır."""
    import sp500_yarim as SY
    if os.path.exists(U2_KOPYA):
        K = pd.read_pickle(U2_KOPYA); eks = [t for t in T if t not in K]
        print('U2 fiyat kopyası okundu:', len(K), 'hisse; kopyada olmayan', len(eks), flush=True)
        return {t: K[t] for t in T if t in K}
    D = SY.indir(T); pd.to_pickle(D, U2_KOPYA); print('U2 fiyatı indirildi ve kopyalandı:', len(D), 'hisse', flush=True)
    return D


def veri_ozeti(D):
    """Girdinin parmak izi: hisse adları + her serinin değerleri (sha256)."""
    import hashlib
    h = hashlib.sha256()
    for t in sorted(D):
        x = D[t]; h.update(t.encode()); h.update(np.ascontiguousarray(x.index.asi8).tobytes())
        h.update(np.ascontiguousarray(x[['Open', 'High', 'Low', 'Close']].to_numpy(dtype='float64')).tobytes())
    return h.hexdigest()


def main(yontem='fork', cikti='sonuc_s61_uzun_taban.json', tohum=61, nrast=NRAST, evrenler=('U2', 'U0')):
    import sp500_yarim as SY
    from sp500_vix import uye_maskesi
    from tarihsel_sinama import veri
    t0 = time.time()
    if 'D0' not in _VERI: _VERI['D0'] = veri()
    D0 = _VERI['D0']; spy = D0['SPY']; gunler = spy.index
    KESIM = spy.index[-1]
    MC = mp.get_context(yontem)
    DU = pd.read_csv(os.path.join(HERE, 'sp500_fiyat_durum.csv.gz'), parse_dates=['bas', 'bit'])
    T2 = sorted(DU[DU.fiyatli].t.unique()); 
    if 'D2' not in _VERI: _VERI['D2'] = u2_veri([t for t in T2 if t not in D0])
    D2 = _VERI['D2']; D = {**D2, **D0}
    if not _VERI.get('TAKVIM_D2'):
        _VERI['TAKVIM'] = ortak_takvim(spy.index, [x.index for x in D.values()]); _VERI['TAKVIM_D2'] = True
    TAKVIM = _VERI['TAKVIM']
    print('ortak takvim kesimi', KESIM.date(), 'süreç başlatma', yontem, '| takvim başı', TAKVIM[0].date(), 'SPY başı', spy.index[0].date(),
          'SPY öncesi seans', int((TAKVIM < spy.index[0]).sum()), flush=True)
    T2 = [t for t in T2 if t in D]; T0 = [t for t in D0 if t != 'SPY']
    kapan = {t: D[t].Close.to_dict() for t in set(T0) | set(T2)}; spc = spy.Close
    IX = {t: kirp(D[t], KESIM).index for t in set(T0) | set(T2)}
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], sonuc={})
    for u, T in [x for x in (('U2', T2), ('U0', T0)) if x[0] in evrenler]:
        for aralik in ('haftalik', 'aylik'):
            for fz in FAZ[aralik]:
                with cf.ProcessPoolExecutor(mp_context=MC) as ex:
                    E = pd.DataFrame([r for L_ in ex.map(bir, [(t, D[t], aralik, fz, KESIM, TAKVIM) for t in T], chunksize=4) for r in L_])
                if not len(E): continue
                E['gun'] = pd.to_datetime(E.gun); E['giris'] = pd.to_datetime(E.giris)
                if u == 'U2': E = E[uye_maskesi(E, DU)].reset_index(drop=True)
                E = E[E.gun >= SY.BAS].reset_index(drop=True); E['key'] = np.arange(len(E))
                # rastgele: aynı gün o günkü üyelerden 5 hisse
                uy = DU[DU.fiyatli & DU.t.isin(T)] if u == 'U2' else None
                isler = {}
                def uygun(t, g):
                    ix = IX.get(t)
                    if ix is None or g not in ix: return False
                    return GECMIS <= ix.get_loc(g)
                for k in E.itertuples():
                    if u == 'U2':
                        aday = uy[(uy.bas <= k.gun) & ((uy.bit.isna()) | (uy.bit > k.gun))].t.to_numpy()
                    else:
                        aday = np.array(T)
                    # eşler uygunluk elemesinden SONRA seçilir (31 Ara, #33 yorum 8246283103): girişte veri var, ≥ GECMIS gün geçmiş, ertesi gün var
                    aday = [t for t in aday if uygun(t, k.giris)]
                    # olay başına ayrı RNG (31 Ara, #33): tohum + olay kimliğinden (hisse, sinyal günü, tür, aralık, faz) türetilir;
                    # bir olay eklenip çıkınca diğer olayların eşleri kaymaz. aday listesi sıralı (sıra çekilişi etkilemesin).
                    aday = sorted(aday)
                    rg = np.random.default_rng([tohum, zlib.crc32(f'{k.t}|{k.gun.date()}|{k.tur}|{aralik}|{fz}'.encode())])
                    for t in (rg.choice(aday, size=min(nrast, len(aday)), replace=False) if len(aday) else []): isler.setdefault(t, []).append((k.key, k.giris))
                with cf.ProcessPoolExecutor(mp_context=MC) as ex:
                    RR = [x for L_ in ex.map(rast, [(t, D[t], g, aralik, fz, KESIM, TAKVIM) for t, g in isler.items() if t in D], chunksize=4) for x in L_]
                RD = {}
                for key, r in RR: RD.setdefault(key, []).append(r)
                so = {}
                for tur in ('taban', 'fincan', 'hepsi'):
                    X = E if tur == 'hepsi' else E[E.tur == tur]
                    if len(X) < 20: so[tur] = dict(n=int(len(X))); continue
                    o = dict(n=int(len(X)))
                    ne = np.array([len(RD.get(kk, [])) for kk in X.key])
                    o['esler'] = dict(ort=round(float(ne.mean()), 3), bes_pay=round(float((ne == nrast).mean()), 4), en_az=int(ne.min()), sifir=int((ne == 0).sum()))
                    o['eksik_vade'] = {uk: dict(**{f'{y}_{v}': int(sum(bool(z[uk][v]) for z in X.eksik) if y == 'olay' else sum(bool(q['_eksik'][uk][v]) for kk in X.key for q in RD.get(kk, [])))
                                                   for y in ('olay', 'rast') for v in ('eksik', 'erken', 'bosluk', 'fazla', 'takvim_disi')},
                                              olay_bosluk_seans=int(sum(z[uk]['bosluk'] for z in X.eksik)),
                                              rast_bosluk_seans=int(sum(q['_eksik'][uk]['bosluk'] for kk in X.key for q in RD.get(kk, [])))) for uk in UFUK}
                    for uk, uf in UFUK.items():
                        for ck in CIKIS:
                            kol = f'{uk}_{ck}'; r = X.r.map(lambda z: z[kol][0]).to_numpy()
                            sp = np.array([float(spc.asof(pd.Timestamp(z[kol][1])) / spc.asof(g) - 1) if spc.asof(g) == spc.asof(g) else np.nan for z, g in zip(X.r, X.giris)])
                            rnd = np.array([np.mean([q[kol] for q in RD.get(kk, [])]) if RD.get(kk) else np.nan for kk in X.key])
                            ex_s, ex_r = r - sp, r - rnd
                            yil = X.giris.dt.year.to_numpy(); yy = pd.Series(ex_r).groupby(yil).mean().dropna()
                            dek_ham = {f'{10 * (y // 10)}s': float(pd.Series(ex_r)[yil // 10 == y // 10].mean()) for y in sorted(set(yil))}
                            dek = {k_: round(v_, 4) for k_, v_ in dek_ham.items()}
                            t_ham = float(yy.mean() / (yy.std(ddof=1) / np.sqrt(len(yy)))) if len(yy) > 2 else None
                            o[kol] = dict(ort=round(float(np.mean(r)), 4), medyan=round(float(np.median(r)), 4), isabet=round(float((r > 0).mean()), 3),
                                          spy_fark=round(float(np.nanmean(ex_s)), 4), rast_fark=round(float(np.nanmean(ex_r)), 4),
                                          rast_fark_yil_t=round(t_ham, 2) if t_ham is not None else None, on_yil=dek, rast_ort=round(float(np.nanmean(rnd)), 4),
                                          # HAM değerler (31 Ara, #33 yorum 8256439275): kararlar bunlarla verilir, yuvarlanmışlar yalnız gösterim
                                          rast_fark_ham=float(np.nanmean(ex_r)), rast_fark_yil_t_ham=t_ham, on_yil_ham=dek_ham)
                    for kol in [f'{uk}_{ck}' for uk in UFUK for ck in CIKIS]:   # 31 Ara: 9 seçeneğin hepsi (önceden 6'sı)
                        try: o['portfoy_' + kol] = dict(zip(('yillik', 'dusus', 'donem45_arti', 'donem45_arti_n', 'donem45_n', 'yillik_ham', 'dusus_ham'), portfoy(X, kol, kapan, gunler)))
                        except Exception as ex_: o['portfoy_' + kol] = dict(hata=f'{type(ex_).__name__}: {ex_}')
                    so[tur] = o
                    print(u, aralik, fz, tur, 'n', len(X), '| 12a süre', o['12a_sure'], '| 12a ort.altı', o['12a_ortalama_alti']['rast_fark'], o['12a_ortalama_alti']['spy_fark'],
                          '| 6a süre', o['6a_sure']['rast_fark'], '| pf', o['portfoy_12a_sure'], o['portfoy_12a_ortalama_alti'], flush=True)
                out['sonuc'][f'{u} {aralik} {fz}'] = so
                json.dump(out, open(os.path.join(HERE, cikti), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    # SPY al-tut portföy karşılaştırması (aynı dönem)
    s = spc[spc.index >= SY.BAS]; out['spy_al_tut'] = dict(yillik=round(100 * ((s.iloc[-1] / s.iloc[0]) ** (252 / len(s)) - 1), 1), dusus=round(100 * float((s / s.cummax() - 1).min()), 1))
    json.dump(out, open(os.path.join(HERE, cikti), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('SPY', out['spy_al_tut'], 'süre sn', round(time.time() - t0), flush=True)


if __name__ == '__main__':
    main('fork')
    main('spawn', 'sonuc_s61_uzun_taban_spawn.json')         # aynı veriyle; iki dosya aynı olmalı (#33 yorum 8248666830)
    a = json.load(open(os.path.join(HERE, 'sonuc_s61_uzun_taban.json'), encoding='utf-8')); b = json.load(open(os.path.join(HERE, 'sonuc_s61_uzun_taban_spawn.json'), encoding='utf-8'))
    a.pop('tarih', None); b.pop('tarih', None)
    if json.dumps(a, sort_keys=True, default=str) != json.dumps(b, sort_keys=True, default=str):
        print('HATA: fork ve spawn sonuçları FARKLI', flush=True); sys.exit(1)
    print('fork ve spawn sonuçları AYNI', flush=True)
