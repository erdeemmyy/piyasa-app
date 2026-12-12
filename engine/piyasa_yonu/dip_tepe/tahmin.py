"""Dip/tepe tahmini: nihai modelleri egitir (egit) ve guncel veriyle tahmin uretir (DipTepe).
Kullanim:  python dip_tepe/tahmin.py egit      -> modelleri tum kesinlesmis etiketlerle egitip dip_tepe/model/ altina yazar
           python dip_tepe/tahmin.py           -> piyasa + 365 hisse icin bugunku olasiliklar (results/dt_bugun.csv)
           python dip_tepe/tahmin.py NVDA KO   -> tek tek hisseler
Yatirim tavsiyesi degildir."""
import sys, pathlib, json, numpy as np, pandas as pd, joblib
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(ROOT), str(ROOT / "dip_tepe"), str(ROOT / "hisse")]
import os; os.chdir(ROOT)
from fit import model, temiz; import ozellik as OZ; from etiket import etiketle
MD = ROOT / "dip_tepe" / "model"; Q = 0.95
P_THR, P_W, P_TOL = 0.10, 10, 0.04; H_THR, H_W, H_TOL = 0.20, 10, 0.06

def _fitp(D, F, hedef, leaf, alt=1.0):
    tr = D[D[hedef].notna()]
    if alt < 1: tr = tr[(tr[hedef] == 1) | (np.random.default_rng(0).random(len(tr)) < alt)]
    Fk = [f for f in F if tr[f].notna().mean() >= 0.02]; return model("gbm", leaf).fit(temiz(tr[Fk]), tr[hedef].astype(int)), Fk

def egit():
    MD.mkdir(exist_ok=True); grp = pd.read_csv("data/dt_grup.csv", index_col=0).iloc[:, 0]; MF = list(grp.index); meta = {"egitim_tarihi": pd.Timestamp.now().strftime("%Y-%m-%d"), "q": Q}
    Dm = pd.read_pickle("data/dt_piyasa.pkl"); oos = pd.read_pickle("data/dt_piyasa_oos.pkl")
    for h in ("dip", "tepe"):
        m, Fk = _fitp(Dm, MF, h, 30); joblib.dump((m, Fk), MD / f"piyasa_{h}.joblib"); o = oos[("gbm", h)]
        meta[f"piyasa_{h}"] = {"esik": float(o.p.quantile(Q)), "yuzdelikler": [float(x) for x in o.p.quantile(np.linspace(0, 1, 101))], "etiket_son": str(Dm.tarih[Dm[h].notna()].max().date())}
    P = pd.read_pickle("data/dt_hisse_panel.pkl"); LAB = {"dip", "tepe", "bilinme_tarihi", "y20", "y60", "y120", "mdd60", "mup60", "fiyat", "ticker", "evren", "tarih"}; F = [c for c in P.columns if c not in LAB]
    oh = pd.read_pickle("data/dt_hisse_oos.pkl")
    for h in ("dip", "tepe"):
        m, Fk = _fitp(P, F, h, 300, 0.3); joblib.dump((m, Fk), MD / f"hisse_{h}.joblib"); o = oh[("gbm tum", h)]
        meta[f"hisse_{h}"] = {"esik": float(o.p.quantile(Q)), "yuzdelikler": [float(x) for x in o.p.quantile(np.linspace(0, 1, 101))]}
    (MD / "meta.json").write_text(json.dumps(meta)); print("modeller yazildi:", sorted(p.name for p in MD.iterdir()))

