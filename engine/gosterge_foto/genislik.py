"""A bölümü (PLAN.md): genişlik olayları. Kullanım: python3 genislik.py <sp.pkl> <endeks.pkl>. Çıktı: sonuc_genislik.json, genislik.csv.gz"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
UF = (5, 20, 60, 120)


def genislik(C, ix):
    C = C[C.index.isin(ix)]; m = C.rolling(50).mean(); n = m.notna().sum(axis=1)
    return (((C > m) & m.notna()).sum(axis=1) / n.where(n >= 100) * 100).reindex(ix)


def rsi(c, n=14):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); a = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + u / a.replace(0, np.nan))


def olay(m, ses=20):
    """Koşulun ilk günü; koşul en az `ses` seans susmadan yeni olay sayılmaz."""
    out = []; son = -10 ** 9
    for i in np.flatnonzero(np.asarray(m, bool)):
        if i - son > ses: out.append(i)
        son = i
    return np.array(out, int)


def zigzag(c, e=0.10):
    dip, tepe = [], []; yon = 0; t = d = 0
    for i in range(1, len(c)):
        if yon >= 0:
            if c[i] > c[t]: t = i
            elif c[i] <= c[t] * (1 - e): tepe.append(t); yon = -1; d = i
        if yon < 0:
            if c[i] < c[d]: d = i
            elif c[i] >= c[d] * (1 + e): dip.append(d); yon = 1; t = i
    return np.array(dip), np.array(tepe)


def nw_t(X, y, lag):
    ok = np.isfinite(y) & np.isfinite(X).all(axis=1); X, y = X[ok], y[ok]; X = (X - X.mean(0)) / X.std(0); Z = np.c_[np.ones(len(X)), X]
    b = np.linalg.lstsq(Z, y, rcond=None)[0]; u = Z * (y - Z @ b)[:, None]; S = u.T @ u
    for k in range(1, lag + 1):
        g = u[k:].T @ u[:-k]; S += (1 - k / (lag + 1)) * (g + g.T)
    V = np.linalg.inv(Z.T @ Z); se = np.sqrt(np.diag(V @ S @ V)); return round(float(b[1] * 100), 2), round(float(b[1] / se[1]), 2)


if __name__ == '__main__':
    C = pd.read_pickle(sys.argv[1]); E = pd.read_pickle(sys.argv[2]); g = E['^GSPC'].dropna(); g = g[g.index >= '1989-01-01']
    b = genislik(C, g.index); b.rename('b').to_csv(os.path.join(HERE, 'genislik.csv.gz')); k = b.notna() & (g.index >= '1990-01-01'); g_ = g; r = rsi(g)
    m20 = g / g.shift(20) - 1; mn20 = b.rolling(20).min(); mn15 = b.rolling(15).min(); onceki = b.shift(11).rolling(50).min()
    K = {'S1 b<35': b < 35, 'S2 b<25': b < 25, 'S3 25 altından 35 üstüne dönüş': (b > 35) & (b.shift() <= 35) & (mn20 < 25), 'U1 b>84': b > 84, 'U2 b>90': b > 90,
         'U3 84 altına iniş': (b < 84) & (b.shift() >= 84), 'K1 25 altından 15 seansta 50 üstü': (b > 50) & (b.shift() <= 50) & (mn15 < 25),
         'K2 endeks 60g dip, genişlik yüksek dip': (g <= g.rolling(60).min()) & (b >= onceki + 5), 'K3 b<15': b < 15, 'F1 RSI14<30': r < 30, 'F2 endeks 20g −%5': m20 < -0.05}
    c = g.to_numpy(); n = len(c); F = {h: np.r_[c[h:] / c[:-h] - 1, np.full(h, np.nan)] for h in UF}
    kotu = np.array([c[i + 1:i + 61].min() / c[i] - 1 if i + 60 < n else np.nan for i in range(n)]); dip, tepe = zigzag(c); dip = dip[k.to_numpy()[dip]]; tepe = tepe[k.to_numpy()[tepe]]
    bas = int(np.flatnonzero(k.to_numpy())[0]); yil = g.index.year.to_numpy(); rng = np.random.default_rng(7); out = dict(gun=int(k.sum()), dip_sayisi=len(dip), tepe_sayisi=len(tepe), rastgele_gunde_60g_icinde_tepe=round(100 * float(np.mean([((tepe >= q) & (tepe <= q + 60)).any() for q in range(bas, n)])), 1), rastgele_gunde_dip_yakin=round(100 * float(np.mean([np.abs(dip - q).min() <= 10 for q in range(bas, n)])), 1), olaylar={})
    don = {'1990-2007': yil < 2008, '2008-2026': yil >= 2008}; gec = np.arange(n) >= bas
    out['hepsi'] = {h: round(100 * float(np.nanmean(F[h][gec])), 2) for h in UF}; out['hepsi_kotu60_ort'] = round(100 * float(np.nanmean(kotu[gec])), 2); out['hepsi_arti60'] = round(100 * float(np.nanmean((F[60][gec & np.isfinite(F[60])] > 0))), 1)
    for ad, m in K.items():
        i = olay((m & k).to_numpy()); o = dict(n=len(i))
        for h in UF:
            x = F[h][i]; ok = np.isfinite(x); taban = np.nanmean(F[h][gec]); f = float(x[ok].mean() - taban); N = n - bas
            sh = rng.integers(1, N, 2000); ps = np.array([np.nanmean(F[h][bas + (i - bas + s) % N]) for s in sh]) - taban
            o[f'fark{h}'] = round(100 * f, 2); o[f'p{h}'] = round((1 + int((abs(ps) >= abs(f)).sum())) / 2001, 3)
        x = F[60][i]; ok = np.isfinite(x); o['arti60'] = round(100 * float((x[ok] > 0).mean()), 1); o['kotu60_ort'] = round(100 * float(np.nanmean(kotu[i])), 2); o['kotu60_en'] = round(100 * float(np.nanmin(kotu[i])), 1)
        for d, dm_ in don.items():
            j = i[dm_[i]]; o[d] = dict(n=len(j), **{f'fark{h}': round(100 * float(np.nanmean(F[h][j]) - np.nanmean(F[h][gec & dm_])), 2) if len(j) else None for h in (20, 60)})
        o['dip_yakin'] = round(100 * float(np.mean([np.abs(dip - q).min() <= 10 for q in i])), 1); o['yakalanan_dip'] = int(sum(np.abs(i - q).min() <= 10 for q in dip))
        o['tepe_yakin'] = round(100 * float(np.mean([np.abs(tepe - q).min() <= 10 for q in i])), 1); o['60g_icinde_tepe'] = round(100 * float(np.mean([((tepe >= q) & (tepe <= q + 60)).any() for q in i])), 1)
        o['tarihler_son'] = [str(g.index[q].date()) for q in i[-6:]]; out['olaylar'][ad] = o
    X = np.c_[b, r, m20, g / g.rolling(252).max() - 1, g / g.rolling(200).mean() - 1]
    for d, dm_ in {'hepsi': gec, **{a: v & gec for a, v in don.items()}}.items():
        out.setdefault('fiyat_kontrollu', {})[d] = {f'{h}g': dict(zip(('1ss_etki_puan', 'nw_t'), nw_t(X[dm_], F[h][dm_], h))) for h in (20, 60)}
        out.setdefault('yalniz_genislik', {})[d] = {f'{h}g': dict(zip(('1ss_etki_puan', 'nw_t'), nw_t(X[dm_][:, :1], F[h][dm_], h))) for h in (20, 60)}
    json.dump(out, open(os.path.join(HERE, 'sonuc_genislik.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({a: v for a, v in out.items() if a != 'olaylar'}, ensure_ascii=False))
    print(pd.DataFrame({a: {q: (v if not isinstance(v, dict) else f"{v['n']}:{v['fark20']}/{v['fark60']}") for q, v in o.items() if q != 'tarihler_son'} for a, o in out['olaylar'].items()}).T.to_string())
    print({a: o['tarihler_son'] for a, o in out['olaylar'].items()})
