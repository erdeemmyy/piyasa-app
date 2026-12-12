"""BIST gunluk tarayici: son kapanisa gore piyasa durumu, dip/tepe olasiliklari, aylik momentum adaylari,
son 5 gunun formasyon sinyalleri. Once `python -m bist.indir` (veya veri.indir_hepsi) ile veri guncellenmeli.
Kullanim: python bugun.py [--json sonuclar/bugun.json] [--guncelle]
Yatirim tavsiyesi degildir; bulgular icin README.md."""
import os, sys, json, argparse
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("PF_KRIPTO_DIR", "/mnt/project-files/kripto"))
import numpy as np, pandas as pd
from bist import veri
from bist.dt_ortak import model, temiz
from bist.swing_uyarla import st, hazirla as sw_hazirla
import piyasa_yonu as PYN
import dip_tepe_piyasa as DP
import dip_tepe_hisse as DH


def piyasa_bolumu(px, ek, kur):
    K, xu = PYN.kurallar(ek, kur)
    return PYN.bugun(K, xu, kur, ek)


def dip_tepe_piyasa():
    D, F = DP.hazirla()
    oos = pd.read_pickle("sonuclar/dt_piyasa_oos.pkl")
    out = {}
    for hedef, bcol in (("tepe", "bt_bolge"), ("odip20", "bt20")):
        tr = D[D[hedef].notna()]
        Fk = [f for f in F if tr[f].notna().sum() >= 250]
        m = model("gbm", 30).fit(temiz(tr[Fk]), tr[hedef].astype(int))
        p = float(m.predict_proba(temiz(D[Fk].iloc[[-1]]))[:, 1][0])
        o = oos[("gbm", hedef)]
        out[hedef] = dict(olasilik=round(p, 3), oos_esik_95=round(float(np.quantile(o.p, 0.95)), 3),
                          oos_yuzdelik=round(float((o.p < p).mean()), 3), sinyal=bool(p >= np.quantile(o.p, 0.95)))
    out["tarih"] = str(D.tarih.iloc[-1].date())
    return out


def momentum_adaylari(px, ek, kur, n=10):
    B, xu = sw_hazirla(px, ek, kur)
    skor, p = st.aylik_momentum(B)
    son = skor.iloc[-1].dropna().sort_values(ascending=False)
    c = B["C"].iloc[-1]; atr = B["atr22"].iloc[-1]
    piyasa_ok = bool(B["spy_ok"].iloc[-1].iloc[0])
    liste = [dict(hisse=t, skor=round(float(s), 3), mom_12_1=round(float(B["mom"].iloc[-1][t]), 3),
                  zirve_orani=round(float(B["z52"].iloc[-1][t]), 3), stop_usd_atr3=round(float(c[t] - 3 * atr[t]), 4))
             for t, s in son.head(n).items()]
    return dict(xu100_usd_200g_ustu=piyasa_ok, adaylar=liste,
                not_=("XU100 USD 200g altinda: kural yeni giris yapmaz." if not piyasa_ok else "Esit agirlik, 21 gun tut, 3 ATR stop."))


def formasyonlar(px_tl, gun=5):
    import teknik as TK
    out = []
    for t in px_tl["Close"].columns:
        df = pd.DataFrame({a: px_tl[a][t] for a in ("Open", "High", "Low", "Close", "Volume")}).dropna(subset=["Close"])
        if len(df) < 300 or df.index[-1] < px_tl["Close"].index[-1]:
            continue
        df = df.iloc[-600:]
        try:
            ps = TK.desenler(df, "1d")
        except Exception:
            continue
        for p in ps:
            s = p.get("sinyal_idx")
            if s is not None and s >= len(df) - gun:
                out.append(dict(hisse=t, tip=p["tip"], yon=p["yon"], tarih=str(df.index[s].date()),
                                kenar_tl=round(float(p["kenar"]), 2), hedef_tl=round(float(p["hedef"]), 2), stop_tl=round(float(p["stop"]), 2)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--json", default="sonuclar/bugun.json"); ap.add_argument("--guncelle", action="store_true")
    a = ap.parse_args()
    if a.guncelle:
        ham = os.path.join(veri.DATA, "hisse_ham.pkl")
        if os.path.exists(ham):
            os.remove(ham)
        veri.indir_hepsi()
    px, ek, kur = veri.yukle(usd=True)
    pxtl, _, _ = veri.yukle(usd=False)
    R = dict(piyasa=piyasa_bolumu(px, ek, kur), dip_tepe_piyasa=dip_tepe_piyasa(), aylik_momentum=momentum_adaylari(px, ek, kur),
             formasyon_son5gun=formasyonlar(pxtl),
             uyari="Testlerde yalniz aylik momentum ve XU100 dip/tepe bilgisi tutarli bir sey gosterdi; formasyonlar ve kisa vadeli kurallar rastgeleden iyi degil. README.md")
    json.dump(R, open(a.json, "w"), ensure_ascii=False, indent=1, default=str)
    print(json.dumps(R, ensure_ascii=False, indent=1, default=str)[:4000])