class DipTepe:
    def __init__(self):
        self.meta = json.loads((MD / "meta.json").read_text()); self.m = {k: joblib.load(MD / f"{k}.joblib") for k in ("piyasa_dip", "piyasa_tepe", "hisse_dip", "hisse_tepe")}; self._M = None
    def _piyasa_ozellik(self):
        if self._M is None:
            g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna()
            c = pd.concat([pd.read_pickle("data/hisse_ohlcv_1990.pkl").xs("Close", axis=1, level=1), pd.read_pickle("data/hisse2_ohlcv.pkl").xs("Close", axis=1, level=1)], axis=1).reindex(g.index)
            self._g = g; self._M = OZ.piyasa_ozellik(g, OZ.genislik(c))
        return self._M
    def _cikti(self, tur, X):
        r = {}
        for h in ("dip", "tepe"):
            m, Fk = self.m[f"{tur}_{h}"]; p = float(m.predict_proba(temiz(X[Fk]))[:, 1][-1]); me = self.meta[f"{tur}_{h}"]
            r[h] = {"olasilik_skoru": round(p, 4), "esik": round(me["esik"], 4), "sinyal": bool(p >= me["esik"]), "gecmis_yuzdelik": int(np.searchsorted(me["yuzdelikler"], p))}
        return r
    def piyasa(self):
        M = self._piyasa_ozellik(); r = self._cikti("piyasa", M.iloc[[-1]]); r.update(sembol="^GSPC", veri_tarihi=str(M.index[-1].date()), fiyat=round(float(self._g.Close.iloc[-1]), 2)); return r
    def _hisse_X(self, df):
        M = self._piyasa_ozellik(); c = df.Close; f = OZ.teknik(df); sp = self._g.Close.reindex(c.index).ffill(); r = c.pct_change()
        for n in (20, 60, 250): f[f"rel{n}"] = c.pct_change(n)-sp.pct_change(n)
        f["beta120"] = r.rolling(120).cov(sp.pct_change())/sp.pct_change().rolling(120).var(); f["dd_tum"] = c/c.cummax()-1
        return f.join(M, how="left")
    def hisse(self, sym, df=None):
        if df is None:
            import yfinance as yf
            df = yf.download(sym, start="1990-01-01", progress=False, auto_adjust=True, threads=False)
            if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
            df.index = pd.to_datetime(df.index).tz_localize(None)
        df = df.dropna(subset=["Close"]); df = df[df.index <= self._piyasa_ozellik().index[-1]]
        if len(df) < 300: raise KeyError(f"{sym}: yeterli gecmis yok")
        X = self._hisse_X(df); r = self._cikti("hisse", X.iloc[[-1]]); r.update(sembol=sym, veri_tarihi=str(X.index[-1].date()), fiyat=round(float(df.Close.iloc[-1]), 2)); return r
    def tara(self):
        rows = []
        for fn, ev in (("data/hisse_ohlcv_1990.pkl", 1), ("data/hisse2_ohlcv.pkl", 2)):
            pan = pd.read_pickle(fn)
            for t in pan.columns.get_level_values(0).unique():
                try:
                    r = self.hisse(t, pan[t]); rows.append(dict(ticker=t, evren=ev, tarih=r["veri_tarihi"], fiyat=r["fiyat"], p_dip=r["dip"]["olasilik_skoru"], dip_sinyal=r["dip"]["sinyal"], dip_yuzdelik=r["dip"]["gecmis_yuzdelik"],
                                                        p_tepe=r["tepe"]["olasilik_skoru"], tepe_sinyal=r["tepe"]["sinyal"], tepe_yuzdelik=r["tepe"]["gecmis_yuzdelik"]))
                except Exception: pass
        return pd.DataFrame(rows)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "egit": egit(); sys.exit()
    d = DipTepe(); print(json.dumps(d.piyasa(), ensure_ascii=False))
    if a:
        for s in a: print(json.dumps(d.hisse(s.upper()), ensure_ascii=False))
    else:
        T = d.tara(); T = T[T.tarih == T.tarih.max()]; T.to_csv("results/dt_bugun.csv", index=False)
        print("DIP sinyali:", ", ".join(T[T.dip_sinyal].sort_values("p_dip", ascending=False).ticker) or "yok"); print("TEPE sinyali:", ", ".join(T[T.tepe_sinyal].sort_values("p_tepe", ascending=False).ticker) or "yok")
