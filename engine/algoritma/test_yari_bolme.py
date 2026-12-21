"""Denetim #12 regresyon testi: yarı bölmesi düzeltmesi yalnız '1. yarı' satırlarını değiştirmeli; 'tümü' ve '2. yarı' eski bölmeyle aynı.

  python algoritma/test_yari_bolme.py      (pytest ile de çalışır; kayıtlar sonuclar/ altında, bit20/bit60 dahil)"""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [BURA, os.path.dirname(BURA)]
SON = os.path.join(BURA, "sonuclar")


def _ayni(E, Y, k):
    E = E.set_index(k).sort_index(); Y = Y.set_index(k).sort_index()
    pd.testing.assert_frame_equal(E, Y, check_dtype=False)


def test_wl_sinif_tum_ve_ikinci_yari_degismez():
    import wl_sinif
    from rs_puan import evren
    for p in ("bist", "abd"):
        _, _, bolme, _, _ = evren(p)
        D = pd.read_csv(os.path.join(SON, f"wl_sinif_{p}_kayit.csv.gz"), parse_dates=["tarih", "bit20", "bit60"])
        E = wl_sinif.ozet(D, bolme, eski=True); Y = wl_sinif.ozet(D, bolme)
        for d in ("tümü", "2. yarı"): _ayni(E[E.donem == d], Y[Y.donem == d], ["sinif", "donem"])
        # 1. yarıda sonucu sınırı aşan kayıt kalmamalı
        assert (Y[Y.donem == "1. yarı"].n <= E[E.donem == "1. yarı"].n.values).all()


def test_tfan_zayif_tum_ve_ikinci_yari_degismez():
    import tfan_zayif as T
    for p in ("bist", "abd"):
        D, _ = T.yukle(p)
        T.ESKI = True; E = T.ozet(D, p); T.ESKI = False; Y = T.ozet(D, p)
        for d in ("tümü", "2. yarı"): _ayni(E[E.donem == d], Y[Y.donem == d], ["piyasa", "donem", "esik", "aday"])


def test_bitis_gercek_seans():
    for p in ("bist", "abd"):
        D = pd.read_csv(os.path.join(SON, f"wl_sinif_{p}_kayit.csv.gz"), parse_dates=["tarih", "bit20", "bit60"])
        assert (D.bit20 > D.tarih).all() and (D.bit60.dropna() > D.bit20[D.bit60.notna()]).all()


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("geçti:", k)
