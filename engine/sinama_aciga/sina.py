"""Açığa satış sınaması, 2. adım (ölçütler ON_KAYIT.md'de, veri görülmeden yazıldı).
Kullanım: python sina.py FIYAT.pkl.gz TEMEL.pkl.gz ACIGA.csv.gz SONUC_KLASORU"""
import sys, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG)
from wl_list import WL, SCAN
GECIKME = 9; UFUK = (60, 120, 250); BOL = pd.Timestamp('2022-01-01')


def nw(x, L):
    """Ortalama ve Newey-West t."""
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    if n < 8: return np.nan, np.nan, n
    e = x - x.mean(); s = e @ e / n
    for k in range(1, min(L, n - 1) + 1): s += 2 * (1 - k / (L + 1)) * (e[k:] @ e[:-k]) / n
    return x.mean(), x.mean() / np.sqrt(s / n) if s > 0 else np.nan, n


def panel(F, TM, S):
    g = F['SPY'].index; T = [t for t in F if t not in ('SPY', 'QQQ')]
    al = lambda k: pd.DataFrame({t: F[t][k] for t in T}).reindex(g)
    AC, C, V, B = al('Adj Close'), al('Close'), al('Volume'), al('Stock Splits')
    b = B.where(B > 0, 1.0).fillna(1.0)
    # carpan[gün] = o günden SONRAKİ bölünmelerin çarpımı (gün dahil değil)
    car = b[::-1].cumprod()[::-1].shift(-1).fillna(1.0)
    ACf = AC.ffill(); m50 = C.rolling(50, min_periods=50).max(); o200 = C.rolling(200, min_periods=200).mean(); v20 = V.rolling(20, min_periods=15).mean()
    S = S.copy(); S['takas'] = pd.to_datetime(S.takas); p0 = g.searchsorted(S.takas, side='right') - 1
    S['tp'] = p0; S['kp'] = p0 + GECIKME; S = S[(S.tp >= 0) & (S.kp + 1 < len(g))].copy()
    ci = pd.Series(range(len(T)), index=T); j = ci[S.t].to_numpy(); k = S.kp.to_numpy()
    al2 = lambda X, i: X.to_numpy()[i, j]
    S['acik_d'] = S.acik * al2(car, S.tp.to_numpy()); S['gun'] = g[k]
    TM = TM[['t', 'filed', 'shares']].dropna().copy(); TM['filed'] = pd.to_datetime(TM.filed); TM = TM[TM.shares > 0]
    fp = np.clip(g.searchsorted(TM.filed, side='right') - 1, 0, None); ok = TM.t.isin(ci.index); TM, fp = TM[ok], fp[ok]
    TM['pay_d'] = TM.shares * car.to_numpy()[fp, ci[TM.t].to_numpy()]
    S['t'] = S.t.astype(object); TM['t'] = TM.t.astype(object); S['gun'] = S.gun.astype('datetime64[ns]'); TM['filed'] = TM.filed.astype('datetime64[ns]')
    S = pd.merge_asof(S.sort_values('gun'), TM.sort_values('filed')[['t', 'filed', 'pay_d']], left_on='gun', right_on='filed', by='t', tolerance=pd.Timedelta('400D'), allow_exact_matches=False)
    j = ci[S.t].to_numpy(); k = S.kp.to_numpy()
    S['oran'] = S.acik_d / S.pay_d; S.loc[(S.oran > 1) | (S.oran <= 0), 'oran'] = np.nan
    S['kapat'] = S.acik_d / al2(v20, k); S.loc[~np.isfinite(S.kapat), 'kapat'] = np.nan
    S['zirve'] = al2(C, k) >= al2(m50, k); S['alt200'] = al2(C, k) < al2(o200, k)
    S = S.sort_values(['t', 'takas']); q = S.groupby('t'); r = S.acik_d / q.acik_d.shift(2) - 1; S['deg'] = r.where((q.tp.diff(2) <= 35) & np.isfinite(r))
    j = ci[S.t].to_numpy(); k = S.kp.to_numpy(); e = al2(AC, k + 1); Cn = ACf.to_numpy()
    for h in UFUK:
        i = k + 1 + h; var = i < len(g); x = np.full(len(S), np.nan); x[var] = Cn[i[var], j[var]] / e[var] - 1; S[f'g{h}'] = x
        dip = AC[::-1].rolling(h, min_periods=1).min()[::-1].shift(-1).to_numpy() if h == 120 else None
        if h == 120: S['dus'] = np.where(var, (dip[k + 1, j] / e - 1 < -.40).astype(float), np.nan)
    S = S[np.isfinite(e)]
    U = pd.read_csv(os.path.join(ENG, 'sinama_abd', 'girdi', 'sp500_uyelik.csv.gz'), parse_dates=['start_date', 'end_date']); U['t'] = U.ticker.str.replace('.', '-', regex=False)
    M = S[['t', 'gun']].reset_index().merge(U[['t', 'start_date', 'end_date']], on='t'); M = M[(M.gun >= M.start_date) & (M.end_date.isna() | (M.gun < M.end_date))]
    S['sp'] = S.index.isin(M['index']); S['biz'] = S.t.isin(set(WL) | set(SCAN))
    return S


