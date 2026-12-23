"""PR #15 "kademeli plan" kuralının sınaması (erdem 20 Ara: "kodu sen yaz ChatGPT denetlesin"). Yalnız araştırma; hiçbir şey bağlanmaz.
Kural (docs/app.js kdCalc): hedef = min(piyasa w, hisse w); mevcut pay hedefe tek adımda en çok 25 puan yaklaşır; 5 seansta bir kontrol.
piyasa w = buyume_trend (v1) + dt_poz PAR['piyasa'] (canlıdaki gibi, ^GSPC). hisse w = dt_poz PAR['hisse'] + hisse dip/tepe modeli sinyalleri.
Hisse modeli eğitim verisi (data/dt_hisse_panel.pkl, dt_hisse_oos.pkl) depoda yok → aynı özellik listesi (model/hisse_*.joblib Fk) ve
aynı etiket (etiket.etiketle 0,20/10/0,06) ile 274 hisselik evrende (algoritma/veri/swing_abd.pkl, bugünün evreni: hayatta kalma yanlılığı)
yıllık ileri yürüyüşle yeniden üretildi. rel20/60/250, beta120, dd_tum tanımları depoda yok → yeniden tanımlandı (aşağıda).
  python algoritma/kademe/kademe.py panel     # özellik + etiket paneli (/tmp/kademe_panel.pkl)
  python algoritma/kademe/kademe.py oos       # yıllık ileri yürüyüş → sonuc/hisse_oos.pkl
  python algoritma/kademe/kademe.py sina      # stratejiler → sonuc/kademe.txt"""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
KD = os.path.dirname(os.path.abspath(__file__)); BURA = os.path.dirname(KD); ENG = os.path.dirname(BURA); PY = os.path.join(ENG, "piyasa_yonu")
SON = os.path.join(KD, "sonuc"); os.makedirs(SON, exist_ok=True)
H_THR, H_W, H_TOL = 0.20, 10, 0.06; KESIM = "2026-12-11"


def panel():
    sys.path[:0] = [PY, os.path.join(PY, "hisse"), os.path.join(PY, "dip_tepe")]; cwd = os.getcwd(); os.chdir(PY)
    import joblib, ozellik as OZ
    from etiket import etiketle
    _, F = joblib.load(os.path.join(PY, "dip_tepe", "model", "hisse_dip.joblib"))
    H = pd.read_pickle(os.path.join(BURA, "veri", "swing_abd.pkl")); E = pd.read_pickle(os.path.join(BURA, "veri", "abd.pkl"))["endeks"]
    H = {t: v[v.index <= KESIM] for t, v in H.items()}; E = E[E.index <= KESIM]
    C = pd.DataFrame({t: v.Close for t, v in H.items()})
    M = OZ.piyasa_ozellik(E, OZ.genislik(C)); er = E.Close.pct_change()
    parca = []
    for t, v in H.items():
        v = v.dropna(subset=["Close"])
        if len(v) < 400: continue
        f = OZ.teknik(v); c = v.Close; r = c.pct_change(); ei = E.Close.reindex(c.index)
        for n in (20, 60, 250): f[f"rel{n}"] = c.pct_change(n) - ei.pct_change(n)          # yeniden tanım: endekse göre fazla getiri
        eri = er.reindex(c.index); f["beta120"] = r.rolling(120).cov(eri) / eri.rolling(120).var()
        f["dd_tum"] = c / c.cummax() - 1
        L = etiketle(c, H_THR, H_W, H_TOL); f["dip"] = L.dip; f["tepe"] = L.tepe
        f["bilinme_tarihi"] = pd.to_datetime([c.index[int(k)] if k == k else pd.NaT for k in L.bilinme])
        f = f.join(M.reindex(c.index)); f["ticker"] = t; f["tarih"] = c.index; f["fiyat"] = c.values
        parca.append(f)
    P = pd.concat(parca, ignore_index=True); os.chdir(cwd)
    eks = [k for k in F if k not in P.columns]; print("panel", P.shape, "eksik özellik:", eks)
    pd.to_pickle((P, [k for k in F if k in P.columns]), "/tmp/kademe_panel.pkl")


