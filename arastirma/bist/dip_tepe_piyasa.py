"""BIST 100 (USD bazli) dip/tepe modeli: ABD'deki yontemin aynisi (GBM, yillik walk-forward, yalniz kesinlesmis etiketle egitim).
Etiket: zigzag %15 (BIST oynakligi ABD'nin ~1,5 kati; ABD'de %10), bolge = donume +-10 gun ve %5 fiyat yakinligi.
'Onceden': onumuzdeki 20/60 islem gununde donum olusacak mi. Sinyal: skor, o gune kadarki OOS skorlarin ust %5'i.
Cikti: sonuclar/dt_piyasa.csv, sonuclar/dt_piyasa_oos.pkl"""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from bist import veri
from bist.dt_ortak import etiketle, walk, esik_genisleyen, onceden_etiket, dongu, teknik, genislik, dis_ozellik

THR, W, TOL = 0.15, 10, 0.05


def hazirla():
    px, ek, kur = veri.yukle(usd=True)
    end = pd.read_pickle(os.path.join(veri.DATA, "endeks_dis.pkl"))["XU100.IS"].reindex(px["Close"].index)
    k = kur.reindex(end.index)
    x = end.copy()
    for a in ("Open", "High", "Low", "Close"):
        x[a] = end[a] / k
    x = x.ffill()
    T = teknik(x, "p_")
    TL = teknik(end.ffill(), "tl_")[["tl_ma200", "tl_dd252", "tl_r20", "tl_rsi14"]]
    G = genislik(px["Close"].where(px["Close"].notna()))
    Xd = dis_ozellik(x.index, ek, kur)
    Dg = dongu(x.Close, THR)
    X = pd.concat([T, TL, G, Xd, Dg], axis=1)
    L = etiketle(x.Close, THR, W, TOL)
    D = X.join(L)
    for H in (20, 60):
        o, _ = onceden_etiket(x.Close, THR, H)
        D[f"odip{H}"] = o[f"dip{H}"]; D[f"otepe{H}"] = o[f"tepe{H}"]; D[f"bil{H}"] = o[f"bilinme{H}"]
    c = x.Close
    for H in (20, 60, 120):
        D[f"y{H}"] = c.shift(-(H + 1)) / c.shift(-1) - 1
    D["fiyat"] = c
    ix = x.index
    bt = lambda s: [ix[int(v)] if v == v else pd.NaT for v in s]
    D["bt_bolge"] = bt(D.bilinme); D["bt20"] = bt(D.bil20); D["bt60"] = bt(D.bil60)
    D = D.iloc[250:].reset_index(names="tarih")
    D.attrs["donumler"] = L.attrs["donumler"]
    return D, list(X.columns)


def degerlendir(o, D, hedef, q=0.95):
    o = o.merge(D[["tarih", hedef, "y20", "y60", "y120"]], on="tarih")
    o["esik"] = esik_genisleyen(o, q, 500); o["sinyal"] = o.p >= o.esik
    o = o[o.esik.notna()]
    v = o.dropna(subset=[hedef]); S = o[o.sinyal]; Sv = S.dropna(subset=[hedef])
    tip = -1 if "dip" in hedef else 1
    piv = [d for d, t, k, p in D.attrs["donumler"] if t == tip and o.tarih.min() <= d <= v.tarih.max()]
    gun = o.tarih.values; sg = o.tarih[o.sinyal].values; hit = []
    pen = W if hedef in ("dip", "tepe") else int(hedef.lstrip("odiptepe"))
    for d in piv:
        i = np.searchsorted(gun, np.datetime64(d))
        js = np.searchsorted(gun, sg) - i
        hit.append(bool(((js >= -pen) & (js <= (W if hedef in ("dip", "tepe") else 0))).any()))
    return dict(hedef=hedef, auc=roc_auc_score(v[hedef], v.p), baz=100 * v[hedef].mean(), sinyal_gun=len(S),
                isabet=100 * Sv[hedef].mean() if len(Sv) else np.nan, donum=len(piv), yakalanan=int(sum(hit)),
                s_y20=100 * S.y20.mean(), s_y60=100 * S.y60.mean(), s_y120=100 * S.y120.mean(), s_y60_arti=100 * (S.y60.dropna() > 0).mean(),
                tum_y20=100 * o.y20.mean(), tum_y60=100 * o.y60.mean(), tum_y120=100 * o.y120.mean(), tum_y60_arti=100 * (o.y60.dropna() > 0).mean()), o


if __name__ == "__main__":
    D, F = hazirla()
    print(len(D), "gun", len(F), "ozellik; dip orani %.3f tepe %.3f" % (D.dip.mean(), D.tepe.mean()))
    print("donumler:", [(str(d.date()), t) for d, t, k, p in D.attrs["donumler"]])
    rows, keep = [], {}
    yillar = range(2010, 2027)
    for hedef, bcol in (("dip", "bt_bolge"), ("tepe", "bt_bolge"), ("odip20", "bt20"), ("otepe20", "bt20"), ("odip60", "bt60"), ("otepe60", "bt60")):
        Dh = D.assign(bilinme_tarihi=D[bcol])
        for kind in ("gbm", "logit"):
            o = walk(Dh, F, hedef, yillar, kind, leaf=30)
            r, oo = degerlendir(o, D, hedef)
            rows.append(dict(model=kind, **r)); keep[(kind, hedef)] = oo
            print(rows[-1], flush=True)
    R = pd.DataFrame(rows).round(2)
    R.to_csv("sonuclar/dt_piyasa.csv", index=False); pd.to_pickle(keep, "sonuclar/dt_piyasa_oos.pkl")
    print(R.to_string())
