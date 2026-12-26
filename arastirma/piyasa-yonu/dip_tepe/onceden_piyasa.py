import sys; sys.path.insert(0, "dip_tepe"); sys.path.insert(0, "hisse")
import numpy as np, pandas as pd
from fit import *; from onceden import *
THR = 0.10; HS = (20, 60)
def hazirla():
    D = pd.read_pickle("data/dt_piyasa.pkl").set_index("tarih"); grp = pd.read_csv("data/dt_grup.csv", index_col=0).iloc[:, 0].to_dict(); c = D.fiyat
    X = pd.concat([dongu(c, THR), balon(c)], axis=1)
    for k in X.columns: grp[k] = "dongu" if k.startswith("d_") else "balon"
    D = D.join(X)
    for H in HS:
        L, piv = onceden_etiket(c, THR, H); D[f"tepe{H}"] = L[f"tepe{H}"]; D[f"dip{H}"] = L[f"dip{H}"]; D[f"bil{H}"] = [c.index[int(k)] if k == k else pd.NaT for k in L[f"bilinme{H}"]]
    D["tepe_kalan"] = L.tepe_kalan; D["dip_kalan"] = L.dip_kalan
    D = D.reset_index(); D.attrs["donumler"] = [(c.index[i], t) for i, t, cf in piv]; return D, grp
def degerlendir(o, D, hedef, H, ad, q=0.95):
    tur = "tepe" if hedef.startswith("tepe") else "dip"
    o = o.merge(D[["tarih", hedef, "y20", "y60", "mdd60", "mup60", "d_son_teyit_tepe", f"{tur}_kalan"]], on="tarih"); o["esik"] = esik_genisleyen(o, q, 500); o["sinyal"] = o.p >= o.esik
    v = o.dropna(subset=[hedef]); S = o[o.sinyal]; Sv = S.dropna(subset=[hedef]); tip = 1 if tur == "tepe" else -1; days = o.tarih.values; sig = np.searchsorted(days, o.tarih[o.sinyal].values)
    piv = [d for d, t in D.attrs["donumler"] if t == tip and o.tarih[o.esik.notna()].min() <= d <= v.tarih.max()]; hit = []; lead = []
    for d in piv:
        i = np.searchsorted(days, np.datetime64(d)); w = sig[(sig < i) & (sig >= i-H)]; hit.append(len(w) > 0); lead += [i - w.min()] if len(w) else []
    st = v[v.d_son_teyit_tepe == (0 if tur == "tepe" else 1)]                               # ilgili dongu durumu icinde ayirma gucu
    return dict(model=ad, hedef=hedef, auc=roc_auc_score(v[hedef], v.p), auc_durum_ici=roc_auc_score(st[hedef], st.p) if st[hedef].nunique() > 1 else np.nan, baz=100*v[hedef].mean(), sinyal_gun=len(S), isabet=100*Sv[hedef].mean() if len(Sv) else np.nan,
                donum=len(piv), onceden_yakalanan=sum(hit), medyan_onculuk_gun=np.median(lead) if lead else np.nan, s_y20=100*S.y20.mean(), s_y60=100*S.y60.mean(), s_mdd60=100*S.mdd60.mean(), s_mdd60_10=100*(S.mdd60.dropna() <= -.10).mean(),
                s_mup60=100*S.mup60.mean(), tum_y20=100*o.y20.mean(), tum_y60=100*o.y60.mean(), tum_mdd60=100*o.mdd60.mean(), tum_mdd60_10=100*(o.mdd60.dropna() <= -.10).mean(), tum_mup60=100*o.mup60.mean()), o
def walkH(D, F, hedef, H, years, kind, leaf=30):
    D2 = D.drop(columns=["bilinme_tarihi"], errors="ignore").rename(columns={f"bil{H}": "bilinme_tarihi"}); return walk(D2, F, hedef, years, kind, leaf)
if __name__ == "__main__":
    D, grp = hazirla(); D.to_pickle("data/on_piyasa.pkl"); pd.Series(grp).to_csv("data/on_grup.csv"); F = list(grp); rows = []; keep = {}
    print(len(F), {h: round(D[h].mean(), 3) for h in ("tepe20", "tepe60", "dip20", "dip60")}, flush=True)
    cfg = [("gbm hepsi", "gbm", F), ("logit makro (literatur)", "logit", [f for f in F if grp[f] == "makro_kredi"]), ("gbm makro+balon+dongu", "gbm", [f for f in F if grp[f] in ("makro_kredi", "balon", "dongu")]),
           ("kiyas: yalniz dongu", "gbm", [f for f in F if grp[f] == "dongu"]), ("kiyas: yalniz teknik", "gbm", [f for f in F if grp[f] == "teknik"]), ("gbm hepsi - dongu", "gbm", [f for f in F if grp[f] != "dongu"]),
           ("yalniz balon", "gbm", [f for f in F if grp[f] == "balon"]), ("yalniz vix+opsiyon", "gbm", [f for f in F if grp[f] in ("vix", "opsiyon")]), ("yalniz genislik", "gbm", [f for f in F if grp[f] == "genislik"]), ("logit hepsi", "logit", F)]
    for ad, kind, fs in cfg:
        for H in HS:
            for tur in ("tepe", "dip"):
                h = f"{tur}{H}"; o = walkH(D, fs, h, H, range(1997, 2027), kind); r, oo = degerlendir(o, D, h, H, ad); rows.append(r); keep[(ad, h)] = oo
        pd.DataFrame(rows).to_csv("results/on_piyasa.csv", index=False); print(ad, flush=True)
    pd.to_pickle(keep, "data/on_piyasa_oos.pkl"); R = pd.DataFrame(rows)
    print(R[["model", "hedef", "auc", "auc_durum_ici", "baz", "isabet", "onceden_yakalanan", "donum", "medyan_onculuk_gun", "s_y60", "tum_y60", "s_mdd60_10", "tum_mdd60_10"]].round(2).sort_values(["hedef", "model"]).to_string(index=False))
