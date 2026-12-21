"""Büyüme-trend 2: her alt dönemde al-tutun gerisinde kalmayan kurgu araması (erdem, 15 Ara 2026).
Sorun: mevcut kural işsizlik 12 aylık ortalamanın biraz üstüne çıkınca da (0,1 puan) fiyat SMA200 altındaysa çıkıyor; 2023 Ekim, 2025 Nisan
gibi resesyonsuz düşüşlerde dipte satıp dönüşü kaçırıyor (2025: −10,4 puan).
Aday aile (360): SMA n × işsizlik koşulu (ortalamanın s üstü YA DA 12 ay dibinden s yükselmiş, Sahm tipi) × fiyat tamponu × politika.
SEÇİM yalnız 1963-2000 ile: ölçüt = 4 alt dönemin (1963-72, 1973-82, 1983-92, 1993-2000) en kötüsündeki al-tuta göre yıllık fark (en büyük olan),
eşitlikte Sharpe. Sonra 2001-2013, 2014-2026, son 3 yıl, her yıl ayrı raporlanır; nakit faizli (^IRX) ve faizsiz.
  python algoritma/bt2.py"""
import os, sys, itertools, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara2 as T2, hizli as Hz, buyume_trend as BT, makro as MK

ONCE = [("1963-01-01", "1973-01-01"), ("1973-01-01", "1983-01-01"), ("1983-01-01", "1993-01-01"), ("1993-01-01", "2001-01-01")]


def sinyal(c, u, n, tip, s, t):
    uu = u.copy(); uu.index = uu.index + pd.Timedelta(days=45); uu = uu.reindex(uu.index.union(c.index)).ffill().reindex(c.index)
    sma = c.rolling(n, min_periods=n).mean(); alt = c < sma * (1 - t)
    kotu = (uu > uu.rolling(252, min_periods=126).mean() + s) if tip == "ort" else (uu - uu.rolling(252, min_periods=126).min() >= s)
    tepe = (alt & kotu).fillna(False); dip = (~tepe) & ((c > sma) | ~kotu).fillna(False)
    return dip.values, tepe.values


def main():
    G = T2.uzun_abd(); c = G.Close; idx = c.index; u, kay = BT.unrate()
    irx = veri._yf(["^IRX"], "1960-01-01")["^IRX"].Close; rf = (irx.reindex(idx).ffill().fillna(0).values / 100) / 252
    rg = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]; mu, mk = Hz.ortalamalar(c.values)
    son3 = (idx[-1] - pd.Timedelta(days=365 * 3)).strftime("%Y-%m-%d")
    DON = dict(d2001_13=("2001-01-01", "2014-01-01"), d2014_26=("2014-01-01", None), son3=(son3, None), d2001_26=("2001-01-01", None))
    def olc(r):
        o = {}
        for k, (a, b) in DON.items():
            for m, v in T2.donem(r, idx, a, b).items(): o[f"{k}_{m}"] = v
        o["once_min_fark"] = min(T2.donem(r, idx, a, b)["yillik"] - T2.donem(rg, idx, a, b)["yillik"] for a, b in ONCE)
        o["once_sharpe"] = T2.donem(r, idx, "1963-01-01", "2001-01-01")["sharpe"]; o["once_mdd"] = T2.donem(r, idx, "1963-01-01", "2001-01-01")["mdd"]
        return o
    satir = [dict(kural="al-tut", politika="-", nakit=0, **olc(rg))]
    for (n, tip, s, t, pol) in itertools.product([150, 200, 250], ["ort", "dip"], [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7], [0.0, 0.02, 0.05],
                                                  ["motor_piyasa", "sert", "yumusak", "anahtar0", "anahtar50"]):
        if tip == "ort" and s > 0.3: continue
        if tip == "dip" and s < 0.3: continue
        dip, tepe = sinyal(c, u, n, tip, s, t); w = T2.agirlik(c.values, mu, mk, dip, tepe, pol); ws = np.r_[1.0, 1.0, w[:-2]]
        for nakit in (0, 1):
            r = T2.getiri(rg, w) + nakit * (1 - ws) * rf
            satir.append(dict(kural=f"n={n} {tip}+{s} t={t}", politika=pol, nakit=nakit, cik_gun=round(100 * float(tepe[idx >= "2001"].mean()), 1), **olc(r)))
    S = pd.DataFrame(satir); S.to_csv(os.path.join(T2.SON, "bt2_adaylar.csv"), index=False, float_format="%.3f")
    # mevcut kural (n=200 ort+0 t=0 motor_piyasa) ve 1963-2000 ile seçilen
    pd.set_option("display.width", 300)
    c_ = ["kural", "politika", "nakit", "once_min_fark", "once_sharpe"] + [f"{d}_{m}" for d in DON for m in ("yillik", "mdd", "sharpe")]
    for nk in (0, 1):
        X = S[(S.nakit == nk) | (S.kural == "al-tut")]
        mev = X[(X.kural == "n=200 ort+0.0 t=0.0") & (X.politika == "motor_piyasa")]
        sec = X[X.kural != "al-tut"].sort_values(["once_min_fark", "once_sharpe"], ascending=False).head(5)
        print(f"\n=== nakit faizi={'var' if nk else 'yok'} ===")
        print(pd.concat([X[X.kural == "al-tut"], mev, sec])[c_].to_string(float_format="%.2f"))
        Y = X[X.kural != "al-tut"]; at = S[S.kural == "al-tut"].iloc[0]
        ok = Y[(Y.d2001_13_yillik >= at.d2001_13_yillik) & (Y.d2014_26_yillik >= at.d2014_26_yillik) & (Y.son3_yillik >= at.son3_yillik)]
        print(f"  2001-13, 2014-26 ve son 3 yılın ÜÇÜNDE de al-tuttan iyi ya da eşit aday sayısı: {len(ok)} / {len(Y)}")
        if len(ok): print(ok.sort_values("d2001_26_sharpe", ascending=False).head(8)[c_ + ["cik_gun"]].to_string(float_format="%.2f"))


if __name__ == "__main__":
    main()
