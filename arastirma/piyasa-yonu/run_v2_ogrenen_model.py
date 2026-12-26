"""Nihai algoritmanin (AYI / FIRSAT / NOTR) tam backtest'i.  python run_regime.py [--refresh]
Cikti: results/ altinda CSV + PNG.  Donemler: gelistirme 2002-2017 (parametreler burada secildi), test 2018+ (dokunulmamis)."""
import sys, pathlib, warnings, json
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from phantom_direction import data, features2 as F2, regime as R, episodes as E, backtest as B, model as M
warnings.filterwarnings("ignore")
if "--refresh" in sys.argv:
    data.refresh("data")
RES = pathlib.Path("results"); RES.mkdir(exist_ok=True)
d = data.load("data"); y = d["yahoo"]; y = y[y.SPY.notna()]
Xm = R.build_market_X(y, d["fred"], d["fg"], d["news_sffed"])["1994-06-01":]
PERIODS = {"gelistirme": ("2002-01-01", "2017-12-31"), "test": ("2018-01-01", "2026-12-31")}
rng = np.random.default_rng(0)


def shift_pvalue(sig, r, n=1000, higher=True):
    """Dairesel kaydirma testi: sinyal serisini zamanda rastgele kaydirip (otokorelasyon korunur) farkin sans eseri olma olasiligi."""
    z = pd.concat([sig.astype(float), r], axis=1).dropna(); s, v = z.iloc[:, 0].values > 0.5, z.iloc[:, 1].values
    if s.sum() < 5: return np.nan
    obs = v[s].mean() - v.mean()
    k = rng.integers(60, len(s) - 60, n)
    sims = np.array([v[np.roll(s, kk)].mean() - v.mean() for kk in k])
    return float((sims >= obs).mean() if higher else (sims <= obs).mean())


def strat_perf(price, off, cash_rate, a, b):
    ret = price.pct_change(); held = (1 - off.astype(float)).shift(2)
    cash = (cash_rate.reindex(ret.index).ffill() / 100 / 252).shift(1).fillna(0)
    s = (held * ret + (1 - held) * cash - held.diff().abs().fillna(0) * 5 / 1e4)[a:b].dropna()
    return s, B.perf(s), B.perf(ret[a:b].dropna()), float(held[a:b].mean()), int(held[a:b].diff().abs().sum())


