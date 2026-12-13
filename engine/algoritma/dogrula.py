"""Tur 3: ABD'de bulunan SMA200 tabanlı kuralların bağımsız doğrulaması (kurallar DEĞİŞTİRİLMEDEN uygulanır).

  python algoritma/dogrula.py

 1. Başka endeksler: Nasdaq, Russell 2000, Dow, DAX, FTSE, Nikkei, Euro Stoxx 50, Hang Seng (yerel para, nakit getirisi 0).
 2. Nakit getirisi: S&P 500'de nakitte 13 haftalık hazine bonosu (^IRX) faizi alınırsa.
 3. Hisse tepe bulgusu: RSI(2) > 70 ve kapanış < SMA200 sonrası 60 gün endekse göre getiri, geniş evren (izleme listesi + piyasa_yonu evreni).
Kurallar tur 2'de 2001 öncesi veriyle seçilenlerdir; burada hiçbir parametre ayarlanmaz."""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path.insert(0, BURA)
import veri, kurallar as K, degerlendir as D, tara2 as T2, hizli as Hz

SON = os.path.join(BURA, "sonuclar")
ADAY = {  # ad: (dip kuralı, tepe kuralı, politika)
    "A trend200 [sert]": (("trend", dict(n=200, t=0.0)), ("trend", dict(n=200, t=0.0)), "sert"),
    "B dip SMA200+%3 / tepe Bollinger üst [anahtar0]": (("trend", dict(n=200, t=0.03)), ("bant", dict(n=20, k=2.0)), "anahtar0"),
    "C trend200 %2 tampon [motor]": (("trend", dict(n=200, t=0.02)), ("trend", dict(n=200, t=0.02)), "motor_piyasa"),
    "D ortalama kesişimi 50/200 [motor]": (("macapraz", dict(f=50, s=200)), ("macapraz", dict(f=50, s=200)), "motor_piyasa"),
}
ENDEKS = {"^GSPC": "S&P 500", "^IXIC": "Nasdaq", "^RUT": "Russell 2000", "^DJI": "Dow", "^GDAXI": "DAX", "^FTSE": "FTSE 100",
          "^N225": "Nikkei 225", "^STOXX50E": "Euro Stoxx 50", "^HSI": "Hang Seng"}


def sinyal(E, kural):
    a, p = kural; d, t = K.AILE[a](E, **p)
    return np.nan_to_num(np.asarray(d, float)).astype(bool), np.nan_to_num(np.asarray(t, float)).astype(bool)


def calis(E, ad, rf=None):
    dk, tk, pol = ADAY[ad]; dip = sinyal(E, dk)[0]; tepe = sinyal(E, tk)[1]
    c = E.Close.values; mu, mk = Hz.ortalamalar(c); w = T2.agirlik(c, mu, mk, dip, tepe, pol)
    rg = np.r_[0.0, c[1:] / c[:-1] - 1]; r = T2.getiri(rg, w)
    if rf is not None: r = r + (1 - np.r_[1.0, 1.0, w[:-2]]) * rf
    return r, w


