"""Her formasyon tipinden bir örnek (günlük grafik, hacim teyitli, en yeni) -> ornekler/"""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import pandas as pd
import teknik as T, cizim as C
from veri_binance import yukle
D = yukle("1d"); os.makedirs("ornekler", exist_ok=True)
oncelik = ["BTC", "ETH", "SOL", "BNB", "XRP", "ADA", "LINK", "AVAX", "DOGE", "LTC"]
secim = {}
for c in oncelik + [c for c in D if c not in oncelik]:
    df = D[c][D[c]["Volume"] > 0]
    g = T.gostergeler(df)
    for p in T.desenler(df, "1d"):
        s = p.get("sinyal_idx")
        if s is None or s + 30 >= len(df): continue
        key = (p["tip"], p["yon"])
        if g["rhacim"].iloc[p["kirilim_idx"]] < 1.5 and p["tip"] not in ("Fincan-kulp", "Çanak", "Dikdörtgen"): continue
        if key not in secim or (c in oncelik and secim[key][0] not in oncelik) or \
                (df.index[s] > secim[key][1].index[secim[key][2]["sinyal_idx"]] and (c in oncelik) == (secim[key][0] in oncelik)):
            secim[key] = (c, df, p)
for (tip, yon), (c, df, p) in sorted(secim.items()):
    yol = "ornekler/" + C.dosya_adi(f"{tip}_{yon}_{c}.png")
    C.ciz(df, p, yol, coin=c, tf="1d")
    print(yol)
