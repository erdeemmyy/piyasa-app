"""Gece 19 Ara 2026 — hipotez (1b): ABD hisse kararı için tf_an'a alternatif, fiyat tabanlı puan (göreli güç / SMA200 / 52 hafta zirvesine yakınlık).

  python algoritma/rs_puan.py abd|bist

15 Ara sınaması (tfan_karar.py): ABD'de tf_an AL/BEKLE/ALMA sonraki getiriyi ayırmıyor (AL−ALMA 20g fazla getiri −0,56 / −0,30 puan).
Burada aynı evren (swing_rejim / tfan_karar ile aynı), aynı ufuk (20 ve 60 işlem günü, endekse göre fazla getiri) ve
aynı AL/ALMA payları (en üst %33 AL, en alt %18 ALMA ~ tf_an ±15 eşiğindeki paylar) ile 9 aday puan sınanır.
Takvim: endeksin işlem günlerinde 10 günde bir; her tarihte yalnız o güne kadarki kapanışlar kullanılır (ileriye bakış yok).
Seçim yalnız 1. yarıyla (ABD 2003-2013, BIST 2011-2018) yapılır, 2. yarı görülmemiş dönemdir. Aile ortalaması şans ölçüsüdür.
BIST'te aynı adaylar parametre değiştirmeden doğrulama içindir.
Uyarı: evren bugünün listesi, hayatta kalma yanlılığı kaybedenleri (ALMA tarafını) iyi gösterir; yani momentum türü puanların aleyhinedir.
Motor dosyası değiştirilmez; sonuç yalnız not ve öneridir."""
import os, sys, time, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path.insert(0, BURA); sys.path.insert(0, ENG)
import veri
SON = os.path.join(BURA, "sonuclar")
AL_PAY, ALMA_PAY = 0.335, 0.177          # tf_an ±15 eşiğinde ABD günlük AL %33,5, ALMA %17,7


def evren(piy):
    if piy == "bist":
        import pazar
        P = pazar.PAZAR["bist"]; ev = [t for t in P["evren"] if t not in (P["endeks"], "XU030.IS", "XBANK.IS")]
        return ev, "2011-01-01", pd.Timestamp("2019-01-01"), P["endeks"], "2008-01-01"
    sys.path.insert(0, os.path.join(ENG, "piyasa_yonu", "hisse")); from evren import TICKERS; from wl_list import WL
    ETF = {"DRAM", "NASA", "ARKK", "ARKG", "GLD", "CBRS", "TSAT"}
    ev = [t for t in dict.fromkeys(list(TICKERS) + list(WL)) if t not in ETF]
    return ev, "2003-01-01", pd.Timestamp("2014-01-01"), "SPY", "2000-01-01"


def adaylar(C, V):
    """C: kapanış matrisi (tarih × hisse). Her aday için aynı boyutta puan matrisi (yüksek = AL). Yalnız geçmiş veri."""
    r = lambda n: C / C.shift(n) - 1
    sma200 = C.rolling(200, min_periods=200).mean(); sma50 = C.rolling(50, min_periods=50).mean()
    hi252 = C.rolling(252, min_periods=252).max()
    gr = C.pct_change()
    A = {
        "mom12_1": C.shift(21) / C.shift(252) - 1,                       # 12 ay getirisi, son ay hariç (Jegadeesh-Titman)
        "mom6": r(126),                                                  # 6 ay göreli güç (aynı tarihte endekse göre sıra = getiri sırası)
        "mom3": r(63),
        "sma200_uzaklik": C / sma200 - 1,                                # SMA200'e göre yer
        "zirve52_yakinlik": C / hi252,                                   # George-Hwang 52 hafta zirvesine yakınlık
        "trend_ikili": np.sign(C - sma200) + np.sign(sma50 - sma200),    # kaba trend: -2..+2
        "ters_1ay": -r(21),                                              # kısa vadeli tersine dönüş
        "dusuk_oynaklik": -gr.rolling(63, min_periods=60).std(),
    }
    rk = lambda X: X.rank(axis=1, pct=True)
    A["birlesik"] = (rk(A["mom12_1"]) + rk(A["sma200_uzaklik"]) + rk(A["zirve52_yakinlik"])) / 3
    return A


def degerlendir(S, F20, F60, tarihler, bolme):
    """Her tarih için kesitsel sıra korelasyonu ve AL (üst %33,5) − ALMA (alt %17,7) farkı."""
    satir = []
    for t in tarihler:
        s = S.loc[t]; f = F20.loc[t]; g = F60.loc[t]
        m = s.notna() & f.notna()
        if m.sum() < 30: continue
        s, f, g = s[m], f[m], g[m]
        q = s.rank(pct=True)
        al, alma = q > 1 - AL_PAY, q <= ALMA_PAY
        satir.append(dict(tarih=t, n=int(m.sum()), ic20=s.rank().corr(f.rank()), al20=f[al].mean(), alma20=f[alma].mean(),
                          bekle20=f[~al & ~alma].mean(), al60=g[al].mean(), alma60=g[alma].mean()))
    D = pd.DataFrame(satir); D["fark20"] = D.al20 - D.alma20; D["fark60"] = D.al60 - D.alma60
    D["yari"] = np.where(D.tarih < bolme, "1. yarı", "2. yarı"); D["yil"] = D.tarih.dt.year
    return D