def oos():
    sys.path[:0] = [os.path.join(PY, "dip_tepe")]
    from fit import model, temiz
    P, F = pd.read_pickle("/tmp/kademe_panel.pkl"); P = P[P.tarih >= "2000-01-01"]; out = {}
    rng = np.random.default_rng(0)
    for h in ("dip", "tepe"):
        oo = []
        for yr in range(2003, 2027):
            t0, t1 = pd.Timestamp(f"{yr}-01-01"), pd.Timestamp(f"{yr+1}-01-01")
            tr = P[(P.bilinme_tarihi < t0) & P[h].notna()]; te = P[(P.tarih >= t0) & (P.tarih < t1)]
            if len(te) == 0 or tr[h].sum() < 20: continue
            tr = tr[(tr[h] == 1) | (rng.random(len(tr)) < 0.3)]                                # canlı eğitimdeki gibi negatiflerin %30'u
            Fk = [f for f in F if tr[f].notna().mean() >= 0.02]
            m = model("gbm", 300).fit(temiz(tr[Fk]), tr[h].astype(int))
            o = te[["tarih", "ticker"]].copy(); o["p"] = m.predict_proba(temiz(te[Fk]))[:, 1]; oo.append(o); print(h, yr, len(tr), flush=True)
        out[h] = pd.concat(oo)
    pd.to_pickle(out, os.path.join(SON, "hisse_oos.pkl"))


def esik(o, q=0.95, min_n=500):
    """Nedensel eşik: o güne kadarki tüm örnek-dışı olasılıkların q yüzdeliği (fit.esik_genisleyen ile aynı mantık, hızlı)."""
    o = o.sort_values("tarih"); g = o.groupby("tarih").p.apply(np.array); th = {}; pool = np.array([])
    import bisect
    srt = []
    for t, v in g.items():
        th[t] = srt[int(q * (len(srt) - 1))] if len(srt) >= min_n else np.nan
        for x in v: bisect.insort(srt, float(x))
    return o.tarih.map(th).values, o


