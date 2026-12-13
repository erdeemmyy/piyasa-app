"""Sinyallerin 6 ay / 1 yil / 5 yil ufkunda sonuclari (surum 4).  python ufuk_analizi.py   (once run_final_v4.py)"""
import numpy as np, pandas as pd, warnings, pathlib
warnings.filterwarnings("ignore"); pd.set_option("display.width", 250)
from phantom_direction import data, features2 as F2, regime3 as R3
RES = pathlib.Path("results"); Z = pd.read_pickle(RES / "v4.pkl"); outs, full = Z["outs"], Z["full"]
H = {"6 ay": 126, "1 yil": 252, "5 yil": 1260}
GR = {"S&P 500 (1990-2026)": {"^GSPC1990": full}, "7 baska endeks": {k: outs[k] for k in ("QQQ", "IWM", "EFA", "EEM", "^GDAXI", "^FTSE", "^N225")},
      "11 sektor": {k: outs[k] for k in data.SECTORS}}
def conds(o):
    ent = (o.durum == "AYI") & (o.durum.shift(1) != "AYI")
    return {"Tum gunler": pd.Series(True, index=o.index), "NORMAL durumundaki gunler": o.durum == "NORMAL", "AYI durumundaki gunler": o.durum == "AYI",
            "AYI'ya giris gunu": ent, "Teyitli FIRSAT bayragi (puan 2-3)": o.firsat_bayrak & (o.puan >= 2), "Teyitli FIRSAT bayragi (puan 0-1)": o.firsat_bayrak & (o.puan < 2),
            "ERKEN FIRSAT bayragi (puan 1-3)": o.erken_firsat_bayrak & (o.puan >= 1), "ERKEN FIRSAT bayragi (puan 0)": o.erken_firsat_bayrak & (o.puan < 1)}
rows = []
for g, d in GR.items():
    acc = {}
    for name, o in d.items():
        o = o[o.index >= "1990-06-01"]; p = o.fiyat
        for cn, m in conds(o).items():
            for hn, h in H.items():
                r = (p.shift(-(h + 1)) / p.shift(-1) - 1)[m.values].dropna()
                mn = (F2.fwd_max_drawdown(p, h))[m.values].dropna()
                a = acc.setdefault((cn, hn), {"r": [], "m": []}); a["r"] += list(r.values); a["m"] += list(mn.values)
    for (cn, hn), a in acc.items():
        r, m = np.array(a["r"]), np.array(a["m"])
        if len(r) < 3: continue
        rows.append({"grup": g, "kosul": cn, "ufuk": hn, "n": len(r), "ort_getiri": r.mean(), "medyan": np.median(r), "yukselis_orani": (r > 0).mean(),
                     "kotu_durum_%10": np.percentile(r, 10), "iyi_durum_%90": np.percentile(r, 90), ">=%10_dusus_orani": (r <= -0.10).mean(), "ufuk_ici_ort_en_derin": m.mean()})
T = pd.DataFrame(rows); T.to_csv(RES / "v4_ufuk_analizi.csv", index=False)
for g in GR:
    print("==", g); print(T[T.grup == g].drop(columns="grup").round(3).to_string(index=False))
# S&P 500: AYI girisleri tek tek
o = full[full.index >= "1990-06-01"]; p = o.fiyat; ent = o.index[(o.durum == "AYI") & (o.durum.shift(1) != "AYI")]
E = pd.DataFrame({"neden": o.neden.reindex(ent), **{hn: (p.shift(-(h + 1)) / p.shift(-1) - 1).reindex(ent) for hn, h in H.items()}}); E.to_csv(RES / "v4_ufuk_ayi_girisleri_SP500.csv"); print(E.round(3).to_string())
fl = o.index[o.firsat_bayrak | o.erken_firsat_bayrak]
Fz = pd.DataFrame({"erken": o.erken_firsat_bayrak.reindex(fl), "teyitli": o.firsat_bayrak.reindex(fl), "puan": o.puan.reindex(fl), "durum": o.durum.reindex(fl), **{hn: (p.shift(-(h + 1)) / p.shift(-1) - 1).reindex(fl) for hn, h in H.items()}}); Fz.to_csv(RES / "v4_ufuk_firsat_bayraklari_SP500.csv"); print(Fz.round(3).to_string())
