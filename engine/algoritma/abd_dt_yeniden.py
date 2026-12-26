"""ABD ekranındaki S&P 500 dip / tepe modelinin (piyasa_yonu/dip_tepe) yürüyen örnek-dışı skorunu yeniden üretir → sonuclar/abd_dt_oos.csv.
Eğitim sırasında yazılan data/dt_piyasa_oos.pkl ve on_piyasa_oos.pkl depoda yok; burada aynı özellik (ozellik.piyasa_ozellik + onceden.dongu / balon),
aynı etiket (0,10 / 10 / 0,04; önceden 20 ve 60 gün) ve aynı model (fit.walk, gbm, leaf 30) kullanılır. Her test yılı yalnız o yıldan önce kesinleşmiş
etiketlerle eğitilir. Denetim: skor dağılımı canlı modelin kaydettiği yüzdeliklerle (model/meta.json, on_meta.json) karşılaştırılır.
Motor dosyasına dokunmaz; /tmp/dtk altındaki kopyada çalışır.  python algoritma/abd_dt_yeniden.py  (indirme ~1 dk + eğitim ~1 dk)"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); KOK = "/tmp/dtk"; PY = os.path.join(KOK, "piyasa_yonu")
CSV = os.path.join(BURA, "sonuclar", "abd_dt_oos.csv"); HEDEF = ("dip", "tepe", "dip20", "tepe20", "dip60", "tepe60"); YILLAR = range(1999, 2027)


def veri():
    """Kopya + endeks ve 365 hisse (genişlik için). Makro / opsiyon dosyaları depodaki önbellektir."""
    if not os.path.exists(os.path.join(PY, "data", "endeks_ohlcv.pkl")):
        shutil.rmtree(PY, ignore_errors=True); shutil.copytree(os.path.join(ENG, "piyasa_yonu"), PY)
        subprocess.run([sys.executable, os.path.join(PY, "dip_tepe", "indir.py")], check=True)


def tablo():
    os.chdir(PY); sys.path[:0] = [PY, os.path.join(PY, "dip_tepe"), os.path.join(PY, "hisse")]
    import ozellik as OZ
    from etiket import etiketle
    from onceden import balon, dongu, onceden_etiket
    kesim = pd.read_csv("data/yahoo.csv", index_col=0, parse_dates=True).index[-1]        # makro önbelleğin son günü: sonrası üretilmez
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna(); g = g[g.index <= kesim]
    c = pd.concat([pd.read_pickle(f"data/{f}.pkl").xs("Close", axis=1, level=1) for f in ("hisse_ohlcv_1990", "hisse2_ohlcv")], axis=1).reindex(g.index)
    M = OZ.piyasa_ozellik(g, OZ.genislik(c)); O = pd.concat([M, dongu(g.Close, 0.10), balon(g.Close)], axis=1)
    gun = lambda k: pd.to_datetime([g.index[int(i)] if i == i else pd.NaT for i in k])
    D = O.copy(); D["tarih"] = g.index; E = etiketle(g.Close, 0.10, 10, 0.04); D["dip"], D["tepe"], D["bil"] = E.dip, E.tepe, gun(E.bilinme)
    for H in (20, 60):
        L, _ = onceden_etiket(g.Close, 0.10, H); D[f"dip{H}"], D[f"tepe{H}"], D[f"bil{H}"] = L[f"dip{H}"], L[f"tepe{H}"], gun(L[f"bilinme{H}"])
    D[D.tarih >= "1990-01-01"].to_pickle(os.path.join(KOK, "tablo.pkl")); json.dump([list(M.columns), list(O.columns)], open(os.path.join(KOK, "oz.json"), "w"))


def egit(h):
    sys.path.insert(0, os.path.join(PY, "dip_tepe")); from fit import walk
    D = pd.read_pickle(os.path.join(KOK, "tablo.pkl")); F0, F1 = json.load(open(os.path.join(KOK, "oz.json"))); sfx = h[-2:] if h[-2:] in ("20", "60") else ""
    D["bilinme_tarihi"] = D["bil" + sfx]
    return h, walk(D, F1 if sfx else F0, h, YILLAR, "gbm", 30).set_index("tarih").p


def main():
    veri(); tablo()
    with ProcessPoolExecutor(3) as ex: S = dict(ex.map(egit, HEDEF))
    o = pd.DataFrame(S)[list(HEDEF)]; o.round(5).to_csv(CSV, date_format="%Y-%m-%d")
    m = {**json.load(open(f"{PY}/dip_tepe/model/meta.json")), **json.load(open(f"{PY}/dip_tepe/model/on_meta.json"))}; q = np.linspace(0, 1, 101)
    print("satır", len(o), o.index[0].date(), o.index[-1].date())
    for h in HEDEF:
        e = m["piyasa_" + h]; y = np.quantile(o[h].dropna(), q)
        print(f"{h:7s} eşik canlı {e['esik']:.3f} yeniden {o[h].quantile(.95):.3f} | yüzdelik korelasyonu {np.corrcoef(y, e['yuzdelikler'])[0, 1]:.4f} | ort. mutlak fark {np.abs(y - np.array(e['yuzdelikler'])).mean():.4f}")


if __name__ == "__main__":
    main()
