"""Tum stratejilerin backtest'i: 2 hisse evreni x 2 donem, rastgele secim ve SPY kiyasli.
Kullanim: python calistir_backtest.py [--veri data] [--cikti sonuclar]"""
import argparse, os
import numpy as np
import pandas as pd
from swing import veri, stratejiler as st, backtest as bt

DONEMLER = {"2001-2018": ("2001-01-01", "2018-12-31"), "2019-2026": ("2019-01-01", "2026-12-31")}


def faktor_tablosu(C, sektor_map, sek):
    f = pd.DataFrame(index=C.index, columns=C.columns, dtype=float)
    sek = sek.reindex(C.index).ffill()
    for t in C.columns:
        s = sektor_map.get(t)
        col = sek[s] if (s in sek.columns) else sek["SPY"]
        f[t] = col.fillna(sek["SPY"])     # sektor ETF'i yoksa (XLRE<2015, XLC<2018) SPY
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--veri", default="data"); ap.add_argument("--cikti", default="sonuclar")
    ap.add_argument("--tohum", type=int, default=5)
    a = ap.parse_args()
    os.makedirs(a.cikti, exist_ok=True)
    smap = veri.sektor_haritasi(); sek = veri.sektor_kapanis()
    durum = veri.piyasa_durumu()
    p1 = veri.panel_yukle(os.path.join(a.veri, "evren1.pkl"))
    spy = p1["Close"]["SPY"]
    evrenler = {"evren1": p1, "evren2": veri.panel_yukle(os.path.join(a.veri, "evren2.pkl"))}
    satirlar, tum_islemler = [], []
    for ev, px in evrenler.items():
        px = {k: v.drop(columns=[c for c in ["SPY", "QQQ", "IWM", "DIA", "^VIX"] if c in v.columns]) for k, v in px.items()}
        F = faktor_tablosu(px["Close"], smap, sek)
        B = st.hazirla(px, F, spy, durum=durum, sektor=smap)
        for ad, fn in st.STRATEJILER.items():
            skor, p = fn(B)
            # rastgele kiyas 1: ayni uygunluk filtresi, rastgele secim (siralamanin katkisi)
            # rastgele kiyas 2: tum likit hisseler, rastgele secim (filtrenin katkisi)
            evrensel = pd.DataFrame(0.0, index=B["C"].index, columns=B["C"].columns).where(B["likit"])
            for dn, (b, e) in DONEMLER.items():
                varyantlar = [("strateji", skor, None, None), ("strateji_kapanista_giris", skor, None, None)]
                if durum is not None:
                    izin = durum.shift(1).reindex(B["C"].index).ffill() != "AYI"
                    varyantlar.append(("strateji+AYI_filtresi", skor, None, izin))
                for etiket, sk, tohum, izin in varyantlar:
                    gz = "kapanis" if etiket.endswith("kapanista_giris") else "acilis"
                    r, isl, m = bt.calistir(B, sk, p, giris_izni=izin, bas=b, bit=e, giris_zamani=gz)
                    satirlar.append(dict(evren=ev, strateji=ad, vade=st.VADE[ad], donem=dn, varyant=etiket, **bt.ozet(r, isl, m)))
                    if etiket == "strateji":
                        tum_islemler.append(isl.assign(evren=ev, strateji=ad))
                        rh = bt.beta_notr(r, m, spy.pct_change(), maliyet_bp_yil=20)
                        satirlar.append(dict(evren=ev, strateji=ad, vade=st.VADE[ad], donem=dn, varyant="strateji+beta_notr_SPY_hedge", **bt.ozet(rh, isl, m)))
                for etiket, sk in [("rastgele_ayni_filtre", skor), ("rastgele_tum_likit", evrensel)]:
                    oz = [bt.ozet(*bt.calistir(B, sk, p, rastgele=s, bas=b, bit=e)) for s in range(a.tohum)]
                    satirlar.append(dict(evren=ev, strateji=ad, vade=st.VADE[ad], donem=dn, varyant=etiket,
                                         **pd.DataFrame(oz).mean(numeric_only=True).to_dict()))
                print(ev, ad, dn, "tamam", flush=True)
    for dn, (b, e) in DONEMLER.items():
        rs = spy.pct_change().loc[b:e]
        satirlar.append(dict(evren="-", strateji="SPY_al_tut", vade="-", donem=dn, varyant="kiyas", **bt.ozet(rs)))
    sonuc = pd.DataFrame(satirlar)
    sonuc.to_csv(os.path.join(a.cikti, "backtest_ozet.csv"), index=False)
    pd.concat(tum_islemler).to_csv(os.path.join(a.cikti, "islemler.csv.gz"), index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 500, "display.float_format", "{:.3f}".format):
        print(sonuc[["evren", "strateji", "donem", "varyant", "yillik_getiri", "sharpe", "azami_dusus", "islem", "isabet", "ort_islem"]])


if __name__ == "__main__":
    main()
