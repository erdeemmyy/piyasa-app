"""Gece izleme (zamanlanmış görevin ilk adımı). Motoru değiştirmez.
 1. Yahoo önbelleğini tazeler (ABD, BIST).
 2. engine/buyume_trend.py'yi çalıştırır (güncel durum -> buyume_trend.json) ve günlüğe satır ekler (sonuclar/buyume_trend_gunluk.csv).
 3. Kötüleşme kontrolü: büyüme-trend kuralının son 1 ve 3 yıllık Sharpe / düşüşü al-tuta göre; BIST'te bist_kod + anahtar politikası.
    Eşik: 3 yıllık Sharpe al-tutun 0,20 altına düşerse ya da 3 yıllık en büyük düşüş al-tutunkinden kötüyse KÖTÜLEŞME yazar.
Çıktı: sonuclar/izleme.csv (her gece bir satır) ve ekrana özet.  python algoritma/gece.py"""
import os, sys, json, warnings, datetime as dt
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path.insert(0, BURA); sys.path.insert(0, ENG)
import veri, tara2 as T2, hizli as Hz, buyume_trend as BT, dt_poz

SON = T2.SON


def pencere(r, idx, yil):
    m = idx >= idx[-1] - pd.Timedelta(days=365 * yil); return T2.metrik(r[m])


def main():
    veri.abd(yenile=True); veri.bist(yenile=True)
    fn = os.path.join(veri.VERI, "abd_uzun.pkl")
    if os.path.exists(fn): os.remove(fn)
    G = T2.uzun_abd(); c = G.Close; u, kay = BT.unrate()
    o = BT.hesapla(c[c.index >= "1999-01-01"], u); o["kaynak_issizlik"] = kay
    json.dump(o, open(BT.CIKTI, "w"), ensure_ascii=False, indent=1)
    gfn = os.path.join(SON, "buyume_trend_gunluk.csv")
    pd.DataFrame([dict(calisma=dt.date.today().isoformat(), **{k: o[k] for k in ("tarih", "durum", "w", "kapanis", "sma200", "issizlik", "issizlik_ort12a", "kaynak_issizlik")})]).to_csv(
        gfn, mode="a", header=not os.path.exists(gfn), index=False)
    tepe, dip, *_ = BT.sinyaller(c, u); p = dt_poz.PAR["piyasa"]
    w = Hz.politika(c.values, tepe.values, dip.values, p["a"], p["b"], p["c"], p["K"]); rg = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]
    r = T2.getiri(rg, w); satir = dict(calisma=dt.date.today().isoformat(), veri_tarihi=str(c.index[-1].date()), durum=o["durum"])
    uyar = []
    for yil in (1, 3):
        a = pencere(r, c.index, yil); b = pencere(rg, c.index, yil)
        satir.update({f"bt_{yil}y_sharpe": a["sharpe"], f"bt_{yil}y_mdd": a["mdd"], f"bt_{yil}y_yillik": a["yillik"],
                      f"altut_{yil}y_sharpe": b["sharpe"], f"altut_{yil}y_mdd": b["mdd"], f"altut_{yil}y_yillik": b["yillik"]})
        if yil == 3 and (a["sharpe"] < b["sharpe"] - 0.20 or a["mdd"] < b["mdd"] - 1): uyar.append("ABD büyüme-trend 3 yılda al-tutun gerisinde")
    # BIST: bist_kod sinyalleri + anahtar politikası (izlenen ipucu)
    try:
        import tara
        X = veri.bist(); E = X["endeks"]; cb = E.Close.values; bd, bt = tara.bist_taban(E.index)
        wb = Hz.anahtar(np.asarray(bt, np.bool_), np.asarray(bd, np.bool_), 0.0); rb = np.r_[0.0, cb[1:] / cb[:-1] - 1]
        a = pencere(T2.getiri(rb, wb), E.index, 3); b = pencere(rb, E.index, 3)
        satir.update(bist_3y_sharpe=a["sharpe"], bist_3y_mdd=a["mdd"], bist_altut_3y_sharpe=b["sharpe"], bist_altut_3y_mdd=b["mdd"])
        if a["sharpe"] < b["sharpe"] - 0.20: uyar.append("BIST bist_kod+anahtar 3 yılda al-tutun gerisinde (izlenen ipucu, motorda bağlı değil)")
    except Exception as e:
        satir["bist_hata"] = str(e)[:120]
    satir["uyari"] = "KÖTÜLEŞME: " + "; ".join(uyar) if uyar else "yok"
    ifn = os.path.join(SON, "izleme.csv")
    pd.DataFrame([satir]).to_csv(ifn, mode="a", header=not os.path.exists(ifn), index=False, float_format="%.3f")
    print(json.dumps(satir, ensure_ascii=False, default=float, indent=1))


if __name__ == "__main__":
    main()