def main():
    os.makedirs(SON, exist_ok=True); satir = []
    H = veri._yf(list(ENDEKS), "1960-01-01")
    for tk, isim in ENDEKS.items():
        if tk not in H: print("yok", tk); continue
        E = H[tk].copy(); E.loc[E.Volume <= 0, "Volume"] = np.nan
        bas = E.index[0] + pd.Timedelta(days=400); bas = max(bas, pd.Timestamp("1970-01-01")); idx = E.index
        c = E.Close.values; rg = np.r_[0.0, c[1:] / c[:-1] - 1]
        def kayit(ad, r, w=None):
            o = dict(endeks=isim, kural=ad, bas=str(bas.date()))
            for k, (a, b) in dict(tam=(bas, None), once2001=(bas, "2001-01-01"), y01_13=("2001-01-01", "2014-01-01"), y14_26=("2014-01-01", None)).items():
                for m, v in T2.donem(r, idx, a, b).items(): o[f"{k}_{m}"] = v
            o["ort_w"] = float(np.mean(w[idx >= bas])) if w is not None else 1.0
            satir.append(o)
        kayit("al-tut", rg)
        for ad in ADAY: r, w = calis(E, ad); kayit(ad, r, w)
    S = pd.DataFrame(satir); S.to_csv(os.path.join(SON, "dogrula_endeksler.csv"), index=False, float_format="%.3f")
    # nakit faizi: S&P 500 + ^IRX
    G = T2.uzun_abd(); irx = veri._yf(["^IRX"], "1960-01-01")["^IRX"].Close
    rf = (irx.reindex(G.index).ffill().fillna(0).values / 100) / 252; idx = G.index; c = G.Close.values; rg = np.r_[0.0, c[1:] / c[:-1] - 1]
    G = G.copy(); G.loc[G.Volume <= 0, "Volume"] = np.nan; nk = []
    for ad, r in [("al-tut", rg)] + [(a, calis(G, a, rf)[0]) for a in ADAY]:
        o = dict(kural=ad)
        for k, (a, b) in dict(tam=("2001-01-01", None), y01_13=("2001-01-01", "2014-01-01"), y14_26=("2014-01-01", None)).items():
            for m, v in T2.donem(r, idx, a, b).items(): o[f"{k}_{m}"] = v
        nk.append(o)
    N = pd.DataFrame(nk); N.to_csv(os.path.join(SON, "dogrula_nakit_faizi.csv"), index=False, float_format="%.3f")
    # hisse tepe bulgusu
    sys.path.insert(0, os.path.join(ENG, "piyasa_yonu", "hisse")); from evren import TICKERS
    sys.path.insert(0, ENG); from wl_list import WL
    ETF = {"DRAM", "NASA", "ARKK", "ARKG", "GLD", "CBRS", "TSAT"}
    evr = [t for t in dict.fromkeys(list(TICKERS) + list(WL)) if t not in ETF]
    HS = veri._yf(evr, "1999-01-01"); ref_s = H["^GSPC"].Close; hs = []
    for t, df in HS.items():
        c = df.Close; r2 = K._rsi(c, 2); sma = c.rolling(200).mean(); ref = ref_s.reindex(df.index).ffill().values
        sig_t = ((r2 > 70) & (c < sma)).values; sig_d = ((r2 < 10) & (c > sma)).values      # karşılaştırma: Connors dip (RSI2<10, trend üstü)
        f = D.ileri(c.values, 60) - D.ileri(ref, 60)
        for yari, m in (("2001-13", (df.index >= "2001-01-01") & (df.index < "2014-01-01")), ("2014-26", df.index >= "2014-01-01")):
            tum = f[m & ~np.isnan(f)]
            for yon, s in (("tepe", sig_t), ("dip", sig_d)):
                e = D.olaylar(s & m, 20); v = f[e]; v = v[~np.isnan(v)]
                if len(v): hs.append(dict(hisse=t, yari=yari, yon=yon, olay=len(v), sonra=100 * v.mean(), tum=100 * tum.mean()))
    Hd = pd.DataFrame(hs); Hd["fark"] = Hd.sonra - Hd.tum
    O = Hd.groupby(["yon", "yari"]).apply(lambda g: pd.Series(dict(hisse=g.hisse.nunique(), olay=int(g.olay.sum()),
        fark_olay_agirlikli=np.average(g.fark, weights=g.olay), hisse_payi_negatif=100 * (g.fark < 0).mean()))).reset_index()
    O.to_csv(os.path.join(SON, "dogrula_hisse_tepe.csv"), index=False, float_format="%.3f")
    pd.set_option("display.width", 250)
    print(S[["endeks", "kural", "bas", "tam_yillik", "tam_mdd", "tam_sharpe", "once2001_sharpe", "y01_13_sharpe", "y14_26_sharpe", "y14_26_yillik", "ort_w"]].to_string(float_format="%.2f"))
    print(N.to_string(float_format="%.2f")); print(O.to_string(float_format="%.2f")); print("hisse sayısı", len(HS))


if __name__ == "__main__":
    main()
