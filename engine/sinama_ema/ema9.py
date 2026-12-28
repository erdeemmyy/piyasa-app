"""Sınama 56 / 1a, F1, 2b, 2c: tek başına EMA9 dönüşü alımı, ortalama uzunluğu (F1) ve hisselerde EMA50 tepkisinde açığa satış. Tanım ON_KAYIT.md.
Kullanım: ema9.py hazirla u0|u2|u3b   →   ema9.py uzun|f1|kisa u0|u2|u3b"""
import ortak_ema as oe, ortak as o, sys, numpy as np, pandas as pd
import kisa_etf as KE
from ema9_donus import donus
u = sys.argv[2]; is_ = sys.argv[1]
G0 = pd.read_pickle(o.VER + '/gspc.pkl')   # 1993 öncesi piyasa: ^GSPC (temettüsüz), sonrası SPY; yalnız takvim, beta ve kapı için
D = o.yukle(u); T = [t for t in D if t not in ('SPY', 'QQQ')]; G = G0.index
SPYK = pd.Series(G0.Close < oe.ema(G0.Close, 50), G)
if u == 'u2':
    DU = pd.read_csv(o.HER + 'sp500_fiyat_durum.csv.gz', parse_dates=['bas', 'bit']); UY = {t: np.zeros(len(G), bool) for t in T}
    for r in DU[DU.fiyatli].itertuples():
        if r.t in UY: UY[r.t] |= np.asarray((G >= r.bas) & ((G < r.bit) if r.bit == r.bit else True))


def evren(t):
    d = D[t]; d = d[d.index.isin(G)]; ok = o.evren_vek(d, G0) & (np.arange(len(d)) >= 300) & ((d.Close * d.Volume).rolling(20).mean().to_numpy() >= 2e7)
    if u == 'u2': ok &= pd.Series(UY[t], G).reindex(d.index).to_numpy()
    return t, d, pd.Series(ok, d.index)


def isle(a):
    t, d, ok, m = a; out = []; g = d.index
    if m[0] == 'uzun':
        J, S, E = donus(d, *m[1:]); w = ok.to_numpy()[J]; k = RS[t].reindex(g).to_numpy(); q = w & (k[J] >= .8); J, S = J[q], S[q]
        return oe.islem(t, d, J, S, 1, E, 10 ** 6, 3.0, dict(rs=k))
    J, st, E, A = KE.hazir(d); q = ok.to_numpy()[J]; return oe.islem(t, d, J[q], st[q], -1, E, 20, 3.0, dict(rs=(A / d.Close).to_numpy()))


def fark(X, h=10, FM=None):
    """Aynı gün, aynı grup (evren şartını sağlayan bütün hisseler) ortalamasına göre h günlük getiri farkı."""
    FM = FM or globals()['FM']; o_ = {}; A = FW[h].to_numpy()
    for p, (a, z) in oe.P.items():
        y = X[(X.gun >= a) & (X.gun <= z)]; f = A[G.get_indexer(y.gun), FW[h].columns.get_indexer(y.t)]; r = oe.t_ay(f - FM[h].reindex(y.gun).to_numpy(), y.gun); o_[p] = f"{100 * r['ort']:+.2f}% (t {r['t']:+.1f}, n {r['n']})"
    return o_


IR = oe.irx(G)
EVL = [evren(t) for t in T]; del D   # tek süreç: bellek ortak
KP = {t: d.Close.to_dict() for t, d, s in EVL}
M63 = pd.DataFrame({t: d.Close.pct_change(63).where(s).reindex(G) for t, d, s in EVL}); RSm = M63.rank(axis=1, pct=True); RS = {t: RSm[t] for t in T}
LID = pd.DataFrame({t: (d.Close > oe.ema(d.Close, 50)) & (oe.ema(d.Close, 21) > oe.ema(d.Close, 50)) for t, d, s in EVL}).reindex(G).eq(True) & (RSm >= .8)   # aynı gün yükselen trenddeki lider hisseler
FW = {}; FM = {}; FL = {}
for h in (10, 20): X = pd.DataFrame({t: (d.Close.shift(-h) / d.Open.shift(-1) - 1).reindex(G) for t, d, s in EVL}); FW[h] = X; FM[h] = X.where(M63.notna()).mean(axis=1); FL[h] = X.where(LID).mean(axis=1)


