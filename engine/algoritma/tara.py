"""Dip/tepe al-sat uyarısı taraması. ABD ve BIST ayrı ayrı çalışır; sonuçlar engine/algoritma/sonuclar/<piyasa>_*.csv ve özet .md.

  python algoritma/tara.py abd            # gerçek veri (Yahoo)
  python algoritma/tara.py bist
  python algoritma/tara.py abd --sentetik # internetsiz kod denemesi (sonuç anlamsız)

Aşamalar
 1. Endeks: her kural × parametre × pozisyon politikası için yıllık getiri / en büyük düşüş / Sharpe, tam dönem ve iki yarı.
 2. Çapraz: en iyi 15 dip kuralı × en iyi 15 tepe kuralı birlikte.
 3. Yürüyen seçim (asıl sonuç): her yıl başında yalnızca o güne kadarki veriye göre en iyi Sharpe'lı kombinasyon seçilir, o yıl uygulanır.
    Bu, binlerce deneme arasından şanslı olanı seçme (aşırı uydurma) yanılgısını ölçer.
 4. Hisseler: her kuralın dip/tepe sinyali sonrası 60 günlük getirisi endekse göre (hisse seçimi değeri var mı?), iki yarıda ayrı.
Taban (geçilmesi gereken):
 ABD endeks: motorun kendi sınaması (dt_poz.SINAMA, S&P 500 2001-2026: %7,6 yıllık, -%49, Sharpe 0,50) ve al-tut.
 BIST endeks: bist_kod modelinin örneklem dışı olasılıkları (odip20 + tepe bölgesi, %95 genişleyen eşik) aynı politikayla.
 Hisseler: sinyal sonrası getiri tüm günlerden farksız (iki piyasada da hisse seçimi değeri bulunmamıştı)."""
import os, sys, time, argparse
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import veri, kurallar as K, degerlendir as D

SON = os.path.join(BURA, "sonuclar")
AYAR = dict(abd=dict(bas="2001-01-01", bolme="2014-01-01", egitim_yil=8), bist=dict(bas="2010-01-01", bolme="2018-01-01", egitim_yil=5))


def bist_taban(idx):
    """bist_kod modelinin örneklem dışı sinyalleri (dip_tepe_piyasa.degerlendir ile aynı eşik).
    Kaynak: sonuclar/bist_oos_tam.csv = bist_yeniden.py ile üretilen, 2010'dan başlayan TAM skor. bist_kod/sonuclar/oos_*.csv ısınma sonrası
    kısım olduğundan ona 500 gün ısınma uygulamak eşiği kaydırıyordu (denetim #09)."""
    o = pd.read_csv(os.path.join(SON, "bist_oos_tam.csv"), parse_dates=["tarih"]).set_index("tarih"); out = []
    for ad in ("odip20", "tepe"):
        p = o[ad]; th = p.expanding().quantile(0.95).shift(1); th[p.expanding().count() <= 500] = np.nan
        out.append((p >= th).reindex(idx).fillna(False).values.astype(bool))
    return tuple(out)


def endeks(X, piy, ay):
    E = X["endeks"]; E = E[E.index >= pd.Timestamp(ay["bas"]) - pd.Timedelta(days=400)]
    vx = X.get("vix"); c = E.Close; bas = pd.Timestamp(ay["bas"])
    R = {}; satir = []; sinyal = {}
    def kaydet(isim, aile, dip, tepe, pol):
        w = D.agirlik(c.values, dip, tepe, D.POLITIKA[pol]); r = D.getiri(c, w); r = r[r.index >= bas]
        R[(isim, pol)] = r; m = D.donemler(r, ay["bolme"])
        satir.append(dict(kural=isim, aile=aile, politika=pol, dip_gun=int(dip[c.index >= bas].sum()), tepe_gun=int(tepe[c.index >= bas].sum()),
                          ort_w=float(w[c.index >= bas].mean()), **m))
    altut = c.pct_change().fillna(0); altut = altut[altut.index >= bas]; R[("al-tut", "-")] = altut
    satir.append(dict(kural="al-tut", aile="taban", politika="-", **D.donemler(altut, ay["bolme"])))
    if piy == "bist":
        try:
            bd, bt = bist_taban(c.index); kaydet("TABAN bist_kod modeli", "taban", bd, bt, "motor_piyasa"); sinyal["taban"] = (bd, bt)
        except Exception as e: print("bist tabanı okunamadı:", e)
    t0 = time.time(); n = 0
    for aile, p in K.kombinasyonlar(vix_var=vx is not None):
        try: dip, tepe = K.AILE[aile](E, vx=vx, **p)
        except Exception as e: print("hata", aile, p, e); continue
        dip = np.nan_to_num(np.asarray(dip, float)).astype(bool); tepe = np.nan_to_num(np.asarray(tepe, float)).astype(bool)
        isim = K.ad(aile, p); sinyal[isim] = (dip, tepe)
        for pol in ("motor_piyasa", "yalniz_dip", "sert", "yumusak"): kaydet(isim, aile, dip, tepe, pol)
        n += 1
    print(f"  {piy} endeks: {n} kural, {len(satir)} satır, {time.time()-t0:.0f} sn")
    T = pd.DataFrame(satir)
    # çapraz: dip ve tepe kuralları ayrı ayrı en iyi olanlar
    yd = T[T.politika == "yalniz_dip"].nlargest(15, "tam_sharpe").kural.tolist()
    tp = T[T.politika == "motor_piyasa"].assign(f=lambda x: x.tam_sharpe).nlargest(15, "f").kural.tolist()
    for a in yd:
        for b in tp:
            if a == b: continue
            for pol in ("motor_piyasa", "sert"):
                kaydet(f"DIP {a} + TEPE {b}", "capraz", sinyal[a][0], sinyal[b][1], pol)
    T = pd.DataFrame(satir)
    return T, R