def fark(S, sec, kol, h, enaz=5):
    """Gün başına: seçilenlerin ortalaması − gerisinin ortalaması."""
    q = S[S[kol].notna()]; s = sec[q.index]; o = {}
    a = q[s].groupby('gun')[kol].agg(['mean', 'size']); b = q[~s].groupby('gun')[kol].mean()
    a = a[a['size'] >= enaz]; d = (a['mean'] - b).dropna(); L = max(1, h // 10)
    for ad, x in (('tum', d), ('ilk', d[d.index < BOL]), ('son', d[d.index >= BOL])): o[ad], o['t_' + ad], o['n_' + ad] = nw(x, L)
    o['secilen'] = a['mean'].reindex(d.index).mean(); o['gerisi'] = b.reindex(d.index).mean(); o['hisse_gun'] = a['size'].reindex(d.index).mean()
    return o


if __name__ == '__main__':
    F = pd.read_pickle(sys.argv[1]); S = panel(F, pd.read_pickle(sys.argv[2]), pd.read_csv(sys.argv[3])); os.makedirs(sys.argv[4], exist_ok=True); S.to_pickle(os.path.join(sys.argv[4], 'panel.pkl')); R = []
    for grup in ('biz', 'sp'):
        P = S[S[grup]].copy(); print(grup, len(P), P.t.nunique(), 'oran var', round(P.oran.notna().mean(), 3), '>%20 pay', round((P.oran > .2).mean(), 3), P.gun.min().date(), P.gun.max().date())
        ust = lambda c, p: P.groupby('gun')[c].rank(pct=True) > p
        K = {'1 oran>%20': (P.oran > .2, P.oran.notna()), '1b oran üst %10': (ust('oran', .9), P.oran.notna()), 'A kapatma süresi üst %10': (ust('kapat', .9), P.kapat.notna()),
             'B açık en çok artan %10': (ust('deg', .9), P.deg.notna()), 'B açık en çok azalan %10': (P.groupby('gun').deg.rank(pct=True) <= .1, P.deg.notna()),
             'C oran üst %10 + 50g zirve': (ust('oran', .9) & P.zirve, P.oran.notna()), 'D açık artan + 200g altı': ((P.deg > 0) & P.alt200, P.deg.notna())}
        for ad, (s, var) in K.items():
            for kol, h in (('g60', 60), ('g120', 120), ('g250', 250), ('dus', 120)): R.append(dict(grup=grup, aday=ad, olcu=kol, **fark(P[var], s, kol, h)))
    R = pd.DataFrame(R); os.makedirs(sys.argv[4], exist_ok=True); R.to_csv(os.path.join(sys.argv[4], 'uzun.csv'), index=False)
    pd.set_option('display.width', 250); f = R.copy(); y = ['tum', 'ilk', 'son', 'secilen', 'gerisi']; f[y] = (f[y] * 100).round(1); print(f.round(1).to_string())