def topla(m):
    X = pd.DataFrame([k for t, d, s in EVL for k in isle((t, d, s, m))])
    X['m63'] = M63.to_numpy()[G.get_indexer(X.gun), M63.columns.get_indexer(X.t)]; X['h1_t'] = [None if pd.isna(v) else v for v in X.h1_t.astype(object)]; return oe.R_ekle(X, .002, .03)


def ilk(X, n, key): X = X.sort_values(['gun', key], ascending=[True, False]); X['sira'] = X.groupby('gun').cumcount(); return X[X.sira < n]


def yaz(ad, X, risk, C, od=0.0, maliyet=('0.002', '0.004')):
    print('##', u, ad); [print('  ', p, v) for p, v in oe.Rtab(X).items()]; print('   gruba göre 10 gün', fark(X)); print('   gruba göre 20 gün', fark(X, 20)); (X.side > 0).all() and print('   aynı gün trenddeki liderlere göre 10 / 20 gün', fark(X, 10, FL), fark(X, 20, FL))
    for m in maliyet:
        c, n, atl = oe.pf(X.assign(odunc=od), KP, G, IR, m, risk, bas='1990-01-02' if u != 'u3b' else '2009-12-31'); print(f'   portföy risk {risk} maliyet {m}', {p: tuple(round(float(x), 1) for x in oe.ist(c, *z)) for p, z in oe.P.items()}, 'n', n, 'atlanan', atl, '45g artı %', round(oe.art45(c)), flush=True)
        if m == '0.002': C[ad] = c


if __name__ == '__main__':
    C = {}
    if is_ == 'uzun':
        if u == 'u0':   # gönderideki örnekler: tanım bunları yakalıyor mu
            for t in ('DELL', 'MRVL', 'ARM'):
                if t in RS: d, ok = next((d, s) for a, d, s in EVL if a == t); J, S, E = donus(d); print('   örnek', t, '2026 dönüş günleri:', [str(d.index[j].date()) for j in J if d.index[j] >= pd.Timestamp('2026-01-01') and RS[t].get(d.index[j], 0) >= .8])
        X = [];
        for t, d, ok in EVL:
            J, S, E = donus(d); k = RS[t].reindex(d.index).to_numpy()[J]; m = M63[t].reindex(d.index).to_numpy()[J]; q = ok.to_numpy()[J] & (k >= .8); X.append(pd.DataFrame(dict(t=t, gun=d.index[J[q]], stop=S[q], m63=m[q])))
        pd.concat(X).to_pickle(f'{o.VER}/sin_{u}.pkl'); X = topla(('uzun', 9, False)); X.to_pickle(f'{o.VER}/uz_{u}{oe.EKAD}.pkl'); yaz('1a ilk 3', ilk(X, 3, 'm63'), '0.005', C); yaz('1a ilk 5', ilk(X, 5, 'm63'), '0.005', C, maliyet=('0.002',)); yaz('1a ilk 3, risk %1', ilk(X, 3, 'm63'), '0.01', C, maliyet=('0.002',))
    if is_ == 'f1':
        for n, s in [x for x in ((5, False), (7, False), (9, False), (9, True), (12, False), (15, False), (21, False)) if len(sys.argv) < 4 or (x[0] % 2 == 1) == (sys.argv[3] == 'tek')]: yaz(f"F1 {'SMA' if s else 'EMA'}{n}", ilk(topla(('uzun', n, s)), 3, 'm63'), '0.005', C, maliyet=('0.002',))
    if is_ == 'kisa':
        KE.TANIM = sys.argv[3] if len(sys.argv) > 3 else None; X = topla(('kisa',)); X.to_pickle(f"{o.VER}/ks_{u}{KE.TANIM or ''}{oe.EKAD}.pkl"); yaz('2b hisse ilk 3', ilk(X, 3, 'rs'), '0.005', C, .03); y = X[SPYK.reindex(X.gun).to_numpy(bool)]; yaz('2c SPY<EMA50 ilk 3', ilk(y, 3, 'rs'), '0.005', C, .03)
    pd.to_pickle(C, f"{o.VER}/c_{is_}_{u}{KE.TANIM or ''}{oe.EKAD}.pkl")