def yuruyen(R, ay, haric=("al-tut",)):
    """Her yıl başında geçmiş Sharpe'a göre en iyi kombinasyonu seç, o yıl uygula. Döner: örneklem dışı getiri, seçim listesi."""
    anah = [k for k in R if k[0] not in haric and not k[0].startswith("TABAN")]
    M = pd.DataFrame({k: R[k] for k in anah}); yillar = sorted(set(M.index.year))
    ilk = yillar[0] + ay["egitim_yil"]; parca = []; sec = []
    for y in yillar:
        if y < ilk: continue
        tr = M[M.index.year < y]; sh = tr.mean() / tr.std()
        k = sh.idxmax(); parca.append(M.loc[M.index.year == y, k]); sec.append(dict(yil=y, kural=k[0], politika=k[1], egitim_sharpe=float(sh[k] * np.sqrt(252))))
    return pd.concat(parca), pd.DataFrame(sec)


def hisseler(X, piy, ay, kurallar_):
    E = X["endeks"].Close; bas = pd.Timestamp(ay["bas"]); satir = []
    for isim, (aile, p) in kurallar_.items():
        acc = {k: [] for k in ("dip1", "dip2", "tepe1", "tepe2")}
        for t, df in X["hisse"].items():
            df = df[df.index >= bas - pd.Timedelta(days=400)]
            if len(df) < 300: continue
            try: dip, tepe = K.AILE[aile](df, vx=None, **p)
            except Exception: continue
            ref = E.reindex(df.index).ffill().values; m = (df.index >= bas)
            for yari, msk in (("1", m & (df.index < ay["bolme"])), ("2", df.index >= ay["bolme"])):
                for yon, s in (("dip", dip), ("tepe", tepe)):
                    s = np.nan_to_num(np.asarray(s, float)).astype(bool) & msk
                    o = D.olay_ozet(df.Close.values, s, H=(60,), ref=ref)
                    f = D.ileri(df.Close.values, 60) - D.ileri(ref, 60); tum = f[msk & ~np.isnan(f)]
                    acc[yon + yari].append((o["olay"], o["s60"], 100 * tum.mean() if len(tum) else np.nan))
        row = dict(kural=isim, aile=aile)
        for k, v in acc.items():
            v = [x for x in v if x[0] > 0 and x[1] == x[1]]
            if not v: continue
            w = np.array([x[0] for x in v], float)
            row[k + "_olay"] = int(w.sum()); row[k + "_s60"] = float(np.average([x[1] for x in v], weights=w)); row[k + "_t60"] = float(np.nanmean([x[2] for x in v]))
        satir.append(row)
    T = pd.DataFrame(satir)
    for y in ("1", "2"):
        if f"dip{y}_s60" in T: T[f"dip{y}_fark"] = T[f"dip{y}_s60"] - T[f"dip{y}_t60"]
        if f"tepe{y}_s60" in T: T[f"tepe{y}_fark"] = T[f"tepe{y}_s60"] - T[f"tepe{y}_t60"]
    return T


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("piyasa", choices=["abd", "bist"]); ap.add_argument("--sentetik", action="store_true")
    ap.add_argument("--hisse_kural", type=int, default=150, help="hisse aşamasında denenecek kural sayısı (endekste en iyi olanlar + aile başına en iyiler)")
    a = ap.parse_args(); piy = a.piyasa; ay = AYAR[piy]; os.makedirs(SON, exist_ok=True)
    X = veri.sentetik() if a.sentetik else veri.yukle(piy)
    on = piy + ("_sentetik" if a.sentetik else "")
    T, R = endeks(X, piy, ay); T.sort_values("tam_sharpe", ascending=False).to_csv(os.path.join(SON, on + "_endeks.csv"), index=False, float_format="%.3f")
    oos, sec = yuruyen(R, ay); sec.to_csv(os.path.join(SON, on + "_yuruyen.csv"), index=False, float_format="%.3f")
    ilk = oos.index[0]; at = R[("al-tut", "-")]; at = at[at.index >= ilk]
    Y = [dict(kural="YÜRÜYEN SEÇİM (örneklem dışı)", **D.donemler(oos, ay["bolme"])), dict(kural="al-tut (aynı dönem)", **D.donemler(at, ay["bolme"]))]
    for k in R:
        if k[0].startswith("TABAN"): r = R[k]; Y.append(dict(kural=k[0] + " (aynı dönem)", **D.donemler(r[r.index >= ilk], ay["bolme"])))
    pd.DataFrame(Y).to_csv(os.path.join(SON, on + "_yuruyen_ozet.csv"), index=False, float_format="%.3f")
    # hisse aşaması: endekste öne çıkan + her aileden en iyi 5 kural
    tek = T[(T.aile != "capraz") & (T.aile != "taban")]
    sec_k = list(dict.fromkeys(tek.nlargest(a.hisse_kural // 2, "tam_sharpe").kural.tolist() +
                               tek.sort_values("tam_sharpe", ascending=False).groupby("aile").head(5).kural.tolist()))[:a.hisse_kural]
    harita = {}
    for aile, p in K.kombinasyonlar(vix_var=False):
        nm = K.ad(aile, p)
        if nm in sec_k: harita[nm] = (aile, p)
    H = hisseler(X, piy, ay, harita); H.to_csv(os.path.join(SON, on + "_hisse.csv"), index=False, float_format="%.3f")
    print(pd.DataFrame(Y).to_string()); print(T.nlargest(10, "tam_sharpe")[["kural", "politika", "tam_yillik", "tam_mdd", "tam_sharpe", "y1_sharpe", "y2_sharpe"]].to_string())


if __name__ == "__main__":
    main()
