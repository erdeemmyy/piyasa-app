"""Pay dağıtımı sınaması (ölçütler ON_KAYIT.md'de, sonuç görülmeden yazıldı).
Kullanım: python sina.py FIYAT.pkl.gz EK_FIYAT.pkl SONUC_KLASORU [sepet_sayisi]
Yalnız araştırma: getiri oranlarıyla çalışır, uygulamada para hesabı yapmaz."""
import os
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'
import sys, time, warnings, concurrent.futures as cf
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
import riskfolio as rp
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG)
GERI, MALIYET, BOL = 252, 0.001, pd.Timestamp('2018-01-01')
KUT = ['En düşük oynaklık', 'En düşük CVaR', 'Risk eşitleme', 'HRP', 'En yüksek Sharpe']
KENDI = ['A oynaklığa ters', 'B yarı eşit yarı HRP', 'C momentum eğimli', 'D eşit + nakit freni']


def paylar(R):
    """R: son 252 günün getirileri (gün x hisse). Yöntem -> pay dizisi; çözüm bulunamazsa eşit pay ve sayaç."""
    n = R.shape[1]; e = np.full(n, 1 / n); o = {'Eşit pay': e}; hata = 0
    P = rp.Portfolio(returns=R); P.assets_stats(method_mu='hist', method_cov='hist'); P.upperlng = min(1.0, 2 / n)
    def al(f):
        nonlocal hata
        try:
            w = f(); w = None if w is None else w.reindex(R.columns).to_numpy().ravel().clip(0)
            if w is not None and np.isfinite(w).all() and w.sum() > .5: return w / w.sum()
        except Exception: pass
        hata += 1; return e
    o[KUT[0]] = al(lambda: P.optimization(model='Classic', rm='MV', obj='MinRisk', hist=True))
    o[KUT[1]] = al(lambda: P.optimization(model='Classic', rm='CVaR', obj='MinRisk', hist=True))
    o[KUT[2]] = al(lambda: P.rp_optimization(model='Classic', rm='MV', hist=True))
    o[KUT[3]] = al(lambda: rp.HCPortfolio(returns=R).optimization(model='HRP', codependence='pearson', rm='MV', linkage='single', leaf_order=True))
    o[KUT[4]] = al(lambda: P.optimization(model='Classic', rm='MV', obj='Sharpe', rf=0, hist=True))
    iv = 1 / R.std().clip(lower=1e-4).to_numpy(); o[KENDI[0]] = iv / iv.sum(); o[KENDI[1]] = (e + o[KUT[3]]) / 2
    m = (1 + R.iloc[:-21]).prod().rank().to_numpy(); c = .5 + (m - 1) / max(n - 1, 1); o[KENDI[2]] = c / c.sum()
    so = R.iloc[-60:].mean(axis=1).std() * np.sqrt(252); o[KENDI[3]] = e * min(1.0, .25 / so) if so > 0 else e
    return o, hata


def yurut(G, W):
    """G: dönem günlük getirileri; W: başlangıç payları (toplamı <1 ise kalan nakit). Günlük net getiri ve dönem sonu payları."""
    v = W * np.cumprod(1 + G, axis=0); nk = 1 - W.sum(); top = v.sum(axis=1) + nk; r = np.empty(len(G)); r[0] = top[0] - 1; r[1:] = top[1:] / top[:-1] - 1
    return r, v[-1] / top[-1]


def yol(a):
    """Bir sepet yolu: donemler = [(karar_k, bas_k, son_k, hisseler, sabit pay|None)] -> yöntem x gün getirisi."""
    donemler, X, T = a; ti = {t: i for i, t in enumerate(T)}; C, K, son, hata = {}, {}, {}, 0
    for kk, b, s, H, sabit in donemler:
        j = [ti[t] for t in H]; R = pd.DataFrame(np.nan_to_num(X[kk - GERI + 1:kk + 1, j]), columns=H); W, h = paylar(R); hata += h
        if sabit is not None: W['Bugünkü pay'] = np.array([sabit[t] for t in H], float) / sum(sabit[t] for t in H)
        G = np.nan_to_num(X[b:s, j])
        for ad, w in W.items():
            onc = son.get(ad, {}); dev = sum(abs(w[i] - onc.get(t, 0)) for i, t in enumerate(H)) + sum(v for t, v in onc.items() if t not in H)
            r, sw = yurut(G, w); r[0] -= dev * MALIYET; C.setdefault(ad, []).append(r); ek = np.zeros(len(r)); ek[0] = dev * MALIYET; K.setdefault(ad, []).append(ek); son[ad] = dict(zip(H, sw))
    return {ad: np.concatenate(v) for ad, v in C.items()}, hata, {ad: np.concatenate(v) for ad, v in K.items()}


def olc(r):
    c = np.cumprod(1 + r); z = np.maximum.accumulate(np.r_[1, c])[1:]; return c[-1] ** (252 / len(r)) - 1, (c / z - 1).min()


def nw(x, L=20):
    e = x - x.mean(); n = len(x); s = e @ e / n + sum(2 * (1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, L + 1)); return x.mean() / np.sqrt(s / n) if s > 0 else np.nan


def art45(r):
    c = np.r_[1, np.cumprod(1 + r)]; return (c[45:] > c[:-45]).mean() * 100


