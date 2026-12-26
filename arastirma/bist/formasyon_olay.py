"""BIST formasyon kirilimlari olay calismasi. Kripto/ABD calismasindaki tespit kodu (../kripto/teknik.py desenler,
gercek zamanli sinyal mumu, ileriye bakma yok) degistirilmeden kullanilir. Formasyonlar TL grafikte aranir (yatirimcinin
gordugu grafik); getiriler USD bazinda ve XU100'e gore (goreli) olculur. Giris: sinyal gununun ertesi acilisi.
Islem simulasyonu: stop / olculen hedef / 60 gun, yon basina 15 bp. Kiyas: ayni hissede rastgele gunler (her 10 gunde bir).
Cikti: sonuclar/formasyon_olaylar.csv, sonuclar/formasyon_ozet.csv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PF_KRIPTO_DIR", "/mnt/project-files/kripto"))
import numpy as np, pandas as pd
from multiprocessing import Pool
from bist import veri
import teknik as TK

MAL = 0.0015
H = 60


def tek(args):
    t, df, kur, xu = args
    rows, base = [], []
    O, Hh, L, C = (df[a].values for a in ("Open", "High", "Low", "Close"))
    k = kur.reindex(df.index).ffill().values; x = xu.reindex(df.index).ffill().values
    n = len(df)
    for i in range(260, n - H - 1, 10):
        base.append(dict(t=t, tarih=df.index[i], usd60=(C[i + H] / k[i + H]) / (O[i + 1] / k[i + 1]) - 1,
                         gor60=(C[i + H] / O[i + 1]) / (x[i + H] / x[i + 1]) - 1))
    try:
        ps = TK.desenler(df, "1d")
    except Exception as e:
        return rows, base
    for p in ps:
        s = p.get("sinyal_idx")
        if s is None or s < 260 or s + H + 1 >= n:
            continue
        e = s + 1; g = O[e]; yon = 1 if p["yon"] == "long" else -1
        stop, hedef = p["stop"], p["hedef"]
        cik, neden = C[e + H - 1], "sure"
        for j in range(e, e + H):
            if yon > 0:
                if L[j] <= stop: cik, neden = min(stop, O[j]), "stop"; break
                if Hh[j] >= hedef: cik, neden = max(hedef, O[j]), "hedef"; break
            else:
                if Hh[j] >= stop: cik, neden = max(stop, O[j]), "stop"; break
                if L[j] <= hedef: cik, neden = min(hedef, O[j]), "hedef"; break
        jc = j
        islem_tl = yon * (cik / g - 1) - 2 * MAL
        islem_usd = yon * ((cik / k[jc]) / (g / k[e]) - 1) - 2 * MAL
        rows.append(dict(t=t, tip=p["tip"], yon=p["yon"], tarih=df.index[s], neden=neden, islem_tl=islem_tl, islem_usd=islem_usd,
                         usd20=(C[e + 19] / k[e + 19]) / (g / k[e]) - 1, usd60=(C[e + H - 1] / k[e + H - 1]) / (g / k[e]) - 1,
                         gor20=(C[e + 19] / g) / (x[e + 19] / x[e]) - 1, gor60=(C[e + H - 1] / g) / (x[e + H - 1] / x[e]) - 1))
    return rows, base


if __name__ == "__main__":
    px, ek, kur = veri.yukle(usd=False)
    xu = ek["XU100.IS"].ffill()
    isler = []
    for t in px["Close"].columns:
        df = pd.DataFrame({a: px[a][t] for a in ("Open", "High", "Low", "Close", "Volume")}).dropna(subset=["Close"])
        if len(df) > 400:
            isler.append((t, df, kur, xu))
    with Pool(os.cpu_count()) as pool:
        out = pool.map(tek, isler)
    R = pd.DataFrame([r for a, b in out for r in a]); Bz = pd.DataFrame([r for a, b in out for r in b])
    R.to_csv("sonuclar/formasyon_olaylar.csv", index=False)
    R["donem"] = np.where(R.tarih < "2017-01-01", "2006-2016", "2017-2026"); Bz["donem"] = np.where(Bz.tarih < "2017-01-01", "2006-2016", "2017-2026")
    rows = []
    for (tip, yon, dn), g in R.groupby(["tip", "yon", "donem"]):
        sg = 1 if yon == "long" else -1
        rows.append(dict(tip=tip, yon=yon, donem=dn, n=len(g), islem_usd_ort=100 * g.islem_usd.mean(), islem_usd_med=100 * g.islem_usd.median(),
                         isabet=100 * (g.islem_usd > 0).mean(), hedef_orani=100 * (g.neden == "hedef").mean(), stop_orani=100 * (g.neden == "stop").mean(),
                         yonlu_gor60=100 * sg * g.gor60.mean(), yonlu_gor60_arti=100 * (sg * g.gor60 > 0).mean(),
                         yonlu_usd60=100 * sg * g.usd60.mean()))
    for dn, g in Bz.groupby("donem"):
        rows.append(dict(tip="RASTGELE_GUN", yon="long", donem=dn, n=len(g), yonlu_gor60=100 * g.gor60.mean(), yonlu_gor60_arti=100 * (g.gor60 > 0).mean(),
                         yonlu_usd60=100 * g.usd60.mean()))
    S = pd.DataFrame(rows).round(2); S.to_csv("sonuclar/formasyon_ozet.csv", index=False)
    print(S.to_string())
