"""Gece 22 Ara 2026 — EK (ön kayıtlı DEĞİL, bist_formasyon.py sonuçları görüldükten sonra yazıldı): kaçınma tarafı sağlam mı, eski bulgu neden farklı?

  python algoritma/bist_formasyon_ek.py bist|abd

1. İkili tepe (27 ayar) ve OBO (9 ayar) aileleri; ana betikteki giriş, ufuk, yarı ve ölçüler aynı.
2. Uç değerlere dayanıklı ölçü: getirinin aynı günkü evren içindeki yüzdelik sırası − 50 (dört formasyon, varsayılan ayar).
3. BIST: wl_analyze ZAYIF / BEKLE ile örtüşme (kayıt sinyalden önceki son 30 gün) ve ZAYIF dışındaki sinyaller.
4. BIST: eski ölçü (XU100'e göre 60g − rastgele günlerin XU100'e göre 60g'si) ile aynı gün evren farkı yan yana, ikili dip."""
import sys, os
import numpy as np, pandas as pd
from multiprocessing import Pool
import bist_formasyon as B
from bist_formasyon import F, SON, VARS, ort_t, olc, ozet, zigzag_onay


def _aile(t):
    d = B._G["HS"][t]; out = set()
    for k in (2.0, 2.5, 3.0):
        pv, on = zigzag_onay(d, k); o = {p[0]: c for p, c in zip(pv, on)}
        isler = [("İkili tepe", f"t{x:.2f}_h{h:.2f}_k{k}", F.double_tops_bear, dict(tol=x, min_depth=h)) for x in (.02, .03, .04) for h in (.06, .08, .12)]
        isler += [("OBO", f"t{x:.2f}_k{k}", F.head_shoulders_bear, dict(tol=x)) for x in (.03, .04, .05)]
        for tip, ad, fn, kw in isler:
            for p in fn(d, pv, **kw):
                if p["kirilim_idx"] is not None: out.add((t, tip, ad, d.index[max(int(p["kirilim_idx"]), o[p["sag"]])], False))
    return sorted(out)


def main():
    piy = sys.argv[1] if len(sys.argv) > 1 else "bist"; HS, x, bas, bolme = B.hazirla(piy); B._G["HS"] = HS
    with Pool(4) as p: R = p.map(_aile, sorted(HS), chunksize=4)
    E = pd.DataFrame([r for rr in R for r in rr], columns=["t", "tip", "ayar", "tarih", "hacim"]); E = olc(HS, x, E[E.tarih >= bas].reset_index(drop=True), piy)
    E = E[E.fark20.notna()]; O = ozet(E, bolme); O = O[O.hacim == "hepsi"]; O.to_csv(os.path.join(SON, f"formasyon_{piy}_kacinma_aile.csv"), index=False)
    print(f"{piy} 1. aile")
    for tip in ("İkili tepe", "OBO"):
        Q = O[O.tip == tip].pivot(index="ayar", columns="donem", values=["fark20", "es20", "fark60", "es60"])
        for o in ("fark20", "es20", "fark60", "es60"):
            q = Q[o]; s = q["1. yarı"].idxmin()
            print(f"  {tip} {o}: ort {q['1. yarı'].mean():+.2f} / {q['2. yarı'].mean():+.2f}; eksi ayar {(q['1. yarı']<0).sum()}, {(q['2. yarı']<0).sum()} / {len(q)}; seçilen {s} {q.loc[s,'1. yarı']:+.2f} → {q.loc[s,'2. yarı']:+.2f}")
    V = pd.read_csv(os.path.join(SON, f"formasyon_{piy}_olay.csv.gz"), parse_dates=["tarih", "bit20", "bit60"])
    ix = x.index; C = pd.DataFrame({t: d.Close for t, d in HS.items()}).reindex(ix).ffill(limit=5); A = pd.DataFrame({t: d.Open for t, d in HS.items()}).reindex(ix)
    print(f"{piy} 2. yüzdelik sıra − 50 (t)")
    for h in (20, 60):
        P = (C.shift(-h) / A.shift(-1) - 1).rank(axis=1, pct=True) - 0.5
        V[f"s{h}"] = P.values[ix.get_indexer(V.tarih), P.columns.get_indexer(V.t)]
        for tip, Y in V.groupby("tip"):
            print(f"  {h}g {tip}: " + " | ".join("%+.1f (%.1f)" % ort_t(Z[f"s{h}"], Z.tarih, 2 if h == 20 else 6) for Z in (Y[Y[f"bit{h}"] < bolme], Y[Y.tarih >= bolme])))
    if piy != "bist": return
    W = pd.read_csv(os.path.join(SON, "wl_sinif_bist_kayit.csv.gz"), parse_dates=["tarih"])[["t", "tarih", "cls"]].sort_values("tarih")
    M = pd.merge_asof(V.sort_values("tarih"), W, on="tarih", by="t", tolerance=pd.Timedelta(days=30), allow_exact_matches=False)
    print("3. ZAYIF / BEKLE örtüşmesi")
    for tip in ("İkili tepe", "OBO"):
        Y = M[(M.tip == tip) & M.cls.notna()]; z = Y.cls.str.startswith("ZAYIF")
        print(f"  {tip}: kayıtlı {len(Y)}, ZAYIF payı %{100*z.mean():.0f} (tüm kayıtlarda %{100*W.cls.str.startswith('ZAYIF').mean():.0f})")
        for ad, K in (("ZAYIF", Y[z]), ("ZAYIF değil", Y[~z])):
            print(f"    {ad} n={len(K)} fark20: " + " | ".join("%+.2f (%.1f)" % ort_t(Z.fark20, Z.tarih, 2) for Z in (K[K.bit20 < bolme], K[K.tarih >= bolme])))
    xo = (x.Close.shift(-60) / x.Open.shift(-1) - 1); G = (C.shift(-60) / A.shift(-1) - 1).clip(-.95, 3); g = G.sub(xo, axis=0)
    D = V[V.tip == "İkili dip"].copy(); D["gor"] = D.g60 - xo.reindex(D.tarih).values
    print("4. ikili dip 60g: XU100'e göre olay | rastgele gün | fark || aynı gün evren farkı")
    for ad, a, b in (("1. yarı", bas, bolme), ("2. yarı", bolme, ix[-1])):
        m = (ix >= pd.Timestamp(a)) & (ix < b); d = D[(D.tarih >= a) & (D.tarih < b)]; r = np.nanmean(g[m].values[::10])
        print(f"  {ad}: {100*d.gor.mean():+.2f} | {100*r:+.2f} | {100*(d.gor.mean()-r):+.2f} || {100*d.fark60.mean():+.2f}")


if __name__ == "__main__":
    main()
