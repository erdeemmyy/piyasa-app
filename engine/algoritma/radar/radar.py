"""ABD Piyasa Radarı (issue #11) — PLAN.md'deki deney. Yalnız araştırma; motor dosyası değişmez.
  python algoritma/radar/radar.py veri      # radar/veri/*.csv.gz (kesim 2026-12-11)
  python algoritma/radar/radar.py sinif     # 228 varyant, ileri yürüyüş → radar/sonuc/sinif_*.csv
  python algoritma/radar/radar.py strateji  # ağırlık stratejisi → radar/sonuc/strateji.txt
  python algoritma/radar/radar.py aday      # kendi aday fikirlerimiz A1-A5 → radar/sonuc/aday.csv"""
import os, sys, warnings, json
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
RAD = os.path.dirname(os.path.abspath(__file__)); BURA = os.path.dirname(RAD); ENG = os.path.dirname(BURA)
sys.path[:0] = [BURA, ENG]
VER = os.path.join(RAD, "veri"); SON = os.path.join(RAD, "sonuc"); os.makedirs(VER, exist_ok=True); os.makedirs(SON, exist_ok=True)
KESIM = "2026-12-11"; HS = (5, 20, 60)


# ---------------------------------------------------------------- veri
def veri_kur():
    import veri as V
    pd_ = lambda f: pd.read_csv(os.path.join(ENG, "piyasa_yonu", "data", f), index_col=0, parse_dates=True)
    y = pd_("yahoo.csv"); fr = pd_("fred.csv"); op = pd_("options.csv"); pc = pd_("putcall_cboe.csv")
    d = V._yf(["^GSPC", "^NDX", "QQQ", "^RUT", "SPY"], "1960-01-01")
    px = pd.DataFrame({k: v.Close for k, v in d.items()})
    for k in ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "RSP", "IWM", "HYG", "IEF", "^VIX3M", "^SKEW", "DX-Y.NYB", "^IRX", "GC=F", "HG=F"]:
        px[k] = y[k]
    px["^VIX"] = op["^VIX"].combine_first(y["^VIX"])
    px = px[px.index <= KESIM].dropna(how="all"); px.to_csv(os.path.join(VER, "fiyat.csv.gz"))
    fr[fr.index <= KESIM].to_csv(os.path.join(VER, "fred.csv.gz")); pc[pc.index <= KESIM].to_csv(os.path.join(VER, "putcall.csv.gz"))
    # hisse evreni genişliği (bugünün 274 hissesi; hayatta kalma yanlılığı)
    H = pd.read_pickle(os.path.join(BURA, "veri", "swing_abd.pkl"))
    C = pd.DataFrame({t: v.Close if "Close" in v else v.iloc[:, 3] for t, v in H.items()}); C = C[C.index <= KESIM]
    n = C.notna().sum(1); r = C.diff()
    gen = pd.DataFrame({"n": n, "ust50": (C > C.rolling(50, min_periods=50).mean()).sum(1) / n,
                        "ust200": (C > C.rolling(200, min_periods=200).mean()).sum(1) / n,
                        "ad": ((r > 0).sum(1) - (r < 0).sum(1)) / n,
                        "nhnl": ((C >= C.rolling(252, min_periods=252).max()).sum(1) - (C <= C.rolling(252, min_periods=252).min()).sum(1)) / n})
    gen.to_csv(os.path.join(VER, "genislik_evren.csv.gz"))
    print("fiyat", px.index[0].date(), px.index[-1].date(), "genislik", gen.index[0].date(), len(gen))


def yukle():
    r = lambda f: pd.read_csv(os.path.join(VER, f), index_col=0, parse_dates=True)
    return r("fiyat.csv.gz"), r("fred.csv.gz"), r("putcall.csv.gz"), r("genislik_evren.csv.gz")


# ---------------------------------------------------------------- etiketler
def zigzag(c, thr=0.10):
    """Kapanış ZigZag. Döner: [(dönüş indeksi, 'tepe'/'dip', teyit indeksi)]. Teyit = %thr ters hareketin tamamlandığı gün."""
    c = np.asarray(c); hi = lo = 0; yon = 0; P = []
    for i in range(1, len(c)):
        if yon >= 0 and c[i] > c[hi]: hi = i
        if yon <= 0 and c[i] < c[lo]: lo = i
        if yon >= 0 and c[i] <= c[hi] * (1 - thr): P.append((hi, "tepe", i)); yon = -1; lo = i
        elif yon <= 0 and c[i] >= c[lo] * (1 + thr): P.append((lo, "dip", i)); yon = 1; hi = i
    return P


