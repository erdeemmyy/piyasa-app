"""Kripto OHLCV indirme (Yahoo Finance; borsa API'leri bu ortamda kapalı).
Günlük: tüm geçmiş. Saatlik: son 730 gün; 4 saatlik saatlikten üretilir.
Evren: bugünün büyük coinleri + sağkalım yanlılığını azaltmak için çökmüş/
geride kalmış eski büyük coinler (LUNA, FTT, EOS, ...)."""
import sys, pandas as pd, yfinance as yf

BUYUK = "BTC ETH BNB SOL XRP ADA DOGE TRX AVAX LINK DOT LTC BCH XLM ATOM ETC XMR FIL ALGO NEAR UNI AAVE ICP HBAR VET".split()
ESKI = "LUNA1 FTT EOS XEM IOTA DASH ZEC WAVES NEO BSV QTUM OMG ZIL ICX BAT".split()
COINS = BUYUK + ESKI


def _temizle(d):
    d = d.dropna(subset=["Open", "High", "Low", "Close"])
    d = d[(d["Close"] > 0) & (d["High"] >= d["Low"])]
    return d[["Open", "High", "Low", "Close", "Volume"]].astype(float)


def indir(out="data"):
    tick = [c + "-USD" for c in COINS]
    gun, saat = {}, {}
    D = yf.download(tick, period="max", interval="1d", group_by="ticker", progress=False, auto_adjust=False)
    H = yf.download(tick, period="730d", interval="1h", group_by="ticker", progress=False, auto_adjust=False)
    for c, t in zip(COINS, tick):
        try:
            d = _temizle(D[t]); h = _temizle(H[t])
        except KeyError:
            print("yok", t); continue
        if len(d) > 300: gun[c] = d
        if len(h) > 2000:
            h = h.iloc[:-1]                        # son (açık) mum
            saat[c] = h
        print(c, len(d), len(h))
    pd.to_pickle(gun, f"{out}/gunluk.pkl")
    pd.to_pickle(saat, f"{out}/saatlik.pkl")
    pd.to_pickle({c: dortsaat(h) for c, h in saat.items()}, f"{out}/dortsaat.pkl")


def dortsaat(h):
    r = h.resample("4h", origin="epoch").agg(dict(Open="first", High="max", Low="min", Close="last", Volume="sum"))
    return r.dropna()


def yukle(tf, yol="data"):
    return pd.read_pickle(f"{yol}/{ {'1d': 'gunluk', '4h': 'dortsaat', '1h': 'saatlik'}[tf] }.pkl")


if __name__ == "__main__":
    indir(sys.argv[1] if len(sys.argv) > 1 else "data")
