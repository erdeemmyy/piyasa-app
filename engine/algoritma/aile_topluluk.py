"""Tur 4b: parametre seçimi yerine aile topluluğu. Her (aile, politika) için tüm parametre üyelerinin eşit ağırlıklı ortalaması tek aday olur
(aşırı uydurmaya dayanıklı). Yürüyen seçim bu ~100 topluluk arasında yapılır.  python algoritma/aile_topluluk.py abd|bist"""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import tara2 as T2, tara4 as T4

piy = sys.argv[1]
S = T2.calistir(piy, ek=T4.ek_abd if piy == "abd" else T4.ek_bist)
tek = S["aile"] != "capraz"; df = pd.DataFrame(S["M"][:, tek]); grp = pd.Series(list(zip(S["aile"][tek], S["pol"][tek])))
cols, ad = [], []
for g, ix in grp.groupby(grp).groups.items():
    cols.append(df.iloc[:, list(ix)].mean(1).values); ad.append(f"{g[0]} [{g[1]}] ({len(ix)} üye)")
M = np.vstack(cols).T; idx = S["idx"]; ay = S["ay"]
S2 = dict(M=M, idx=idx, ay=ay, isim=np.array(ad, object), pol=np.array([""] * len(ad), object))
satir = [dict(yontem="al-tut", **T2.ozet(S["altut"], idx, ay))]
for k, r in S["taban"].items(): satir.append(dict(yontem=k, **T2.ozet(r, idx, ay)))
for yon, kk, et in (("sharpe", 1, "YÜRÜYEN topluluk en iyi Sharpe"), ("ilk", 3, "YÜRÜYEN topluluk ilk 3"), ("mar", 1, "YÜRÜYEN topluluk en iyi getiri/düşüş")):
    r, kay = T2.secim(S2, yon, kk); satir.append(dict(yontem=et, **T2.ozet(r, idx, ay))); kay.to_csv(os.path.join(T2.SON, f"{piy}_t4b_{yon}.csv"), index=False)
Y = pd.DataFrame(satir); Y.to_csv(os.path.join(T2.SON, f"{piy}_t4b_ozet.csv"), index=False, float_format="%.3f")
tr = idx < pd.Timestamp(ay["oos"]); te = ~tr
A = pd.DataFrame(dict(topluluk=ad, once=M[tr].mean(0) / M[tr].std(0) * 15.87, sonra=M[te].mean(0) / M[te].std(0) * 15.87))
for k, (a, b) in dict(y1=(ay["oos"], ay["bolme"]), y2=(ay["bolme"], None)).items():
    mm = (idx >= pd.Timestamp(a)) & ((idx < pd.Timestamp(b)) if b else True)
    for j, nm in enumerate(ad):
        m = T2.metrik(M[mm, j]); A.loc[j, f"{k}_yillik"] = m["yillik"]; A.loc[j, f"{k}_mdd"] = m["mdd"]; A.loc[j, f"{k}_sharpe"] = m["sharpe"]
A.sort_values("once", ascending=False).to_csv(os.path.join(T2.SON, f"{piy}_t4b_topluluklar.csv"), index=False, float_format="%.3f")
pd.set_option("display.width", 250); print(Y.to_string(float_format="%.2f"))
print(A.sort_values("once", ascending=False).head(15).to_string(float_format="%.2f"))
print("korelasyon önce/sonra:", round(np.corrcoef(np.nan_to_num(A.once), np.nan_to_num(A.sonra))[0, 1], 2))