def hedef(n, P, tip, h):
    """y[t]=1 ⇔ (t, t+h] içinde 'tip' dönüşü."""
    y = np.zeros(n, np.int8)
    for p, t, _ in P:
        if t == tip: y[max(0, p - h): p] = 1
    return y


# ---------------------------------------------------------------- özellikler
def rsi(c, n=14):
    d = c.diff(); up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def ozellik(varlik):
    px, fr, pc, gen = yukle(); ana = "^GSPC" if varlik == "SPY" else "^NDX"
    c = px[ana].dropna(); idx = c.index; X = pd.DataFrame(index=idx); G = {}
    al = lambda s: s.reindex(idx.union(s.index)).ffill().reindex(idx)
    s50, s200 = c.rolling(50).mean(), c.rolling(200).mean()
    X["sma50"] = c / s50 - 1; X["sma200"] = c / s200 - 1
    for k in (5, 20, 60, 120, 250): X[f"mom{k}"] = c.pct_change(k)
    X["zirve252"] = c / c.rolling(252).max() - 1; X["dip252"] = c / c.rolling(252).min() - 1
    X["oyn20"] = np.log(c).diff().rolling(20).std() * np.sqrt(252); X["rsi14"] = rsi(c)
    G["G1"] = list(X.columns)
    # G2 genişlik
    sek = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB"]; S = px[sek].reindex(idx)
    ok = S.notna().all(1) & (S.index >= "1999-12-31")
    X["sek_ust50"] = ((S > S.rolling(50).mean()).mean(1)).where(ok); X["sek_ust200"] = ((S > S.rolling(200).mean()).mean(1)).where(ok)
    X["rsp_spy60"] = (al(px.RSP) / al(px.SPY)).pct_change(60)
    kucuk = (al(px.IWM) / al(px.SPY)); eski = (al(px["^RUT"]) / al(px["^GSPC"]))
    X["kucuk60"] = kucuk.pct_change(60).where(kucuk.notna(), eski.pct_change(60))
    g = gen.reindex(idx); gok = g.n >= 150
    for k in ("ust50", "ust200", "nhnl"): X[f"ev_{k}"] = g[k].where(gok)
    X["ev_ad10"] = g.ad.rolling(10).mean().where(gok)
    yak_z, yak_d = (X.zirve252 > -0.03).astype(float), (X.dip252 < 0.03).astype(float)
    X["uyum_tepe"] = yak_z * X.sek_ust50.diff(60); X["uyum_dip"] = yak_d * X.sek_ust50.diff(60)
    G["G2"] = ["sek_ust50", "sek_ust200", "rsp_spy60", "kucuk60", "ev_ust50", "ev_ust200", "ev_nhnl", "ev_ad10", "uyum_tepe", "uyum_dip"]
    # G3 oynaklık
    vix = al(px["^VIX"]); X["vix"] = vix; X["vix_d20"] = vix - vix.shift(20); X["vix_vix3m"] = vix / al(px["^VIX3M"]); X["skew"] = al(px["^SKEW"])
    G["G3"] = ["vix", "vix_d20", "vix_vix3m", "skew"]
    # G4 put/call (2003-10…2019-10)
    pcr = pc.reindex(idx); son = pc.dropna(how="all").index.max()
    X["pc_top10"] = pcr.pc_total.rolling(10, min_periods=5).mean().where(idx <= son)
    X["pc_hisse10"] = pcr.pc_equity.rolling(10, min_periods=5).mean().where(idx <= son)
    G["G4"] = ["pc_top10", "pc_hisse10"]
    # G5 kredi ve faiz
    f = fr.reindex(idx.union(fr.index)).ffill().reindex(idx)
    X["baa10y"] = f.BAA10Y; X["baa_d60"] = f.BAA10Y - f.BAA10Y.shift(60); X["hyg_ief60"] = (al(px.HYG) / al(px.IEF)).pct_change(60)
    X["t10y3m"] = f.T10Y3M; X["dgs10_d60"] = f.DGS10 - f.DGS10.shift(60); X["dtb3"] = f.DTB3
    G["G5"] = ["baa10y", "baa_d60", "hyg_ief60", "t10y3m", "dgs10_d60", "dtb3"]
    # G6 makro (45 gün gecikme)
    u = fr.UNRATE.dropna(); u.index = u.index + pd.Timedelta(days=45); uu = al(u)
    X["iss_ort"] = uu - uu.rolling(252, min_periods=126).mean(); X["iss_dip"] = uu - uu.rolling(252, min_periods=126).min()
    G["G6"] = ["iss_ort", "iss_dip"]
    # kendi adaylarımız
    dfn = sum(np.log(al(px[k])) for k in ("XLU", "XLP", "XLV")) - sum(np.log(al(px[k])) for k in ("XLY", "XLI", "XLF"))
    X["A1_savunma60"] = dfn.diff(60).where(ok); X["A2_bakir_altin60"] = np.log(al(px["HG=F"]) / al(px["GC=F"])).diff(60)
    vv = X.vix_vix3m; X["A3_vade_duzelme"] = ((vv.shift(1) > 1) & (vv <= 1)).rolling(5).max().where(vv.notna())
    X["A4_sikisma"] = (X.oyn20.rolling(252).rank(pct=True) < 0.10).astype(float).where(X.oyn20.rolling(252).count() >= 252) * yak_z
    X["A5_dolar60"] = np.log(al(px["DX-Y.NYB"])).diff(60)
    G["A"] = ["A1_savunma60", "A2_bakir_altin60", "A3_vade_duzelme", "A4_sikisma", "A5_dolar60"]
    return c, X.replace([np.inf, -np.inf], np.nan), G


