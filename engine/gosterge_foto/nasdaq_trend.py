"""Video başlığındaki iddia (düşen trend çizgisi kırılımı, Nasdaq): endeks olay sınaması. Videonun içeriği DEĞİL; yalnız başlıktan okunan işaret.
Çizgi: ts_formasyon.trend_kirilim (en az 3 temas). Olay: ilk kırılım, 20 seans sessizlik. Ölçü: 20/60/120 seans getiri − tüm günler; dairesel kaydırma p (2000)."""
import json, os, sys, concurrent.futures as cf
import numpy as np, pandas as pd, yfinance as yf
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import ts_formasyon as F, trade_engine as TE
from genislik import olay


def tara(a):
    dd, js = a; out = []
    for j in js:
        for r in F.trend_kirilim(F.diziler(dd.iloc[max(0, j - 299):j + 1])):
            if r['durum'] == 'kırılım': out.append(j)
    return out


if __name__ == '__main__':
    S = {}
    for s in ('^NDX', '^IXIC', '^GSPC', 'QQQ'):
        d = yf.download(s, start='1985-10-01', auto_adjust=True, progress=False, multi_level_index=False).dropna(subset=['Close']); dd = TE.ind(d); n = len(dd); c = dd.Close.to_numpy()
        with cf.ProcessPoolExecutor(4) as ex: js = sorted(j for L in ex.map(tara, [(dd, list(range(300 + k, n, 4))) for k in range(4)]) for j in L)
        m = np.zeros(n, bool); m[js] = True; i = olay(m); alt = c < pd.Series(c).rolling(200).mean().to_numpy(); rng = np.random.default_rng(7); o = dict(bas=str(dd.index[300].date()), son=str(dd.index[-1].date()), n=len(i), son_olaylar=[str(dd.index[q].date()) for q in i[-5:]])
        yil = dd.index.year.to_numpy(); gec = np.arange(n) >= 300
        for h in (20, 60, 120):
            f = np.r_[c[h:] / c[:-h] - 1, np.full(h, np.nan)]; t = np.nanmean(f[300:]); x = f[i]; x = x[np.isfinite(x)]; e = x.mean() - t; N = n - 300
            ps = np.array([np.nanmean(f[300 + (i - 300 + k) % N]) for k in rng.integers(1, N, 2000)]) - t
            fk = lambda q, z: [int(len(q)), round(100 * float(np.nanmean(f[q]) - np.nanmean(f[z])), 2)] if len(q) else None
            o[f'{h}g'] = dict(normal=round(100 * t, 2), fark=round(100 * e, 2), p=round((1 + int((abs(ps) >= abs(e)).sum())) / 2001, 3), arti=round(100 * float((x > 0).mean()), 1), normal_arti=round(100 * float((f[300:][np.isfinite(f[300:])] > 0).mean()), 1),
                              once_2008=fk(i[yil[i] < 2008], gec & (yil < 2008)), sonra_2008=fk(i[yil[i] >= 2008], gec & (yil >= 2008)), sma200_alti=fk(i[alt[i]], gec & alt))
        S[s] = o; print(s, json.dumps(o, ensure_ascii=False), flush=True)
    json.dump(S, open(os.path.join(HERE, 'sonuc_nasdaq_trend.json'), 'w'), ensure_ascii=False, indent=1)
