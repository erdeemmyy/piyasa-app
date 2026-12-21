"""Gece 21 Ara 2026 — hipotez: BIST'te tf_an kararı ile wl_analyze 'ZAYIF / BEKLE' sınıfını birleştirmek hisse seçimini iyileştirir mi?

  python algoritma/tfan_zayif.py            (bist ve abd; --eski: denetim #12 öncesi bölme)

Girdi (yeniden hesap yok, iki önceki gecenin kayıtları):
  sonuclar/tfan_<p>_kayit.csv.gz     tf_an günlük karar puanı (15 Ara, 10 günde bir, o güne kadarki veri)
  sonuclar/wl_sinif_<p>_kayit.csv.gz wl_analyze sınıfı + 20/60g endekse göre fazla getiri (20 Ara, 20 günde bir)
Birleştirme: her wl kaydına aynı hissenin o tarihte ya da ÖNCESİNDEKİ en yakın tf_an kaydı (≤14 takvim günü) eklenir → ileriye bakış yok.
Ölçü: aynı tarihteki evren ortalamasından fark (puan, 20g ve 60g); tarih başına ortalama, tarihler arası t (20g adım/20g ufuk örtüşmez).
'İyileşme' = aynı tarihte (AL ve ZAYIF değil) − AL farkı; t eşleşmiş tarih farklarından.
Şans: eşik ailesi ±5/10/15/20/25 (5 eşik × 4 aday); eşik ve aday 1. yarıda seçilir, 2. yarıda bakılır.
Doğrulama: aynı tanım parametre değiştirmeden ABD evreninde (hayatta kalma yanlılığı; mutlak değil göreli okunmalı).
Yarılar: BIST 2011-2018 / 2019-2026, ABD 2003-2013 / 2014-2026."""
import os, sys
import numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__)); SON = os.path.join(BURA, "sonuclar")
BOLME = {"bist": pd.Timestamp("2019-01-01"), "abd": pd.Timestamp("2014-01-01")}
ESIKLER = (5, 10, 15, 20, 25)
ESKI = "--eski" in sys.argv          # eski (hatalı) bölme: yalnız sinyal tarihine göre
ZAYIF = "ZAYIF / BEKLE"


def yukle(p):
    W = pd.read_csv(os.path.join(SON, f"wl_sinif_{p}_kayit.csv.gz"), parse_dates=["tarih", "bit20", "bit60"])
    T = pd.read_csv(os.path.join(SON, f"tfan_{p}_kayit.csv.gz"), parse_dates=["tarih"])
    T = T[T.tf == "d"][["hisse", "tarih", "puan"]].rename(columns={"hisse": "t", "tarih": "tf_tarih"}).dropna()
    W = W.sort_values("tarih"); T = T.sort_values("tf_tarih")
    D = pd.merge_asof(W, T, left_on="tarih", right_on="tf_tarih", by="t", direction="backward", tolerance=pd.Timedelta(days=14))
    kayip = D.puan.isna().mean()
    D = D.dropna(subset=["puan"]).copy()
    D["g20"] = D.f20 - D.groupby("tarih").f20.transform("mean")
    D["g60"] = D.f60 - D.groupby("tarih").f60.transform("mean")
    D["Z"] = D.cls == ZAYIF
    return D, kayip


def grup_seri(D, m, col="g20"):
    return D[m].groupby("tarih")[col].mean()


def tstat(s):
    s = s.dropna()
    if len(s) < 3 or s.std() == 0: return np.nan
    return s.mean() / (s.std() / np.sqrt(len(s)))


def adaylar(D, e):
    AL, ALMA, Z = D.puan >= e, D.puan <= -e, D.Z
    return {"AL": AL, "AL ve ZAYIF değil": AL & ~Z, "AL ve ZAYIF": AL & Z,
            "ALMA": ALMA, "ZAYIF": Z, "ALMA veya ZAYIF": ALMA | Z, "ALMA ve ZAYIF": ALMA & Z}