KUMELER = {"G1": ["G1"], "G1+G2": ["G1", "G2"], "G1+G3": ["G1", "G3"], "G1+G5": ["G1", "G5"], "G1+G6": ["G1", "G6"], "G1+G4": ["G1", "G4"],
           "hepsi": ["G1", "G2", "G3", "G5", "G6"]}


def kurallar(X):
    """PLAN'daki K1-K5 (puan = 0/1). Döner {(ad, tip): dizi}."""
    v = lambda s: s.fillna(0).values.astype(float)
    return {("K1 SMA200 altı", "tepe"): v(X.sma200 < 0), ("K2 VIX/VIX3M>1", "dip"): np.where(X.vix_vix3m.isna(), np.nan, (X.vix_vix3m > 1).astype(float)),
            ("K3 RSI<30", "dip"): v(X.rsi14 < 30), ("K3 RSI>70", "tepe"): v(X.rsi14 > 70),
            ("K4 uyumsuzluk", "tepe"): np.where(X.sek_ust50.isna(), np.nan, (X.uyum_tepe < -0.2).astype(float)),
            ("K4 uyumsuzluk", "dip"): np.where(X.sek_ust50.isna(), np.nan, (X.uyum_dip > 0.2).astype(float)),
            ("K5 kredi açılıyor", "tepe"): np.where(X.baa_d60.isna(), np.nan, (X.baa_d60 > 0.5).astype(float))}


# ---------------------------------------------------------------- ileri yürüyüş
def model_kur(tur):
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    if tur == "logit": return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    return HistGradientBoostingClassifier(max_depth=3, max_iter=200, learning_rate=0.05, random_state=0)


def yuru(X, cols, y, P, tip, h, tur, maske, ilk_yil):
    """Yıllık yeniden eğitim; eğitim örnekleri s+h ≤ (T'den önce teyit edilen son dönüşün günü). Döner (oos puan, yıllık eşik dizisi)."""
    idx = X.index; Z = X[cols].values; puan = np.full(len(idx), np.nan); esik = np.full(len(idx), np.nan)
    pos = np.arange(len(idx)); yil = idx.year
    for Y in range(ilk_yil, idx[-1].year + 1):
        T = np.searchsorted(idx, pd.Timestamp(f"{Y}-01-01"))
        kes = [p for p, _, k in P if k < T]
        if not kes: continue
        son = max(kes); tr = maske & (pos + h <= son); te = maske & (yil == Y)
        if tr.sum() < 500 or te.sum() == 0 or y[tr].sum() < 5: continue
        m = model_kur(tur).fit(Z[tr], y[tr]); puan[te] = m.predict_proba(Z[te])[:, 1]
        esik[te] = np.quantile(m.predict_proba(Z[tr])[:, 1], 0.90)
    return puan, esik


