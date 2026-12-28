"""Gece 28 Ara ön kaydına (abd_dipgiris_gorulmemis.py, 7636f87) denetim sonrası EK DUYARLILIK (#10). Ön kayıt sonucu DEĞİŞMEZ.
1) Tam pencere: olay yalnız önceki 60 işlem gününün 60'ında da geçerli oran gözlemi varsa sayılır. Ana çalışmada eksik oran
   fillna(False) ile 'sinyal yok' sayılıyordu; bu yüzden penceresi eksik 27 Nisan 1973 ana 10 olaya girmişti.
2) Havuz sayımı yuvarlanmamış işaretle (olay CSV'sinde 1987 farkı 0,0'a yuvarlanıyor).
  python algoritma/abd_dipgiris_duyarlilik.py      (önce: python algoritma/abd_dipgiris_gorulmemis.py --veri)"""
import os, sys
import numpy as np
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [BURA, os.path.dirname(BURA)]
import abd_dipgiris_gorulmemis as G
BU = G.BU


def tam_pencere(b, idx, i, ara=G.ARA):
    if i < ara:
        return False
    return bool(b.reindex(idx[i - ara:i]).notna().all())


def main():
    D, _ = G.yukle()
    for ad, d in D.items():
        idx, c, b, don = d["idx"], d["c"], d["b"], G.DON[ad]; a, z = don["tümü"]
        s = G.sinyal(b, idx, don); y = BU.ileri(c, G.H); m = BU.gecerli(idx, y, G.H, a, z); t = y[m].mean()
        ev = G.olay_sira(s, idx, don); ev = ev[m[ev]]; tp = np.array([tam_pencere(b, idx, i) for i in ev], bool)
        for etk, e in (("ana (ön kayıt)", ev), ("tam pencere", ev[tp])):
            v = y[e]; f = v - t
            print(f"{ad:8s} {etk:15s} olay {len(v):2d}  getiri artı {(v > 0).sum():2d}  ort {v.mean():+.3f}  tüm günler {t:.3f}  fark {v.mean() - t:+.3f}  fark artı {(f > 0).sum():2d}")
        if (~tp).any():
            print(f"         penceresi eksik olaylar: {[str(idx[i].date()) for i in ev[~tp]]}")
        if ad == "ABD":
            for i in ev:
                print(f"         {idx[i].date()}  getiri {y[i]:+.4f}  fark {y[i] - t:+.4f}  tam pencere {'evet' if tam_pencere(b, idx, i) else 'HAYIR'}")
    for etk, suz in (("ana (ön kayıt)", False), ("tam pencere", True)):
        x = []
        for ad, i, t_ in G.havuz(D):
            d = D[ad]; a, z = G.DON[ad]["tümü"]; y = BU.ileri(d["c"], G.H); m = BU.gecerli(d["idx"], y, G.H, a, z)
            if m[i] and (not suz or tam_pencere(d["b"], d["idx"], i)):
                x.append(y[i] - y[m].mean())
        x = np.array(x)
        print(f"HAVUZ {etk:15s} olay {len(x)}  fark artı (yuvarlanmamış) {(x > 0).sum()}  fark = 0 {(x == 0).sum()}  ort fark {x.mean():+.3f}  en küçük |fark| {np.abs(x).min():.4f}")


if __name__ == "__main__":
    main()
