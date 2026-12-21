"""Sınama 38b: günlük mumdan yaklaşık hacim profili ne kadar güvenilir? (erdem 21 Ara hacim profili isteği; Genel Müdür "yaklaşık profilin güvenilirliğini açıkça yaz").
Yahoo'dan (yfinance) ücretsiz gün içi veri: 1 saatlik mum ~730 gün, 5 dakikalık ~60 gün geriye gider; daha eskisi yok. Bu yüzden 1990-2026 sınaması günlük mumla yapılır,
burada son 2 yılda günlük profil gün içi profille karşılaştırılır. Referans da kusursuz değil (gerçek işlem fiyatı değil, mum aralığına yayma); 5 dk en yakın olanı.
Hisseler: canli_havuz'da en sık AL çıkan 60 hisse. Karşılaştırmalar (aynı dilim kenarlarıyla, 50 dilim, %70 değer alanı, hacim_profil_sinama ile aynı kod):
  A) 120 günlük pencere: günlük mum vs 1 saatlik mum, son ~2 yılda her 10 işlem gününde.
  B) 40 günlük pencere: günlük vs 5 dk ve 1 saatlik vs 5 dk, son ~20 işlem gününde.
Ölçüler: |PoC/VAL/VAH farkı| / ATR (ortanca, %90'lık), konum (alt/değer altı/değer üstü/üst) ve vah_kir/bosluk/direnc uyumu, dilim hacimlerinin korelasyonu.
Çıktı: sonuc_hacim_profil_guven.json (katı JSON)."""
import os, sys, time, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import hacim_profil_sinama as HP
import rsi_uyum_sinama as RU


def indir(t, aralik, donem):
    import yfinance as yf
    for i in range(3):
        try:
            d = yf.download(t, period=donem, interval=aralik, auto_adjust=False, progress=False, threads=False)
            if d is not None and len(d):
                if isinstance(d.columns, pd.MultiIndex): d.columns = d.columns.get_level_values(0)
                return d[['High', 'Low', 'Close', 'Volume']].dropna()
        except Exception as ex: print('indirme', t, aralik, type(ex).__name__)
        time.sleep(2 * (i + 1))
    return None


def gun_ici_ix(d):
    ix = d.index
    if ix.tz is not None: ix = ix.tz_convert('America/New_York')
    return pd.DatetimeIndex(ix.date)


def karsilastir(G, I, j, W, at):
    """G: günlük çerçeve, I: gün içi çerçeve (gün etiketli). j günü, önceki W gün (j hariç), hacim_profil_sinama.ozellik ile aynı pencere."""
    gunler = G.index[j - W:j]; c = float(G.Close.iloc[j]); c0 = float(G.Close.iloc[j - 1])
    H, L, V = G.High.to_numpy(float), G.Low.to_numpy(float), G.Volume.to_numpy(float)
    p = HP.profil(H, L, V, j - W, j)
    m = I.gun.isin(gunler)
    if p is None or m.sum() < W * 3 or I.gun[m].nunique() < 0.95 * W: return None
    e, vg = p; Ii = I[m]
    q = HP.profil(Ii.High.to_numpy(float), Ii.Low.to_numpy(float), Ii.Volume.to_numpy(float), 0, int(m.sum()), kenar=e)
    if q is None: return None
    vi = q[1]
    o = {}
    for ad, v in (('g', vg), ('i', vi)):
        poc, val, vah = HP.deger_alani(e, v); orta = (e[:-1] + e[1:]) / 2; mm = v.mean()
        ic = (orta > c) & (orta <= c + 2 * at); yak = (orta > c) & (orta <= c + at)
        o[ad] = dict(poc=poc, val=val, vah=vah, konum='alt' if c < val else ('deger_alt' if c < poc else ('deger_ust' if c <= vah else 'ust')),
                     vah_kir=bool(c > vah and c0 <= vah), bosluk=bool(ic.any() and v[ic].mean() < 0.5 * mm), direnc=bool((v[yak] > 1.5 * mm).any()))
    r = dict(kor=float(np.corrcoef(vg, vi)[0, 1]))
    for k in ('poc', 'val', 'vah'): r[k] = abs(o['g'][k] - o['i'][k]) / at
    for k in ('konum', 'vah_kir', 'bosluk', 'direnc'): r[k + '_uyum'] = o['g'][k] == o['i'][k]
    r['vah_kir_g'] = o['g']['vah_kir']; r['vah_kir_i'] = o['i']['vah_kir']
    return r


