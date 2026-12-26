"""TradingView gostergelerinin TEK BASINA al-sat sinyali olarak gecmis testi (ABD hisseleri, S&P 500, kripto).

Sinyaller (Pine varsayilanlariyla, tv_gosterge.py):
  wvf_dip      : Williams Vix Fix sinyali basladi (onceki 5 gun yoktu) -> long
  squeeze      : sikisma salindi; yon = momentum isareti (>0 long, <0 short)
  supertrend   : SuperTrend yon degistirdi (yukari -> long, asagi -> short)
  ut_bot       : UT Bot yon degistirdi (ayni)
Islem: sinyal t kapanisinda, giris t+1 acilisi, cikis t+H kapanisi. Maliyet: hisse 5 bp/yon, kripto 15 bp/yon.
Kiyas: ayni varliktan 20 rastgele gun, ayni yon ve ayni H. Fark = sinyal - rastgele ortalamasi;
t istatistigi sinyal gunu bazinda kumelenir (ayni gun birden fazla hissede sinyal birbirinden bagimsiz degil).

Ayrica trend sistemi: SuperTrend / UT Bot yukariyken long, asagiyken nakit (sinyal kapanista, islem ertesi acilista
yaklasimi yerine 1 gun gecikmeli kapanis-kapanis getirisi), al-tut ile karsilastirma.

Kullanim: python sinyal_testi.py  (piyasa-yonu ve kripto klasorlerinin yanindan calistirin)
"""
import os, sys, zlib
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tv_gosterge as TV

KOK = os.environ.get("PF_KOK", "/mnt/project-files")
N_RAST = 20


def olaylar(df):
    h, l, c = df.High, df.Low, df.Close; E = {}
    w = TV.williams_vix_fix(h, l, c)["sinyal"].fillna(0)
    E["wvf_dip"] = [(i, 1) for i in np.where((w.values == 1) & (w.shift(1).rolling(5).max().values == 0))[0]]
    s = TV.squeeze(h, l, c); m = s["momentum"].values
    E["squeeze"] = [(i, 1 if m[i] > 0 else -1) for i in np.where(s["salindi"].values)[0] if np.isfinite(m[i]) and m[i] != 0]
    for ad, fn in (("supertrend", TV.supertrend), ("ut_bot", TV.ut_bot)):
        y = fn(h, l, c)["yon"]; d = y.diff().values
        E[ad] = [(i, int(y.iloc[i])) for i in np.where(np.isfinite(d) & (d != 0))[0]]
    return E


def varlik_test(ad, df, H, maliyet, donemler):
    df = df.dropna(subset=["Open", "High", "Low", "Close"]); df = df[(df.Close > 0) & (df.Open > 0)]
    if len(df) < 300: return []
    o, c = df.Open.values, df.Close.values; n = len(df); rng = np.random.default_rng(zlib.crc32(ad.encode()))
    gecerli = np.arange(60, n - H - 1)
    if len(gecerli) < 50: return []
    def r(i, yon): return yon * (c[i + H] / o[i + 1] - 1) - 2 * maliyet
    rows = []
    for sin, ev in olaylar(df).items():
        for i, yon in ev:
            if i < 60 or i + H >= n: continue
            rr = np.array([r(j, yon) for j in rng.choice(gecerli, N_RAST)])
            t = df.index[i]; per = next((k for k, (a, b) in donemler.items() if a <= t <= b), None)
            rows.append((ad, sin, t, per, yon, r(i, yon), rr.mean()))
    return rows


def trend_sistemi(ad, df, maliyet):
    df = df.dropna(subset=["Close"]); df = df[df.Close > 0]
    if len(df) < 300: return []
    r = df.Close.pct_change().fillna(0); out = []
    for sn, fn in (("supertrend", TV.supertrend), ("ut_bot", TV.ut_bot)):
        y = fn(df.High, df.Low, df.Close)["yon"]; pos = (y == 1).astype(float).shift(1).fillna(0)
        net = pos * r - pos.diff().abs().fillna(0) * maliyet
        out.append(pd.DataFrame({"varlik": ad, "sistem": sn, "tarih": df.index, "sis": net.values, "al_tut": r.values, "pos": pos.values}))
    return out