def auc(y, s):
    from sklearn.metrics import roc_auc_score
    k = ~np.isnan(s)
    return roc_auc_score(y[k], s[k]) if k.sum() > 50 and 0 < y[k].sum() < k.sum() else np.nan


def boot_fark(y, s1, s0, yil, n=500, seed=0):
    rng = np.random.default_rng(seed); Ys = np.unique(yil); I = {v: np.flatnonzero(yil == v) for v in Ys}; F = []
    for _ in range(n):
        ii = np.concatenate([I[v] for v in rng.choice(Ys, len(Ys))])
        a, b = auc(y[ii], s1[ii]), auc(y[ii], s0[ii])
        if a == a and b == b: F.append(a - b)
    return np.percentile(F, [5, 95]) if F else (np.nan, np.nan)


def olaylar(puan, esik, P, tip, h, idx):
    """Alarm olayları: puan ≥ eşik; 20 gün sessizlik sonrası yeni olay. Döner sözlük."""
    al = np.nan_to_num(puan >= esik, nan=0).astype(bool) & ~np.isnan(puan); bas = []; son = -10 ** 9
    for i in np.flatnonzero(al):
        if i - son > 20: bas.append(i)
        son = i
    pv = [p for p, t, _ in P if t == tip and not np.isnan(puan[p])]
    dogru = sum(any(b < p <= b + h for p in pv) for b in bas)
    yak, once = 0, []
    for p in pv:
        bb = [b for b in bas if p - h <= b < p]
        if bb: yak += 1; once.append(p - bb[0])
    return dict(alarm=len(bas), dogru=dogru, dogru_oran=round(dogru / len(bas), 3) if bas else np.nan, donus=len(pv), yakalanan=yak,
                yanlis=len(bas) - dogru, gun_once_medyan=float(np.median(once)) if once else np.nan)


