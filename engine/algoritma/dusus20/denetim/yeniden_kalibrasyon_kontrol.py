"""#21 denetimi · üçüncü taraf risk21h (olgunlaşmış tahminlerle yeniden kalibrasyon) bağımsız tekrarı.
python3 -I yeniden_kalibrasyon_kontrol.py yahoo.csv
Tahminler dagilim_kontrol.py ile aynı (ayrı kod). Kalibrasyon: logit(p) üzerinde lojistik, kendi Newton-Raphson'umuz;
L2 cezası yalnız eğimde (λ = 1/C, C=1; sklearn ile aynı tanım) ve cezasız iki sürüm.
Olgunlaşma: yıl Y için yalnız t+20 tarihi Y'nin ilk seansından ÖNCE olan tahminler.
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, F = G["P"], G["F"]
P = P.join(F[["bit"]])


def newton(xv, yv, lam):
    """min −loglik + λ/2·b² (sabit cezasız). Dönüş (a, b)."""
    a, b = 0.0, 0.0
    for _ in range(100):
        eta = a + b * xv; p = 1 / (1 + np.exp(-eta)); w = p * (1 - p)
        g = np.array([np.sum(p - yv), np.sum((p - yv) * xv) + lam * b])
        H = np.array([[w.sum(), (w * xv).sum()], [(w * xv).sum(), (w * xv * xv).sum() + lam]])
        adim = np.linalg.solve(H, g); a, b = a - adim[0], b - adim[1]
        if np.abs(adim).max() < 1e-12:
            break
    return a, b


lg = lambda p: np.log(p / (1 - p))
for ad in ("vix", "disp"):
    for lam, etiket in ((1.0, "C=1"), (0.0, "cezasız")):
        q = pd.Series(np.nan, index=P.index); egim = {}
        for yil in range(2016, 2026):
            gun = P.index[P.index.year == yil]
            tr = P[P.bit < gun.min()]
            if not (tr.index.max() < tr.bit.max() < gun.min()):
                raise RuntimeError("olgunlaşma")
            a, b = newton(lg(tr["p_" + ad].to_numpy()), tr.y.to_numpy(), lam)
            egim[yil] = (round(b, 3), round(tr.y.mean(), 4), len(tr), tr.index.max().date())
            q[gun] = 1 / (1 + np.exp(-(a + b * lg(P.loc[gun, "p_" + ad].to_numpy()))))
        T = P.loc["2016":]
        print(f"{ad} {etiket}: Brier ham {((T['p_' + ad] - T.y) ** 2).mean():.6f} → düzeltilmiş {((q['2016':] - T.y) ** 2).mean():.6f}, "
              f"sapma {(q['2016':] - T.y).mean():+.4f}, AUC {roc_auc_score(T.y, q['2016':]):.4f}")
        if lam == 1.0:
            for y in (2016, 2017, 2020, 2021, 2025):
                print("   ", y, "eğim, eğitim olay payı, eğitim günü, son eğitim tahmini:", egim[y])
# Negatif eğimin kaynağı: 2013-15 tahminlerinin o dönem içindeki ayrım gücü
E = P[P.bit < P.index[P.index.year == 2016].min()]
print("2016 eğitimi (olgunlaşmış 2013-15):", len(E), "gün, olay payı", round(E.y.mean(), 4),
      "AUC vix", round(roc_auc_score(E.y, E.p_vix), 3), "AUC disp", round(roc_auc_score(E.y, E.p_disp), 3))
for y in range(2013, 2016):
    e = E[E.index.year == y]
    if e.y.nunique() == 2:
        print("  ", y, "AUC vix", round(roc_auc_score(e.y, e.p_vix), 3), "ort. tahmin", round(e.p_vix.mean(), 3), "olay payı", round(e.y.mean(), 3))