def ozet(R, ad):
    R = R.copy(); R["fark"] = R.sinyal - R.rastgele; rows = []
    for (sin, per, yon), g in list(R.groupby(["sinyal_turu", "donem", "yon"])) + [((s, "hepsi", y), g) for (s, y), g in R.groupby(["sinyal_turu", "yon"])]:
        gd = g.groupby("tarih").fark.mean(); t = gd.mean() / gd.std() * np.sqrt(len(gd)) if len(gd) > 2 else np.nan
        rows.append(dict(evren=ad, sinyal=sin, yon="long" if yon == 1 else "short", donem=per, olay=len(g), gun=len(gd), ort_sinyal=100 * g.sinyal.mean(),
                         ort_rastgele=100 * g.rastgele.mean(), fark=100 * g.fark.mean(), t_kume=t, isabet=100 * (g.sinyal > 0).mean(), isabet_rast=100 * (g.rastgele > 0).mean()))
    return pd.DataFrame(rows)


def sistem_ozet(S, ad, yil_gun):
    rows = []
    for (sn, per), g in S.groupby(["sistem", "donem"]):
        for k in ("sis", "al_tut"):
            p = g.groupby("tarih")[k].mean()                                          # esit agirlikli portfoy
            eq = (1 + p).cumprod(); yil = len(p) / yil_gun
            rows.append(dict(evren=ad, sistem=sn, donem=per, seri="sistem" if k == "sis" else "al_tut", yillik=100 * (eq.iloc[-1] ** (1 / yil) - 1), sharpe=p.mean() / p.std() * np.sqrt(yil_gun),
                             azami_dusus=100 * (eq / eq.cummax() - 1).min(), piyasada=100 * g.pos.mean() if k == "sis" else 100.0))
    return pd.DataFrame(rows)


def calistir(ad, veriler, H, maliyet, donemler, yil_gun, cikti):
    rows, sis = [], []
    for k, df in veriler.items():
        rows += varlik_test(k, df, H, maliyet, donemler); sis += trend_sistemi(k, df, maliyet)
    R = pd.DataFrame(rows, columns=["varlik", "sinyal_turu", "tarih", "donem", "yon", "sinyal", "rastgele"]).dropna(subset=["donem"])
    S = pd.concat(sis); S["donem"] = [next((k for k, (a, b) in donemler.items() if a <= t <= b), None) for t in S.tarih]; S = S.dropna(subset=["donem"])
    S2 = S.copy(); S2["donem"] = "hepsi"; S = pd.concat([S, S2])
    O = ozet(R, ad); Y = sistem_ozet(S, ad, yil_gun)
    O.to_csv(f"{cikti}/sinyal_{ad}.csv", index=False); Y.to_csv(f"{cikti}/sistem_{ad}.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 300):
        print(O.round(2).to_string(index=False)); print(Y.round(2).to_string(index=False), flush=True)


if __name__ == "__main__":
    cikti = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonuclar"); os.makedirs(cikti, exist_ok=True)
    hangi = sys.argv[1:] or ["hisse", "sp500", "kripto_1d", "kripto_4h"]
    DH = {"1993-2010": (pd.Timestamp("1993-01-01"), pd.Timestamp("2010-12-31")), "2011-2026": (pd.Timestamp("2011-01-01"), pd.Timestamp("2026-12-31"))}
    DK = {"2017-2021": (pd.Timestamp("2017-01-01"), pd.Timestamp("2021-12-31")), "2022-2026": (pd.Timestamp("2022-01-01"), pd.Timestamp("2026-12-31"))}
    if "hisse" in hangi:
        V = {}
        for fn in ("hisse_ohlcv_1990.pkl", "hisse2_ohlcv.pkl"):
            pan = pd.read_pickle(f"{KOK}/piyasa-yonu/data/{fn}")
            for t in pan.columns.get_level_values(0).unique():
                if t not in V: V[t] = pan[t]
        calistir("hisse", V, 20, 0.0005, DH, 252, cikti)
    if "sp500" in hangi:
        g = pd.read_pickle(f"{KOK}/piyasa-yonu/data/endeks_ohlcv.pkl")["^GSPC"]
        calistir("sp500", {"^GSPC": g}, 20, 0.0005, DH, 252, cikti)
    sys.path.insert(0, f"{KOK}/kripto")
    for tf, H in (("1d", 30), ("4h", 42)):
        if f"kripto_{tf}" not in hangi: continue
        V = pd.read_pickle(f"{KOK}/kripto/data/{ {'1d': 'gunluk', '4h': 'dortsaat'}[tf] }.pkl")
        V = {k: d[d.Volume > 0] for k, d in V.items()}
        calistir(f"kripto_{tf}", V, H, 0.0015, DK, 365 if tf == "1d" else 365 * 6, cikti)
