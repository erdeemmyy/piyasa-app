"""Uzun vade ayrıntılı sınama (19 Ara 2026). Aylık panel: SEC o gün bilinen temel veri + Yahoo fiyat/hacim.
Ölçüt sınaması (Spearman IC, Newey-West t), beşte bir dilim portföyleri ve kural simülasyonları."""
import numpy as np, pandas as pd

def nw_t(x, L):
    x = np.asarray(pd.Series(x).dropna(), float); n = len(x)
    if n < 8: return np.nan
    e = x - x.mean(); v = e @ e / n
    for l in range(1, min(L, n - 1) + 1): v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return x.mean() / np.sqrt(v / n)

def fiyat_ozellik(P):
    rows = []
    for t, p in P.items():
        a = p['Adj Close'].astype(float); c = p['Close'].astype(float); vol = p['Volume'].astype(float)
        r = a.pct_change()
        sma200 = a.rolling(200).mean(); hi = a.rolling(252).max()
        v63 = vol.rolling(63).mean(); v189p = vol.shift(63).rolling(189).mean()
        upv = (vol.where(r > 0, 0)).rolling(63).sum() / vol.rolling(63).sum()
        dv = (c * vol).rolling(63).median(); sd = r.rolling(63).std() * np.sqrt(252)
        d = pd.DataFrame(dict(px=a, s200=sma200, hi=hi, akis_k=v63 / v189p, upv=upv, dvol=dv, vol=sd))
        g = r.clip(lower=0).rolling(14).mean(); l = (-r.clip(upper=0)).rolling(14).mean(); d['rsi'] = 100 - 100 / (1 + g / l)
        m = d.resample('ME').last()
        m['ret1f'] = m.px.shift(-1) / m.px - 1
        m['ret12f'] = m.px.shift(-12) / m.px - 1
        m['mom12_1'] = m.px.shift(1) / m.px.shift(12) - 1
        m['mom6'] = m.px / m.px.shift(6) - 1
        m['ret1'] = m.px / m.px.shift(1) - 1
        m['hi52'] = m.px / m.hi - 1
        m['ust200'] = (m.px > m.s200).astype(float)
        m['akis'] = ((m.akis_k >= 1.3) & (m.upv > 0.5)).astype(float)
        m['t'] = t; rows.append(m.reset_index().rename(columns={'Date': 'tarih', 'index': 'tarih'}))
    return pd.concat(rows, ignore_index=True)

DONEM = [('2011-2014', 2011, 2014), ('2015-2018', 2015, 2018), ('2019-2022', 2019, 2022), ('2023-2026', 2023, 2026)]

def ic_tablo(X, cols, h='ret1f', L=2, minn=40):
    out = []
    for c, yon in cols.items():
        s = []
        for d, g in X.groupby('tarih'):
            g = g[[c, h]].dropna()
            if len(g) < minn: continue
            s.append((d, g[c].rank().corr(g[h].rank()) * yon))
        s = pd.Series(dict(s)).sort_index()
        row = dict(olcut=c, ay=len(s), ic=s.mean(), t_nw=nw_t(s, L))
        for ad, a, b in DONEM:
            ss = s[(s.index.year >= a) & (s.index.year <= b)]
            row[f'ic {ad}'] = ss.mean(); row[f't {ad}'] = nw_t(ss, L)
        out.append(row)
    return pd.DataFrame(out)

def ozet(r, bench=None, L=2):
    """r: aylık getiri serisi. bench: aynı indeksli kıyas serisi."""
    r = r.dropna(); n = len(r)
    if n < 12: return {}
    eq = (1 + r).cumprod(); cagr = eq.iloc[-1] ** (12 / n) - 1; dd = (eq / eq.cummax() - 1).min()
    o = dict(ay=n, yillik=cagr * 100, en_buyuk_dusus=dd * 100)
    if bench is not None:
        b = bench.reindex(r.index); ex = r - b
        be = (1 + b).cumprod(); bc = be.iloc[-1] ** (12 / n) - 1
        o.update(kiyas_yillik=bc * 100, fazla_yillik=(cagr - bc) * 100, t_nw=nw_t(ex, L))
    return o