def sina():
    sys.path[:0] = [ENG, BURA]
    import buyume_trend as BT, dt_poz, veri
    PH, PP = dt_poz.PAR["hisse"], dt_poz.PAR["piyasa"]
    oo = pd.read_pickle(os.path.join(SON, "hisse_oos.pkl")); sig = {}
    for h in ("dip", "tepe"):
        th, o = esik(oo[h]); o = o.assign(s=(o.p.values >= th) & ~np.isnan(th)); sig[h] = o.pivot(index="tarih", columns="ticker", values="s")
    H = pd.read_pickle(os.path.join(BURA, "veri", "swing_abd.pkl")); E = pd.read_pickle(os.path.join(BURA, "veri", "abd.pkl"))["endeks"]
    E = E[E.index <= KESIM]; g = E.Close; u = pd.read_csv(os.path.join(PY, "data", "fred.csv"), index_col=0, parse_dates=True).UNRATE.dropna()
    tg, dg, *_ = BT.sinyaller(g, u, surum=1); wm = pd.Series(dt_poz.politika(g.values, tg.values, dg.values, PP["a"], PP["b"], PP["c"], PP["K"]), g.index)
    idx = sig["dip"].index; bas = idx[0]
    C = pd.DataFrame({t: v.Close for t, v in H.items()}).reindex(idx); R = C.pct_change()
    irx = veri._yf(["^IRX"], "1990-01-01")["^IRX"].Close; rf = (irx.reindex(idx).ffill().fillna(0) / 100 / 252).values
    WM = wm.reindex(idx).ffill().values
    tick = [t for t in C.columns if t in sig["dip"].columns]
    WH = pd.DataFrame(1.0, idx, tick)
    for t in tick:
        c = C[t]; ok = c.notna().values
        if ok.sum() < 300: continue
        w = np.ones(len(c)); cc = c.values[ok]
        w[ok] = dt_poz.politika(cc, sig["tepe"][t].fillna(False).values[ok], sig["dip"][t].fillna(False).values[ok], PH["a"], PH["b"], PH["c"], PH["K"])
        WH[t] = w
    tick = [t for t in tick if C[t].notna().sum() >= 300]; C, R, WH = C[tick], R[tick], WH[tick]
    def kademe(hedef, adim=0.25, her=5):
        """PR #15: her 'her' seansta bir, mevcut pay hedefe en çok 'adim' kadar yaklaşır. Pay arada fiyatla kayar (adet sabit)."""
        W = np.empty_like(hedef); cur = hedef[0].copy(); n = len(hedef); r = np.nan_to_num(R.values)
        for i in range(n):
            if i > 0:                                                            # adet sabit: pay = w·(1+r) / (w·(1+r) + (1−w)·(1+rf))
                a = cur * (1 + r[i]); cur = a / (a + (1 - cur) * (1 + rf[i]))
            if i % her == 0: cur = cur + np.clip(hedef[i] - cur, -adim, adim)
            W[i] = cur
        return W
    hm = np.minimum(WM[:, None], WH.values)
    ST = {"al-tut": np.ones_like(hm), "hisse kuralı (w_h)": WH.values, "piyasa kuralı (w_m)": np.repeat(WM[:, None], len(tick), 1),
          "min, her gün, sınırsız": hm, "PR #15: min, %25 adım, 5 seans": kademe(hm), "min, %25 adım, her gün": kademe(hm, 0.25, 1),
          "min, sınırsız, 5 seans": kademe(hm, 1.0, 5)}
    canli = C.notna().values; r = np.nan_to_num(R.values)
    def portfoy(W, bp):
        """Eşit ağırlıklı (o gün fiyatı olan hisseler), her hisse kendi bütçesinde: getiri = w_{t-1}·r + (1−w_{t-1})·rf − |Δw|·maliyet. Günlük değerleme."""
        Wp = np.vstack([W[:1], W[:-1]]); dW = np.abs(np.diff(np.vstack([W[:1], W]), axis=0))
        g = Wp * r + (1 - Wp) * rf[:, None] - dW * bp / 1e4
        g = np.where(canli, g, np.nan); return np.nanmean(g, 1), np.nanmean(np.where(canli, dW, np.nan), 1)
    def olc(g, dw, m):
        g = g[m]; e = np.cumprod(1 + g); yl = len(g) / 252
        return f"{100*(e[-1]**(1/yl)-1):.2f} / {100*(e/np.maximum.accumulate(e)-1).min():.1f} / {(g-rf[m]).mean()/g.std()*np.sqrt(252):.2f} / {dw[m].sum()/yl:.2f}"
    DON = [("tüm (" + str(bas.date())[:4] + "-2026)", bas, idx[-1]), ("1. yarı", bas, idx[len(idx) // 2]), ("2. yarı", idx[len(idx) // 2], idx[-1]),
           ("2014-2026", "2014-01-01", idx[-1]), ("2008", "2008-01-01", "2008-12-31"), ("2020", "2020-01-01", "2020-12-31"), ("2022", "2022-01-01", "2022-12-31")]
    out = [f"Evren {len(tick)} hisse (bugünkü liste, hayatta kalma yanlılığı), {bas.date()}…{idx[-1].date()}, eşit ağırlık, bono faizi. Hücre: yıllık % / azami düşüş % / Sharpe (bono üstü) / yıllık işlem hacmi (hisse başına Σ|Δw|)"]
    for bp in (10, 30):
        out.append(f"\n=== {bp} bp ===\ndönem | " + " | ".join(ST))
        S = {k: portfoy(W, bp) for k, W in ST.items()}
        for dn, a, b in DON:
            m = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b)); out.append(f"{dn} | " + " | ".join(olc(*S[k], m) for k in ST))
    # gecikme: hedef düştüğünde/yükseldiğinde PR #15 payının hedefe ulaşma süresi (seans)
    pr = ST["PR #15: min, %25 adım, 5 seans"]; d = []; u_ = []
    for j in range(hm.shape[1]):
        h = hm[:, j]; w = pr[:, j]; ch = np.flatnonzero(np.abs(np.diff(h)) > 0.05) + 1
        for i in ch:
            k = np.flatnonzero(np.abs(w[i:i + 60] - h[i]) < 0.02)
            (d if h[i] < h[i - 1] else u_).append(k[0] if len(k) else 60)
    out.append(f"\nPR #15 gecikmesi: hedef düşünce (azaltma) hedefe ±2 puan yaklaşma medyan {np.median(d):.0f} seans (ort {np.mean(d):.1f}, n={len(d)}); "
               f"hedef yükselince (alım) medyan {np.median(u_):.0f} seans (ort {np.mean(u_):.1f}, n={len(u_)})")
    out.append(f"Ortalama hedef pay: w_m {WM.mean():.3f}, w_h {WH.values[canli].mean():.3f}, min {hm[canli].mean():.3f}; hisse sinyal günü payı dip %{100*sig['dip'].mean().mean():.1f}, tepe %{100*sig['tepe'].mean().mean():.1f}")
    txt = "\n".join(out); print(txt); open(os.path.join(SON, "kademe.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    {"panel": panel, "oos": oos, "sina": sina}[sys.argv[1]]()
