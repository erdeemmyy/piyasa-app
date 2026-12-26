"""Açığa satış sınaması, 3. adım: canlı kuralın AL adaylarında (canli_havuz) açığa satışın etkisi + oynaklık denetimi.
Kullanım: python kirilim.py FIYAT.pkl.gz PANEL.pkl SONUC_KLASORU"""
import sys, os
import numpy as np, pandas as pd
from sina import nw, BOL
HERE = os.path.dirname(os.path.abspath(__file__)); SA = os.path.join(os.path.dirname(HERE), 'sinama_abd')


def olaylar(F, S):
    g = F['SPY'].index
    X = pd.concat([pd.read_csv(os.path.join(SA, f), parse_dates=['gun']) for f in ('canli_havuz.csv.gz', 'canli_havuz_f1.csv.gz', 'canli_havuz_f2.csv.gz')])
    X = X.drop_duplicates(['t', 'gun']); X = X[X.gun.isin(g) & X.t.isin(F) & (X.gun >= S.gun.min())].copy(); X['k'] = g.searchsorted(X.gun)
    X['sira'] = X.groupby('gun').hk.rank(ascending=False, method='first')
    for h in (10, 60): X[f'g{h}'] = np.nan
    X['r10'] = np.nan
    for t, q in X.groupby('t'):
        c = F[t]['Adj Close'].reindex(g).ffill().to_numpy(); k = q.k.to_numpy()
        for h in (10, 60):
            v = k + 1 + h < len(g); y = np.full(len(q), np.nan); y[v] = c[k[v] + 1 + h] / c[k[v] + 1] - 1; X.loc[X.t == t, f'g{h}'] = y
    X['r10'] = X.g10 / ((X.entry - X.stop) / X.entry).where(lambda r: r > .005)
    P = S[['t', 'gun', 'oran', 'kapat', 'deg', 'zirve']].rename(columns=dict(gun='rapor')).sort_values('rapor')
    X['t'] = X.t.astype(object); X['gun'] = X.gun.astype('datetime64[ns]')
    return pd.merge_asof(X.sort_values('gun'), P, left_on='gun', right_on='rapor', by='t', tolerance=pd.Timedelta('30D')).reset_index(drop=True)


def ayir(X, c, kol, lo=1 / 3, hi=2 / 3):
    q = X[X[c].notna() & X[kol].notna()].copy(); q['ay'] = q.gun.dt.to_period('M'); q['x'] = q[kol] - (q.groupby('gun')[kol].transform('mean') if kol != 'r10' else 0)
    r = q.groupby('ay')[c].rank(pct=True); d = (q[r > hi].groupby('ay').x.mean() - q[r <= lo].groupby('ay').x.mean()).dropna(); d.index = d.index.to_timestamp()
    o = dict(n=len(q), yuksek_ham=q[r > hi][kol].mean(), dusuk_ham=q[r <= lo][kol].mean())
    for ad, x in (('tum', d), ('ilk', d[d.index < BOL]), ('son', d[d.index >= BOL])): o[ad], o['t_' + ad], _ = nw(x, 3 if kol == 'g60' else 1)
    return o


if __name__ == '__main__':
    F = pd.read_pickle(sys.argv[1]); S = pd.read_pickle(sys.argv[2]); X = olaylar(F, S); print('olay', len(X), 'eşleşen', X.oran.notna().sum(), X.kaynak.value_counts().head(8).to_dict())
    R = []
    for alt, q in (('hepsi', X), ('yalnız kırılım', X[X.kaynak.str.contains('ırılım|kirilim', case=False)]), ('hacimde ilk 3', X[X.sira <= 3])):
        if len(q) < 300: print(alt, 'az olay', len(q)); continue
        for c in ('oran', 'kapat', 'deg'):
            for kol in ('g10', 'g60', 'r10'): R.append(dict(alt=alt, olcu=c, sonuc=kol, **ayir(q, c, kol)))
    R = pd.DataFrame(R); R.to_csv(os.path.join(sys.argv[3], 'kirilim.csv'), index=False); pd.set_option('display.width', 220); print(R.round(4).to_string())
    # Sonradan eklenen denetim: aynı gün, aynı oynaklık beşte birindeki hisselerle eşleştirme (biz ve S&P)
    g = F['SPY'].index; T = sorted(S.t.unique()); Z = pd.DataFrame({t: F[t]['Adj Close'] for t in T}).reindex(g).pct_change(fill_method=None).rolling(60, min_periods=40).std()
    S['oyn'] = Z.to_numpy()[S.kp, pd.Series(range(len(T)), index=T)[S.t].to_numpy()]; E = []
    for gr in ('biz', 'sp'):
        P = S[S[gr] & S.oran.notna() & S.oyn.notna() & S.g120.notna()].copy(); P['b'] = np.ceil(P.groupby('gun').oyn.rank(pct=True) * 10); ust = P.groupby('gun').oran.rank(pct=True) > .9
        for ad, s in (('oran>%20', P.oran > .2), ('oran üst %10', ust)):
            if s.sum() < 500: continue
            for kol in ('g120', 'dus'):
                b = P[~s].groupby(['gun', 'b'])[kol].mean().rename('taban'); q = P[s].join(b, on=['gun', 'b']); d = (q[kol] - q.taban).groupby(q.gun).mean().dropna()
                m = P[s].groupby('gun')[kol].median().mean(), P[~s].groupby('gun')[kol].median().mean()
                E.append(dict(grup=gr, aday=ad, olcu=kol, esit_oynaklik_fark=nw(d, 12)[0], t=nw(d, 12)[1], ilk=d[d.index < BOL].mean(), son=d[d.index >= BOL].mean(), ortanca_secilen=m[0], ortanca_gerisi=m[1]))
    E = pd.DataFrame(E); E.to_csv(os.path.join(sys.argv[3], 'oynaklik.csv'), index=False); print(E.round(3).to_string())
