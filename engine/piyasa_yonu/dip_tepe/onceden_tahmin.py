"""ONCEDEN tahmin: onumuzdeki 20 / 60 islem gunu icinde tepe ya da dip donumu olusma skoru (piyasa ve hisse).
  python dip_tepe/onceden_tahmin.py egit     -> nihai modelleri egitir (dip_tepe/model/on_*.joblib)
  python dip_tepe/onceden_tahmin.py          -> piyasa + 365 hisse (results/on_bugun.csv)
  python dip_tepe/onceden_tahmin.py NVDA     -> tek hisse
Yatirim tavsiyesi degildir."""
import sys, pathlib, json, os, numpy as np, pandas as pd, joblib
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT), str(ROOT / "dip_tepe"), str(ROOT / "hisse")]; os.chdir(ROOT)
from fit import model, temiz; import ozellik as OZ; from onceden import dongu, balon; from tahmin import DipTepe, MD
HEDEF = ("tepe20", "dip20", "tepe60", "dip60"); Q = 0.95

def egit():
    meta = {}; grp = pd.read_csv("data/on_grup.csv", index_col=0).iloc[:, 0]; MF = list(grp.index); D = pd.read_pickle("data/on_piyasa.pkl"); oos = pd.read_pickle("data/on_piyasa_oos.pkl")
    for h in HEDEF:
        tr = D[D[h].notna()]; Fk = [f for f in MF if tr[f].notna().sum() >= 250]; m = model("gbm", 30).fit(temiz(tr[Fk]), tr[h].astype(int)); joblib.dump((m, Fk), MD / f"on_piyasa_{h}.joblib")
        o = oos[("gbm hepsi", h)]; meta[f"piyasa_{h}"] = {"esik": float(o.p.quantile(Q)), "yuzdelikler": [float(x) for x in o.p.quantile(np.linspace(0, 1, 101))]}
    P = pd.read_pickle("data/on_hisse_panel.pkl"); oh = pd.read_pickle("data/on_hisse_oos.pkl"); rng = np.random.default_rng(0)
    LAB = {"tepe20", "tepe60", "dip20", "dip60", "bil20", "bil60", "y20", "y60", "mdd60", "mup60", "ticker", "evren", "tarih"}; F = [c for c in P.columns if c not in LAB]
    for h in HEDEF:
        tr = P[P[h].notna()]; tr = tr[rng.random(len(tr)) < 0.35]; Fk = [f for f in F if tr[f].notna().mean() >= 0.02]; m = model("gbm", 300).fit(temiz(tr[Fk]), tr[h].astype(int)); joblib.dump((m, Fk), MD / f"on_hisse_{h}.joblib")
        o = oh[("gbm hepsi", h)]; meta[f"hisse_{h}"] = {"esik": float(o.p.quantile(Q)), "yuzdelikler": [float(x) for x in o.p.quantile(np.linspace(0, 1, 101))]}
    (MD / "on_meta.json").write_text(json.dumps(meta)); print("onceden modelleri yazildi")

class Onceden(DipTepe):
    def __init__(self):
        super().__init__(); self.om = json.loads((MD / "on_meta.json").read_text()); self.o = {f"{t}_{h}": joblib.load(MD / f"on_{t}_{h}.joblib") for t in ("piyasa", "hisse") for h in HEDEF}; self._OM = None
    def _on_piyasa_ozellik(self):
        if self._OM is None:
            M = self._piyasa_ozellik(); c = self._g.Close.reindex(M.index); self._OM = pd.concat([M, dongu(c, 0.10), balon(c)], axis=1)
        return self._OM
    def _cik(self, tur, X):
        r = {}
        for h in HEDEF:
            m, Fk = self.o[f"{tur}_{h}"]; p = float(m.predict_proba(temiz(X.reindex(columns=Fk)))[:, 1][-1]); me = self.om[f"{tur}_{h}"]
            r[h] = {"skor": round(p, 4), "esik": round(me["esik"], 4), "sinyal": bool(p >= me["esik"]), "gecmis_yuzdelik": int(np.searchsorted(me["yuzdelikler"], p))}
        return r
    def onceden_piyasa(self):
        X = self._on_piyasa_ozellik(); r = self._cik("piyasa", X.iloc[[-1]]); r.update(sembol="^GSPC", veri_tarihi=str(X.index[-1].date())); return r
    def onceden_hisse(self, sym, df=None):
        if df is None:
            import yfinance as yf
            df = yf.download(sym, start="1990-01-01", progress=False, auto_adjust=True, threads=False)
            if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
            df.index = pd.to_datetime(df.index).tz_localize(None)
        OM = self._on_piyasa_ozellik(); df = df.dropna(subset=["Close"]); df = df[df.index <= OM.index[-1]]
        if len(df) < 800: raise KeyError(f"{sym}: yeterli gecmis yok (en az 800 islem gunu)")
        c = df.Close; r = c.pct_change(); f = OZ.teknik(df); sp = self._g.Close.reindex(c.index).ffill()
        for n in (20, 60, 250): f[f"rel{n}"] = c.pct_change(n)-sp.pct_change(n)
        f["beta120"] = r.rolling(120).cov(sp.pct_change())/sp.pct_change().rolling(120).var(); f["dd_tum"] = c/c.cummax()-1
        f = f.join(dongu(c, 0.20, "hd_")); f["hb_r500"] = c.pct_change(500); f["hb_oynaklik_yuzdelik"] = r.rolling(20).std().rolling(500).rank(pct=True); f["hb_zirvede_gun60"] = (c >= c.rolling(252).max()*0.99).rolling(60).sum()
        X = f.iloc[[-1]].join(OM, how="left"); out = self._cik("hisse", X); out.update(sembol=sym, veri_tarihi=str(X.index[-1].date()), fiyat=round(float(c.iloc[-1]), 2)); return out
    def onceden_tara(self):
        rows = []
        for fn, ev in (("data/hisse_ohlcv_1990.pkl", 1), ("data/hisse2_ohlcv.pkl", 2)):
            pan = pd.read_pickle(fn)
            for t in pan.columns.get_level_values(0).unique():
                try:
                    r = self.onceden_hisse(t, pan[t]); rows.append(dict(ticker=t, evren=ev, tarih=r["veri_tarihi"], fiyat=r["fiyat"], **{f"{h}_skor": r[h]["skor"] for h in HEDEF}, **{f"{h}_sinyal": r[h]["sinyal"] for h in HEDEF}))
                except Exception: pass
        return pd.DataFrame(rows)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "egit": egit(); sys.exit()
    d = Onceden(); print(json.dumps(d.onceden_piyasa(), ensure_ascii=False))
    if a:
        for s in a: print(json.dumps(d.onceden_hisse(s.upper()), ensure_ascii=False))
    else:
        T = d.onceden_tara(); T = T[T.tarih == T.tarih.max()]; T.to_csv("results/on_bugun.csv", index=False); print({h: int(T[f"{h}_sinyal"].sum()) for h in HEDEF}, len(T))
