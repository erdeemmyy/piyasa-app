"""Geniş kripto evreni: motorun kripto listesi (pazar.KRIPTO, ~250) + veri.py'deki çöken/eski coinler. Yahoo günlük → veri/genis.pkl.
Not: Yahoo'da artık hiç olmayan (tamamen silinmiş) coinler yok; bu bir hayatta kalma yanlılığıdır."""
import os, sys, time, yfinance as yf, pandas as pd
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(K, '..', '..', 'engine'))
import pazar
eski = pd.read_pickle(os.path.join(K, 'veri', 'gunluk.pkl'))
T = sorted(set(pazar.KRIPTO))
out = {}
for i in range(0, len(T), 40):
    ch = T[i:i + 40]
    for _ in range(3):
        try: d = yf.download(ch, start='2017-01-01', progress=False, group_by='ticker', auto_adjust=True, threads=True); break
        except Exception: time.sleep(5)
    for t in ch:
        try:
            x = d[t][['Open', 'High', 'Low', 'Close', 'Volume']].dropna(subset=['Close']); x = x[x.Close > 0]
            if len(x) > 200: out[t.replace('-USD', '')] = x
        except Exception: pass
import re
ad = lambda s: re.sub(r'\d+$', '', s)
var = {ad(k) for k in out}
for k, x in eski.items():
    if k not in var: out[k] = x
print(len(out), 'coin'); pd.to_pickle(out, os.path.join(K, 'veri', 'genis.pkl'))
