"""Hata analizi: yanlis FIRSAT ve yanlis AYI sinyallerinde hangi parametreler farkliydi?
Olaylar: 20 varlik (SPY, S&P 500 1990-2001, 7 endeks, 11 sektor). Cift yonlu donem sinamasi: <=2011 ve >=2012."""
import numpy as np, pandas as pd, warnings, pathlib
warnings.filterwarnings("ignore")
from sklearn.metrics import roc_auc_score
from phantom_direction import data, features as F, features2 as F2, regime3 as R3
RES = pathlib.Path("results")
d = data.load("data"); y = d["yahoo"]; fred = d["fred"]
Z = pd.read_pickle(RES / "v3.pkl"); outs = Z["outs"]
bidx = pd.bdate_range("1988-01-01", y.index[-1])

from phantom_direction import context as C
def asset_feats(p: pd.Series) -> pd.DataFrame:
    a = pd.DataFrame(index=p.index)
    hi = p.rolling(252, min_periods=120).max(); ma = p.rolling(200).mean()
    a["dusus_derinligi"] = p / hi - 1
    a["dusus_dip_60g"] = (p / hi - 1).rolling(60).min()
    last_high = pd.Series(np.where(p >= hi, np.arange(len(p)), np.nan), index=p.index).ffill()
    a["zirveden_gecen_gun"] = np.arange(len(p)) - last_high
    a["200g_alti_gun_orani"] = (p < ma).where(ma.notna()).rolling(250, min_periods=100).mean()
    a["200g_ort_egimi"] = ma / ma.shift(60) - 1
    a["dipten_tepki"] = p / p.rolling(60).min() - 1
    a["getiri_250g_gecmis"] = p / p.shift(250) - 1
    return a

G = C.context(y, fred, d["news_sffed"])
fe, ae = [], []
for name, o in outs.items():
    p = o.fiyat; A = asset_feats(p); ctx = G.reindex(p.index, method="ffill")
    ev = o.index[o.firsat_bayrak.values]
    t = pd.concat([ctx.loc[ev], A.loc[ev]], axis=1)
    t["onceki_ayi"] = (o.durum.shift(1).reindex(ev) == "AYI").astype(float).values
    t["getiri_120g"] = F2.fwd_return(p, 120).reindex(ev).values; t["getiri_250g"] = F2.fwd_return(p, 250).reindex(ev).values
    t["maxdusus_60g"] = F2.fwd_max_drawdown(p, 60).reindex(ev).values; t["maxdusus_120g"] = F2.fwd_max_drawdown(p, 120).reindex(ev).values
    t.insert(0, "varlik", name); fe.append(t.reset_index(names="tarih"))
    sp = R3.spells(o)
    if len(sp):
        en = pd.to_datetime(sp.giris)
        s = pd.concat([ctx.loc[en].reset_index(drop=True), A.loc[en].reset_index(drop=True)], axis=1)
        s["fayda"] = sp.fayda.values; s["donem_ici_en_dusuk"] = sp.donem_ici_en_dusuk.values; s["gun"] = sp.gun.values
        s.insert(0, "varlik", name); s.insert(1, "tarih", en.values); ae.append(s)
FE = pd.concat(fe, ignore_index=True); AE = pd.concat(ae, ignore_index=True)
FE = FE[FE.tarih >= "1990-06-01"]; AE = AE[AE.tarih >= "1990-06-01"]
FE["basarili"] = ((FE.getiri_120g > 0) & (FE.maxdusus_120g > -0.10)).astype(float).where(FE.getiri_120g.notna())
AE["gercek_ayi"] = (AE.donem_ici_en_dusuk <= -0.10).astype(float)
FE.to_csv(RES / "hata_firsat_olaylari.csv", index=False); AE.to_csv(RES / "hata_ayi_girisleri.csv", index=False)
feats = [c for c in list(G.columns) + list(asset_feats(outs["SPY"].fiyat).columns) + ["onceki_ayi"]]

def uni(T, label, feats):
    rows = []
    for f in feats:
        if f not in T: continue
        r = {"parametre": f}
        for nm, m in (("hepsi", T.tarih > "1900"), ("<=2011", T.tarih <= "2011-12-31"), (">=2012", T.tarih >= "2012-01-01")):
            z = T[m][[f, label]].dropna()
            r[f"AUC_{nm}"] = roc_auc_score(z[label], z[f]) if len(z) > 25 and z[label].nunique() > 1 and z[f].nunique() > 1 else np.nan
            r[f"n_{nm}"] = len(z)
        a, b = r["AUC_<=2011"] - 0.5, r["AUC_>=2012"] - 0.5
        r["tutarli"] = bool(a * b > 0 and min(abs(a), abs(b)) >= 0.08)
        r["ort_basarili"] = T.loc[T[label] == 1, f].mean(); r["ort_basarisiz"] = T.loc[T[label] == 0, f].mean()
        rows.append(r)
    return pd.DataFrame(rows).sort_values("AUC_hepsi")
pd.set_option("display.width", 250)
print("FIRSAT olaylari:", len(FE), "basari orani", FE.basarili.mean().round(3), "| <=2011:", FE[FE.tarih <= "2011-12-31"].basarili.mean().round(3), ">=2012:", FE[FE.tarih >= "2012"].basarili.mean().round(3))
U1 = uni(FE, "basarili", feats); U1.to_csv(RES / "hata_firsat_parametreler.csv", index=False); print(U1.round(3).to_string(index=False))
print("AYI girisleri:", len(AE), "gercek ayi orani", AE.gercek_ayi.mean().round(3))
U2 = uni(AE, "gercek_ayi", [f for f in feats if f != "onceki_ayi"]); U2.to_csv(RES / "hata_ayi_parametreler.csv", index=False); print(U2.round(3).to_string(index=False))