def ozet(R):
    if not len(R): return dict(n=0)
    R = pd.DataFrame(R)
    o = dict(n=int(len(R)), hisse=int(R.t.nunique()), dilim_korelasyon_ortanca=round(float(R.kor.median()), 3))
    for k in ('poc', 'val', 'vah'): o[k + '_fark_atr'] = dict(ortanca=round(float(R[k].median()), 2), y90=round(float(R[k].quantile(0.9)), 2))
    for k in ('konum', 'vah_kir', 'bosluk', 'direnc'): o[k + '_uyum'] = round(float(R[k + '_uyum'].mean()), 3)
    g, i = R.vah_kir_g, R.vah_kir_i                  # nadir olay: uyum oranı yanıltır, ayrıca isabet
    o['vah_kir'] = dict(gunluk=int(g.sum()), gun_ici=int(i.sum()), ikisi=int((g & i).sum()))
    return o


if __name__ == '__main__':
    t0 = time.time()
    X = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), usecols=['t'])
    T = [t for t in X.t.value_counts().index if t not in ('SPY', 'QQQ')][:60]
    RA, RB1, RB2 = [], [], []; eksik = []
    for t in T:
        G = indir(t, '1d', '2y'); I1 = indir(t, '1h', '729d'); I5 = indir(t, '5m', '60d')
        if G is None or I1 is None: eksik.append(t); continue
        G.index = pd.DatetimeIndex(G.index.date)
        tr = pd.concat([G.High - G.Low, (G.High - G.Close.shift()).abs(), (G.Low - G.Close.shift()).abs()], axis=1).max(axis=1)
        ATR = tr.rolling(14).mean().to_numpy()
        I1 = I1.assign(gun=gun_ici_ix(I1))
        bas1 = G.index.searchsorted(I1.gun.min())
        for j in range(max(bas1 + 120, 140), len(G), 10):
            r = karsilastir(G, I1, j, 120, ATR[j])
            if r: RA.append(dict(t=t, **r))
        if I5 is not None and len(I5):
            I5 = I5.assign(gun=gun_ici_ix(I5)); bas5 = G.index.searchsorted(I5.gun.min())
            for j in range(max(bas5 + 40, 60), len(G)):
                r = karsilastir(G, I5, j, 40, ATR[j])
                if r: RB1.append(dict(t=t, **r))
            # 1 saatlik vs 5 dk ayrı: aynı kenarlarla
            for j in range(max(bas5 + 40, 60), len(G)):
                gunler = G.index[j - 40:j]; m1 = I1.gun.isin(gunler); m5 = I5.gun.isin(gunler)
                if m1.sum() < 200 or I5.gun[m5].nunique() < 38: continue
                lo = float(G.Low.iloc[j - 40:j].min()); hi = float(G.High.iloc[j - 40:j].max()); e = np.linspace(lo, hi, HP.NB + 1)
                a1 = HP.profil(I1.High[m1].to_numpy(float), I1.Low[m1].to_numpy(float), I1.Volume[m1].to_numpy(float), 0, int(m1.sum()), kenar=e)
                a5 = HP.profil(I5.High[m5].to_numpy(float), I5.Low[m5].to_numpy(float), I5.Volume[m5].to_numpy(float), 0, int(m5.sum()), kenar=e)
                if a1 is None or a5 is None: continue
                p1, p5 = HP.deger_alani(e, a1[1]), HP.deger_alani(e, a5[1]); at = ATR[j]
                RB2.append(dict(t=t, kor=float(np.corrcoef(a1[1], a5[1])[0, 1]), poc=abs(p1[0] - p5[0]) / at, val=abs(p1[1] - p5[1]) / at, vah=abs(p1[2] - p5[2]) / at,
                                konum_uyum=True, vah_kir_uyum=True, bosluk_uyum=True, direnc_uyum=True, vah_kir_g=False, vah_kir_i=False))
        print(t, len(RA), len(RB1), len(RB2), round(time.time() - t0))
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], hisse_istenen=len(T), eksik=eksik,
               A_gunluk_vs_1saat_120g=ozet(RA), B_gunluk_vs_5dk_40g=ozet(RB1),
               C_1saat_vs_5dk_40g={k: v for k, v in ozet(RB2).items() if not (k.endswith('_uyum') or k == 'vah_kir')})
    print(out)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_hacim_profil_guven.json'))
