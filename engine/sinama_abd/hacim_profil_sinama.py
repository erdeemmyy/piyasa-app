"""Motor-ABD sınaması 38 (erdem 21 Ara: "Böyle alım satım emirlerini gösteren hacim şeklinde datalara ulaşıp ona göre analiz yapabilir miyiz", TrendSpider ORCL haftalık:
Value Area High / PoC / Value Area Low, sağda fiyat düzeyine göre hacim). Hacim profili canlı AL kurulumlarının sonucunu ya da stop/hedef yerini iyileştiriyor mu?
Veri: gerçek emir defteri ya da alış/satış ayrımı 1990'a giden ücretsiz kaynakta yok; profil günlük mumdan YAKLAŞIK kurulur:
  her mumun hacmi mumun [düşük, yüksek] aralığına düzgün yayılır (kesişen dilim payıyla), 50 dilim. Güvenilirlik ayrı betikte (hacim_profil_guven.py, saatlik/5 dk mumla).
Profil penceresi: AL gününden ÖNCEKİ W mum (kırılım mumunun kendi hacmi düzeyleri belirlemesin; ileri bakış yok). Ana W=120, sağlamlık için 60 ve 250 (olay düzeyi).
  PoC = en çok hacimli dilimin ortası; değer alanı = PoC'tan başlayıp hacmi büyük komşu dilim eklenerek toplam hacmin %70'i (VAL-VAH).
  HVN = ortalama dilim hacminin 1,5 katı üstü dilim; LVN = 0,5 katı altı.
Bayraklar (AL günü j kapanışı C ile):
  konum  : alt (C<VAL), deger_alt (VAL≤C<PoC), deger_ust (PoC≤C≤VAH), ust (C>VAH).
  vah_kir: C>VAH ve önceki kapanış ≤ VAH (kırılım değer alanının / yüksek hacimli bölgenin üstüne bugün çıktı).
  poc_ust: C>PoC.
  bosluk : C ile C+2 ATR arasındaki dilimlerin ortalama hacmi < 0,5 × ortalama (üstte düşük hacimli boşluk, "önü açık").
  direnc : C ile C+1 ATR arasında HVN var (hemen üstte yüksek hacimli düğüm).
  Kendi adaylarım: dar_va = değer alanı genişliği < 4 ATR (hacim sıkışması); poc_yuk = PoC son 20 günde yükseldi; poc_uzak = (C−PoC)/ATR üst üçte biri.
Ölçüler: (1) olay R10/R60/isabet, bayraklı-bayraksız, aylık fark t'si, kaynak ve on yıl kırılımı (Sınama 37 kars()).
  (2) portföy (portfoy_mtm, açılış girişi, bono, %0,2; 2h 10g×1 ilk 3, 2a 60g×1,5 3 günde bir 1.): baz; bayraklıyı öne al; risk ×1,5; yalnız; at.
      Plasebo: ay eşleşmeli rastgele bayrak (yerine koymadan), 3 tekrar (Sınama 37 plasebo_bayrak, ChatGPT #2 düzeltmesine uygun).
  (3) stop / hedef yeri: stop_val = VAL − 0,25 ATR (girişin altında ve ≤ 3 ATR uzakta ise; yoksa canlı stop); stop_poc aynı PoC ile;
      hedef_hvn = girişin 1 ATR üstü ile canlı 2. hedef arasındaki ilk HVN varsa 2. hedef o düzey (1. hedef onun altında kalacak şekilde).
      Plasebo: aynı hissenin 250 işlem günü ÖNCEKİ profili (doğru dağılım, yanlış zaman) aynı kuralla.
Çıktı: sonuc_hacim_profil.json (katı JSON), hacim_profil_bayrak.csv.gz."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import ts_formasyon as F0
import rsi_uyum_sinama as RU
import rsi_kirilim_sinama as RK
import portfoy_mtm as PM
from tarihsel_sinama import veri
NB, VA_PAY, W0, ESKI = 50, 0.70, 120, 250


def profil(H, L, V, a, b, nb=NB, kenar=None):
    """[a, b) mumlarından yaklaşık hacim profili: (kenarlar, dilim hacmi). Her mumun hacmi [L, H] aralığına düzgün yayılır.
    kenar verilirse dilimler onunla (güvenilirlik karşılaştırması: gün içi mumlar günlük profilin dilimlerine)."""
    h, l, v = H[a:b], L[a:b], V[a:b]
    ok = np.isfinite(h) & np.isfinite(l) & np.isfinite(v) & (v > 0) & (h >= l)
    h, l, v = h[ok], l[ok], v[ok]
    if len(h) < 10: return None
    if kenar is None:
        lo, hi = float(l.min()), float(h.max())
        if not hi > lo: return None
        e = np.linspace(lo, hi, nb + 1)
    else: e = np.asarray(kenar, float); nb = len(e) - 1; lo, hi = e[0], e[-1]
    gen = np.maximum(h - l, (hi - lo) * 1e-9)                       # tek fiyatlı mum: hacmi tek dilime düşer
    ust = np.minimum(h[:, None], e[None, 1:]); alt = np.maximum(l[:, None], e[None, :-1])
    kes = np.clip(ust - alt, 0, None)
    tek = (h - l) <= 0
    if tek.any():
        k = np.clip(np.searchsorted(e, l[tek], side='right') - 1, 0, nb - 1); kes[tek] = 0; kes[np.flatnonzero(tek), k] = gen[tek]
    return e, (kes / gen[:, None] * v[:, None]).sum(0)


def deger_alani(e, vol, pay=VA_PAY):
    """PoC dilimi ve değer alanı [VAL, VAH]: PoC'tan başlayıp hacmi büyük komşu eklenir (eşitlikte üst), toplamın pay'ı dolana kadar."""
    p = int(np.argmax(vol)); a = b = p; top = vol.sum(); s = vol[p]
    while s < pay * top and (a > 0 or b < len(vol) - 1):
        va = vol[a - 1] if a > 0 else -1.0; vb = vol[b + 1] if b < len(vol) - 1 else -1.0
        if vb >= va: b += 1; s += vb
        else: a -= 1; s += va
    return (e[p] + e[p + 1]) / 2, e[a], e[b + 1]


def ozellik(H, L, C, V, ATR, j, W=W0, kayik=0):
    """j günü kapanışında, j−kayik'ten önceki W mumun profiline göre düzeyler ve bayraklar (kayik>0: plasebo, eski profil)."""
    b = j - kayik; a = b - W
    if a < 0: return None
    p = profil(H, L, V, a, b)
    at = ATR[j]
    if p is None or not (at > 0): return None
    e, vol = p; poc, val, vah = deger_alani(e, vol); c = C[j]; m = vol.mean(); orta = (e[:-1] + e[1:]) / 2
    ic = (orta > c) & (orta <= c + 2 * at); yak = (orta > c) & (orta <= c + at)
    hvn_ust = orta[(orta > c + at) & (vol > 1.5 * m)]
    return dict(poc=poc, val=val, vah=vah,
                konum='alt' if c < val else ('deger_alt' if c < poc else ('deger_ust' if c <= vah else 'ust')),
                vah_kir=bool(c > vah and C[j - 1] <= vah), poc_ust=bool(c > poc),
                bosluk=bool(ic.any() and vol[ic].mean() < 0.5 * m), direnc=bool((vol[yak] > 1.5 * m).any()),
                dar_va=bool((vah - val) < 4 * at), poc_mesafe=float((c - poc) / at), hvn1=float(hvn_ust.min()) if len(hvn_ust) else np.nan)


