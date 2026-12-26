"""BIST hisse bazinda dip/tepe modeli (USD fiyat). ABD'deki hisse modelinin aynisi:
zigzag %25 (ABD %20; BIST hisse oynakligi daha yuksek), bolge +-10 gun ve %6 fiyat yakinligi; onceden dip20/tepe20.
Hisseler alfabetik sirayla iki gruba ayrilir: model yalniz A grubunda egitilir, B grubu hic egitimde kullanilmaz.
Haftalik ornekleme (cuma), iki yilda bir yeniden egitim, yalniz kesinlesmis etiketler. Sinyal: A grubundaki OOS skorlarin ust %5'i.
Cikti: sonuclar/dt_hisse.csv, sonuclar/dt_hisse_oos.pkl"""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from bist import veri
from bist.dt_ortak import etiketle, onceden_etiket, dongu, teknik, model, temiz, esik_genisleyen
import dip_tepe_piyasa as DP

THR, W, TOL = 0.25, 10, 0.06
PIYASA_OZ = ["p_ma200", "p_dd252", "p_r20", "p_r60", "p_rsi14", "p_vol20", "g_ma50_ustu", "g_ma200_ustu", "g_20g_dip", "g_ad10",
             "kur_r20", "kur_r60", "kur_oyn20", "vix", "vix_ort60", "EEM_ma200", "SPY_ma200", "abd_ayi", "tcmb_faiz_deg250", "reel_faiz"]


def panel():
    px, ek, kur = veri.yukle(usd=True)
    Dm, _ = DP.hazirla()
    M = Dm.set_index("tarih")[PIYASA_OZ]
    cols = sorted(px["Close"].columns)
    grup = {t: (1 if i % 2 == 0 else 2) for i, t in enumerate(cols)}
    parca, piv = [], {}
    xu = Dm.set_index("tarih").fiyat
    for t in cols:
        df = pd.DataFrame({a: px[a][t] for a in ("Open", "High", "Low", "Close", "Volume")}).dropna(subset=["Close"])
        if len(df) < 400:
            continue
        X = teknik(df, "h_")
        X = X.join(dongu(df.Close, THR, "hd_"))
        X["h_goreli_r60"] = df.Close.pct_change(60) - xu.reindex(df.index).pct_change(60)
        X["h_goreli_r250"] = df.Close.pct_change(250) - xu.reindex(df.index).pct_change(250)
        X["h_hacim_usd20"] = np.log1p((df.Close * df.Volume).rolling(20).mean())
        L = etiketle(df.Close, THR, W, TOL)
        o20, _ = onceden_etiket(df.Close, THR, 20)
        c = df.Close
        Y = pd.DataFrame({"dip": L.dip, "tepe": L.tepe, "odip20": o20.dip20, "otepe20": o20.tepe20,
                          "bt_bolge": [df.index[int(k)] if k == k else pd.NaT for k in L.bilinme],
                          "bt20": [df.index[int(k)] if k == k else pd.NaT for k in o20.bilinme20],
                          "y20": c.shift(-21) / c.shift(-1) - 1, "y60": c.shift(-61) / c.shift(-1) - 1,
                          "mdd60": c[::-1].rolling(60).min()[::-1].shift(-2) / c.shift(-1) - 1}, index=df.index)
        P = X.join(Y).iloc[250:]
        P = P[P.index.dayofweek == 4]
        P = P.join(M, how="left")
        P["ticker"] = t; P["grup"] = grup[t]
        parca.append(P.reset_index(names="tarih"))
        piv[t] = L.attrs["donumler"]
    return pd.concat(parca, ignore_index=True), piv


def walk2(P, F, hedef, bcol, yillar):
    out = []; rng = np.random.default_rng(0)
    A = P[P.grup == 1]
    for yr in list(yillar)[::2]:
        t0, t1 = pd.Timestamp(f"{yr}-01-01"), pd.Timestamp(f"{yr + 2}-01-01")
        tr = A[(A[bcol] < t0) & A[hedef].notna()]
        tr = tr[(tr[hedef] == 1) | (rng.random(len(tr)) < 0.5)]
        te = P[(P.tarih >= t0) & (P.tarih < t1)]
        if len(te) == 0 or tr[hedef].sum() < 100:
            continue
        Fk = [f for f in F if tr[f].notna().mean() >= 0.05]
        m = model("gbm", 200).fit(temiz(tr[Fk]), tr[hedef].astype(int))
        o = te[["tarih", "ticker", "grup", hedef, "y20", "y60", "mdd60"]].copy(); o["p"] = m.predict_proba(temiz(te[Fk]))[:, 1]
        out.append(o)
    return pd.concat(out, ignore_index=True)


def degerlendir(o, hedef, q=0.95):
    th = esik_genisleyen(o[o.grup == 1], q, 5000)
    esik = o[o.grup == 1].assign(e=th).drop_duplicates("tarih").set_index("tarih").e
    o["esik"] = o.tarih.map(esik); o["sinyal"] = o.p >= o.esik
    rows = []
    for g in (1, 2):
        e = o[(o.grup == g) & o.esik.notna()]; v = e.dropna(subset=[hedef]); S = e[e.sinyal]; Sv = S.dropna(subset=[hedef])
        rows.append(dict(hedef=hedef, grup="A_egitim" if g == 1 else "B_gorulmedi", auc=roc_auc_score(v[hedef], v.p), baz=100 * v[hedef].mean(),
                         sinyal=len(S), isabet=100 * Sv[hedef].mean(), s_y20=100 * S.y20.mean(), s_y60=100 * S.y60.mean(),
                         s_y60_arti=100 * (S.y60.dropna() > 0).mean(), s_mdd60=100 * S.mdd60.mean(),
                         tum_y20=100 * e.y20.mean(), tum_y60=100 * e.y60.mean(), tum_y60_arti=100 * (e.y60.dropna() > 0).mean(), tum_mdd60=100 * e.mdd60.mean()))
    return rows, o


if __name__ == "__main__":
    t = time.time()
    P, piv = panel(); P.to_pickle("data/dt_hisse_panel.pkl"); pd.to_pickle(piv, "data/dt_hisse_donum.pkl")
    LAB = {"tarih", "ticker", "grup", "dip", "tepe", "odip20", "otepe20", "bt_bolge", "bt20", "y20", "y60", "mdd60"}
    F = [c for c in P.columns if c not in LAB]
    print(P.shape, len(F), "ozellik", round(time.time() - t), "sn", flush=True)
    rows, keep = [], {}
    for hedef, bcol in (("dip", "bt_bolge"), ("tepe", "bt_bolge"), ("odip20", "bt20"), ("otepe20", "bt20")):
        o = walk2(P, F, hedef, bcol, range(2010, 2027))
        r, oo = degerlendir(o, hedef); rows += r; keep[hedef] = oo
        print(pd.DataFrame(r).round(2).to_string(), round(time.time() - t), "sn", flush=True)
    R = pd.DataFrame(rows).round(2); R.to_csv("sonuclar/dt_hisse.csv", index=False); pd.to_pickle(keep, "sonuclar/dt_hisse_oos.pkl")
    print(R.to_string())
