"""Motor-ABD sınaması 37 (erdem 21 Ara: "Yine aynı şey var bunları öğrenip algoritmana ekle", TrendSpider GOOG: "Bullish RSI divergence inside the wedge").
Soru: canlı AL kurulumlarında (yayındaki formasyon kırılımı = düşen kama / alçalan / daralan üçgen, hacimli 20 g kırılım, hacimli tepe kırılımı)
kırılımdan ÖNCE pozitif RSI uyumsuzluğu olması sonucu değiştiriyor mu?
Havuz: canli_havuz.csv.gz (Sınama 33-36 ile aynı, 3 günde bir tarama, 1993+, h2p ≥ 0,10). Olay R'si islemler_tsaday.csv.gz canlı satırlarından.
Bayraklar (yalnız kırılım gününe kadarki veriyle; ileri bakış yok):
  uy_ic   : formasyon satırında formasyonun başlangıcı (ts_formasyon.kama_ucgen 'bas') ile kırılım günü arasında görülmüş pozitif RSI uyumsuzluğu
            (uygulamadaki tanım; son dip formasyonun içinde). Kırılım/tepe kırılımı satırlarında pencere son 40 mum.
  uy_ic2  : aynı, iki dip de pencerenin içinde (TrendSpider GOOG gibi).
  uy_taze : (sürüm 1) 1 mumluk "taze" tanımla uy_ic; sürüm 2de uy_ic bu tanım.
  Kendi adaylarım: mc_ic = pencerede MACD pozitif uyumsuzluğu (uygulamadaki tanım); rsi30 = pencerede RSI(14) ≤ 30 görülmüş (aşırı satımdan kırılım);
            neg10 = son 10 günde negatif RSI uyumsuzluğu (Sınama 36'daki süzgeç, kaynağa göre).
Ölçüler: (1) bayraklı / bayraksız R10, R60, isabet (R>0, yalnız ölçülmüş), n, kaynak ve on yıl kırılımı, fark t'si (aylık ortalamalar).
  (2) portföy (portfoy_mtm sürüm 5, açılış girişi, bono, %0,2): baz; bayraklıyı sıralamada öne al; bayraklıda risk ×1,5; yalnız bayraklı; bayraklıyı at.
      Plasebo (ChatGPT #2 düzeltmesine uygun): aynı havuzda, her ay bayraklı satır sayısı kadar rastgele satır bayraklanır (yerine koymadan), 3 tekrar;
      öne alma ve risk varyantları plasebo bayrakla da koşulur.
Çıktı: sonuc_rsi_kirilim.json, rsi_kirilim_bayrak.csv.gz.
Sürüm 2 (21 Ara, ChatGPT #2 yorum 7903594060, denetim kolu doğruladı):
  - Pencere gerçek kırılım gününde biter: formasyonda kırılım günü = a + f['gun'] (tarama günü j'den en çok 2 gün önce olabilir), 20g/tepe kırılımında j.
    'öncesi' = kırılım gününden ÖNCEKİ günlerde görülmüş; kırılım günü ilk kez görülen (_gun) ve kırılımdan sonra tarama gününe kadar ilk kez görülen (_sonra) ayrı.
    Sürüm 1 pencereyi j'de bitiriyordu: kırılımdan sonra görülen uyumsuzluk 'öncesi' sayılabiliyordu.
  - İki tanım ayrı: uy_ic = 238'den beri uygulamadaki çizim (2 sol / 1 sağ mum); uy_ic_eski = 237'ye kadarki çizim (2 sol / 2 sağ mum). uy_taze kalktı (= uy_ic).
  - Formasyonu yeniden bulunamayan satırlar ('formasyon (bulunamadı)') bayraksız tutulur ve 'tum' olay karşılaştırmasına girmez; sayısı raporlanır.
  - JSON katı (NaN → null)."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import ts_formasyon as F0
import rsi_uyum_sinama as RU
import portfoy_mtm as PM
from tarihsel_sinama import veri
CANLI_F = {'Düşen kama', 'Alçalan üçgen', 'Daralan üçgen'}
PEN = 40


def mtespit(j, P, L, M, C, at, geri=70):
    """MACD pozitif uyumsuzluğu (ts_formasyon.macd_uyumsuzluk mantığı: adım ≥ 0,25 ATR, ilk dipte MACD < 0)."""
    a = np.searchsorted(P, j - geri + 1); b = np.searchsorted(P, j - 2, side='right'); Q = P[a:b]; e = 0.25 * at[j]
    if len(Q) < 2 or not e > 0: return None
    sec = []
    for i in Q[::-1]:
        if not np.isfinite(M[i]): break
        if not sec: sec.append(i); continue
        k = sec[-1]
        if k - i < 4: continue
        if L[i] > L[k] and M[i] < M[k] - e: sec.append(i)
        if len(sec) == 3: break
    if len(sec) < 2: return None
    ilk, son = sec[-1], sec[0]
    if son < j - 11 or M[ilk] >= 0 or C[j] < L[son] or L[son] > L[j - geri + 1:j + 1].min(): return None
    return int(ilk), int(son)


def pencere(det, bas, kj, j):
    """det(q, ad) → q gününe kadarki veriyle görülen (ilk, son) ya da None. Son dip pencerede (son ≥ bas) olanlar sayılır.
    Döner: her tanım için kırılım gününden önce (q < kj), kırılım günü ilk kez (q == kj), kırılımdan sonra ilk kez (kj < q ≤ j)."""
    o = {}
    for ad, k in (('yeni', 'uy_ic'), ('eski', 'uy_ic_eski'), ('macd', 'mc_ic')):
        once = gun = sonra = iki = False
        for q in range(max(bas, 0), j + 1):
            x = det(q, ad)
            if not (x and x[1] >= bas): continue
            if q < kj: once = True; iki = iki or x[0] >= bas
            elif q == kj: gun = True
            else: sonra = True
        o[k] = once; o[k + '_gun'] = gun and not once; o[k + '_sonra'] = sonra and not (once or gun)
        if ad == 'yeni': o['uy_ic2'] = iki
    return o


BAYRAK = ('uy_ic', 'uy_ic_gun', 'uy_ic_sonra', 'uy_ic2', 'uy_ic_eski', 'uy_ic_eski_gun', 'uy_ic_eski_sonra', 'mc_ic', 'mc_ic_gun', 'mc_ic_sonra', 'rsi30', 'neg10')
BULUNAMADI = 'formasyon (bulunamadı)'


def bayrak(args):
    t, d, rows = args; out = []
    try:
        A = F0.diziler(d); H, L, C, R, M, at = A["H"], A["L"], A["C"], A["RSI"], A["MACD"], A["ATR"]; ix = d.index
        PL2, PL1, PH2 = RU.piv(L, 2, 2, False), RU.piv(L, 2, 1, False), RU.piv(H, 2, 2, True)
        ma = pd.Series(C).rolling(50).mean().to_numpy()
        cache = {}
        def det(j, ad):                                   # j gününde görülen uyumsuzluk (ilk, son) — önbellekli
            k = (j, ad)
            if k not in cache:
                if ad == 'eski': cache[k] = RU.tespit(j, PL2, L, R, C, 70, 2, 'poz')
                elif ad == 'yeni': cache[k] = RU.tespit(j, PL1, L, R, C, 70, 1, 'poz')
                elif ad == 'neg': cache[k] = RU.tespit(j, PH2, H, R, C, 70, 2, 'neg', ma=ma)
                else: cache[k] = mtespit(j, PL2, L, M, C, at)
            return cache[k]
        for r in rows:
            j = int(ix.searchsorted(pd.Timestamp(r['gun']), side='right')) - 1
            if j < 400 or ix[j] != pd.Timestamp(r['gun']): continue
            bas = j - PEN; kj = j; tur = 'kirilim'
            if r['kaynak'] == 'canlı:formasyon':
                a = max(0, j - 429); tur = None
                for f in F0.kama_ucgen(F0.dilim(A, a, j + 1)):
                    if f['ad'] in CANLI_F and f['yon'] > 0 and f['durum'] == 'kırılım' and f['gun'] >= j - a - 2:
                        bas = a + int(f['bas']); kj = a + int(f['gun']); tur = f['ad']; break
                if tur is None:
                    out.append(dict(rid=r['rid'], tur=BULUNAMADI, pen=None, kj_fark=None, **{b: False for b in BAYRAK})); continue
            o = dict(rid=r['rid'], tur=tur, pen=int(kj - bas), kj_fark=int(j - kj), **pencere(det, bas, kj, j))
            o['rsi30'] = bool(kj > bas and np.nanmin(R[bas:kj]) <= 30)
            o['neg10'] = any(det(q, 'neg') for q in range(max(0, j - 10), j + 1))   # Sınama 36 süzgeci: AL kararı günü (j) itibarıyla
            out.append(o)
    except Exception as ex: print('hata', t, type(ex).__name__, ex)
    return out


def aylik_t(x, g):
    m = pd.Series(x.values, index=g.dt.to_period('M').values).groupby(level=0).mean().dropna()
    return round(float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))), 2) if len(m) > 3 else None


def kars(Y, f):
    """Bayraklı / bayraksız R ve isabet, fark t'si (aylık ortalama farkı)."""
    a, b = Y[Y[f]], Y[~Y[f]]
    def ozet(z):
        r10, r60 = z.R10.dropna(), z.R60.dropna()
        return dict(n=int(len(z)), R10=round(float(r10.mean()), 3) if len(r10) else None, R60=round(float(r60.mean()), 3) if len(r60) else None,
                    isabet10=round(float((r10 > 0).mean()), 3) if len(r10) else None, n10=int(len(r10)), n60=int(len(r60)))
    o = dict(bayrakli=ozet(a), bayraksiz=ozet(b))
    if len(a) > 20:
        m = pd.concat([a.groupby(a.gun.dt.to_period('M')).R10.mean(), b.groupby(b.gun.dt.to_period('M')).R10.mean()], axis=1).dropna()
        d = m.iloc[:, 0] - m.iloc[:, 1]; o['t_fark10'] = round(float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), 2) if len(d) > 3 else None
        m = pd.concat([a.groupby(a.gun.dt.to_period('M')).R60.mean(), b.groupby(b.gun.dt.to_period('M')).R60.mean()], axis=1).dropna()
        d = m.iloc[:, 0] - m.iloc[:, 1]; o['t_fark60'] = round(float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))), 2) if len(d) > 3 else None
    return o


