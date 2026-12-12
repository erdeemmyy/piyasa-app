"""Surum 3 (kural tabanli durum makinesi) - nihai backtest.   python run_final.py [--refresh]
Tasarim orneklemi : SPY 2002-2026 (kurallar bu doneme bakilarak yazildi)
Bagimsiz sinama   : S&P 500 1990-2001, diger ABD endeksleri, yurt disi endeksler, sektor ETF'leri (kurallar DEGISTIRILMEDEN)"""
import sys, pathlib, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from phantom_direction import data, features as F, features2 as F2, regime3 as R3, episodes as E, backtest as B
RES = pathlib.Path("results"); RES.mkdir(exist_ok=True)
EXTRA = {"^GSPC": "S&P 500 endeksi", "QQQ": "Nasdaq 100", "IWM": "Russell 2000", "EFA": "Gelismis ulkeler (ABD disi)",
         "EEM": "Gelisen ulkeler", "^GDAXI": "Almanya DAX", "^FTSE": "Ingiltere FTSE 100", "^N225": "Japonya Nikkei 225"}
FOREIGN = {"^GDAXI", "^FTSE", "^N225"}          # ABD kapanisindan once kapanir -> VIX/kredi 1 gun gecikmeli kullanilir
xf = pathlib.Path("data/extra.csv")
if "--refresh" in sys.argv or not xf.exists():
    import yfinance as yf
    fr = {}
    for t in EXTRA:
        df = yf.download(t, start="1988-01-01", progress=False, auto_adjust=True, threads=False)
        if isinstance(df.columns, pd.MultiIndex): df.columns = df.columns.get_level_values(0)
        fr[t] = df["Close"]
    x = pd.DataFrame(fr); x.index = pd.to_datetime(x.index).tz_localize(None); x.to_csv(xf)
if "--refresh" in sys.argv:
    data.refresh("data")
d = data.load("data"); y = d["yahoo"]; fred = d["fred"]
x = pd.read_csv(xf, index_col=0, parse_dates=True)
vix_long = y["^VIX"].dropna(); irx = y["^IRX"].dropna()
news_d_all = F.news_disturbance(d["news_sffed"], pd.bdate_range("1988-01-01", y.index[-1]), lag_days=7, halflife=None)

def run_asset(price, foreign=False):
    v = vix_long.shift(1) if foreign else vix_long
    return R3.run(price, v.reindex(price.dropna().index, method="ffill"), fred.BAA10Y, fred.T10Y3M,
                  news_d_all.reindex(price.dropna().index, method="ffill"), use_fast=False, opp_exits_bear=False)

def strat(out, off, a, b):
    p = out.fiyat; ret = p.pct_change(); held = (1 - off.astype(float)).shift(2)
    c = (irx.reindex(ret.index, method="ffill") / 100 / 252).shift(1).fillna(0)
    s = (held * ret + (1 - held) * c - held.diff().abs().fillna(0) * 5 / 1e4)[a:b].dropna()
    return s, B.perf(s), float(held[a:b].mean()), int(held[a:b].diff().abs().sum())

def events(out, flag, a, b):
    p = out.fiyat; ev = out.index[out[flag].values & (out.index >= a) & (out.index <= b)]
    return pd.DataFrame({"onceki_durum": out.durum.shift(1).reindex(ev),
                         **{f"getiri_{h}g": F2.fwd_return(p, h).reindex(ev) for h in (20, 60, 120, 250)},
                         "maxdusus_60g": F2.fwd_max_drawdown(p, 60).reindex(ev)})

