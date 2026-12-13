"""Örnek: ABD hisselerinde fincan-kulp ve çanak taraması.
Kullanım: python ornek_abd.py AAPL MSFT LLY
Gerekenler: pip install yfinance mplfinance pandas numpy"""
import sys
import yfinance as yf
from formasyon import find_rounded, plot_rounded

for t in sys.argv[1:] or ["LLY", "CAT", "TSLA"]:
    df = yf.download(t, period="10y", interval="1d", auto_adjust=True, progress=False,
                     multi_level_index=False).dropna()
    for n, p in enumerate(find_rounded(df)):
        kir = df.index[p["kirilim_idx"]].date() if p["kirilim_idx"] is not None else "-"
        print(f'{t:6} {p["tip"]:12} {p["durum"]:9} başlangıç {df.index[p["sol"]].date()} '
              f'kırılım {kir} kenar {p["kenar"]:.2f} hedef {p["hedef"]:.2f} hacim {p["hacim_teyidi"]}')
        plot_rounded(df, p, f"{t}_{n}_{p['tip']}.png", title=f'{t} {p["tip"]} ({p["durum"]})')