def plasebo_bayrak(Y, f, seed):
    """Her ayda gerçek bayraklı satır sayısı kadar rastgele satır (yerine koymadan) bayraklanır."""
    rng = np.random.default_rng(seed); ay = Y.gun.dt.to_period('M'); yeni = np.zeros(len(Y), bool)
    for m, k in Y[Y[f]].groupby(ay[Y[f]]).size().items():
        ix = np.flatnonzero((ay == m).to_numpy()); yeni[rng.choice(ix, size=min(k, len(ix)), replace=False)] = True
    return yeni


if __name__ == '__main__':
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = spy.index
    X = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun']); X = X[X.t.isin(D.keys())].reset_index(drop=True); X['rid'] = X.index
    G = {t: g.to_dict('records') for t, g in X.groupby('t')}
    with cf.ProcessPoolExecutor() as ex: B = pd.DataFrame([o for L_ in ex.map(bayrak, [(t, D[t], G[t]) for t in G], chunksize=2) for o in L_])
    X = X.merge(B, on='rid', how='left')
    for c in BAYRAK: X[c] = X[c].fillna(False).astype(bool)
    X0 = pd.read_csv(os.path.join(HERE, 'islemler_tsaday.csv.gz'), parse_dates=['gun']); X0 = X0[X0.grup == 'canli'][['t', 'gun', 'kaynak', 'entry', 'R10', 'R60']]
    X0['ek'] = X0.entry.round(4); X['ek'] = X.entry.round(4)
    X = X.merge(X0.drop(columns='entry').drop_duplicates(['t', 'gun', 'kaynak', 'ek']), on=['t', 'gun', 'kaynak', 'ek'], how='left')
    X.drop(columns='ek').to_csv(os.path.join(HERE, 'rsi_kirilim_bayrak.csv.gz'), index=False)
    print('havuz', len(X), 'R eşleşen', int(X.R10.notna().sum()), 'sn', round(time.time() - t0)); print(X.groupby('tur')[list(BAYRAK)].mean().round(3).to_string())
    X['grup'] = np.where(X.kaynak == 'canlı:formasyon', X.tur, X.kaynak.str.replace('canlı:', '', regex=False)); X['oy'] = (X.gun.dt.year // 10) * 10
    XB = X[X.tur != BULUNAMADI]
    out = dict(tarih=str(pd.Timestamp.today().date()), surum=2, aciklama=__doc__.split('\n')[0], havuz=int(len(X)), pencere_mum=PEN,
               formasyon_bulunamadi=int((X.tur == BULUNAMADI).sum()), kirilim_tarama_farki=X.kj_fark.value_counts().sort_index().to_dict(),
               bayrak_payi={c: round(float(XB[c].mean()), 4) for c in BAYRAK})
    out['olay'] = {}
    for f in BAYRAK:
        o = dict(tum=kars(XB, f), grup={g: kars(z, f) for g, z in X.groupby('grup')}, on_yil={str(k): kars(z, f) for k, z in XB.groupby('oy')})
        out['olay'][f] = o; print(f, o['tum'])
    # portföy
    cks = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
    with cf.ProcessPoolExecutor() as ex: ol = [r for L_ in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), cks) for t, g in X.groupby('t')], chunksize=2) for r in L_]
    OLY = pd.DataFrame(ol); OK = OLY[OLY.neden.isna()] if 'neden' in OLY else OLY
    hk = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx = hk.shift(1).to_dict(); kapan = {t: D[t].Close.to_dict() for t in X.t.unique()}
    r2h = lambda k: 0.01; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01
    def kos(ad, Y, bayr=None, carp=1.0):
        res = {}
        for L_, sec, key, rf in (('2h', PM.sec_hafta, '10_1.0_1_1', r2h), ('2a', PM.sec_ay, '60_1.5_0_1', r2a)):
            S = sec(Y); T_ = S.merge(OK[OK.sec == key].drop(columns=[c for c in ('sec', 'neden') if c in OK]), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            ff = (lambda k, rf=rf: rf(k) * (carp if k.get(bayr) else 1.0)) if bayr else rf
            cv, df_, atl = PM.portfoy(T_, ff, kapan, 0.002, True, irx, gunler)
            egri[(L_, ad)] = cv
            o = dict(secilen=int(len(S)), bayrakli_secilen=int(S[bayr].sum()) if bayr else None, islem=int(len(df_)), **PM.rap(cv, egri.get((L_, 'baz'))))
            out['portfoy'][f'{L_} · {ad}'] = o; res[L_] = o
            print(L_, ad, [round(float(v), 1) for v in o['A_1993_2009']], [round(float(v), 1) for v in o['B_2010_2026']], o.get('nw_t_fark'), 'bayraklı seçilen', o['bayrakli_secilen'])
        return res
    egri = {}; out['portfoy'] = {}
    kos('baz', X)
    for f in ('uy_ic', 'uy_ic_eski', 'mc_ic', 'rsi30'):
        Y = X.assign(hk=X.hk + np.where(X[f], 1e6, 0)); kos(f'{f} öne', Y, f)
        kos(f'{f} risk ×1,5', X, f, 1.5)
        kos(f'yalnız {f}', X[X[f]], f)
        kos(f'{f} at', X[~X[f]])
        for r in range(3):
            pf = f'pl_{f}_{r}'; Z = X.assign(**{pf: plasebo_bayrak(X, f, 10 * r + 1)})
            kos(f'plasebo {f} öne {r}', Z.assign(hk=Z.hk + np.where(Z[pf], 1e6, 0)), pf)
            kos(f'plasebo {f} risk ×1,5 {r}', Z, pf, 1.5)
    kos('neg10 at', X[~X.neg10])
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_rsi_kirilim.json'))
    print('süre sn', round(time.time() - t0))
