"""Tum backtest'i calistirir ve results/ klasorune CSV + grafik yazar.
   python run_backtest.py [--refresh] [--gdelt KLASOR]"""
import argparse, json, pathlib, warnings
import numpy as np, pandas as pd
from phantom_direction import data, features as F, model as M, backtest as B
warnings.filterwarnings("ignore")

ap = argparse.ArgumentParser()
ap.add_argument("--refresh", action="store_true"); ap.add_argument("--gdelt", default=None)
ap.add_argument("--no-boot", action="store_true")
a = ap.parse_args()
if a.refresh:
    data.refresh("data", a.gdelt)
d = data.load("data")
y, fred, fg, news = d["yahoo"], d["fred"], d["fg"], None   # v1 haber testi v3 raporunda SF Fed endeksiyle yapildi
y = y[y[data.MARKET].notna()]
RES = pathlib.Path("results"); RES.mkdir(exist_ok=True)
H = [1, 5, 20]; LAG = 1
EVAL_START = "2015-01-01"       # ML modelinin orneklem-disi baslangici (2011-2014 ilk egitim)
NEWS_START = "2018-01-01"

mf = F.market_features(y, fred, fg)
core = [c for c in mf.columns]
assets = [data.MARKET, *data.SECTORS]
rows, strat_rows, curves, quant = [], [], {}, []
scores = {}

def add(asset, target, model, h, sig, fwd, thr, strong, period, extra=None):
    m = B.direction_metrics(sig, fwd, h, thr, strong, boot=not a.no_boot)
    if m:
        m.update(varlik=asset, hedef=target, model=model, ufuk=h, donem=period, **(extra or {}))
        rows.append(m)

for asset in assets:
    p = y[asset]
    sf = F.sector_features(y, asset) if asset != data.MARKET else None
    nd_mkt = F.news_disturbance(news, mf.index, "market")
    nd = nd_mkt if asset == data.MARKET else 0.5 * nd_mkt + 0.5 * F.news_disturbance(news, mf.index, asset)
    has_news = news is not None and nd.notna().sum() > 300
    ms = M.prior_market_score(mf)
    if asset == data.MARKET:
        prior, prior_n = ms, M.prior_market_score(mf, nd)
        X = mf[core]
    else:
        prior = M.prior_sector_score(mf, sf, asset, ms)
        prior_n = M.prior_sector_score(mf, sf, asset, ms, nd)
        X = pd.concat([mf[core], sf], axis=1)
    first_ok = X.dropna().index[0]
    prior = prior.where(X.notna().all(axis=1))
    prior_n = prior_n.where(X.notna().all(axis=1))
    scores[asset] = prior
    rel = (p / y[data.MARKET]) if asset != data.MARKET else None
    for h in H:
        fwd = F.forward_returns(p, h, LAG)
        targets = [("mutlak", fwd)]
        if rel is not None:
            targets.append(("goreli", F.forward_returns(p, h, LAG) - F.forward_returns(y[data.MARKET], h, LAG)))
        for tname, tgt in targets:
            # --- A) Prior skor (yalnizca mutlak yon icin tasarlandi; goreli icin sektor skoru - piyasa skoru)
            sigA = prior if tname == "mutlak" else (prior - ms)
            add(asset, tname, "Prior", h, sigA, tgt, 0.0, 20.0, "tam")
            add(asset, tname, "Prior", h, sigA[EVAL_START:], tgt[EVAL_START:], 0.0, 20.0, "oos2015")
            # --- B) Walk-forward lojistik
            pB = M.walk_forward_logit(X, tgt, h, LAG, start=EVAL_START)
            add(asset, tname, "WF-Logit", h, pB, tgt, 0.5, 0.10, "oos2015")
            if tname == "mutlak":
                for nm, sg, thr in [("Prior", sigA, 0.0), ("WF-Logit", pB, 0.5)]:
                    st = B.strategy(sg[EVAL_START:], p, y["^IRX"], thr, lag=LAG)
                    st = st[st.index >= pB.dropna().index[0]] if pB.notna().any() else st
                    if len(st) > 252:
                        strat_rows.append({"varlik": asset, "model": nm, "ufuk": h,
                                           **{f"str_{k}": v for k, v in B.perf(st.strateji).items()},
                                           **{f"at_{k}": v for k, v in B.perf(st.al_tut).items()},
                                           "piyasada_kalma": st.poz.mean(),
                                           "islem_sayisi": int(st.poz.diff().abs().sum())})
                        if h == 5:
                            curves[(asset, nm)] = st
                if asset == data.MARKET:
                    for nm, sg in [("Prior", sigA), ("WF-Logit", pB)]:
                        q = B.quantile_table(sg[EVAL_START:], tgt[EVAL_START:]); q["model"] = nm; q["ufuk"] = h
                        quant.append(q.reset_index())
            # --- Haber bozucu terimi: ayni donemde haberli / habersiz karsilastirma
            if has_news:
                sigAn = prior_n if tname == "mutlak" else (prior_n - ms)
                add(asset, tname, "Prior", h, sigA[NEWS_START:], tgt[NEWS_START:], 0.0, 20.0, "haber_donemi")
                add(asset, tname, "Prior+Haber", h, sigAn[NEWS_START:], tgt[NEWS_START:], 0.0, 20.0, "haber_donemi")
                add(asset, tname, "YalnizHaber", h, nd[NEWS_START:], tgt[NEWS_START:], 0.0, 0.3, "haber_donemi")
                Xn = X.assign(news_d=nd)[NEWS_START:]
                p0 = M.walk_forward_logit(X[NEWS_START:], tgt, h, LAG, min_train=504)
                p1 = M.walk_forward_logit(Xn, tgt, h, LAG, min_train=504)
                common = p0.dropna().index.intersection(p1.dropna().index)
                add(asset, tname, "WF-Logit", h, p0.reindex(common), tgt, 0.5, 0.10, "haber_oos")
                add(asset, tname, "WF-Logit+Haber", h, p1.reindex(common), tgt, 0.5, 0.10, "haber_oos")
    print(asset, "ok", flush=True)

res = pd.DataFrame(rows)
lead = ["varlik", "hedef", "model", "ufuk", "donem"]
res = res[lead + [c for c in res.columns if c not in lead]]
res.to_csv(RES / "v1_yon_metrikleri.csv", index=False)
pd.DataFrame(strat_rows).to_csv(RES / "v1_strateji.csv", index=False)
pd.concat(quant).to_csv(RES / "v1_skor_dilimleri_SPY.csv", index=False)
pd.DataFrame(scores).to_csv(RES / "v1_prior_skorlar.csv")

print(res[(res.varlik == "SPY")].round(3).to_string())
