"""Bugünün kripto sinyalleri: son kapanmış mumlarda kırılım veren formasyonlar ve
kırılıma yakın (oluşan) formasyonlar; her biri için çizim.

ALGORİTMA (önceden belirlendi, geçmiş testte ayarlanmadı):
  AL  : boğa yönlü kırılım (ikili dip, TOBO, fincan-kulp, çanak, üçgen/kama/dikdörtgen
        yukarı kırılımı) + kırılım hacmi >= 20 mum medyanının 1,5 katı
        + kapanış EMA200 üstünde + BTC günlük kapanışı 200 günlük ortalamanın üstünde
  SAT : ayı yönlü kırılım (ikili tepe, OBO, üçgen/kama/dikdörtgen aşağı kırılımı)
        + hacim >= 1,5x + kapanış EMA200 altında + BTC 200 günlük ortalamanın altında
        (spotta: elde varsa sat / long açma; vadelide short)
  İZLE: kırılım var ama koşullardan biri eksik
  Giriş: sinyal mumundan sonraki açılış. Stop: formasyon stopu. Hedef: ölçülen hareket.
  Süre sınırı: 1g grafikte 30 gün, 4s grafikte 7 gün.

Kullanım: python tara.py [1d|4h] [çıktı klasörü]
"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import teknik as T
import cizim as C
from veri_binance import yukle
from test_et import btc_rejim

YENI = {"1d": 3, "4h": 6, "1h": 12}          # son kaç mumdaki kırılımlar "yeni" sayılır
YAKIN = 0.03                                    # kırılım seviyesine %3'ten yakın oluşan formasyonlar


def tara(tf="1d", out=None):
    D = yukle(tf)
    son_t = max(d.index[-1] for d in D.values())
    rj = btc_rejim(yukle("1d")["BTC"])
    btc_boga = bool(rj.iloc[-1]) if pd.notna(rj.iloc[-1]) else None
    # rejim için bugünün (kapanmış) BTC mumunu da kullan
    b = yukle("1d")["BTC"]["Close"]; btc_boga = bool(b.iloc[-1] > b.rolling(200).mean().iloc[-1])
    rows, cizilecek = [], []
    for c, df in D.items():
        df = df[df["Volume"] > 0]
        if df.index[-1] != son_t or len(df) < 250:
            continue                                  # listeden çıkmış ya da kısa geçmiş
        g = T.gostergeler(df)
        n = len(df) - 1
        px = df["Close"].iloc[-1]
        for p in T.desenler(df, tf):
            s = p.get("sinyal_idx")
            if s is not None:
                if n - s >= YENI[tf]:
                    continue
                hv = T.hacim_ozellik(df, g, p)
                long_ = p["yon"] == "long"
                trend_ok = (px > g["ema200"].iloc[-1]) == long_
                rejim_ok = btc_boga == long_
                hacim_ok = hv["kirilim_hacmi"] >= 1.5
                # fiyat stop ya da hedefe ulaştıysa sinyal bitti
                r = slice(s + 1, n + 1)
                if long_ and (df["Low"].values[r].min(initial=np.inf) <= p["stop"] or df["High"].values[r].max(initial=0) >= p["hedef"]):
                    continue
                if not long_ and (df["High"].values[r].max(initial=0) >= p["stop"] or df["Low"].values[r].min(initial=np.inf) <= p["hedef"]):
                    continue
                karar = ("AL" if long_ else "SAT") if (hacim_ok and trend_ok and rejim_ok) else "İZLE"
                durum = f"kırıldı ({n - s} mum önce)" if n > s else "kırıldı (son mum)"
            else:
                if p["yon"] == "?":                   # üçgen/kama: iki yöne de bakılır
                    mu, cu, ml, cl = p["cizgi"]
                    ust, alt = mu * n + cu, ml * n + cl
                    h0 = p["hedef"] - p["kenar"]
                    hx = [y for x, y in p["noktalar"] if abs(y - (mu * x + cu)) <= abs(y - (ml * x + cl))]
                    lx = [y for x, y in p["noktalar"] if abs(y - (mu * x + cu)) > abs(y - (ml * x + cl))]
                    if ust - px <= px - alt:
                        p = dict(p, yon="long", kenar=ust, stop=lx[-1], hedef=ust + h0); uz = (ust - px) / px
                    else:
                        p = dict(p, yon="short", kenar=alt, stop=hx[-1], hedef=alt - h0); uz = (px - alt) / px
                elif p["yon"] == "short":
                    uz = (px - p["kenar"]) / px
                else:
                    uz = (p["kenar"] - px) / px
                if not (0 <= uz <= YAKIN) or n - p["sag"] > 60:
                    continue
                hv = dict(kirilim_hacmi=np.nan, hacim_kuruma=np.nan, obv_yonu=np.nan)
                karar, durum = "BEKLE", f"kırılıma %{100*uz:.1f}"
            e = px
            risk = abs(e / p["stop"] - 1); odul = abs(p["hedef"] / e - 1)
            rows.append(dict(coin=c, tf=tf, formasyon=p["tip"], yon=p["yon"], karar=karar, durum=durum,
                             fiyat=e, kirilim_seviyesi=p["kenar"], stop=p["stop"], hedef=p["hedef"],
                             risk=round(risk, 3), odul=round(odul, 3), odul_risk=round(odul / max(risk, 1e-9), 2),
                             kirilim_hacmi=round(hv["kirilim_hacmi"], 2), hacim_kuruma=round(hv["hacim_kuruma"], 2),
                             obv_yonu=round(hv["obv_yonu"], 2), rsi=round(float(g["rsi"].iloc[-1]), 0),
                             ema200_ustu=bool(px > g["ema200"].iloc[-1]), btc_boga=btc_boga))
            cizilecek.append((c, df, p, karar))
    r = pd.DataFrame(rows)
    if r.empty:
        return r
    sira = {"AL": 0, "SAT": 1, "İZLE": 2, "BEKLE": 3}
    r["_s"] = r.karar.map(sira)
    r = r.sort_values(["_s", "odul_risk"], ascending=[True, False]).drop(columns="_s")
    r = r.drop_duplicates(["coin", "formasyon", "yon", "karar"])
    if out:
        os.makedirs(out, exist_ok=True)
        r.to_csv(f"{out}/sinyaller_{tf}.csv", index=False)
        keep = set(r.index)
        for i, (c, df, p, karar) in enumerate(cizilecek):
            if i not in keep:
                continue
            ad = f"{out}/" + C.dosya_adi(f"{tf}_{karar}_{c}_{p['tip']}.png")
            C.ciz(df, p, ad, coin=c, tf=tf, sinyal=f"Karar: {karar}")
    return r


if __name__ == "__main__":
    tf = sys.argv[1] if len(sys.argv) > 1 else "1d"
    out = sys.argv[2] if len(sys.argv) > 2 else f"tarama-{pd.Timestamp.utcnow():%Y-%m-%d}"
    pd.set_option("display.width", 250)
    r = tara(tf, out)
    print(r.to_string(index=False) if len(r) else "sinyal yok")
