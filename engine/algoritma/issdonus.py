"""Gece 17 Ara 2026 hipotezi: büyüme-trend kuralında İŞSİZLİK DÖNÜŞÜ ile erken yeniden giriş.
Sorun (bekleyen iş): 1990-92 gibi resesyon sonrası dönemlerde kural geç dönüyor; işsizlik tepe yaptıktan sonra da 12 aylık ortalamanın
üstünde kaldığı için (ortalama gecikir) fiyat SMA200'ün altına her sarktığında yeniden çıkıyor. 16 Ara fiyat tabanlı hızlandırma reddedildi.
Hipotez: işsizlik tepe yapıp düşmeye başlayınca "kötü" koşulu biter (yeniden gir), ortalamanın altına inmesini beklemez.
Aile: taban (v1 / v2) × dönüş biçimi
  tepe : işsizlik son m ayın en yükseğinden en az d puan aşağıda      m {6, 12} ay × d {0,2 0,3 0,5}
  egim : işsizlik k ay önceki değerinden en az d puan aşağıda          k {3, 6} ay × d {0,0 0,2 0,3}
= 2 × 12 aday + 2 taban. SEÇİM yalnız 1963-2000 ile (bt2 ölçütü). Şans etkisi: aile topluluğu. Görülmemiş: 2001-13, 2014-26, son 3 yıl, 1990-2000.
Doğrulama: Nasdaq, Dow, Russell 2000 parametre değiştirmeden. Politika motorunki, nakit 0.
  python algoritma/issdonus.py"""
import os, sys, itertools, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara2 as T2, hizli as Hz, buyume_trend as BT, bt2, donus as DN

ADAY = [("tepe", m, d) for m in (6, 12) for d in (0.2, 0.3, 0.5)] + [("egim", k, d) for k in (3, 6) for d in (0.0, 0.2, 0.3)]


def sinyal(c, u, tip, s, don=None):
    uu = u.copy(); uu.index = uu.index + pd.Timedelta(days=45); uu = uu.reindex(uu.index.union(c.index)).ffill().reindex(c.index)
    sma = c.rolling(200, min_periods=200).mean(); alt = c < sma
    kotu = (uu > uu.rolling(252, min_periods=126).mean() + s) if tip == "ort" else (uu - uu.rolling(252, min_periods=126).min() >= s)
    if don is not None:
        b, m, d = don; g = 21 * m
        iyiye = (uu <= uu.rolling(g, min_periods=g // 2).max() - d) if b == "tepe" else (uu < uu.shift(g) - d + 1e-9)
        kotu = kotu & ~iyiye.fillna(False)
    tepe = (alt & kotu).fillna(False); dip = (~tepe) & ((c > sma) | ~kotu).fillna(False)
    return dip.values, tepe.values


def kos(c, u, tip, s):
    rg = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]; mu, mk = Hz.ortalamalar(c.values); R, CG = {}, {}
    for ad, don in [("taban", None)] + [(f"{b} {m}a d={d}", (b, m, d)) for b, m, d in ADAY]:
        dp, tp = sinyal(c, u, tip, s, don)
        R[ad] = T2.getiri(rg, T2.agirlik(c.values, mu, mk, dp, tp, "motor_piyasa")); CG[ad] = round(100 * float(tp[c.index >= "2001"].mean()), 1)
    R["topluluk"] = np.mean([R[k] for k in R if k != "taban"], axis=0); CG["topluluk"] = np.nan
    return rg, R, CG


def main():
    u, kay = BT.unrate(); print("işsizlik kaynağı:", kay, "son:", u.index[-1].date())
    H = veri._yf(["^IXIC", "^DJI", "^RUT"], "1927-01-01"); G = T2.uzun_abd(); satir = []
    for tk, ad in (("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow"), ("^RUT", "Russell 2000")):
        c = (G.Close if tk == "^GSPC" else H[tk].Close).dropna(); c = c[c.index >= "1962-01-01"]
        rg0 = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]
        satir.append(dict(endeks=ad, taban="-", kural="al-tut", **DN.olc(rg0, rg0, c.index)))
        for tb, (tip, s) in (("v1", ("ort", 0.0)), ("v2", ("dip", 0.5))):
            rg, R, CG = kos(c, u, tip, s)
            for nm, r in R.items(): satir.append(dict(endeks=ad, taban=tb, kural=nm, cik_gun=CG[nm], **DN.olc(r, rg, c.index)))
    S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "issdonus_adaylar.csv"), index=False, float_format="%.3f")
    pd.set_option("display.width", 340)
    cols = ["endeks", "taban", "kural", "cik_gun"] + [f"{d}_{m}" for d in ("d1990_00", "d2001_13", "d2014_26", "son3", "d2001_26") for m in ("yillik", "mdd", "sharpe")]
    sp = S[S.endeks == "S&P 500"]
    print(sp[["taban", "kural", "once_min_fark", "once_sharpe"] + cols[3:]].to_string(float_format="%.2f"))
    sec = {}
    for tb in ("v1", "v2"):
        X = sp[(sp.taban == tb) & ~sp.kural.isin(["taban", "topluluk"])].sort_values(["once_min_fark", "once_sharpe"], ascending=False)
        sec[tb] = X.iloc[0].kural; print(f"\n{tb}: 1963-2000 ile seçilen = {sec[tb]}  (taban once_min_fark {sp[(sp.taban==tb)&(sp.kural=='taban')].once_min_fark.iloc[0]:.2f})")
    Z = pd.concat([S[(S.kural == "al-tut")]] + [S[(S.taban == tb) & S.kural.isin(["taban", "topluluk", sec[tb]])] for tb in ("v1", "v2")])
    Z = Z.sort_values(["endeks", "taban"]); Z.to_csv(os.path.join(T2.SON, "issdonus_ozet.csv"), index=False, float_format="%.3f")
    print(Z[cols].to_string(float_format="%.2f"))


if __name__ == "__main__":
    main()