def hisse(args):
    t, d, rows = args; out = []
    try:
        A = F0.diziler(d); H, L, C, at = A["H"], A["L"], A["C"], A["ATR"]; V = d.Volume.to_numpy(float); ix = d.index
        for r in rows:
            j = int(ix.searchsorted(pd.Timestamp(r['gun']), side='right')) - 1
            if j < 400 or ix[j] != pd.Timestamp(r['gun']): continue
            o = dict(rid=r['rid'])
            for W in (60, W0, 250):
                f = ozellik(H, L, C, V, at, j, W)
                if f is None: continue
                if W == W0:
                    o.update(f)
                    g = ozellik(H, L, C, V, at, j - 20, W)
                    o['poc_yuk'] = bool(g is not None and f['poc'] > g['poc'])
                    o['atr'] = float(at[j])
                    pl = ozellik(H, L, C, V, at, j, W, kayik=ESKI)          # plasebo: 250 gün önceki profil
                    if pl: o.update({'pl_' + k: pl[k] for k in ('poc', 'val', 'vah', 'hvn1')})
                else:
                    o.update({f'{k}_{W}': f[k] for k in ('konum', 'vah_kir', 'poc_ust', 'bosluk', 'direnc')})
            out.append(o)
    except Exception as ex: print('hata', t, type(ex).__name__, ex)
    return out


