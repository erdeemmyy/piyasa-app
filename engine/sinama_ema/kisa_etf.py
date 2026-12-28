"""Sınama 56 / 2a, 2d, 2e: EMA50 kaybı sonrası ilk tepkide açığa satış, ETF'ler. Tanım ON_KAYIT.md."""
import ortak_ema as o, numpy as np, pandas as pd, json
from numba import njit
D = pd.read_pickle(o.VER + '/ek.pkl'); G = D['SPY'].index; SPY = D['SPY'].Close
ETF = 'XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY SMH IBB XBI KRE XOP OIH XME GDX GDXJ ITB XHB XRT IYT KWEB TAN URA'.split()
FON = [t for t in D if t.startswith('F') and len(t) == 5]
KAL = {'SMH': ('SOXL', 'SOXS'), 'GDX': ('NUGT', 'DUST'), 'XLF': ('FAS', 'FAZ'), 'XLK': ('TECL', 'TECS'), 'QQQ': ('TQQQ', 'SQQQ'), 'IWM': ('TNA', 'TZA'), 'XBI': ('LABU', 'LABD'), 'XLE': ('ERX', 'ERY')}


@njit(cache=True)
def sinyal(H, C, E, A, bas=60, bak=40):
    N = len(C); S = np.zeros(N, np.bool_); u = C > E; ky = -1; derin = False
    for i in range(max(bas, 26), N):
        if u[i - 1] and not u[i]:
            ky = i if u[i - 25:i].sum() >= 20 else -1; derin = False
        elif u[i]: ky = -1 if not u[i - 1] or ky < 0 else ky
        if ky < 0 or i - ky > bak: continue
        if derin and H[i] >= E[i] - .25 * A[i] and C[i] < E[i] and C[i] < C[i - 1]: S[i] = True; ky = -1; continue
        if C[i] <= E[i] - A[i]: derin = True
    return S


def sinyal_gevsek(H, C, E, A, dusen):
    a = pd.Series(C < E).rolling(10).sum().to_numpy() >= 5; b = a & (H >= E - .25 * A) & (C < E) & (C < np.r_[np.nan, C[:-1]]); b[:76] = False
    if dusen: b &= E < np.r_[np.full(5, np.nan), E[:-5]]
    S = np.zeros(len(C), bool); son = -99
    for j in np.flatnonzero(b):
        if j - son > 5: S[j] = True; son = j
    return S


TANIM = None   # None: ön kayıttaki tanım; 'gevsek' / 'dusen': ek tanım 2g / 2h


def kat(x, g): return 2 if x in ('NUGT', 'DUST', 'ERX', 'ERY') and g >= pd.Timestamp('2020-04-01') else 3   # Direxion 31 Mart 2020'de bu dördünü 3x'ten 2x'e indirdi


def hazir(d, n=50, yontem='ema'):
    if (d.High == d.Low).mean() > .9: d = d.assign(High=d.Close.rolling(2).max())   # fon: yalnız kapanış var; tepki tepesi = dün ve bugün kapanışının büyüğü
    E = (o.ema(d.Close, n) if yontem == 'ema' else d.Close.rolling(n).mean()); A = o.atr(d); S = sinyal_gevsek(*(x.to_numpy(float) for x in (d.High, d.Close, E, A)), TANIM == 'dusen') if TANIM else sinyal(d.High.to_numpy(float), d.Close.to_numpy(float), E.to_numpy(float), A.to_numpy(float), max(60, n + 26)); J = np.flatnonzero(S)
    st = np.maximum(d.High.rolling(5).max(), E) + .5 * A; return J, st.to_numpy()[J], E.to_numpy(), A


def uret(T, n=50, yontem='ema'):
    L = []
    for t in T: J, st, E, _ = hazir(D[t], n, yontem); L += o.islem(t, D[t], J, st, -1, E, 20, 3.0)
    return pd.DataFrame(L)


def olay(T, liste, h=10):
    """Sinyalden sonra ertesi açılıştan h gün kapanışa getiri − aynı gün grubun ortalaması (eksi = satış için iyi)."""
    F = pd.DataFrame({t: D[t].Close.shift(-h) / D[t].Open.shift(-1) - 1 for t in liste}); m = F.mean(axis=1); o_ = {}
    for p, (a, z) in o.P.items():
        y = T[(T.gun >= a) & (T.gun <= z)]; f = np.array([F[t].get(g, np.nan) for t, g in zip(y.t, y.gun)]); r = o.t_ay(f - m.reindex(y.gun).to_numpy(), y.gun); h_ = o.t_ay(f, y.gun)
        o_[p] = f"ham {100 * h_['ort']:+.2f}% (t {h_['t']:+.1f}), gruba göre {100 * r['ort']:+.2f}% (t {r['t']:+.1f})" if r['n'] >= 20 else r['n']
    return o_