rows, strat_rows, event_rows, epi_rows, today, outs = [], [], [], [], [], {}
for asset in [data.MARKET, *data.SECTORS]:
    for use_news in (True, False):
        o = R.run_asset(y, Xm, asset, use_news=use_news)
        wts = o.attrs.pop("weights")
        if use_news: outs[asset] = o
        p = o.fiyat; L = F2.labels(p)
        first = o.p_ayi.first_valid_index()
        if first is None: continue
        for per, (a, b) in PERIODS.items():
            a2 = max(pd.Timestamp(a), first); oo = o.loc[a2:b]
            if len(oo) < 500: continue
            z = pd.concat([oo.p_ayi, L.bear], axis=1).dropna()
            sb, so = E.signal_stats(oo.ayi, L, price=p), E.signal_stats(oo.firsat, L, price=p)
            lb = L.bear.reindex(oo.index)
            r60, r120 = F2.fwd_return(p, 60).reindex(oo.index), F2.fwd_return(p, 120).reindex(oo.index)
            rows.append({"varlik": asset, "haber": use_news, "donem": per, "baslangic": a2.date(), "gun": len(oo),
                         "AUC_ayi": roc_auc_score(z.bear, z.p_ayi) if z.bear.nunique() > 1 else np.nan,
                         "baz_oran_%10_dusus": lb.mean(), "ayi_kesinlik": lb[oo.ayi].mean(),
                         "ayi_yakalama": (lb[oo.ayi] == 1).sum() / max((lb == 1).sum(), 1),
                         "p_ayi_60g": shift_pvalue(oo.ayi, r60, higher=False),
                         "p_firsat_120g": shift_pvalue(oo.firsat, r120, higher=True),
                         "firsat_olay": len(E.cluster_events(oo.firsat, 20)),
                         **{f"ayi_{k}": v for k, v in sb.items()}, **{f"firsat_{k}": v for k, v in so.items()}})
            if use_news:
                s, ps, pb, inm, ntr = strat_perf(p, o.ayi, y["^IRX"], a2, b)
                t200 = p < p.rolling(200).mean()
                _, p2, _, in2, ntr2 = strat_perf(p, t200, y["^IRX"], a2, b)
                strat_rows.append({"varlik": asset, "donem": per,
                                   **{f"algo_{k}": v for k, v in ps.items()}, "algo_piyasada": inm, "algo_islem": ntr,
                                   **{f"altut_{k}": v for k, v in pb.items()},
                                   **{f"ma200_{k}": v for k, v in p2.items()}, "ma200_islem": ntr2})
        if use_news:
            eps = E.drawdown_episodes(p[first:], 0.10)
            troughs = list(eps.dip) if len(eps) else []
            for t in E.cluster_events(o.firsat[first:], 20):
                near = min(troughs, key=lambda x: abs((x - t).days)) if troughs else pd.NaT
                event_rows.append({"varlik": asset, "tarih": t.date(), "donem": "test" if t >= pd.Timestamp("2018-01-01") else "gelistirme",
                                   **{f"getiri_{h}g": F2.fwd_return(p, h).get(t, np.nan) for h in (20, 60, 120, 250)},
                                   "maxdusus_60g": F2.fwd_max_drawdown(p, 60).get(t, np.nan),
                                   "en_yakin_dip": near.date() if troughs else None,
                                   "dipten_gun": (t - near).days if troughs else None,
                                   "dipten_yukari": p[t] / p[near] - 1 if troughs else None})
            for _, e in eps.iterrows():
                w = o.ayi[e.zirve - pd.Timedelta(days=30):e.dip]; on = w[w]
                rec = {"varlik": asset, "zirve": e.zirve.date(), "dip": e.dip.date(), "dusus": e.dusus,
                       "donem": "test" if e.zirve >= pd.Timestamp("2018-01-01") else "gelistirme"}
                if len(on):
                    t = on.index[0]
                    rec.update(ilk_sinyal=t.date(), sinyalde_dusus=p[t] / p[e.zirve] - 1, kalan_dusus=p[e.dip] / p[t] - 1,
                               acik_oran=float(w.mean()))
                # firsat: dipten sonraki 60 gun icinde ilk firsat sinyali
                fo = o.firsat[e.dip:e.dip + pd.Timedelta(days=90)]; fo = fo[fo]
                if len(fo):
                    rec.update(dip_sonrasi_firsat=fo.index[0].date(), firsat_dipten_yukari=p[fo.index[0]] / p[e.dip] - 1)
                epi_rows.append(rec)
            last = o.iloc[-1]
            today.append({"varlik": asset, "tarih": o.index[-1].date(), "durum": last.durum, "p_ayi": last.p_ayi,
                          "p_ayi_esik": float(E.expanding_threshold(o.p_ayi.dropna(), R.P["q"]).iloc[-1])})
            if asset == data.MARKET:
                wts.to_csv(RES / "v2_agirlik_gecmisi_SPY.csv")
    print(asset, "ok", flush=True)

pd.DataFrame(rows).to_csv(RES / "v2_ozet.csv", index=False)
pd.DataFrame(strat_rows).to_csv(RES / "v2_strateji.csv", index=False)
pd.DataFrame(event_rows).to_csv(RES / "v2_firsat_olaylari.csv", index=False)
pd.DataFrame(epi_rows).to_csv(RES / "v2_dusus_donemleri.csv", index=False)
pd.DataFrame(today).to_csv(RES / "v2_bugun.csv", index=False)
pd.concat({k: v[["fiyat", "p_ayi", "ayi", "firsat", "durum"]] for k, v in outs.items()}, axis=1).to_pickle(RES / "v2_sinyaller.pkl")
outs["SPY"][["fiyat", "p_ayi", "ayi", "firsat", "durum"]].to_csv(RES / "v2_sinyaller_SPY.csv")
Xm.tail(1).T.to_csv(RES / "v2_bugun_gostergeler.csv")
