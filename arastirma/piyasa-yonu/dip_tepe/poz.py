"""Pozisyonlanma verileri: CFTC COT (S&P 500 vadeli), FINRA kredili islem borcu, FINRA gunluk aciga satis hacmi.
Yayin gecikmeleri: COT sali verisi cuma yayinlanir -> rapor tarihinden 6 gun sonra kullanilir; kredili islem borcu ay sonundan 30 gun sonra;
aciga satis hacmi bir onceki haftalik ornekten (en az 5 islem gunu eski) alinir."""
import pathlib, glob, numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parent.parent; PZ = ROOT / "data" / "poz"

def _z(s, n): return (s - s.rolling(n, min_periods=n//2).mean())/s.rolling(n, min_periods=n//2).std()

def cot_ozellik(ix: pd.DatetimeIndex) -> pd.DataFrame:
    c = pd.read_csv(PZ / "cot_legacy_sp500.csv", low_memory=False); c["d"] = pd.to_datetime(c.report_date_as_yyyy_mm_dd)
    num = ["open_interest_all", "noncomm_positions_long_all", "noncomm_positions_short_all", "comm_positions_long_all", "comm_positions_short_all", "nonrept_positions_long_all", "nonrept_positions_short_all"]
    c[num] = c[num].apply(pd.to_numeric, errors="coerce"); c["w"] = np.where(c.cftc_contract_market_code == "13874A", 0.2, 1.0)        # e-mini = buyuk kontratin 1/5'i
    c = c[c.cftc_contract_market_code != "13874+"]; g = c[num].mul(c.w, axis=0).groupby(c.d).sum(); oi = g.open_interest_all
    W = pd.DataFrame(index=g.index); W["spek_net"] = (g.noncomm_positions_long_all-g.noncomm_positions_short_all)/oi; W["ticari_net"] = (g.comm_positions_long_all-g.comm_positions_short_all)/oi
    W["kucuk_net"] = (g.nonrept_positions_long_all-g.nonrept_positions_short_all)/oi; W["spek_kisa_oran"] = g.noncomm_positions_short_all/oi; W["oi_deg26"] = oi.pct_change(26)
    t = pd.read_csv(PZ / "cot_tff_sp500.csv", low_memory=False); t["d"] = pd.to_datetime(t.report_date_as_yyyy_mm_dd); t = t[t.cftc_contract_market_code != "13874+"]
    tn = ["open_interest_all", "lev_money_positions_long", "lev_money_positions_short", "asset_mgr_positions_long", "asset_mgr_positions_short", "dealer_positions_long_all", "dealer_positions_short_all"]
    t[tn] = t[tn].apply(pd.to_numeric, errors="coerce"); t["w"] = np.where(t.cftc_contract_market_code == "13874A", 0.2, 1.0); tg = t[tn].mul(t.w, axis=0).groupby(t.d).sum()
    W["kaldirac_net"] = ((tg.lev_money_positions_long-tg.lev_money_positions_short)/tg.open_interest_all).reindex(W.index); W["varlik_yon_net"] = ((tg.asset_mgr_positions_long-tg.asset_mgr_positions_short)/tg.open_interest_all).reindex(W.index)
    W["araci_net"] = ((tg.dealer_positions_long_all-tg.dealer_positions_short_all)/tg.open_interest_all).reindex(W.index)
    for k in ["spek_net", "ticari_net", "kucuk_net", "kaldirac_net", "varlik_yon_net"]:
        W[k+"_z52"] = _z(W[k], 52); W[k+"_z156"] = _z(W[k], 156); W[k+"_deg4"] = W[k].diff(4)
    W.index = W.index + pd.Timedelta(days=6); W = W[~W.index.duplicated()].sort_index(); F = W.reindex(ix, method="ffill", limit=15); F.columns = ["z_cot_"+k for k in F.columns]; return F

def marj_ozellik(ix, close) -> pd.DataFrame:
    m = pd.read_excel(PZ / "margin.xlsx"); m.columns = ["ay", "borc", "nakit", "marj_nakit"]; m["d"] = pd.to_datetime(m.ay + "-01") + pd.offsets.MonthEnd(0) + pd.Timedelta(days=30); m = m.sort_values("d").set_index("d")
    M = pd.DataFrame(index=m.index); M["borc_yoy"] = m.borc.pct_change(12); M["borc_3ay"] = m.borc.pct_change(3); M["borc_zirveden"] = m.borc/m.borc.cummax()-1; M["nakit_borc"] = (m.nakit.fillna(0)+m.marj_nakit.fillna(0))/m.borc
    M["nakit_borc_z36"] = _z(M.nakit_borc, 36); F = M.reindex(ix, method="ffill", limit=70); F["borc_yoy_eksi_endeks"] = F.borc_yoy - close.reindex(ix).pct_change(252)
    F.columns = ["z_marj_"+k for k in F.columns]; return F

def aciga_satis_tablo() -> pd.DataFrame:
    """Haftalik ornek gunlerinde hisse bazinda aciga satis hacim orani (FINRA TRF: FNSQ + FNYX). Sutun: tarih, ticker, svr."""
    out = []
    for d in sorted({pathlib.Path(f).name[4:12] for f in glob.glob(str(PZ / "sv" / "FN*.txt"))}):
        fr = []
        for p in ("FNSQ", "FNYX"):
            f = PZ / "sv" / f"{p}{d}.txt"
            if f.exists() and f.stat().st_size > 1000:
                try: fr.append(pd.read_csv(f, sep="|", usecols=["Symbol", "ShortVolume", "TotalVolume"], dtype={"Symbol": str}).dropna())
                except Exception: pass
        if not fr: continue
        x = pd.concat(fr).groupby("Symbol")[["ShortVolume", "TotalVolume"]].sum(); x = x[x.TotalVolume > 0]; s = (x.ShortVolume/x.TotalVolume).rename("svr").reset_index().rename(columns={"Symbol": "ticker"})
        s["tarih"] = pd.Timestamp(d); s["piyasa_svr"] = x.ShortVolume.sum()/x.TotalVolume.sum(); out.append(s)
    return pd.concat(out, ignore_index=True)

def aciga_satis_ozellik(sv: pd.DataFrame, tickers) -> pd.DataFrame:
    """Hisse x hafta: bir onceki haftalik ornekten (gecikmeli) oran, 4 hafta ort., 26 haftaya gore sapma, 52 hafta z. 'tarih' = kullanilabildigi ornek gunu."""
    w = sv[sv.ticker.isin(set(tickers))].pivot(index="tarih", columns="ticker", values="svr").sort_index(); pm = sv.drop_duplicates("tarih").set_index("tarih").piyasa_svr.sort_index()
    parts = {"hs_svr": w, "hs_svr_4h": w.rolling(4, min_periods=2).mean(), "hs_svr_sapma26": w.rolling(4, min_periods=2).mean()-w.rolling(26, min_periods=13).mean(), "hs_svr_z52": (w-w.rolling(52, min_periods=26).mean())/w.rolling(52, min_periods=26).std(),
             "hs_svr_goreli": w.sub(pm, axis=0)}
    L = pd.concat({k: v.shift(1).stack() for k, v in parts.items()}, axis=1).reset_index(); L.columns = ["tarih", "ticker"] + list(parts)
    P = pd.DataFrame({"z_svr_piyasa": pm.shift(1), "z_svr_piyasa_z52": ((pm-pm.rolling(52, min_periods=26).mean())/pm.rolling(52, min_periods=26).std()).shift(1), "z_svr_piyasa_4h": pm.rolling(4).mean().shift(1)})
    return L, P
