"""Geçmiş test: her formasyon sinyali için işlem simülasyonu ve eşleşik rastgele giriş.

İşlem: sinyal mumunun kapanışında görülür, bir sonraki mumun açılışında girilir.
Çıkış: formasyon stopu, formasyon hedefi (ölçülen hareket) ya da H mum sonra kapanış.
Aynı mumda hem stop hem hedef görülürse stop varsayılır (temkinli).
Maliyet: yön başına %0,10 komisyon + %0,05 kayma = gidiş-dönüş %0,30.

Rastgele kıyas (her sinyal için 20 çekiliş, aynı coin, aynı yön, aynı stop/hedef
yüzdeleri, aynı H):
  rast_tum  : coinin herhangi bir mumu
  rast_kosul: yalnızca sinyalle aynı trend (EMA200 üstü/altı) ve aynı BTC rejimindeki mumlar
Fark = sinyal getirisi - rastgele ortalaması. Kripto coinleri aynı günlerde birlikte
kırılım yaptığı için t istatistiği gün bazında kümelenmiş farklardan hesaplanır.

Kullanım: python test_et.py 1d 4h 1h
"""
import sys, os
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teknik as T
from veri_binance import yukle

MALIYET = 0.003
H = {"1d": 30, "4h": 42, "1h": 72}           # 30 gün, 7 gün, 3 gün
N_RAST = 20
rng = np.random.default_rng(7)


def btc_rejim(gunluk_btc):
    """BTC günlük kapanış > 200 günlük SMA; bir gün gecikmeli (gün içi grafikte
    yalnızca kapanmış dünkü mum bilinir)."""
    c = gunluk_btc["Close"]
    return (c > c.rolling(200).mean()).shift(1)


def islem(o, h, l, c, giris_i, yon, stop_pct, hedef_pct, n):
    """giris_i mumunun açılışında gir; yüzde stop/hedef. Net getiri döner."""
    e = o[giris_i]
    if yon == "long":
        st, hd = e * (1 - stop_pct), e * (1 + hedef_pct)
    else:
        st, hd = e * (1 + stop_pct), e * (1 - hedef_pct)
    son = min(len(c) - 1, giris_i + n - 1)
    cikis, neden = c[son], "süre"
    for j in range(giris_i, son + 1):
        if yon == "long":
            if l[j] <= st: cikis, neden = min(st, o[j]) if j > giris_i else st, "stop"; break
            if h[j] >= hd: cikis, neden = max(hd, o[j]) if j > giris_i else hd, "hedef"; break
        else:
            if h[j] >= st: cikis, neden = max(st, o[j]) if j > giris_i else st, "stop"; break
            if l[j] <= hd: cikis, neden = min(hd, o[j]) if j > giris_i else hd, "hedef"; break
    r = cikis / e - 1
    if yon == "short": r = -r
    return r - MALIYET, neden, j - giris_i + 1


def coin_test(c, df, tf, rejim):
    global rng
    import zlib; rng = np.random.default_rng(zlib.crc32(f"{c}{tf}".encode()))
    df = df[df["Volume"] > 0]
    if len(df) < 400: return []
    g = T.gostergeler(df)
    rj = rejim.reindex(df.index.normalize()).values if tf != "1d" else rejim.reindex(df.index).values
    trend = (df["Close"] > g["ema200"]).values
    o, h, l, cl = (df[x].values for x in ("Open", "High", "Low", "Close"))
    n = H[tf]
    gecerli = np.arange(200, len(df) - n - 1)
    rows = []
    for p in T.desenler(df, tf):
        s = p.get("sinyal_idx")
        if s is None or s < 200 or s + 1 + n >= len(df):
            continue
        e = o[s + 1]
        if p["yon"] == "long":
            sp, hp = 1 - p["stop"] / e, p["hedef"] / e - 1
        else:
            sp, hp = p["stop"] / e - 1, 1 - p["hedef"] / e
        if sp <= 0 or hp <= 0:
            continue                                   # açılışta stop/hedef zaten geçilmiş
        r, neden, sure = islem(o, h, l, cl, s + 1, p["yon"], sp, hp, n)
        hv = T.hacim_ozellik(df, g, p)
        tr, rr = bool(trend[s]), rj[s]
        ra = [islem(o, h, l, cl, i + 1, p["yon"], sp, hp, n)[0] for i in rng.choice(gecerli, N_RAST)]
        havuz = gecerli[(trend[gecerli] == tr) & (rj[gecerli] == rr)]
        rk = [islem(o, h, l, cl, i + 1, p["yon"], sp, hp, n)[0] for i in rng.choice(havuz, N_RAST)] \
            if len(havuz) > 50 else [np.nan]
        rows.append(dict(coin=c, tf=tf, tip=p["tip"], yon=p["yon"], tarih=df.index[s],
                         kirilim_tarih=df.index[p["kirilim_idx"]], gecikme=s - p["kirilim_idx"],
                         stop_pct=sp, hedef_pct=hp, odul_risk=hp / sp, getiri=r, cikis=neden, sure=sure,
                         trend_ust=tr, btc_boga=rr, rsi=float(g["rsi"].iloc[s]),
                         ema200_uzaklik=float(cl[s] / g["ema200"].iloc[s] - 1), **hv,
                         rast_tum=float(np.mean(ra)), rast_kosul=float(np.nanmean(rk))))
    return rows


def calistir(tf):
    D = yukle(tf)
    rejim = btc_rejim(yukle("1d")["BTC"])
    if tf == "1d":
        rejim.index = rejim.index.normalize()
    from multiprocessing import Pool
    with Pool(min(8, os.cpu_count() or 2)) as pool:
        parts = pool.starmap(coin_test, [(c, df, tf, rejim) for c, df in D.items()])
    return pd.DataFrame([x for p in parts for x in p])


if __name__ == "__main__":
    os.makedirs("sonuclar", exist_ok=True)
    for tf in sys.argv[1:] or ["1d"]:
        r = calistir(tf)
        r.to_csv(f"sonuclar/islemler_{tf}.csv", index=False)
        print(tf, len(r))
