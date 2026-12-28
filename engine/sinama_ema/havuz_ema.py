"""Canlı kural kurulum havuzu (üç tarama başlangıcı), isteğe göre hisse EMA20/50 yerine SMA20/50 ile (3c). Kullanım: havuz_ema.py u0|u2|u3b ema|sma BAŞLANGIÇ
Hız: hacmi 20 g ortalamanın 1,3 katını geçmeyen günde kırılım kurulumu zaten canlı kapıdan geçemez, o yüzden hesaplanmaz (sonuç aynı; `dogrula` ile bakılır)."""
import ortak_ema as oe, ortak as o, sys, time, pandas as pd, numpy as np, concurrent.futures as cf
import kacan_havuz as KH
TE = o.TE; _ind = TE.ind
def ind_sma(df):
    d = _ind(df); d['EMA20'] = d.Close.rolling(20, min_periods=5).mean(); d['EMA50'] = d.Close.rolling(50, min_periods=10).mean(); return d
def yontem(y): TE.ind = ind_sma if y == 'sma' else _ind
_tam = KH.degerlendir


def degerlendir_hizli(t, j, dd, A0, wk, x, V, vma, at, C, gor, kaydet_form=True):
    if VMA_[j] > 0 and V[j] > 1.3 * VMA_[j]: return _tam(t, j, dd, A0, wk, x, V, vma, at, C, gor, not YALNIZ_KIRILIM)
    if YALNIZ_KIRILIM: return []   # sma: formasyon satırları ortalamadan bağımsız, ema havuzundan kopyalanır
    a = max(0, j - 429); out = []   # yalnız formasyon bölümü (kacan_havuz.degerlendir ile aynı)
    try: R0 = KH.F0.kama_ucgen(KH.F0.dilim(A0, a, j + 1))
    except Exception: R0 = []
    for r in R0:
        if r['ad'] in KH.TS.CANLI_F and r['yon'] > 0 and r['durum'] == 'kırılım' and r['gun'] >= j - a - 2 and ('c', r['ad'], a + r['gun']) not in gor:
            return _tam(t, j, dd, A0, wk, x, V, vma, at, C, gor)
    return out


VMA_ = None; YALNIZ_KIRILIM = False
def hizli(ac): KH.degerlendir = degerlendir_hizli if ac else _tam
def bir(a):
    t, d, spy, bas, y, hz = a; globals()['YALNIZ_KIRILIM'] = y == 'sma'; yontem(y); hizli(hz); g = spy.index; globals()['VMA_'] = d.Volume.rolling(20).mean().to_numpy(); return [dict(k, faz=f) for f in range(3) for k in o.kur((t, d, spy, set(g[f::3]), bas))]
if __name__ == '__main__':
    u, y, bas = sys.argv[1:4]; D = o.yukle(u); spy = D['SPY'] if 'SPY' in D else o.yukle('u0')['SPY']; T = [t for t in D if t not in ('SPY', 'QQQ')]; t0 = time.time()
    if len(sys.argv) > 4:   # doğrulama
        for t in ('AMD', 'XOM', 'RKLB', 'CCL'):
            a = pd.DataFrame(bir((t, D[t], spy, bas, y, True))); print(round(time.time() - t0, 1)); b = pd.DataFrame(bir((t, D[t], spy, bas, y, False))); print(t, len(a), len(b), a.equals(b), round(time.time() - t0, 1)) 
        sys.exit()
    with cf.ProcessPoolExecutor(4) as ex: H = pd.DataFrame([k for L in ex.map(bir, [(t, D[t], spy, bas, y, True) for t in T], chunksize=2) for k in L])
    if y == 'sma':
        E = pd.read_pickle(f'{o.VER}/k_{u}_ema.pkl'); H = pd.concat([H, E[E.kaynak.str.contains('formasyon')][H.columns]], ignore_index=True)
    H['gun'] = pd.to_datetime(H.gun); g = spy.index; H['dur'] = H.gun.map(o.dur_(spy)); H['tp'] = H.gun.map(pd.Series(np.arange(len(g)), index=g)); H['hk'] = H.hk.fillna(0.0); H['rid'] = np.arange(len(H)); e = []
    for t, q in H.groupby('t'): d = D[t]; e.append(pd.DataFrame(dict(rid=q.rid, dv20=(d.Close * d.Volume).rolling(20).mean().reindex(q.gun).to_numpy())))
    H = H.merge(pd.concat(e), on='rid')
    if u == 'u2':
        from sp500_vix import uye_maskesi
        H['uye'] = uye_maskesi(H, pd.read_csv(o.HER + 'sp500_fiyat_durum.csv.gz', parse_dates=['bas', 'bit']))
    H.to_pickle(f'{o.VER}/k_{u}_{y}.pkl'); print('bitti', u, y, len(H), round(time.time() - t0))