def summarize(name, label, group, out, a, b):
    a, b = pd.Timestamp(a), pd.Timestamp(b)
    a = max(a, out.index[250]); p = out.fiyat
    s, pa, inm, ntr = strat(out, out.ayi, a, b)
    _, pm, _, ntm = strat(out, p < p.rolling(200).mean(), a, b)
    pb = B.perf(p.pct_change()[a:b].dropna())
    sp = R3.spells(out.loc[a:b])
    row = {"varlik": name, "ad": label, "grup": group, "baslangic": a.date(), "bitis": min(b, out.index[-1]).date(),
           "algo_CAGR": pa["CAGR"], "algo_Sharpe": pa["Sharpe"], "algo_MDD": pa["maks_dusus"], "algo_islem": ntr, "piyasada": inm,
           "altut_CAGR": pb["CAGR"], "altut_Sharpe": pb["Sharpe"], "altut_MDD": pb["maks_dusus"],
           "ma200_CAGR": pm["CAGR"], "ma200_Sharpe": pm["Sharpe"], "ma200_MDD": pm["maks_dusus"], "ma200_islem": ntm,
           "ayi_donem_sayisi": len(sp), "ayi_karli_donem": int((sp.fayda > 0).sum()) if len(sp) else 0,
           "ayi_en_iyi": sp.fayda.max() if len(sp) else np.nan, "ayi_ort_fayda": sp.fayda.mean() if len(sp) else np.nan}
    for h in (60, 120):
        r = F2.fwd_return(p, h)[a:b]
        row[f"tum_getiri_{h}g"] = r.mean(); row[f"tum_kazanma_{h}g"] = (r.dropna() > 0).mean()
    for flag, tag in (("firsat_bayrak", "firsat"), ("sok_bayrak", "sok")):
        ev = events(out, flag, a, b)
        for st in ("NORMAL", "AYI"):
            e = ev[ev.onceki_durum == st] if st == "AYI" else ev[ev.onceki_durum != "AYI"]
            row[f"{tag}_{st}_n"] = len(e)
            for h in (60, 120):
                row[f"{tag}_{st}_getiri_{h}g"] = e[f"getiri_{h}g"].mean()
                row[f"{tag}_{st}_kazanma_{h}g"] = (e[f"getiri_{h}g"].dropna() > 0).mean() if len(e) else np.nan
            row[f"{tag}_{st}_maxdusus_60g"] = e["maxdusus_60g"].mean()
        ev.insert(0, "varlik", name); ev.insert(1, "grup", group); ALL_EV[tag].append(ev.reset_index(names="tarih"))
    sp.insert(0, "varlik", name); sp.insert(1, "grup", group); ALL_SP.append(sp)
    return row, s

ALL_EV = {"firsat": [], "sok": []}; ALL_SP = []; rows = []; curves = {}; outs = {}
jobs = [("SPY", "S&P 500 (SPY)", "tasarim", y["SPY"], "2002-01-01", "2026-12-31", False),
        ("^GSPC", "S&P 500 endeksi 1990-2001", "bagimsiz: eski donem", x["^GSPC"], "1990-01-01", "2001-12-31", False)]
for t in ("QQQ", "IWM"):
    jobs.append((t, EXTRA[t], "bagimsiz: diger ABD endeksi", x[t], "1990-01-01", "2026-12-31", False))
for t in ("EFA", "EEM", "^GDAXI", "^FTSE", "^N225"):
    jobs.append((t, EXTRA[t], "bagimsiz: yurt disi", x[t], "1990-01-01", "2026-12-31", t in FOREIGN))
for t, nm in data.SECTORS.items():
    jobs.append((t, nm, "sektor", y[t], "1990-01-01", "2026-12-31", False))
for name, label, group, price, a, b, foreign in jobs:
    out = run_asset(price, foreign); outs[name] = out
    row, s = summarize(name, label, group, out, a, b); rows.append(row); curves[name] = s
    print(name, "ok", flush=True)
res = pd.DataFrame(rows); res.to_csv(RES / "v3_ozet.csv", index=False)
pd.concat(ALL_SP).to_csv(RES / "v3_ayi_donemleri.csv", index=False)
pd.concat(ALL_EV["firsat"]).to_csv(RES / "v3_firsat_olaylari.csv", index=False)
pd.concat(ALL_EV["sok"]).to_csv(RES / "v3_sok_olaylari.csv", index=False)

