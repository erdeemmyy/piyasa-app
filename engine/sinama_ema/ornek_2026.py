"""Gönderideki örneklere denk gelen sinyaller (2026): SMH→SOXL, GDX/GLD→DUST ve DELL, MRVL, ARM. Yalnız gösterim; seçilmiş örnek kanıt değildir."""
import ortak_ema as o, kisa_etf as KE, pandas as pd, numpy as np
import sys; KE.TANIM = sys.argv[1] if len(sys.argv) > 1 else None
for t in ('SMH', 'GDX', 'GLD'):
    d = KE.D[t]; J, st, E, A = KE.hazir(d); T = pd.DataFrame(o.islem(t, d, J, st, -1, E, 20, 3.0)); T = o.R_ekle(T, .002, .01); print(T[T.gun >= '2025-10-01'][['t', 'gun', 'giris_t', 'giris_f', 'stop', 'cikis_t', 'cikis_f', 'cikis_an', 'net', 'R']].round(3).to_string(index=False))
    c = d.Close; e = o.ema(c, 50); u = (c > e); x = u.ne(u.shift()) & (c.index >= '2026-01-01'); print(t, 'EMA50 geçişleri', [(str(k.date()), 'üst' if u[k] else 'alt') for k in c.index[x]])
X = pd.read_pickle(o.VER + '/uz_u0.pkl'); X = X[X.t.isin(['DELL', 'MRVL', 'ARM']) & (X.gun >= '2026-01-01')]; print(X[['t', 'gun', 'giris_f', 'stop', 'cikis_t', 'cikis_f', 'cikis_an', 'net', 'R']].round(3).to_string(index=False)); print(X.groupby('t').R.agg(['size', 'sum', 'mean']))
