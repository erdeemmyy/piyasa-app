"""Tüm zaman dilimleri için ablasyon tablosu + portföy -> sonuclar/ozet_*.csv"""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import pandas as pd, analiz as A
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
cols = ['kural', 'yon', 'donem', 'n', 'gun', 'getiri', 'isabet', 'kar_faktoru', 'rastgele', 'fark', 't_kume']
for tf in sys.argv[1:] or ['1d', '4h', '1h']:
    r = A.yukle(tf)
    a = A.fmt(A.ablasyon(r))[cols]; a.to_csv(f"sonuclar/ablasyon_{tf}.csv", index=False)
    t = A.fmt(A.tablo(r, ['yon', 'tip', 'donem'])); t.to_csv(f"sonuclar/tip_{tf}.csv", index=False)
    print('=====', tf, len(r)); print(a.to_string(index=False))
