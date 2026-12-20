"""2. tur ek düzeltme (issue #11, 20 Ara): bootstrap p = (k+1)/(n+1) (p sıfır olamaz), adaylar 20.000 tekrar; sınıflama p'leri 1.000 tekrardan aynı formülle.
  python algoritma/radar/tur2b.py"""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
RAD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, RAD)
import radar as R, radar2 as R2
from scipy.stats import rankdata


def hauc(y, s):
    r = rankdata(s); n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else np.nan


def p_boot(y, s1, s0, yil, n=20000, seed=0):
    rng = np.random.default_rng(seed); Ys = np.unique(yil); I = [np.flatnonzero(yil == v) for v in Ys]; k = 0; m = 0
    for _ in range(n):
        ii = np.concatenate([I[j] for j in rng.integers(0, len(Ys), len(Ys))])
        a, b = hauc(y[ii], s1[ii]), hauc(y[ii], s0[ii])
        if a == a and b == b: m += 1; k += (a - b) <= 0
    return (k + 1) / (m + 1)


def main():
    from joblib import Parallel, delayed
    S = []
    for varlik in ("SPY", "QQQ"):
        c, X, G = R.ozellik(varlik); idx = X.index; P = R.zigzag(c.values); yil = idx.year.values
        for tip in ("tepe", "dip"):
            for h in R.HS:
                y = R.hedef(len(idx), P, tip, h); degm = R2.degerlendirme_maskesi(len(idx), P, h); isler = []
                for a in G["A"]:
                    cols = G["G1"] + [a]; maske = X[cols].notna().all(1).values; ilk = max(1990, idx[maske][0].year + 8)
                    isler += [(a, cols, maske, ilk), (a + "|G1taban", G["G1"], maske, ilk)]
                Rs = Parallel(n_jobs=4)(delayed(R2.yuru2)(X, cols, y, P, tip, h, "logit", maske, ilk) for _, cols, maske, ilk in isler)
                D = {k: r[0] for (k, *_), r in zip(isler, Rs)}
                Ls = [(a, ~np.isnan(D[a]) & degm) for a in G["A"]]
                PB = Parallel(n_jobs=4)(delayed(p_boot)(y[te], D[a][te], D[a + "|G1taban"][te], yil[te]) for a, te in Ls)
                for (a, te), p in zip(Ls, PB):
                    S.append(dict(varlik=varlik, tip=tip, h=h, aday=a, fark=round(hauc(y[te], D[a][te]) - hauc(y[te], D[a + "|G1taban"][te]), 4), p=p))
                print(varlik, tip, h, flush=True)
    B = pd.DataFrame(S); B["p_holm"] = R2.holm(B.p.values); B.to_csv(os.path.join(R.SON, "aday2b.csv"), index=False)
    A = pd.read_csv(os.path.join(R.SON, "sinif2.csv")); m = A.kume != "G1"
    A.loc[m, "p_duz"] = (A.loc[m, "p"] * 1000 + 1) / 1001; A.loc[m, "p_holm_duz"] = R2.holm(A.loc[m, "p_duz"].values)
    A.to_csv(os.path.join(R.SON, "sinif2.csv"), index=False)
    out = [f"Adaylar (20.000 tekrar, p=(k+1)/(n+1)): {len(B)} karşılaştırma; ham p<0,05 {(B.p<0.05).sum()}, Holm p<0,05 {(B.p_holm<0.05).sum()}",
           B.nsmallest(6, "p").to_string(index=False),
           f"Sınıflama (1.000 tekrar, düzeltilmiş p): Holm p<0,05 {(A.loc[m,'p_holm_duz']<0.05).sum()}, en küçük Holm p {A.loc[m,'p_holm_duz'].min():.3f}"]
    txt = "\n".join(out); print(txt); open(os.path.join(R.SON, "tur2b.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