def sinif():
    from joblib import Parallel, delayed
    satir = []; oos = {}
    for varlik in ("SPY", "QQQ"):
        c, X, G = ozellik(varlik); idx = X.index; P = zigzag(c.values); yil = idx.year.values
        for tip in ("tepe", "dip"):
            for h in HS:
                y = hedef(len(idx), P, tip, h); isler = []
                for kad, gr in KUMELER.items():
                    cols = sum((G[g] for g in gr), []); maske = X[cols].notna().all(1).values & (idx >= "1962-01-01")
                    if maske.sum() < 1000: continue
                    ilk = max(1990, idx[maske][0].year + 8)
                    for tur in ("logit", "agac"):
                        isler.append((kad, tur, cols, maske, ilk)); isler.append((kad + "|G1taban", tur, G["G1"], maske, ilk))
                R = Parallel(n_jobs=4)(delayed(yuru)(X, cols, y, P, tip, h, tur, maske, ilk) for kad, tur, cols, maske, ilk in isler)
                D = {(k, t): r for (k, t, *_), r in zip(isler, R)}
                for (kad, tur), (s, e) in D.items():
                    if kad.endswith("|G1taban"): continue
                    s0 = D[(kad + "|G1taban", tur)][0]; te = ~np.isnan(s)
                    if te.sum() < 250: continue
                    ti = np.flatnonzero(te); yari = idx[ti[len(ti) // 2]]
                    a, a0 = auc(y, s), auc(y, s0)
                    lo, hi = boot_fark(y[te], s[te], s0[te], yil[te]) if kad != "G1" else (np.nan, np.nan)
                    m1 = te & (idx < yari); m2 = te & (idx >= yari)
                    from sklearn.metrics import brier_score_loss
                    ev = olaylar(s, e, P, tip, h, idx)
                    satir.append(dict(varlik=varlik, tip=tip, h=h, kume=kad, model=tur, test=f"{idx[te][0].date()}…{idx[te][-1].date()}", n=int(te.sum()),
                                      pozitif_oran=round(float(y[te].mean()), 3), auc=round(a, 3), auc_G1=round(a0, 3), fark=round(a - a0, 3), fark_lo=round(lo, 3), fark_hi=round(hi, 3),
                                      fark_y1=round(auc(y[m1], s[m1]) - auc(y[m1], s0[m1]), 3), fark_y2=round(auc(y[m2], s[m2]) - auc(y[m2], s0[m2]), 3),
                                      brier=round(brier_score_loss(y[te], s[te]), 4), brier_taban=round(float(y[te].mean() * (1 - y[te].mean())), 4), **ev))
                    oos[(varlik, tip, h, kad, tur)] = (s, e)
                # kurallar: tüm veri döneminde (1990+) puanı sabit; AUC ve olaylar
                for (kad, ktip), sc in kurallar(X).items():
                    if ktip != tip: continue
                    m = (idx >= "1990-01-01") & ~np.isnan(sc); s = np.where(m, sc, np.nan)
                    ev = olaylar(s, np.full(len(s), 0.5), P, tip, h, idx)
                    satir.append(dict(varlik=varlik, tip=tip, h=h, kume=kad, model="kural", test=f"{idx[m][0].date()}…{idx[m][-1].date()}", n=int(m.sum()),
                                      pozitif_oran=round(float(y[m].mean()), 3), auc=round(auc(y, s), 3), **ev))
                print(varlik, tip, h, "bitti", flush=True)
    S = pd.DataFrame(satir); S.to_csv(os.path.join(SON, "sinif.csv"), index=False)
    pd.to_pickle(oos, os.path.join("/tmp", "radar_oos.pkl"))
    return S


# ---------------------------------------------------------------- strateji
def strateji():
    import buyume_trend as BT, dt_poz
    from denetim10b import rsi_aday
    px, fr, *_ = yukle(); oos = pd.read_pickle("/tmp/radar_oos.pkl"); out = []
    for varlik, isl in (("SPY", "SPY"), ("QQQ", "QQQ")):
        c, X, G = ozellik(varlik); idx = X.index
        rg = c.pct_change().fillna(0).values; ri = px[isl].reindex(idx).pct_change().values
        rg = np.where(np.isnan(ri), rg, ri)                                  # işlem fiyatı varsa ETF, yoksa endeks
        rf = (px["^IRX"].reindex(idx).ffill().fillna(0).values / 100) / 252
        sma200, sma50 = c.rolling(200).mean().values, c.rolling(50).mean().values; cv = c.values; zz = X.zirve252.values
        u = fr.UNRATE.dropna(); tg, dg, *_ = BT.sinyaller(c, u, surum=1); P_ = dt_poz.PAR["piyasa"]
        w_bt = dt_poz.politika(cv, tg.values, dg.values, P_["a"], P_["b"], P_["c"], P_["K"]); w_rsi = rsi_aday(cv, w_bt, True)
        def radar_w(kume):
            st, et = oos[(varlik, "tepe", 20, kume, "logit")]; sd, ed = oos[(varlik, "dip", 20, kume, "logit")]
            ta = np.nan_to_num(st >= et, nan=0).astype(bool); da = np.nan_to_num(sd >= ed, nan=0).astype(bool); W = np.ones(len(cv))
            for i in range(len(cv)):
                alt = cv[i] < sma200[i]
                if da[i] or (alt and cv[i] > sma50[i]): W[i] = 0.6
                elif alt and zz[i] <= -0.20: W[i] = 0.2
                elif alt: W[i] = 0.4
                elif ta[i]: W[i] = 0.7
            return W, ~np.isnan(st) & ~np.isnan(sd)
        def getiri(w, bp):
            ws = np.r_[1.0, 1.0, w[:-2]]; w1 = np.r_[1.0, w[:-1]]
            return ws * rg + (1 - ws) * rf - np.abs(np.diff(np.r_[1.0, w1])) * bp / 1e4, ws
        def olc(r, ws, m):
            r = r[m]; e = np.cumprod(1 + r); yl = len(r) / 252
            return dict(yillik=round(100 * (e[-1] ** (1 / yl) - 1), 2), mdd=round(100 * (e / np.maximum.accumulate(e) - 1).min(), 1),
                        sharpe=round(float((r - rf[m]).mean() / r.std() * np.sqrt(252)), 2), hacim=round(float(np.abs(np.diff(ws[m])).sum() / yl), 2),
                        kacan=round(100 * float(((1 - ws[m]) * rg[m]).clip(min=0).sum() / yl), 2))
        for kume, etiket in (("hepsi", "PLAN: hepsi kümesi"), ("G1", "PLAN DIŞI: yalnız fiyat (G1), daha uzun test")):
            Wr, ok = radar_w(kume); bas = idx[ok][0]; m0 = ok
            DON = [("tüm test", bas, idx[-1]), ("1. yarı", bas, idx[ok][ok.sum() // 2]), ("2. yarı", idx[ok][ok.sum() // 2], idx[-1]),
                   ("2000", "2000-01-01", "2000-12-31"), ("2008", "2008-01-01", "2008-12-31"), ("2018", "2018-01-01", "2018-12-31"),
                   ("2020", "2020-01-01", "2020-12-31"), ("2022", "2022-01-01", "2022-12-31"), ("2023-2026", "2023-01-01", idx[-1])]
            for bp in (10, 30):
                out.append(f"\n=== {varlik} · {etiket} · test {bas.date()}… · {bp} bp · yıllık % / azami düşüş % / Sharpe (bono üstü) / yıllık işlem hacmi / kaçırılan yükseliş %/yıl ===")
                sr = {"al-tut": getiri(np.ones(len(cv)), 0), "büyüme-trend (mevcut)": getiri(w_bt, bp), "bant+RSI (#10)": getiri(w_rsi, bp), "radar": getiri(Wr, bp)}
                rr, wsr = sr["radar"]; vol = np.std(rr[m0]) / np.std(sr["al-tut"][0][m0]); sr["sabit karışım (aynı oynaklık)"] = getiri(np.full(len(cv), vol), bp)
                out.append("dönem | " + " | ".join(sr))
                for dn, a, b in DON:
                    m = m0 & (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b))
                    if m.sum() < 60: continue
                    out.append(f"{dn} | " + " | ".join("{yillik} / {mdd} / {sharpe} / {hacim} / {kacan}".format(**olc(r, ws, m)) for r, ws in sr.values()))
            dag = pd.Series(Wr[ok]).value_counts(normalize=True).sort_index()
            out.append(f"radar ağırlık dağılımı ({kume}): " + ", ".join(f"%{int(100*k)}: %{100*v:.0f}" for k, v in dag.items()))
    txt = "\n".join(out); print(txt); open(os.path.join(SON, "strateji.txt"), "w").write(txt + "\n")


# ---------------------------------------------------------------- kendi adaylarımız
def aday():
    from joblib import Parallel, delayed
    satir = []
    for varlik in ("SPY", "QQQ"):
        c, X, G = ozellik(varlik); idx = X.index; P = zigzag(c.values); yil = idx.year.values
        for tip in ("tepe", "dip"):
            for h in HS:
                y = hedef(len(idx), P, tip, h); isler = []
                for a in G["A"]:
                    cols = G["G1"] + [a]; maske = X[cols].notna().all(1).values; ilk = max(1990, idx[maske][0].year + 8)
                    isler += [(a, cols, maske, ilk), (a + "|G1taban", G["G1"], maske, ilk)]
                R = Parallel(n_jobs=4)(delayed(yuru)(X, cols, y, P, tip, h, "logit", maske, ilk) for _, cols, maske, ilk in isler)
                D = {k: r for (k, *_), r in zip(isler, R)}
                for a in G["A"]:
                    s, e = D[a]; s0 = D[a + "|G1taban"][0]; te = ~np.isnan(s)
                    if te.sum() < 250: continue
                    ti = np.flatnonzero(te); yari = idx[ti[len(ti) // 2]]; m1 = te & (idx < yari); m2 = te & (idx >= yari)
                    lo, hi = boot_fark(y[te], s[te], s0[te], yil[te])
                    satir.append(dict(varlik=varlik, tip=tip, h=h, aday=a, test=f"{idx[te][0].date()}…{idx[te][-1].date()}", auc=round(auc(y, s), 3), auc_G1=round(auc(y, s0), 3),
                                      fark=round(auc(y, s) - auc(y, s0), 3), fark_lo=round(lo, 3), fark_hi=round(hi, 3),
                                      fark_y1=round(auc(y[m1], s[m1]) - auc(y[m1], s0[m1]), 3), fark_y2=round(auc(y[m2], s[m2]) - auc(y[m2], s0[m2]), 3)))
                print(varlik, tip, h, "aday bitti", flush=True)
    S = pd.DataFrame(satir); S.to_csv(os.path.join(SON, "aday.csv"), index=False); print(S.to_string()); return S


if __name__ == "__main__":
    {"veri": veri_kur, "sinif": sinif, "strateji": strateji, "aday": aday}[sys.argv[1]]()
