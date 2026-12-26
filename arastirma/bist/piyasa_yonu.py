"""BIST piyasa yonu: basit, onceden sabitlenmis rejim kurallari (USD bazli) + FIRSAT/kur soku olay analizi.
Pozisyon: endeks (XU100, USD bazinda) ya da USD nakit (3 aylik T-bill). Sinyal t kapanisinda, pozisyon t+1.
Maliyet: her gecis 10 bp. Parametreler literatur/ABD calismasindan alindi, BIST verisine bakilarak ayarlanmadi.
Cikti: sonuclar/piyasa_kurallar.csv, sonuclar/piyasa_olaylar.csv, sonuclar/piyasa_durum_gunluk.csv"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from bist import veri, ortak

MALIYET = 0.0010


def kurallar(ek, kur):
    """Her kural icin t gunu 'piyasada mi' (True/False) serisi."""
    x = ek["XU100.IS"].ffill()
    xu = x / kur
    eem = ek["EEM"].ffill()
    abd = ortak.abd_durum(x.index)
    K = {}
    K["T200_USD"] = xu > xu.rolling(200).mean()
    K["T200_TL"] = x > x.rolling(200).mean()
    ay = xu.resample("ME").last()
    m10 = (ay > ay.rolling(10).mean()).reindex(x.index, method="ffill").shift(1)   # ay sonu karari, ertesi ay boyunca
    K["T10AY_USD"] = m10.fillna(False).astype(bool)
    kur_sok = kur.pct_change(20) > 0.07
    K["KUR_SOKU_DEGIL"] = ~kur_sok
    K["T200_USD+KUR"] = K["T200_USD"] & ~kur_sok
    K["ABD_AYI_DEGIL"] = abd != "AYI"
    K["T200_USD+ABD"] = K["T200_USD"] & (abd != "AYI")
    K["EEM200"] = eem > eem.rolling(200).mean()
    oy = K["T200_USD"].astype(int) + K["EEM200"].astype(int) + (kur.pct_change(60) < 0.10).astype(int)
    K["OYLAMA_2/3"] = oy >= 2
    return K, xu


def calistir_kural(ic, xu, nakit):
    poz = ic.astype(float).shift(1).fillna(0)            # t kapanisinda karar, t+1 getirisi
    r_end = xu.pct_change().fillna(0)
    gecis = poz.diff().abs().fillna(0)
    r = poz * r_end + (1 - poz) * nakit - gecis * MALIYET
    return r, poz, int(gecis.sum())


def olaylar(xu, kur, ek):
    """FIRSAT adaylari: USD bazli 252g zirveden -%40 (ilk gun, 120 gun bekleme); kur soku: 20g USDTRY > +%7.
    Sonraki 60/120/250 gun USD getirisi; tum gunlerin ortalamasiyla karsilastirma."""
    rows = []
    dd = xu / xu.rolling(252, min_periods=120).max() - 1
    tanim = {"USD_dusus_40": dd <= -0.40, "USD_dusus_30": dd <= -0.30, "KUR_SOKU_7": kur.pct_change(20) > 0.07,
             "VIX_40": ek["^VIX"] >= 40}
    for ad, kosul in tanim.items():
        son = -10**9
        for i, (t, v) in enumerate(kosul.items()):
            if v and i - son > 120:
                son = i
                rec = dict(olay=ad, tarih=t.date())
                for H in (60, 120, 250):
                    rec[f"r{H}"] = 100 * (xu.iloc[i + H] / xu.iloc[i] - 1) if i + H < len(xu) else np.nan
                rows.append(rec)
    O = pd.DataFrame(rows)
    baz = {f"r{H}": 100 * (xu.shift(-H) / xu - 1).mean() for H in (60, 120, 250)}
    return O, baz


def bugun(K, xu, kur, ek):
    t = xu.index[-1]
    return {k: bool(v.iloc[-1]) for k, v in K.items()} | dict(tarih=str(t.date()), xu100_usd=float(xu.iloc[-1]),
            xu100_usd_200g=float(xu.rolling(200).mean().iloc[-1]), usdtry_20g=float(kur.pct_change(20).iloc[-1]),
            usd_zirveden=float(xu.iloc[-1] / xu.rolling(252).max().iloc[-1] - 1))


if __name__ == "__main__":
    px, ek, kur = veri.yukle(usd=True)
    K, xu = kurallar(ek, kur)
    nakit = ortak.nakit_getiri(xu.index)
    satir = []
    al_tut = xu.pct_change().fillna(0)
    for bas, bit in ortak.DONEMLER + [("2006-01-01", "2026-12-31")]:
        s = slice(bas, bit)
        satir.append(ortak.ozet(al_tut[s], "AL_TUT_XU100_USD") | dict(gecis=0))
        satir.append(ortak.ozet(nakit[s], "USD_NAKIT") | dict(gecis=0))
        for ad, ic in K.items():
            r, poz, g = calistir_kural(ic, xu, nakit)
            satir.append(ortak.ozet(r[s], ad, poz) | dict(gecis=int(poz[s].diff().abs().sum())))
    T = ortak.tablo(satir)
    T.to_csv("sonuclar/piyasa_kurallar.csv", index=False)
    print(T.to_string())
    O, baz = olaylar(xu, kur, ek)
    O.to_csv("sonuclar/piyasa_olaylar.csv", index=False)
    print(O.groupby("olay")[["r60", "r120", "r250"]].agg(["mean", "median", "count", lambda s: (s > 0).mean()]).round(1).to_string())
    print("tum gunler ort.", {k: round(v, 1) for k, v in baz.items()})
    D = pd.DataFrame({k: v.astype(int) for k, v in K.items()}); D["xu100_usd"] = xu; D.to_csv("sonuclar/piyasa_durum_gunluk.csv")
    print(bugun(K, xu, kur, ek))