def ozet(D):
    o = {}
    for ad, Z in (("tümü", D), ("1. yarı", D[D.yari == "1. yarı"]), ("2. yarı", D[D.yari == "2. yarı"])):
        if Z.empty: continue
        se = Z.fark20.std() / np.sqrt(len(Z) / 2)                       # 20g ufuk, 10g adım: örtüşme için etkin n ≈ n/2
        yf = Z.groupby("yil").fark20.mean()
        o[ad] = dict(ic20=round(Z.ic20.mean(), 3), al20=round(100 * Z.al20.mean(), 2), bekle20=round(100 * Z.bekle20.mean(), 2), alma20=round(100 * Z.alma20.mean(), 2),
                     fark20=round(100 * Z.fark20.mean(), 2), t20=round(Z.fark20.mean() / se, 2) if se > 0 else np.nan,
                     fark60=round(100 * Z.fark60.mean(), 2), arti_yil=f"{int((yf > 0).sum())}/{len(yf)}")
    return o


def main():
    piy = sys.argv[1] if len(sys.argv) > 1 else "abd"; t0 = time.time()
    ev, bas, bolme, end, ilk = evren(piy)
    fn = os.path.join(veri.VERI, f"swing_{piy}.pkl")
    if os.path.exists(fn): HS = pd.read_pickle(fn)
    else: HS = veri._yf(ev, ilk); pd.to_pickle(HS, fn)
    import yfinance as yf
    x = yf.download(end, start=ilk, auto_adjust=True, progress=False)["Close"].squeeze().dropna()
    C = pd.DataFrame({t: d.Close for t, d in HS.items() if d is not None and len(d) > 300}).reindex(x.index)
    C = C.where(C > 0)
    print(f"  {piy}: {C.shape[1]} hisse, {len(C)} gün, veri {time.time()-t0:.0f} sn", flush=True)
    xe20 = x.shift(-20) / x - 1; xe60 = x.shift(-60) / x - 1
    F20 = (C.shift(-20) / C - 1).sub(xe20, axis=0); F60 = (C.shift(-60) / C - 1).sub(xe60, axis=0)
    idx = C.index[(C.index >= bas)]
    tarihler = idx[: len(idx) - 20: 10]
    A = adaylar(C, None)
    sat = []; Y = {}
    for ad, S in A.items():
        D = degerlendir(S, F20, F60, tarihler, bolme); Y[ad] = D.groupby("yil").fark20.mean()
        for donem, v in ozet(D).items(): sat.append(dict(piyasa=piy, aday=ad, donem=donem, **v))
    # tf_an karşılaştırması (15 Ara kaydı, aynı paylar: puan ≥15 AL, ≤−15 ALMA)
    T = pd.read_csv(os.path.join(SON, f"tfan_{piy}_kayit.csv.gz"), parse_dates=["tarih"]); T = T[T.tf == "d"]
    x20 = xe20.reindex(T.tarih, method="ffill").values; T["xk"] = T.k.values - x20
    for donem, Z in (("tümü", T), ("1. yarı", T[T.tarih < bolme]), ("2. yarı", T[T.tarih >= bolme])):
        al, alma = Z[Z.puan >= 15].xk.mean(), Z[Z.puan <= -15].xk.mean()
        sat.append(dict(piyasa=piy, aday="tf_an (mevcut)", donem=donem, ic20=round(Z.groupby("tarih").apply(lambda z: z.puan.rank().corr(z.xk.rank()) if len(z) > 10 else np.nan).mean(), 3),
                        al20=round(100 * al, 2), alma20=round(100 * alma, 2), fark20=round(100 * (al - alma), 2)))
    O = pd.DataFrame(sat)
    # aile ortalaması (tf_an hariç) — çok adaydan seçmenin şans ölçüsü
    aile = O[O.aday != "tf_an (mevcut)"].groupby("donem")[["ic20", "fark20", "fark60"]].mean().round(3).reset_index()
    for _, r in aile.iterrows(): sat.append(dict(piyasa=piy, aday="aile ortalaması", **r.to_dict()))
    O = pd.DataFrame(sat)
    # yürüyen seçim: 1. yarıda fark20'si en yüksek aday → 2. yarıda ne yaptı
    b1 = O[(O.donem == "1. yarı") & ~O.aday.isin(["tf_an (mevcut)", "aile ortalaması"])].sort_values("fark20", ascending=False)
    secilen = b1.aday.iloc[0]
    O.to_csv(os.path.join(SON, f"rs_puan_{piy}_ozet.csv"), index=False)
    pd.DataFrame(Y).round(4).to_csv(os.path.join(SON, f"rs_puan_{piy}_yillik.csv"))
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    print(O.to_string(index=False))
    print(f"\n  1. yarıya göre seçilen: {secilen}")
    print(O[(O.aday == secilen)].to_string(index=False))
    print(f"  bitti {time.time()-t0:.0f} sn")


if __name__ == "__main__":
    main()
