"""Piyasa Radarı 2. tur (issue #11 denetimi, 20 Ara 2026). Yalnız araştırma.
Düzeltmeler: (1) test değerlendirmesi yalnız t+h ≤ son teyitli dönüş günü olan günlerde (radar.hedef son dönemi yanlış 0 bırakıyordu);
(2) Brier referansı test ortalaması değil, eğitimde bilinen sıklık; (3) G1'e göre AUC farkı için eşleştirilmiş 1 yıllık blok bootstrap p değeri
(tek yönlü, H0: fark ≤ 0) + Holm (sınıflama 144, adaylar 60 karşılaştırma); (4) dip ölçütleri: düşüş derinliği dilimlerinde PR-AUC,
sabit yanlış alarm bütçesinde (eğitimde yılda ≤ 2 yanlış olay) yakalanan bağımsız dip oranı ve öncü gün.
  python algoritma/radar/radar2.py"""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
RAD = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, RAD)
import radar as R

BUTCE = 2.0; NB = 1000


def olay_bas(al):
    bas = []; son = -10 ** 9
    for i in np.flatnonzero(al):
        if i - son > 20: bas.append(i)
        son = i
    return bas


def yanlis_yil(sc, thr, y_piv, h, n_yil):
    b = olay_bas(sc >= thr); yan = sum(not any(bb < p <= bb + h for p in y_piv) for bb in b)
    return yan / max(n_yil, 1e-9)


def yuru2(X, cols, y, P, tip, h, tur, maske, ilk_yil):
    idx = X.index; Z = X[cols].values; n = len(idx); pos = np.arange(n); yil = idx.year
    puan, e90, eb, oran = (np.full(n, np.nan) for _ in range(4))
    for Y in range(ilk_yil, idx[-1].year + 1):
        T = np.searchsorted(idx, pd.Timestamp(f"{Y}-01-01")); kes = [p for p, _, k in P if k < T]
        if not kes: continue
        son = max(kes); tr = maske & (pos + h <= son); te = maske & (yil == Y)
        if tr.sum() < 500 or te.sum() == 0 or y[tr].sum() < 5: continue
        m = R.model_kur(tur).fit(Z[tr], y[tr]); ptr = m.predict_proba(Z[tr])[:, 1]; puan[te] = m.predict_proba(Z[te])[:, 1]
        e90[te] = np.quantile(ptr, 0.90); oran[te] = y[tr].mean()
        # yanlış alarm bütçesi: eğitim dönemi (yalnız teyitli dönüşler) içinde yılda ≤ BUTCE yanlış olay veren en düşük eşik
        trI = np.flatnonzero(tr); sc = np.full(n, -1.0); sc[trI] = ptr
        piv = [p for p, t, k in P if t == tip and k < T]; nyil = len(trI) / 252
        esik = np.nan
        for q in (0.80, 0.85, 0.90, 0.93, 0.95, 0.97, 0.98, 0.99, 0.995, 0.999):
            th = np.quantile(ptr, q)
            if yanlis_yil(sc, th, piv, h, nyil) <= BUTCE: esik = th; break
        eb[te] = esik if esik == esik else np.quantile(ptr, 0.999)
    return puan, e90, eb, oran


def degerlendirme_maskesi(n, P, h):
    son = max(p for p, _, _ in P)                 # son teyitli dönüşün günü; ötesi belirsiz
    return np.arange(n) + h <= son


def p_boot(y, s1, s0, yil, n=NB, seed=0):
    rng = np.random.default_rng(seed); Ys = np.unique(yil); I = {v: np.flatnonzero(yil == v) for v in Ys}; F = []
    for _ in range(n):
        ii = np.concatenate([I[v] for v in rng.choice(Ys, len(Ys))])
        a, b = R.auc(y[ii], s1[ii]), R.auc(y[ii], s0[ii])
        if a == a and b == b: F.append(a - b)
    F = np.array(F)
    return (float((F <= 0).mean()) if len(F) else np.nan), (np.percentile(F, [5, 95]) if len(F) else (np.nan, np.nan))


def holm(p):
    p = np.asarray(p, float); ok = ~np.isnan(p); m = ok.sum(); adj = np.full(len(p), np.nan)
    o = np.argsort(np.where(ok, p, np.inf)); run = 0
    for r, i in enumerate(o[:m]):
        run = max(run, min(1.0, (m - r) * p[i])); adj[i] = run
    return adj