def seviye_uygula(X, ad, on=''):
    """Stop/hedef varyantı: satırların stop / t1 / t2'si profil düzeyine göre değişir (on='pl_' plasebo düzeyleri). Değişen satır sayısı da döner."""
    Y = X.copy(); g = Y.ref; a = Y.atr
    if ad in ('stop_val', 'stop_poc'):
        s = Y[on + ('val' if ad == 'stop_val' else 'poc')] - 0.25 * a
        ok = s.notna() & (s < g) & ((g - s) <= 3 * a)
        Y.loc[ok, 'stop'] = s[ok]
    else:
        h = Y[on + 'hvn1']; ok = h.notna() & (h >= g + a) & (h < Y.t2)
        Y.loc[ok, 't2'] = h[ok]; Y.loc[ok, 't1'] = np.minimum(Y.t1[ok], g[ok] + 0.5 * (h[ok] - g[ok]))
    return Y, int(ok.sum())


if __name__ == '__main__':
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = spy.index
    X = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); X = X[X.t.isin(D.keys())].reset_index(drop=True); X['rid'] = X.index
    G = {t: g.to_dict('records') for t, g in X.groupby('t')}
    with cf.ProcessPoolExecutor() as ex: B = pd.DataFrame([o for L_ in ex.map(hisse, [(t, D[t], G[t]) for t in G], chunksize=2) for o in L_])
    X = X.merge(B, on='rid', how='left')
    print('profil dolu', round(float(X.poc.notna().mean()), 4), 'sn', round(time.time() - t0))
    X0 = pd.read_csv(os.path.join(HERE, 'islemler_tsaday.csv.gz'), parse_dates=['gun']); X0 = X0[X0.grup == 'canli'][['t', 'gun', 'kaynak', 'entry', 'R10', 'R60']]
    X0['ek'] = X0.entry.round(4); X['ek'] = X.entry.round(4)
    X = X.merge(X0.drop(columns='entry').drop_duplicates(['t', 'gun', 'kaynak', 'ek']), on=['t', 'gun', 'kaynak', 'ek'], how='left').drop(columns='ek')
    X['grup'] = X.kaynak.str.replace('canlı:', '', regex=False); X['oy'] = (X.gun.dt.year // 10) * 10
    X['poc_uzak'] = X.poc_mesafe > X.poc_mesafe.quantile(2 / 3)
    BAY = ('vah_kir', 'poc_ust', 'bosluk', 'direnc', 'dar_va', 'poc_yuk', 'poc_uzak')
    for c in BAY + tuple(f'{k}_{W}' for W in (60, 250) for k in ('vah_kir', 'poc_ust', 'bosluk', 'direnc')):
        if c in X: X[c] = X[c].fillna(False).astype(bool)
    for k in ('ust', 'deger_ust', 'deger_alt', 'alt'): X['k_' + k] = X.konum == k
    X.to_csv(os.path.join(HERE, 'hacim_profil_bayrak.csv.gz'), index=False)
    XP = X[X.poc.notna()]
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], havuz=int(len(X)), profil_dolu=int(len(XP)), pencere=W0, dilim=NB,
               konum_payi=XP.konum.value_counts(normalize=True).round(4).to_dict(), bayrak_payi={c: round(float(XP[c].mean()), 4) for c in BAY})
    # (1) olay
    out['konum_R'] = {k: dict(n=int(len(z)), R10=round(float(z.R10.mean()), 3) if z.R10.notna().any() else None,
                              R60=round(float(z.R60.mean()), 3) if z.R60.notna().any() else None, n10=int(z.R10.notna().sum()),
                              on_yil={str(o): round(float(y.R10.mean()), 3) for o, y in z.groupby('oy') if y.R10.notna().any()},
                              grup={g: round(float(y.R10.mean()), 3) for g, y in z.groupby('grup') if y.R10.notna().any()})
                      for k, z in XP.groupby('konum')}
    print('konum', out['konum_R'])
    out['olay'] = {}
    for f in BAY + tuple('k_' + k for k in ('ust', 'deger_ust', 'deger_alt', 'alt')):
        o = dict(tum=RK.kars(XP, f), grup={g: RK.kars(z, f) for g, z in XP.groupby('grup')}, on_yil={str(k): RK.kars(z, f) for k, z in XP.groupby('oy')})
        out['olay'][f] = o; print(f, o['tum'])
    out['olay_pencere'] = {f'{k}_{W}': RK.kars(XP, f'{k}_{W}') for W in (60, 250) for k in ('vah_kir', 'poc_ust', 'bosluk', 'direnc') if f'{k}_{W}' in XP}
    # (2)-(3) portföy
    cks = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
    hk = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx = hk.shift(1).to_dict(); kapan = {t: D[t].Close.to_dict() for t in X.t.unique()}
    r2h = lambda k: 0.01; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01

    def olaylar(Y):
        with cf.ProcessPoolExecutor() as ex: ol = [r for L_ in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), cks) for t, g in Y.groupby('t')], chunksize=2) for r in L_]
        O = pd.DataFrame(ol); return O[O.neden.isna()] if 'neden' in O else O
    egri = {}; out['portfoy'] = {}

    def kos(ad, Y, OK, bayr=None, carp=1.0, ek=None):
        for L_, sec, key, rf in (('2h', PM.sec_hafta, '10_1.0_1_1', r2h), ('2a', PM.sec_ay, '60_1.5_0_1', r2a)):
            S = sec(Y); T_ = S.merge(OK[OK.sec == key].drop(columns=[c for c in ('sec', 'neden') if c in OK]), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            ff = (lambda k, rf=rf: rf(k) * (carp if k.get(bayr) else 1.0)) if bayr else rf
            try:
                cv, df_, atl = PM.portfoy(T_, ff, kapan, 0.002, True, irx, gunler)
                o = dict(secilen=int(len(S)), bayrakli_secilen=int(S[bayr].sum()) if bayr else None, islem=int(len(df_)), **(ek or {}), **PM.rap(cv, egri.get((L_, 'baz'))))
            except Exception as ex:                       # çok az işlem: eğri ya da alt dönem boş
                out['portfoy'][f'{L_} · {ad}'] = dict(secilen=int(len(S)), hata=f'{type(ex).__name__}: {ex}'); print(L_, ad, 'hata', ex); continue
            egri[(L_, ad)] = cv
            out['portfoy'][f'{L_} · {ad}'] = o
            print(L_, ad, [round(float(v), 1) for v in o['A_1993_2009']], [round(float(v), 1) for v in o['B_2010_2026']], o.get('nw_t_fark'), 'bayraklı seçilen', o['bayrakli_secilen'])
    OK0 = olaylar(X); kos('baz', X, OK0)
    for f in ('vah_kir', 'poc_ust', 'bosluk', 'direnc', 'dar_va', 'poc_uzak'):
        kos(f'{f} öne', X.assign(hk=X.hk + np.where(X[f], 1e6, 0)), OK0, f)
        kos(f'{f} risk ×1,5', X, OK0, f, 1.5)
        kos(f'yalnız {f}', X[X[f]], OK0, f)
        kos(f'{f} at', X[~X[f]], OK0)
        for r in range(3):
            pf = f'pl_{f}_{r}'; Z = X.assign(**{pf: RK.plasebo_bayrak(X, f, 10 * r + 1)})
            kos(f'plasebo {f} öne {r}', Z.assign(hk=Z.hk + np.where(Z[pf], 1e6, 0)), OK0, pf)
            kos(f'plasebo {f} risk ×1,5 {r}', Z, OK0, pf, 1.5)
    for ad in ('stop_val', 'stop_poc', 'hedef_hvn'):
        for on, et in (('', ad), ('pl_', f'plasebo {ad} (250 gün önceki profil)')):
            Y, n = seviye_uygula(X, ad, on); kos(et, Y, olaylar(Y), ek=dict(degisen_satir=n))
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_hacim_profil.json'))
    print('süre sn', round(time.time() - t0))