def ozet(D, p):
    sat = []
    # Denetim #12 düzeltmesi (21 Ara): 1. yarıya yalnız SONUCU da sınırdan önce biten kayıtlar girer. 20 günlük sonucu sınırı aşanlar
    # 1. yarıdan çıkarılır; 60 günlük sonucu aşanların g60'ı 1. yarıda boş bırakılır. Bitiş = endeksin GERÇEK 20./60. seansı
    # (wl_sinif kaydındaki bit20/bit60, ufuk_ekle.py; tatiller dahil). ESKI=True eski bölmeyi (yalnız sinyal tarihine göre) yeniden üretir.
    b = BOLME[p]
    if "bit20" not in D: raise SystemExit("kayıtta bit20/bit60 yok: önce python algoritma/ufuk_ekle.py")
    bit20 = D.bit20; bit60 = D.bit60.fillna(pd.Timestamp.max)
    m1 = (D.tarih < b) if ESKI else (bit20 < b)
    for donem, mm in (("tümü", D.tarih.notna()), ("1. yarı", m1), ("2. yarı", D.tarih >= b)):
        S = D[mm].copy()
        if donem == "1. yarı" and not ESKI: S.loc[bit60[mm] >= b, "g60"] = np.nan
        for e in ESIKLER:
            A = adaylar(S, e)
            for ad, m in A.items():
                s20 = grup_seri(S, m); s60 = grup_seri(S, m, "g60")
                yil = s20.groupby(s20.index.year).mean()
                sat.append(dict(piyasa=p, donem=donem, esik=e, aday=ad, n=int(m.sum()), pay=round(m.mean(), 3),
                                g20=round(100 * s20.mean(), 2), t20=round(tstat(s20), 2), g60=round(100 * s60.mean(), 2),
                                arti_yil=f"{int((yil > 0).sum())}/{len(yil)}"))
            # eşleşmiş farklar
            al, alz = grup_seri(S, A["AL"]), grup_seri(S, A["AL ve ZAYIF değil"])
            fark = (alz - al.reindex(alz.index)).dropna()
            al60, alz60 = grup_seri(S, A["AL"], "g60"), grup_seri(S, A["AL ve ZAYIF değil"], "g60")
            sat.append(dict(piyasa=p, donem=donem, esik=e, aday="İYİLEŞME: AL'dan ZAYIF çıkar", n=int((A["AL"] & S.Z).sum()),
                            g20=round(100 * fark.mean(), 2), t20=round(tstat(fark), 2), g60=round(100 * (alz60 - al60).mean(), 2)))
            ya = grup_seri(S, A["ALMA veya ZAYIF"]); a = grup_seri(S, A["ALMA"])
            f2 = (ya - a.reindex(ya.index)).dropna()
            sat.append(dict(piyasa=p, donem=donem, esik=e, aday="KAÇIN listesi: ALMA→ALMA veya ZAYIF", n=int(A["ALMA veya ZAYIF"].sum()),
                            g20=round(100 * f2.mean(), 2), t20=round(tstat(f2), 2)))
            ust = grup_seri(S, A["AL ve ZAYIF değil"]) - grup_seri(S, A["ALMA veya ZAYIF"])
            eski = grup_seri(S, A["AL"]) - grup_seri(S, A["ALMA"])
            sat.append(dict(piyasa=p, donem=donem, esik=e, aday="AYRIM: (AL∖Z)−(ALMA∪Z) vs AL−ALMA",
                            g20=round(100 * ust.mean(), 2), t20=round(tstat(ust), 2), fark_eski=round(100 * (ust - eski).mean(), 2),
                            t_fark=round(tstat(ust - eski), 2)))
    return pd.DataFrame(sat)


def ortusme(D, p):
    sat = []
    for e in ESIKLER:
        AL, ALMA, Z = D.puan >= e, D.puan <= -e, D.Z
        sat.append(dict(piyasa=p, esik=e, AL_pay=round(AL.mean(), 3), ALMA_pay=round(ALMA.mean(), 3), Z_pay=round(Z.mean(), 3),
                        Z_icinde_ALMA=round((Z & ALMA).sum() / Z.sum(), 3), ALMA_icinde_Z=round((Z & ALMA).sum() / max(1, ALMA.sum()), 3),
                        AL_icinde_Z=round((AL & Z).sum() / max(1, AL.sum()), 3), Z_icinde_AL=round((AL & Z).sum() / Z.sum(), 3)))
    return pd.DataFrame(sat)


def main():
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
    tum, ort = [], []
    for p in ("bist", "abd"):
        D, kayip = yukle(p)
        print(f"\n===== {p}: {len(D)} kayıt (tf_an eşleşmeyen %{100*kayip:.1f} atıldı), {D.tarih.nunique()} tarih")
        O = ozet(D, p); tum.append(O); R = ortusme(D, p); ort.append(R)
        print(R.to_string(index=False))
        print(O[O.esik == 15].to_string(index=False))
        I = O[O.aday.str.startswith("İYİLEŞME")].pivot_table(index="esik", columns="donem", values=["g20", "t20"])
        print("\n  AL'dan ZAYIF çıkarmanın getirisi (puan/20g) eşik ailesi:\n", I.round(2).to_string())
        K = O[O.aday.str.startswith("AYRIM")].pivot_table(index="esik", columns="donem", values=["g20", "fark_eski", "t_fark"])
        print("\n  AYRIM (g20 = yeni ayrım; fark_eski = yeni − eski AL−ALMA, puan/20g):\n", K.round(2).to_string())
        Q = O[O.aday.isin(["ZAYIF", "ALMA ve ZAYIF", "ALMA"])].pivot_table(index=["aday", "esik"], columns="donem", values=["g20", "t20", "g60"])
        print("\n  Kaçınma etiketleri eşik ailesi:\n", Q.round(2).to_string())
        # 1. yarıda seç → 2. yarı
        b1 = O[(O.donem == "1. yarı") & O.aday.isin(["AL", "AL ve ZAYIF değil"])].sort_values("g20", ascending=False).iloc[0]
        b2 = O[(O.donem == "2. yarı") & (O.aday == b1.aday) & (O.esik == b1.esik)].iloc[0]
        print(f"\n  1. yarıda en iyi AL tanımı: {b1.aday} ±{b1.esik} ({b1.g20:+.2f}) → 2. yarı {b2.g20:+.2f} (t {b2.t20})")
    ek = "_eski" if ESKI else ""
    pd.concat(tum).to_csv(os.path.join(SON, f"tfan_zayif_ozet{ek}.csv"), index=False)
    pd.concat(ort).to_csv(os.path.join(SON, "tfan_zayif_ortusme.csv"), index=False)


if __name__ == "__main__":
    main()