# --- Haber bozucusu: haber soku (D <= -0.76 ve fiyat zayif) olay calismasi, SPY 1994+ ------------------
o = outs["SPY"]; p = o.fiyat
c = R3.conditions(p, vix_long.reindex(p.index, method="ffill"), fred.BAA10Y, fred.T10Y3M, news_d_all.reindex(p.index, method="ffill"))
flag, last = np.zeros(len(p), bool), -10**9
for i in np.flatnonzero(c.fast_news.values):
    if i - last >= 60: flag[i] = True; last = i
o2 = o.copy(); o2["haber_sok"] = flag
hv = events(o2, "haber_sok", pd.Timestamp("1994-01-01"), pd.Timestamp("2026-12-31")); hv.to_csv(RES / "v3_haber_sok_olaylari.csv")
nd = news_d_all.reindex(p.index, method="ffill")
ic = {h: B._rank_corr(*pd.concat([nd, F2.fwd_return(p, h)], axis=1).dropna()["1994":].values.T) for h in (1, 5, 20, 60)}
pd.Series(ic, name="haber_D_IC").to_csv(RES / "v3_haber_IC.csv")

# --- SPY dusus donemleri: sinyaller ne zaman geldi? (S&P 500 endeksi 1990+, SPY 2002+ ayni kurallar) ---
full = run_asset(x["^GSPC"]["1989":]); pf = full.fiyat
eps = E.drawdown_episodes(pf["1990":], 0.10); er = []
for _, e in eps.iterrows():
    rec = {"zirve": e.zirve.date(), "dip": e.dip.date(), "dusus": e.dusus, "sure_gun": e.gun}
    w = full.ayi[e.zirve:e.dip]; on = w[w]
    if len(on):
        t = on.index[0]; rec.update(ayi_ilk=t.date(), ayi_aninda_dusus=pf[t] / pf[e.zirve] - 1, ayi_sonrasi_kalan=pf[e.dip] / pf[t] - 1)
    fo = full.firsat_bayrak[e.dip:e.dip + pd.Timedelta(days=120)]; fo = fo[fo]
    if len(fo):
        t = fo.index[0]; rec.update(firsat_ilk=t.date(), firsat_dipten_gun=(t - e.dip).days, firsat_dipten_yukari=pf[t] / pf[e.dip] - 1,
                                    firsat_250g_getiri=F2.fwd_return(pf, 250).get(t, np.nan))
    pre = full.firsat_bayrak[e.zirve:e.dip - pd.Timedelta(days=1)]
    rec["dip_oncesi_erken_firsat_sayisi"] = int(pre.sum())
    er.append(rec)
pd.DataFrame(er).to_csv(RES / "v3_dusus_donemleri_SP500.csv", index=False)
full[["fiyat", "durum", "neden", "firsat_bayrak", "sok_bayrak"]].to_csv(RES / "v3_sinyaller_SP500.csv")

# --- Bugunku durum ---
today = []
for name in ["SPY", *data.SECTORS]:
    o = outs[name]; l = o.iloc[-1]
    lastf = o.index[o.firsat_bayrak]; lasts = o.index[o.sok_bayrak]
    today.append({"varlik": name, "ad": "S&P 500" if name == "SPY" else data.SECTORS[name], "tarih": o.index[-1].date(), "durum": l.durum,
                  "durum_baslangic": o.index[(o.durum != o.durum.shift(1))][-1].date(),
                  "son_firsat_bayragi": lastf[-1].date() if len(lastf) else None, "son_sok_bayragi": lasts[-1].date() if len(lasts) else None,
                  "fiyat_200g_ort_farki": l.fiyat / o.fiyat.rolling(200).mean().iloc[-1] - 1,
                  "zirveden_dusus": l.fiyat / o.fiyat.rolling(252).max().iloc[-1] - 1})
pd.DataFrame(today).to_csv(RES / "v3_bugun.csv", index=False)
pd.to_pickle({"curves": curves, "outs": outs, "full": full}, RES / "v3.pkl")