def ozet(grup, L, gun, taban, EK, spy):
    S = []; g = {ad: np.array([y[ad] for y in L]) for ad in L[0]}; ds = [('tum', slice(None)), ('ilk', gun < BOL), ('son', gun >= BOL)]
    for ad, A in g.items():
        o = dict(grup=grup, yontem=ad)
        A2 = A - np.array([y[ad] for y in EK]); T2 = g[taban] - np.array([y[taban] for y in EK]); q2 = np.array([olc(r)[0] for r in A2]); o.update(iki_kat_yillik=np.median(q2) * 100, iki_kat_fark=np.median(q2 - np.array([olc(r)[0] for r in T2])) * 100, art45=np.median([art45(r) for r in A]), devir_yillik=np.mean([y[ad].sum() for y in EK]) / MALIYET / (len(gun) / 252) * 100)
        for d, m in ds:
            if A[:, m].shape[1] < 250: continue
            q = np.array([olc(r[m]) for r in A]); t = np.array([olc(r[m]) for r in g[taban]]); f = (A[:, m] - g[taban][:, m]).mean(axis=0)
            o.update({f'{d}_yillik': np.median(q[:, 0]) * 100, f'{d}_dusus': np.median(q[:, 1]) * 100, f'{d}_getiri_fark': np.median(q[:, 0] - t[:, 0]) * 100, f'{d}_dusus_fark': np.median(q[:, 1] - t[:, 1]) * 100, f'{d}_t': nw(f) if ad != taban else np.nan})
            if d == 'tum': o['daha_az_dusen_sepet'] = (q[:, 1] > t[:, 1]).mean() * 100
        S.append(o)
    y = olc(spy); S.append(dict(grup=grup, yontem='SPY', tum_yillik=y[0] * 100, tum_dusus=y[1] * 100, art45=art45(spy)))
    return S


if __name__ == '__main__':
    t0 = time.time(); N = int(sys.argv[4]) if len(sys.argv) > 4 else 60; F = pd.read_pickle(sys.argv[1]); E = pd.read_pickle(sys.argv[2]); g = F['SPY'].index; F = {**E, **F}
    T = [t for t in F if t not in ('SPY', 'QQQ')]; A = pd.DataFrame({t: F[t]['Adj Close'] for t in T}).reindex(g); X = A.pct_change(fill_method=None).to_numpy(); dolu = A.notna().to_numpy()
    ce = [k for k in range(1, len(g)) if g[k].quarter != g[k - 1].quarter]   # çeyreğin ilk günü; karar bir önceki kapanış, uygulama bu günün kapanışı
    U = pd.read_csv(os.path.join(ENG, 'sinama_abd', 'girdi', 'sp500_uyelik.csv.gz'), parse_dates=['start_date', 'end_date']); U['t'] = U.ticker.str.replace('.', '-', regex=False)
    rng = np.random.default_rng(20261225); IS = {'S&P tüm': [[] for _ in range(N)], 'S&P oynak': [[] for _ in range(N)]}; C0 = [k for k in ce if g[k] >= pd.Timestamp('2010-01-01')]; uc = C0[1:] + [len(g) - 1]
    for k, s in zip(C0, uc):
        if g[k].quarter == 1 or k == C0[0]:
            uy = set(U.t[(U.start_date <= g[k - 1]) & (U.end_date.isna() | (U.end_date > g[k - 1]))]); H = [i for i, t in enumerate(T) if t in uy and dolu[k - GERI:k, i].all()]
            oy = X[k - GERI:k][:, H].std(axis=0); H2 = [H[i] for i in np.argsort(-oy)[:len(H) // 3]]; sec = {'S&P tüm': [[T[i] for i in rng.choice(H, 20, False)] for _ in range(N)], 'S&P oynak': [[T[i] for i in rng.choice(H2, 20, False)] for _ in range(N)]}
        for gr in IS:
            for y in range(N): IS[gr][y].append((k - 1, k + 1, s + 1, sec[gr][y], None))
    import key_pf, agresif_pf
    ELLE = {'Tema': {t: float(v) for t, v in key_pf._W.items()}, 'Agresif': {t: float(v[1]) for t, v in agresif_pf.H.items()}}
    for ad, W in ELLE.items():
        for y0 in (2017, 2024):
            D = []; C1 = [k for k in ce if g[k].year >= y0]
            for k, s in zip(C1, C1[1:] + [len(g) - 1]): D.append((k - 1, k + 1, s + 1, [t for t in W if t in A and dolu[k - GERI:k, T.index(t)].all()], W))
            IS[f'{ad} {y0}'] = [D]; print(ad, y0, 'hisse', len(D[0][3]), '->', len(D[-1][3]), '/', len(W))
    sp = F['SPY']['Adj Close'].pct_change(fill_method=None).fillna(0); YOL = {}; S = []; ex = cf.ProcessPoolExecutor(4)
    isler = {gr: [ex.submit(yol, (D, X, T)) for D in L] for gr, L in IS.items()}
    for gr, L in isler.items():
        q = [f.result() for f in L]; D = IS[gr][0]; gun = g[np.concatenate([np.arange(b, s) for _, b, s, _, _ in D])]
        S += ozet(gr, [x[0] for x in q], gun, 'Eşit pay' if gr.startswith('S&P') else 'Bugünkü pay', [x[2] for x in q], sp.reindex(gun).to_numpy()); YOL[gr] = pd.DataFrame({a: np.mean([x[0][a] for x in q], axis=0) for a in q[0][0]}, index=gun); print(gr, 'çözülemeyen', sum(x[1] for x in q), '/', len(D) * len(q) * 5, round(time.time() - t0), 'sn', flush=True)
    S = pd.DataFrame(S); os.makedirs(sys.argv[3], exist_ok=True); S.to_csv(os.path.join(sys.argv[3], 'sonuc.csv'), index=False); pd.set_option('display.width', 330); pd.set_option('display.max_columns', 30); print(S.round(1).to_string())
    for y in ('2017', '2024'): print('Tema-Agresif bağıntı', y, round(YOL['Tema ' + y]['Bugünkü pay'].corr(YOL['Agresif ' + y]['Bugünkü pay']), 2))