if __name__ == '__main__':
    import sys; TANIM = sys.argv[1] if len(sys.argv) > 1 else None
    b = pd.Series(1 + np.nan_to_num(np.array([o.irx(G)[g] for g in G], float)) / 100 / 252, G).cumprod(); print('yalnız bono', {p: round(float(o.ist(b, *z)[0]), 1) for p, z in o.P.items()})
    IR = o.irx(G); KP = {t: D[t].Close.to_dict() for t in D}; kapi = (SPY < o.ema(SPY, 50)); C = {}
    def rapor(ad, T, od, mal=.002, grup=None):
        T = o.R_ekle(T.copy(), mal, od); print('##', ad); [print('  ', p, v) for p, v in o.Rtab(T).items()]
        if grup: print('   10 gün:', olay(T, grup))
        for r in ('0.005',):
            for m in ('0.002', '0.004'):
                c, n, atl = o.pf(T.assign(odunc=od), KP, G, IR, m, r); c0 = c
                print(f'   portföy risk {r} maliyet {m}:', {p: tuple(round(float(x), 1) for x in o.ist(c, *z)) for p, z in o.P.items()}, 'n', n, 'atlanan', atl, '45g artı %', round(o.art45(c)))
                if m == '0.002': C[ad + ' ' + r] = c
        return T
    T = uret(ETF); rapor('2a ETF', T, .01, grup=ETF); rapor('2c ETF, SPY<EMA50', T[kapi.reindex(T.gun).to_numpy()], .01, grup=ETF)
    rapor('2a altın/gümüş', uret(['GLD', 'SLV', 'GDX', 'GDXJ']), .01); rapor('2a SMA50 ile', uret(ETF, yontem='sma'), .01, grup=ETF)
    F = uret(FON); rapor('2e Fidelity sektör fonları', F, .01, grup=FON); rapor('2e SPY<EMA50', F[kapi.reindex(F.gun).fillna(False).to_numpy(bool)], .01, grup=FON)
    for yon, ad in ((0, '2d 3x ETF açığa satış'), (1, '2d ters ETF alış'), (2, '2d aynı sinyal 1x ana ETF')):
        L = []; ideal = []
        for a, (uz, te) in KAL.items():
            J, st, E, A = hazir(D[a]); x = {'0': uz, '1': te, '2': a}[str(yon)]; d = D[x]; J = np.array([j for j in J if D[a].index[j] >= D[uz].index[0]])
            # işlem ana ETF'in stop/EMA50/süre kurallarıyla yönetilir; fiyat kaldıraçlı ETF'in kendi açılış/kapanışı. Stop ana ETF'te gün içi vurulursa kaldıraçlıda o günün KAPANIŞI kullanılır (gün içi eşleme yok).
            T0 = o.islem(a, D[a], J, st_ := (np.maximum(D[a].High.rolling(5).max(), pd.Series(E, D[a].index)) + .5 * A).to_numpy()[J], -1, E, 20, 0.0)
            for k in T0:
                if k['giris_t'] not in d.index or k['cikis_t'] not in d.index: continue
                g = d.Open[k['giris_t']]; c = d.Open[k['cikis_t']] if k['cikis_an'] == 'acilis' else d.Close[k['cikis_t']]; kt = 1 if yon == 2 else kat(x, k['giris_t']); rp = min(kt * (k['stop'] / k['giris_f'] - 1), .95); s = 1 if yon == 1 else -1
                L.append({**k, 't': x, 'side': s, 'giris_f': g, 'stop': g * (1 - s * rp), 'cikis_f': c, 'cikis_an': 'acilis' if k['cikis_an'] == 'acilis' else 'kapanis'})
                b = -(D[a].Close[k['cikis_t']] if k['cikis_an'] != 'acilis' else D[a].Open[k['cikis_t']]) / D[a].Open[k['giris_t']] + 1; ideal.append((k['gun'], kt * b, s * (c / g - 1)))
        T = rapor(ad, pd.DataFrame(L), {0: .05, 1: 0, 2: .01}[yon]); I = pd.DataFrame(ideal, columns=['g', 'ideal', 'gercek']); print('   işlem başına brüt: kat×ana hareket', round(100 * I.ideal.mean(), 2), '% gerçek', round(100 * I.gercek.mean(), 2), '% · ETF bazında', T.groupby('t').net.agg(['size', 'mean']).round(3).to_dict('index'))
    # erimenin kendisi: sürekli tutma
    for a, (uz, te) in KAL.items():
        x = pd.concat([D[a].Close, D[te].Close], axis=1).dropna(); x = x[x.index >= '2011-01-01']; y = (x.index[-1] - x.index[0]).days / 365.25; print('  tutma', a, te, [round(100 * ((x.iloc[-1, k] / x.iloc[0, k]) ** (1 / y) - 1), 1) for k in (0, 1)])
    pd.to_pickle(C, o.VER + f"/c_kisa_etf{TANIM or ''}{o.EKAD}.pkl")
