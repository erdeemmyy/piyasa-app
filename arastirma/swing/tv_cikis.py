"""SuperTrend / UT Bot (TradingView) swing stratejilerinde cikis kurali ya da giris filtresi olarak ise yariyor mu?
Ayni backtest (10 slot, 5 bp/yon, t+1 acilis girisi), iki evren x iki donem. Parametreler Pine varsayilani, ayarlanmadi.
Varyantlar: baz | +ST cikis (ayni sure) | ST cikis, sure 63 gune kadar | +UT cikis | UT cikis 63 | ST yukari giris filtresi.
Kullanim: PF_PIYASA_DIR=../piyasa-yonu python tv_cikis.py"""
import os, sys
import numpy as np, pandas as pd
from swing import veri, stratejiler as st, backtest as bt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tv-gostergeler"))
import tv_gosterge as TV
from calistir_backtest import DONEMLER, faktor_tablosu

STRAT = ["aylik_momentum", "aylik_momentum_kurallar", "haftalik_artik_donus", "aylik_teknik"]


def main(cikti="sonuclar"):
    smap = veri.sektor_haritasi(); sek = veri.sektor_kapanis(); durum = veri.piyasa_durumu()
    p1 = veri.panel_yukle("data/evren1.pkl"); spy = p1["Close"]["SPY"]
    ev = {"evren1": p1, "evren2": veri.panel_yukle("data/evren2.pkl")}; rows = []
    for en, px in ev.items():
        px = {k: v.drop(columns=[c for c in ["SPY", "QQQ", "IWM", "DIA", "^VIX"] if c in v.columns]) for k, v in px.items()}
        B = st.hazirla(px, faktor_tablosu(px["Close"], smap, sek), spy, durum=durum, sektor=smap)
        s_ = TV.supertrend(B["H"], B["L"], B["C"]); u_ = TV.ut_bot(B["H"], B["L"], B["C"])
        B["st_asagi"] = s_["yon"] == -1; B["ut_asagi"] = u_["yon"] == -1; B["st_yukari"] = s_["yon"] == 1
        for ad in STRAT:
            skor, p = st.STRATEJILER[ad](B)
            var = [("baz", skor, p), ("+ST cikis", skor, dict(p, cikis="st_asagi")), ("ST cikis, en fazla 63g", skor, dict(p, cikis="st_asagi", tut=63)),
                   ("+UT cikis", skor, dict(p, cikis="ut_asagi")), ("UT cikis, en fazla 63g", skor, dict(p, cikis="ut_asagi", tut=63)),
                   ("ST yukari giris filtresi", skor.where(B["st_yukari"]), p)]
            for dn, (b, e) in DONEMLER.items():
                for vn, sk, pp in var:
                    r, isl, m = bt.calistir(B, sk, pp, bas=b, bit=e)
                    o = bt.ozet(r, isl, m); o["ort_gun"] = (pd.to_datetime(isl.cikis_t) - pd.to_datetime(isl.giris_t)).dt.days.mean() if len(isl) else np.nan
                    o["iz_orani"] = (isl.neden == "iz").mean() if len(isl) else np.nan
                    rows.append(dict(evren=en, strateji=ad, donem=dn, varyant=vn, **o))
                print(en, ad, dn, flush=True)
    for dn, (b, e) in DONEMLER.items():
        rows.append(dict(evren="-", strateji="SPY_al_tut", donem=dn, varyant="kiyas", **bt.ozet(spy.pct_change().loc[b:e])))
    R = pd.DataFrame(rows); R.to_csv(os.path.join(cikti, "tv_cikis.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 300):
        print(R[["evren", "strateji", "donem", "varyant", "yillik_getiri", "sharpe", "azami_dusus", "islem", "isabet", "ort_islem", "ort_gun", "iz_orani"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
