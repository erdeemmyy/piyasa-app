"""Hata analizinden cikan ayirt edici parametrelerle FIRSAT kalite notu ve AYI teyidi: donemler arasi capraz sinama."""
import numpy as np, pandas as pd, warnings, pathlib
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
RES = pathlib.Path("results"); pd.set_option("display.width", 250)
FE = pd.read_csv(RES / "hata_firsat_olaylari.csv", parse_dates=["tarih"]); AE = pd.read_csv(RES / "hata_ayi_girisleri.csv", parse_dates=["tarih"])
F3 = ["enflasyon_yillik", "vix_zirve_120g", "kredi_zirveden_daralma"]
A, Bm = FE.tarih <= "2011-12-31", FE.tarih >= "2012-01-01"
print("era medyanlari:\n", pd.DataFrame({"<=2011": FE[A][F3].median(), ">=2012": FE[Bm][F3].median(), "hepsi": FE[F3].median()}).round(2))
for tr, te, nm in ((A, Bm, "egit<=2011 -> test>=2012"), (Bm, A, "egit>=2012 -> test<=2011")):
    X = FE[F3 + ["basarili"]].dropna(); Xtr, Xte = X[tr.reindex(X.index)], X[te.reindex(X.index)]
    mu, sd = Xtr[F3].mean(), Xtr[F3].std()
    m = LogisticRegression(C=1.0).fit((Xtr[F3] - mu) / sd, Xtr.basarili)
    p = m.predict_proba((Xte[F3] - mu) / sd)[:, 1]
    print(nm, "test AUC", round(roc_auc_score(Xte.basarili, p), 3), "katsayilar", dict(zip(F3, m.coef_[0].round(2))))
FE["puan"] = (FE.enflasyon_yillik <= 3.0).astype(int) + (FE.vix_zirve_120g >= 40).astype(int) + (FE.kredi_zirveden_daralma <= -0.15).astype(int)
FE["not"] = np.where(FE.puan >= 2, "A", "B")
grp = np.where(FE.varlik == "SPY", "SPY", np.where(FE.varlik.isin(["^GSPC", "QQQ", "IWM", "EFA", "EEM", "^GDAXI", "^FTSE", "^N225"]), "8 endeks", "11 sektor"))
FE["grup"] = grp; FE["era"] = np.where(A, "<=2011", ">=2012")
agg = lambda g: pd.Series({"olay": len(g), "basari": g.basarili.mean(), "getiri_120g": g.getiri_120g.mean(), "getiri_250g": g.getiri_250g.mean(),
                           "kazanma_120g": (g.getiri_120g.dropna() > 0).mean(), "maxdusus_120g": g.maxdusus_120g.mean()})
t1 = FE.groupby(["era", "not"]).apply(agg); t2 = FE.groupby(["grup", "not"]).apply(agg); t3 = FE.groupby(["puan"]).apply(agg)
print(t1.round(3)); print(t2.round(3)); print(t3.round(3))
pd.concat({"donem": t1, "grup": t2}).to_csv(RES / "hata_firsat_not_ozeti.csv")
s = FE[((FE.varlik == "^GSPC") & (FE.tarih < "2002")) | ((FE.varlik == "SPY") & (FE.tarih >= "2002"))].sort_values("tarih")
print(s[["tarih", "varlik", "not", "puan", "enflasyon_yillik", "vix_zirve_120g", "kredi_zirveden_daralma", "onceki_ayi", "getiri_120g", "getiri_250g", "maxdusus_120g"]].round(3).to_string(index=False))
s.to_csv(RES / "hata_firsat_SP500_notlu.csv", index=False)
FE.to_csv(RES / "hata_firsat_olaylari.csv", index=False)
# AYI teyidi
AE["teyit"] = np.where(AE.tbill_degisim_250g < 0, "Fed indiriyor", "Fed indirmiyor"); AE["era"] = np.where(AE.tarih <= "2011-12-31", "<=2011", ">=2012")
ag2 = lambda g: pd.Series({"giris": len(g), "gercek_ayi_orani": g.gercek_ayi.mean(), "ort_fayda": g.fayda.mean(), "karli_oran": (g.fayda > 0).mean(), "ort_en_dusuk": g.donem_ici_en_dusuk.mean()})
t4 = AE.groupby(["era", "teyit"]).apply(ag2); print(t4.round(3)); t4.to_csv(RES / "hata_ayi_teyit_ozeti.csv")
print(AE[AE.varlik == "SPY"][["tarih", "teyit", "tbill_degisim_250g", "enflasyon_yillik", "fayda", "donem_ici_en_dusuk", "gun"]].round(3).to_string(index=False))
