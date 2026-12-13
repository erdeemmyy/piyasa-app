"""BIST swing/momentum backtest (USD bazli). ABD'de kullanilan ayni stratejiler, parametreler degistirilmeden.
10 slot, yon basina 15 bp, sinyal t kapanisi -> giris t+1 acilisi. Kiyaslar: ayni filtreyle rastgele secim,
tum likit hisselerden rastgele secim, XU100 USD al-tut, esit agirlikli evren (aylik dengeleme).
Cikti: sonuclar/swing_ozet.csv, sonuclar/swing_islemler.csv.gz"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from bist import veri, ortak
from bist.swing_uyarla import st, bt, hazirla, MALIYET_BP

DONEM = {"2007-2016": ("2007-01-01", "2016-12-31"), "2017-2026": ("2017-01-01", "2026-12-31")}
STRAT = ["gunluk_donus", "gunluk_teknik", "haftalik_artik_donus", "haftalik_teknik", "aylik_momentum", "aylik_teknik"]


def main(tohum=5):
    px, ek, kur = veri.yukle(usd=True)
    B, xu = hazirla(px, ek, kur)
    # XU100 USD 200g ustu kurali (piyasa_yonu.py T200_USD) - giris izni varyanti
    izin = (xu > xu.rolling(200).mean()).shift(1)
    rows, isl_all = [], []
    evrensel = pd.DataFrame(0.0, index=B["C"].index, columns=B["C"].columns).where(B["likit"])
    for ad in STRAT:
        skor, p = getattr(st, ad)(B)
        for dn, (b, e) in DONEM.items():
            for var, gz, iz in [("strateji", "acilis", None), ("kapanista_giris", "kapanis", None), ("+XU100_USD_200g", "acilis", izin)]:
                r, isl, m = bt.calistir(B, skor, p, maliyet_bp=MALIYET_BP, giris_izni=iz, bas=b, bit=e, giris_zamani=gz)
                rows.append(dict(strateji=ad, donem=dn, varyant=var, **bt.ozet(r, isl, m)))
                if var == "strateji":
                    isl_all.append(isl.assign(strateji=ad))
            for var, sk in [("rastgele_ayni_filtre", skor), ("rastgele_tum_likit", evrensel)]:
                oz = [bt.ozet(*bt.calistir(B, sk, p, maliyet_bp=MALIYET_BP, rastgele=s, bas=b, bit=e)) for s in range(tohum)]
                rows.append(dict(strateji=ad, donem=dn, varyant=var, **pd.DataFrame(oz).mean(numeric_only=True).to_dict()))
            print(ad, dn, flush=True)
    rc = B["C"].pct_change(fill_method=None).where(B["likit"].shift(1).fillna(False).astype(bool))
    ew = rc.mean(axis=1).fillna(0)
    for dn, (b, e) in DONEM.items():
        rows.append(dict(strateji="XU100_USD_al_tut", donem=dn, varyant="kiyas", **bt.ozet(xu.pct_change().loc[b:e])))
        rows.append(dict(strateji="esit_agirlik_likit_evren", donem=dn, varyant="kiyas", **bt.ozet(ew.loc[b:e])))
    S = pd.DataFrame(rows)
    S.to_csv("sonuclar/swing_ozet.csv", index=False)
    pd.concat(isl_all).to_csv("sonuclar/swing_islemler.csv.gz", index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 500, "display.float_format", "{:.3f}".format):
        print(S[["strateji", "donem", "varyant", "yillik_getiri", "sharpe", "azami_dusus", "islem", "isabet", "ort_islem", "ort_islem_brut"]])


if __name__ == "__main__":
    main()
