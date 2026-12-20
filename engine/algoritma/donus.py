"""Gece 16 Ara 2026 hipotezi: büyüme-trend kuralında DÖNÜŞ (dip) hızlandırma.
Sorun (bekleyen iş): 1990-92 ve 2020 gibi dönemlerde kural çıkışta doğru, ama yeniden girişi geç (fiyat SMA200 üstüne dönene ya da işsizlik
ortalamanın altına inene kadar dışarıda). Hipotez: çıkış dönemi içinde fiyat kısa ortalamanın (SMA k) üstüne çıkar VE çıkış dönemi dibinden
en az x yükselmişse tepe uyarısı erken biter (yeniden girilir). Fiyat yeniden k altına düşer ve koşullar sürerse tekrar çıkar.
Aile: taban (v1 ortalama üstü / v2 Sahm 0,5) × k {20, 50, 100, 150} × x {0, 5, 10, 15, 20}% = 2 × 20 aday + 2 taban.
SEÇİM yalnız 1963-2000 ile (bt2 ölçütü: 4 alt dönemin en kötüsünde al-tuta göre yıllık fark, eşitlikte Sharpe). Şans etkisi: aile topluluğu
(tüm k×x üyelerinin günlük getirisinin eşit ağırlıklı ortalaması). Görülmemiş: 2001-13, 2014-26, son 3 yıl; ayrıca 1990-2000.
Doğrulama: Nasdaq, Dow, Russell 2000 parametre değiştirmeden. Politika motorunki (dt_poz PAR['piyasa']), nakit 0, %0,1 maliyet.
  python algoritma/donus.py"""
import os, sys, itertools, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara2 as T2, hizli as Hz, buyume_trend as BT, bt2

KS, XS = [20, 50, 100, 150], [0.0, 0.05, 0.10, 0.15, 0.20]


def hizlandir(c, tepe, k, x):
    """tepe dönemi içinde: c > SMA k ve c >= dönem dibi*(1+x) ise tepe biter; dönem (tepe ardışık serisi) bitince dip sıfırlanır."""
    cv = c.values; t = np.asarray(tepe, bool); sk = c.rolling(k, min_periods=k).mean().values; yeni = t.copy(); dmin = np.nan
    for i in range(len(cv)):
        if not t[i]: dmin = np.nan; continue
        dmin = cv[i] if np.isnan(dmin) else min(dmin, cv[i])
        if sk[i] == sk[i] and cv[i] > sk[i] and cv[i] >= dmin * (1 + x): yeni[i] = False
    return yeni


def donemler(idx):
    son3 = (idx[-1] - pd.Timedelta(days=365 * 3)).strftime("%Y-%m-%d")
    return dict(d1990_00=("1990-01-01", "2001-01-01"), d2001_13=("2001-01-01", "2014-01-01"), d2014_26=("2014-01-01", None),
                son3=(son3, None), d2001_26=("2001-01-01", None))


def kos(c, u, tip, s):
    """Her aday için günlük getiri dizisi (sözlük)."""
    idx = c.index; rg = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]; mu, mk = Hz.ortalamalar(c.values)
    dip0, tepe0 = bt2.sinyal(c, u, 200, tip, s, 0.0)
    R = {"taban": T2.getiri(rg, T2.agirlik(c.values, mu, mk, dip0, tepe0, "motor_piyasa"))}
    for k, x in itertools.product(KS, XS):
        tp = hizlandir(c, tepe0, k, x); dp = ~tp
        R[f"k={k} x={int(x * 100)}"] = T2.getiri(rg, T2.agirlik(c.values, mu, mk, dp, tp, "motor_piyasa"))
    R["topluluk"] = np.mean([R[f"k={k} x={int(x * 100)}"] for k, x in itertools.product(KS, XS)], axis=0)
    return rg, R


def olc(r, rg, idx):
    o = {}
    for kk, (a, b) in donemler(idx).items():
        for m, v in T2.donem(r, idx, a, b).items(): o[f"{kk}_{m}"] = v
    if idx[0] < pd.Timestamp("1964-01-01"):
        o["once_min_fark"] = min(T2.donem(r, idx, a, b)["yillik"] - T2.donem(rg, idx, a, b)["yillik"] for a, b in bt2.ONCE)
        o["once_sharpe"] = T2.donem(r, idx, "1963-01-01", "2001-01-01")["sharpe"]
    return o


def main():
    u, kay = BT.unrate(); print("işsizlik kaynağı:", kay)
    H = veri._yf(["^GSPC", "^IXIC", "^DJI", "^RUT"], "1927-01-01"); G = T2.uzun_abd()
    satir = []
    for tk, ad in (("^GSPC", "S&P 500"), ("^IXIC", "Nasdaq"), ("^DJI", "Dow"), ("^RUT", "Russell 2000")):
        c = (G.Close if tk == "^GSPC" else H[tk].Close).dropna(); c = c[c.index >= "1962-01-01"]
        satir.append(dict(endeks=ad, taban="-", kural="al-tut", **olc(np.r_[0.0, c.values[1:] / c.values[:-1] - 1], np.r_[0.0, c.values[1:] / c.values[:-1] - 1], c.index)))
        for tb, (tip, s) in (("v1", ("ort", 0.0)), ("v2", ("dip", 0.5))):
            rg, R = kos(c, u, tip, s)
            for nm, r in R.items(): satir.append(dict(endeks=ad, taban=tb, kural=nm, **olc(r, rg, c.index)))
    S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "donus_adaylar.csv"), index=False, float_format="%.3f")
    pd.set_option("display.width", 320)
    cols = ["endeks", "taban", "kural"] + [f"{d}_{m}" for d in ("d1990_00", "d2001_13", "d2014_26", "son3", "d2001_26") for m in ("yillik", "mdd", "sharpe")]
    sp = S[S.endeks == "S&P 500"]
    print(sp[["taban", "kural", "once_min_fark", "once_sharpe"] + cols[3:]].to_string(float_format="%.2f"))
    # seçim yalnız 1963-2000 ile, her taban için
    sec = {}
    for tb in ("v1", "v2"):
        X = sp[(sp.taban == tb) & ~sp.kural.isin(["taban", "topluluk"])].sort_values(["once_min_fark", "once_sharpe"], ascending=False)
        sec[tb] = X.iloc[0].kural; print(f"\n{tb}: 1963-2000 ile seçilen = {sec[tb]}")
    Z = pd.concat([S[(S.kural == "al-tut")]] + [S[(S.taban == tb) & S.kural.isin(["taban", "topluluk", sec[tb]])] for tb in ("v1", "v2")])
    Z = Z.sort_values(["endeks", "taban"]); Z.to_csv(os.path.join(T2.SON, "donus_ozet.csv"), index=False, float_format="%.3f")
    print(Z[cols].to_string(float_format="%.2f"))


if __name__ == "__main__":
    main()
