"""Dondurulmuş fiyat dosyasında olmayan Tema/Agresif hisselerini indirir. Kullanım: python indir.py FIYAT.pkl.gz EK.pkl"""
import sys, os, pandas as pd, yfinance as yf
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import key_pf, agresif_pf
F = pd.read_pickle(sys.argv[1]); T = [t for t in dict.fromkeys([*key_pf._W, *agresif_pf.H]) if t not in F]
x = yf.download(T, start='2015-01-01', end='2026-12-19', auto_adjust=False, group_by='ticker', progress=False); E = {t: x[t].dropna(subset=['Close']) for t in T if t in x.columns.get_level_values(0) and len(x[t].dropna(subset=['Close']))}
pd.to_pickle(E, sys.argv[2]); print({t: (str(d.index[0].date()), len(d)) for t, d in E.items()}, 'gelmeyen', [t for t in T if t not in E])