def donemli(r, bench, L=2):
    out = {'tümü': ozet(r, bench, L)}
    for ad, a, b in DONEM:
        m = (r.index.year >= a) & (r.index.year <= b); out[ad] = ozet(r[m], bench, L)
    return out

def dilim(X, col, yon=1, q=5, minn=40):
    """her ay col'e göre beşte bir dilim; üst dilim eşit ağırlıklı ret1f. Döner: üst, alt, evren serileri."""
    top, bot, uni = {}, {}, {}
    for d, g in X.groupby('tarih'):
        g = g[[col, 'ret1f']].dropna()
        if len(g) < minn: continue
        k = g[col].rank(pct=True) * yon if yon > 0 else (1 - g[col].rank(pct=True))
        top[d] = g.ret1f[k > 1 - 1 / q].mean(); bot[d] = g.ret1f[k <= 1 / q].mean(); uni[d] = g.ret1f.mean()
    S = lambda x: pd.Series(x).sort_index()
    return S(top), S(bot), S(uni)

def simule(X, skor, N=20, giris=None, cikis=None, agirlik='esit', filtre=None, stop=None, maliyet=0.002, tampon=2.0, katki=None):
    """Aylık kural simülasyonu.
    skor: X sütun adı (yüksek iyi). giris(g): uygun satırlar maskesi. cikis(row): True → sat.
    Tutulanlar: çıkış koşulu ya da sıra tampon*N dışına düşünce satılır (cikis None ise yalnız sıra). Boş yerlere en yüksek skorlu uygunlar.
    agirlik: esit | tersvol | skor. filtre(d): 0..1 arası hisse payı (gerisi nakit, getiri 0). stop: girişten bu oranda düşünce sat (ay sonu).
    maliyet: alım+satım toplam oranı (yarısı her yönde)."""
    held = {}; rets = {}; dev = []
    for d, g in X.groupby('tarih'):
        g = g.set_index('t'); g = g[g[skor].notna()]
        if len(g) < 40: continue
        rk = g[skor].rank(ascending=False)
        # çıkışlar
        sat = []
        for t, e in held.items():
            if t not in g.index: sat.append(t); continue
            row = g.loc[t]
            if cikis is not None and cikis(row): sat.append(t); continue
            if cikis is None and rk[t] > tampon * N: sat.append(t); continue
            if stop is not None and row.px / e < 1 - stop: sat.append(t); continue
        for t in sat: held.pop(t)
        el = g if giris is None else g[giris(g)]
        aday = [t for t in el.sort_values(skor, ascending=False).index if t not in held]
        yeni = aday[:max(0, N - len(held))]
        for t in yeni: held[t] = g.loc[t, 'px']
        h = [t for t in held if t in g.index]
        if not h: rets[d] = 0.0; dev.append(0.0); continue
        w = pd.Series(1.0, index=h)
        if agirlik == 'tersvol': w = 1 / g.loc[h, 'vol'].clip(lower=0.1).fillna(0.4)
        if agirlik == 'skor': w = g.loc[h, skor] - g[skor].min() + 1e-9
        w = w / w.sum()
        pay = 1.0 if filtre is None else filtre(d)
        c_ = w * g.loc[h, 'ret1f'].fillna(0) * pay
        if katki is not None:
            for t_, v_ in c_.items(): katki[t_] = katki.get(t_, 0.0) + v_
        r = c_.sum()
        turn = (len(sat) + len(yeni)) / max(N, 1)
        rets[d] = r - turn * maliyet / 2  # her satış ve her alım maliyet/2
        dev.append(turn)
    return pd.Series(rets).sort_index(), float(np.mean(dev)) * 12