def olaylar2(puan, esik, P, tip, h, degm):
    gec = ~np.isnan(puan) & degm; al = np.zeros(len(puan), bool); al[gec] = puan[gec] >= esik[gec]
    bas = olay_bas(al); pv = [p for p, t, _ in P if t == tip and gec[max(0, p - h):p].any()]
    dogru = sum(any(b < p <= b + h for p in pv) for b in bas); yak, once = 0, []
    for p in pv:
        bb = [b for b in bas if p - h <= b < p]
        if bb: yak += 1; once.append(p - bb[0])
    yil = gec.sum() / 252
    return dict(alarm=len(bas), dogru=dogru, yanlis_yil=round((len(bas) - dogru) / yil, 2) if yil else np.nan, donus=len(pv), yakalanan=yak,
                yakalama_oran=round(yak / len(pv), 3) if pv else np.nan, gun_once_medyan=float(np.median(once)) if once else np.nan)


def main():
    from joblib import Parallel, delayed
    from sklearn.metrics import brier_score_loss, average_precision_score
    S1, S2, S3 = [], [], []
    for varlik in ("SPY", "QQQ"):
        c, X, G = R.ozellik(varlik); idx = X.index; P = R.zigzag(c.values); yil = idx.year.values
        derin = X.zirve252.values
        for tip in ("tepe", "dip"):
            for h in R.HS:
                y = R.hedef(len(idx), P, tip, h); degm = degerlendirme_maskesi(len(idx), P, h); isler = []
                for kad, gr in R.KUMELER.items():
                    cols = sum((G[g] for g in gr), []); maske = X[cols].notna().all(1).values & (idx >= "1962-01-01")
                    ilk = max(1990, idx[maske][0].year + 8)
                    for tur in ("logit", "agac"):
                        isler += [(kad, tur, cols, maske, ilk), (kad + "|G1taban", tur, G["G1"], maske, ilk)]
                Rs = Parallel(n_jobs=4)(delayed(yuru2)(X, cols, y, P, tip, h, tur, maske, ilk) for kad, tur, cols, maske, ilk in isler)
                D = {(k, t): r for (k, t, *_), r in zip(isler, Rs)}
                isler_b = []
                for (kad, tur), (s, e90, eb, oran) in D.items():
                    if kad.endswith("|G1taban"): continue
                    s0 = D[(kad + "|G1taban", tur)][0]; te = ~np.isnan(s) & degm
                    if te.sum() < 250: continue
                    isler_b.append((kad, tur, te))
                PB = Parallel(n_jobs=4)(delayed(p_boot)(y[te], D[(k, t)][0][te], D[(k + "|G1taban", t)][0][te], yil[te]) for k, t, te in isler_b)
                for (kad, tur, te), (pv, (lo, hi)) in zip(isler_b, PB):
                    s, e90, eb, oran = D[(kad, tur)]; s0 = D[(kad + "|G1taban", tur)][0]
                    ti = np.flatnonzero(te); yari = idx[ti[len(ti) // 2]]; m1 = te & (idx < yari); m2 = te & (idx >= yari)
                    r = dict(varlik=varlik, tip=tip, h=h, kume=kad, model=tur, test=f"{idx[te][0].date()}…{idx[te][-1].date()}", n=int(te.sum()),
                             auc=round(R.auc(y[te], s[te]), 3), auc_G1=round(R.auc(y[te], s0[te]), 3))
                    r["fark"] = round(r["auc"] - r["auc_G1"], 3); r["fark_lo"] = round(lo, 3); r["fark_hi"] = round(hi, 3)
                    r["fark_y1"] = round(R.auc(y[m1], s[m1]) - R.auc(y[m1], s0[m1]), 3); r["fark_y2"] = round(R.auc(y[m2], s[m2]) - R.auc(y[m2], s0[m2]), 3)
                    r["p"] = round(pv, 4) if kad != "G1" else np.nan
                    r["brier"] = round(brier_score_loss(y[te], s[te]), 4); r["brier_gecmis_oran"] = round(float(np.mean((y[te] - oran[te]) ** 2)), 4)
                    r["brier_beceri"] = round(1 - r["brier"] / r["brier_gecmis_oran"], 3)
                    r.update({f"e90_{k}": v for k, v in olaylar2(s, e90, P, tip, h, degm).items()})
                    r.update({f"butce_{k}": v for k, v in olaylar2(s, eb, P, tip, h, degm).items()})
                    if tip == "dip":
                        for ad, a, b in (("0-5", -0.05, 1), ("5-10", -0.10, -0.05), ("10-20", -0.20, -0.10), ("20+", -9, -0.20)):
                            k = te & (derin > a) & (derin <= b)
                            if k.sum() > 50 and 0 < y[k].sum() < k.sum():
                                r[f"prauc_{ad}"] = round(average_precision_score(y[k], s[k]), 3); r[f"prauc_G1_{ad}"] = round(average_precision_score(y[k], s0[k]), 3)
                                r[f"taban_{ad}"] = round(float(y[k].mean()), 3)
                    S1.append(r)
                print(varlik, tip, h, flush=True)
        # adaylar A1-A5 (logit)
        for tip in ("tepe", "dip"):
            for h in R.HS:
                y = R.hedef(len(idx), P, tip, h); degm = degerlendirme_maskesi(len(idx), P, h); isler = []
                for a in G["A"]:
                    cols = G["G1"] + [a]; maske = X[cols].notna().all(1).values; ilk = max(1990, idx[maske][0].year + 8)
                    isler += [(a, cols, maske, ilk), (a + "|G1taban", G["G1"], maske, ilk)]
                Rs = Parallel(n_jobs=4)(delayed(yuru2)(X, cols, y, P, tip, h, "logit", maske, ilk) for _, cols, maske, ilk in isler)
                D = {k: r for (k, *_), r in zip(isler, Rs)}
                Ls = [(a, ~np.isnan(D[a][0]) & degm) for a in G["A"]]
                PB = Parallel(n_jobs=4)(delayed(p_boot)(y[te], D[a][0][te], D[a + "|G1taban"][0][te], yil[te]) for a, te in Ls)
                for (a, te), (pv, (lo, hi)) in zip(Ls, PB):
                    s, s0 = D[a][0], D[a + "|G1taban"][0]
                    S2.append(dict(varlik=varlik, tip=tip, h=h, aday=a, n=int(te.sum()), auc=round(R.auc(y[te], s[te]), 3), auc_G1=round(R.auc(y[te], s0[te]), 3),
                                   fark=round(R.auc(y[te], s[te]) - R.auc(y[te], s0[te]), 3), fark_lo=round(lo, 3), fark_hi=round(hi, 3), p=round(pv, 4)))
    A = pd.DataFrame(S1); m = A.kume != "G1"; A.loc[m, "p_holm"] = holm(A.loc[m, "p"].values)
    B = pd.DataFrame(S2); B["p_holm"] = holm(B.p.values)
    A.to_csv(os.path.join(R.SON, "sinif2.csv"), index=False); B.to_csv(os.path.join(R.SON, "aday2.csv"), index=False)
    out = [f"Sınıflama: {m.sum()} karşılaştırma; ham p<0,05: {(A.loc[m,'p']<0.05).sum()}, Holm p<0,05: {(A.loc[m,'p_holm']<0.05).sum()}, Holm p<0,10: {(A.loc[m,'p_holm']<0.10).sum()}",
           f"Adaylar: {len(B)} karşılaştırma; ham p<0,05: {(B.p<0.05).sum()}, Holm p<0,05: {(B.p_holm<0.05).sum()}"]
    out.append("\nEn küçük 8 p (sınıflama):\n" + A[m].nsmallest(8, "p")[["varlik", "tip", "h", "kume", "model", "auc", "auc_G1", "fark", "p", "p_holm"]].to_string(index=False))
    out.append("\nEn küçük 5 p (adaylar):\n" + B.nsmallest(5, "p")[["varlik", "tip", "h", "aday", "fark", "p", "p_holm"]].to_string(index=False))
    g = A[A.kume == "G1"]
    out.append("\nG1 (fiyat) — değerlendirme maskeli AUC, Brier becerisi (geçmiş sıklığa göre), bütçe alarmları:\n" + g[["varlik", "tip", "h", "model", "n", "auc", "brier_beceri",
               "butce_alarm", "butce_yanlis_yil", "butce_donus", "butce_yakalanan", "butce_yakalama_oran", "butce_gun_once_medyan"]].to_string(index=False))
    d = A[(A.tip == "dip") & (A.model == "logit") & A.kume.isin(["G1", "G1+G3", "hepsi"])]
    pc = [c for c in A.columns if c.startswith("prauc_") or c.startswith("taban_")]
    out.append("\nDip PR-AUC düşüş derinliği dilimlerinde (taban = o dilimde dip oranı):\n" + d[["varlik", "h", "kume"] + sorted(pc)].to_string(index=False))
    out.append(f"\nBrier becerisi > 0 (geçmiş sıklıktan iyi) satır: {(A.brier_beceri > 0).sum()} / {len(A)}; tepe: {((A.brier_beceri > 0) & (A.tip=='tepe')).sum()} / {(A.tip=='tepe').sum()}")
    txt = "\n".join(out); print(txt); open(os.path.join(R.SON, "tur2.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
