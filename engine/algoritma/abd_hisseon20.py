"""Gece 1 Oca 2027 — hipotez: ekrandaki '20 gün içinde dip uyarısı' (hisse, önceden modeli dip20) listesindeki hisselerde 20 işlem günü içinde gerçekten dip dönüşü geliyor mu;
bu, aynı günün bütün hisselerinden ve oynaklığı eşit hisselerden daha sık mı; ve uyarıdan sonra getiri bilgisi var mı?

  python algoritma/abd_hissedip60.py --veri     (özellik paneli → /tmp/hd, ~1 dk; önce bu)
  python algoritma/abd_hisseon20.py --etiket    (dip20 etiketi, döngü özellikleri, 60 günlük yol → /tmp/hd/on*.*, ~1 dk)
  python algoritma/abd_hisseon20.py --egit      (2000-2026 yıllık ileri yürüyüş → /tmp/hd/oos_on_dip.pkl, ~7 dk; arka planda)
  python algoritma/abd_hisseon20.py --denetim   (yalnız sinyal sayısı, canlı skor dağılımı ve canlı kodla özellik eşitliği; SONUÇ yazmaz)
  python algoritma/abd_hisseon20.py             (tam çalışma)

ÖN KAYIT (hiçbir isabet ya da getiri hesaplanmadan yazıldı)
- Model: canlı on_hisse_dip20'nin aynısı (gbm, leaf 300, satırların rastgele %35'i, dolu oranı ≥%2 olan özellikler; onceden_tahmin.py). Etiket: (t, t+20] içinde %20 zigzag dip dönüşü var mı.
  Zigzag eşiği depoda yazılı değil; %20 VARSAYIM (canlı özellikler dongu(c, 0.20) kullanıyor, 'bölge' modelleri de %20). Canlı modelin örnek-dışı skoru depoda yok; her yıl yalnız o yıldan
  önce kesinleşmiş etiketlerle yeniden eğitilir. En az 800 günlük geçmişi olan satırlar (canlıdaki gibi). Makro veri depodaki önbellek (son gün 11 Ara 2026).
- Sinyal = skor, ÖNCEKİ günlerin bütün örnek-dışı skorlarının %95 yüzdeliğini aşıyor. Sayım 2001'den başlar (2000 yalnız eşik için).
- Önceden bilinen (kör değil): S&P 500'ün '20 günde dip' uyarısı hedefini tutturuyor ama getiri bilgisi yok (26 Ara); hisse 'dip bölgesi' sinyali getiride 'en çok düşeni al'ı geçmiyor (30 Ara). Bu listenin sayıları bilinmiyordu.
- İSABET = etiket. GETİRİ = t+1 kapanışından t+61 kapanışına. Birim = takvim yarıyılı (≥30 sinyalli hisse-gün), EŞİT ağırlık; p = işaret çevirme (20.000), tek yanlı.
- Kıyaslar: evren = aynı günün bütün hisseleri; oynaklık eşi = aynı gün sinyalsiz, vol60'ı hemen alt ve üstteki iki hisse (±%5), doğrusal ara değer (abd_hissetepe60.iki_yanli);
  basit = her gün sinyal sayısı kadar, 60 günlük zirveden en çok düşen hisse (sonuç bilinmeden seçilir).
- Üç p Holm ile düzeltilir: H1 isabet − evren > 0; H2 isabet − oynaklık eşi > 0; H3 getiri − evren > 0. Ortak koşullar: 2001-26'da ve iki yarıda (2001-13 / 2014-26) artı, Holm p < 0,05,
  tek yarıyıl çıkınca işaret dönmüyor, iki alt evrende artı.
- 'Uyarı hedefini tutturuyor': H1. 'Oynaklığın ötesinde bilgi': H2. 'Getiri bilgisi var': H3 VE getiri − basit kıyas 2001-26'da ve iki yarıda artı, p < 0,05.
- Yanlılık: evren bugün yaşayan şirketler; dip dönüşü yapamadan batanlar yok → isabet ve getiri YUKARI kayar. Geçmezse güçlü, geçerse zayıf kanıt.
- Bilgi (ölçüt değil): isabet − basit, artıda olma, yoldaki en kötü nokta, kümenin ilk günü, 26 fon, isabet edenlerde dibe kalan gün.
- Karar: motora kural bağlanmaz (ekran listesi sınaması). Geçmezse yalnız metin önerisi yazılır; ekranı bu kol değiştirmez."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
if __name__ == "__main__" and "--egit" in sys.argv: os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
import abd_hissedip60 as H6, abd_hissetepe60 as H7
HD, PY, SON, T, DONEM, MIN = H6.HD, H6.PY, H6.SON, H6.T, H6.DONEM, H6.MIN
KAPSAM_YAZ = {"ana", "ilk gün", "fonlar"}
OLCU = ["isabet", "getiri", "arti", "asagi", "vol60"]
YON = "dip"   # abd_hissetepeon20.py bunu "tepe" yapar (süreçler fork ile devralır)


def yol(ad, uz="pkl"):
    """Yöne bağlı ara dosya (etiket/skor): on_dip.pkl, oos_on_tepe.pkl … Özellik dosyaları (on_x, on_m, on_ad) yönden bağımsız, ortak."""
    return f"{HD}/{ad}_{YON}.{uz}"


def yaz(D, ad):
    D = D.copy(); D.attrs["yon"] = YON; D.to_pickle(yol(ad))


def oku(ad):
    """Dosyadaki yön bu çalışmanın yönüyle aynı değilse dur (tepe skorları dip raporuna, ya da tersi, karışmasın)."""
    D = pd.read_pickle(yol(ad)); y = D.attrs.get("yon")
    if y != YON: raise SystemExit(f"{yol(ad)}: dosyanın yönü {y!r}, bu çalışma {YON!r} — önce bu yönde --etiket/--egit çalıştırın")
    return D


def s_oku():
    S = np.load(yol("on_s", "npz")); y = str(S["yon"]) if "yon" in S.files else None
    if y != YON: raise SystemExit(f"{yol('on_s', 'npz')}: dosyanın yönü {y!r}, bu çalışma {YON!r}")
    return S


def _satir(a):
    (ev, t), c = a; H6.yol(); from onceden import onceden_etiket, dongu
    E, _ = onceden_etiket(c, 0.20, 20); k = E.bilinme20.values; bil = np.array([c.index[int(i)].value if i == i else np.iinfo(np.int64).max for i in k])
    r = c.pct_change(); f = dongu(c, 0.20, "hd_"); f["hb_r500"] = c.pct_change(500); f["hb_oynaklik_yuzdelik"] = r.rolling(20).std().rolling(500).rank(pct=True)
    f["hb_zirvede_gun60"] = (c >= c.rolling(252).max() * 0.99).rolling(60).sum(); y = H7.yol_olcu(c.values)
    q = pd.DataFrame(dict(tarih=c.index, evren=ev, ticker=t, isabet=E[f"{YON}20"].values, kalan=E[f"{YON}_kalan"].values, bil_on=bil, getiri=y[:, 1], asagi=y[:, 3], vol60=(100 * np.log(c).diff().rolling(60).std()).values, sira=np.arange(len(c))))
    return q, f.astype("float32"), list(f.columns)


def etiket_hazirla():
    H6.yol(); import veri; from onceden import dongu, balon
    Q = pd.read_pickle(f"{HD}/q.pkl")[["tarih", "ticker", "evren", "g60"]]; kes = Q.tarih.max()
    P = [pd.read_pickle(f"data/{f}.pkl").xs("Close", axis=1, level=1) for f in ("hisse_ohlcv_1990", "hisse2_ohlcv")] + [pd.DataFrame({t: d.Close for t, d in veri._yf(H6.FON, "1990-01-01").items()})]
    is_ = [((e, t), s) for e, p in zip((1, 2, 9), P) for t in p.columns for s in [p[t].dropna()[lambda s: s.index <= kes]] if len(s) >= 300]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(_satir, is_, chunksize=8))
    A = pd.concat([x[0] for x in R], ignore_index=True); X2 = np.concatenate([x[1].values for x in R]); A["ix"] = np.arange(len(A)); n = len(Q)
    Q = Q.merge(A, on=["evren", "ticker", "tarih"], how="left", validate="one_to_one"); assert len(Q) == n and Q.ix.notna().all(), "panel satırı eşleşmedi"
    X2 = X2[Q.ix.astype(int).values]; X2 = np.where(np.isfinite(X2), X2, np.nan).clip(-1e6, 1e6).astype("float32"); k = Q.getiri.notna() & Q.g60.notna() & (Q.evren < 9)
    print("satır", n, "| getiri panelle en büyük fark (hisse)", float((Q.getiri - Q.g60)[k].abs().max()))
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna(); kesim = pd.read_csv("data/yahoo.csv", index_col=0, parse_dates=True).index[-1]; c = g.Close[g.index <= kesim]
    M = np.load(f"{HD}/m.npy"); mi = np.load(f"{HD}/mi.npy"); assert len(M) == len(c) and (c.index[mi] == Q.tarih).all(), "piyasa satırı hizasız"
    B = pd.concat([dongu(c, 0.10), balon(c)], axis=1); b = B.to_numpy("float64"); b = np.where(np.isfinite(b), b, np.nan).clip(-1e6, 1e6).astype("float32")
    import joblib; ad = json.load(open(f"{HD}/ad.json")); nx = ad[:np.load(f"{HD}/x.npy", mmap_mode="r").shape[1]]; AD = nx + R[0][2] + ad[len(nx):] + list(B.columns)
    _, Fk = joblib.load(os.path.join(PY, "dip_tepe", "model", f"on_hisse_{YON}20.joblib")); print("özellik", len(AD), "| canlı modelde olup burada olmayan:", [z for z in Fk if z not in AD], "| fazlası:", [z for z in AD if z not in Fk])
    np.save(f"{HD}/on_x.npy", np.hstack([np.load(f"{HD}/x.npy"), X2])); np.save(f"{HD}/on_m.npy", np.hstack([M, b])); json.dump(AD, open(f"{HD}/on_ad.json", "w"))
    Q["dd60"] = np.load(f"{HD}/x.npy", mmap_mode="r")[:, ad.index("dd60")]; yaz(Q.drop(columns=["g60", "ix"]), "on")


def _yil(yr):
    H6.yol(); from fit import model
    X = np.load(f"{HD}/on_x.npy", mmap_mode="r"); M = np.load(f"{HD}/on_m.npy", mmap_mode="r"); mi = np.load(f"{HD}/mi.npy", mmap_mode="r"); t0, t1 = T(f"{yr}-01-01"), T(f"{yr + 1}-01-01"); S = s_oku(); y, tarih = S["y"], S["tarih"]
    tr = np.flatnonzero((S["bil"] < t0.value) & ~np.isnan(y) & (S["evren"] < 9)); tr = tr[np.random.default_rng(yr).random(len(tr)) < 0.35]
    te = np.flatnonzero((tarih >= np.datetime64(t0)) & (tarih < np.datetime64(t1)) & (S["sira"] >= 799)); nx = X.shape[1]
    A = np.empty((len(tr), nx + M.shape[1]), "float32"); A[:, :nx] = X[tr]; A[:, nx:] = M[mi[tr]]; Fk = np.array([(~np.isnan(A[:, j])).mean() >= 0.02 for j in range(A.shape[1])])
    if not Fk.all(): A = A[:, Fk]
    m = model("gbm", 300).fit(A, y[tr].astype(int)); del A
    p = np.concatenate([m.predict_proba(np.hstack([X[i], M[mi[i]]])[:, Fk])[:, 1] for i in np.array_split(te, 4)]); print(yr, "eğitim", len(tr), "sınama", len(te), time.strftime("%H:%M:%S"), flush=True); return te, p


def egit():
    Q = oku("on"); np.savez(yol("on_s", "npz"), yon=np.array(YON), y=Q.isabet.values, bil=Q.bil_on.values.astype("int64"), evren=Q.evren.values, sira=Q.sira.values, tarih=Q.tarih.values); del Q
    with ProcessPoolExecutor(int(os.environ.get("ISCI", "4"))) as ex: R = list(ex.map(_yil, sorted(H6.YILLAR, reverse=True)))
    oos_yaz(oku("on"), R)


def oos_yaz(Q, R):
    """R: yıllar (sıra önemsiz) için (satır indeksi, skor). Dosya tarih artan sırada yazılır; yukle() gün kodunu bu sıradan verir (nedensel eşik)."""
    O = Q.iloc[np.concatenate([a for a, _ in R])].copy(); O["p"] = np.concatenate([b for _, b in R]); O = O.sort_values(["tarih", "ticker"]).reset_index(drop=True); yaz(O, "oos_on")


def yukle():
    O = oku("oos_on")
    if not O.tarih.is_monotonic_increasing: raise SystemExit(f"{yol('oos_on')}: tarihler artan sırada değil — nedensel eşik geleceği görür; --egit'i yeniden çalıştırın")
    O["gun"] = pd.factorize(O.tarih)[0]; h = O.evren < 9; H = O[h].copy(); H["esik"] = H6.nedensel_esik(H.gun.values, H.p.values); F = O[~h].copy(); F["esik"] = F.gun.map(H.groupby("gun").esik.first())
    for D in (H, F): D["s"] = D.p >= D.esik; D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2")
    return H.reset_index(drop=True), F.reset_index(drop=True)


def canli_esitlik(n=6):
    """Canlı kodun son satır skoru ile canlı modelin bu paneldeki son satır skoru (özellikler aynı mı)."""
    H6.yol(); import joblib; from onceden_tahmin import Onceden
    o = Onceden(); m, Fk = o.o[f"hisse_{YON}20"]; AD = json.load(open(f"{HD}/on_ad.json")); Q = oku("on"); X = np.load(f"{HD}/on_x.npy", mmap_mode="r"); M = np.load(f"{HD}/on_m.npy"); mi = np.load(f"{HD}/mi.npy"); pan = pd.read_pickle("data/hisse_ohlcv_1990.pkl")
    for t in ["AAPL", "XOM", "NVDA", "KO", "BA", "JPM"][:n]:
        i = np.flatnonzero((Q.ticker == t) & (Q.evren == 1))[-1:]
        if len(i) == 0: continue
        z = pd.DataFrame(np.hstack([X[i], M[mi[i]]]).astype(float), columns=AD)[Fk]; r = o.onceden_hisse(t, pan[t][pan[t].index <= Q.tarih[i[0]]]); print(f"   {t} {Q.tarih[i[0]].date()} panel {m.predict_proba(z)[0, 1]:.4f} | canlı kod {r['veri_tarihi']} {r[f'{YON}20']['skor']:.4f}")


def olc(ad, D, s, sat, TB, olcu=OLCU):
    # basit kıyas sayısı n VERİLEN s maskesinden sayılır (ilk gün vb.; 1 Oca denetim düzeltmesi — önce D.s idi)
    Y = D[olcu].to_numpy(float); s = np.asarray(s); E = H7.iki_yanli(D.gun.values, D.s.values, D.vol60.to_numpy(float), Y); n = pd.Series(s.astype(int)).groupby(D.gun.values).transform("sum").values; b = (D.groupby("gun").dd60.rank(method="first") <= n).values; a0 = D.tarih.values >= np.datetime64("2001-01-01")
    for j, k in enumerate(olcu):
        ev = D.groupby("gun")[k].transform("mean").values; f = np.isfinite(Y[:, j])
        # basit: kıyas yalnız sinyalin geçerli (ölçüsü dolu) olduğu günlerde; 'eşit kapsam' = günlük geçerli sinyal adedi = geçerli kıyas adedi (1 Oca denetim düzeltmesi)
        gv = D.gun.values; sv = pd.Series((s & f & a0).astype(int)).groupby(gv).transform("sum").values; cv = pd.Series((b & f & a0).astype(int)).groupby(gv).transform("sum").values
        if ad in KAPSAM_YAZ: print(f"kapsam {ad} {k}: sinyalli gün {len(np.unique(gv[s & a0]))}, geçerli sinyalli gün {len(np.unique(gv[s & f & a0]))}, "
                                   f"geçerli sinyal/kıyas adedi eşit olmayan gün {len(np.unique(gv[(sv > 0) & (sv != cv)]))}; geçerli sinyal {int((s & f & a0).sum())}, eşleşen kıyas {int((b & f & a0 & (sv > 0)).sum())}, "
                                   f"eski yöntemde kıyas {int((b & f & a0).sum())}")
        for kn, K in (("evren", ev), ("oynaklık eşi", E[:, j]), ("basit", None), ("basit eşit kapsam", None)):
            zk = (sv == cv) if kn == "basit eşit kapsam" else (cv > 0) if kn == "basit" else True   # basit: iki tarafın da geçerli olduğu günler
            z = s & f & a0 & zk & (np.isfinite(K) if K is not None else True); x = pd.DataFrame(dict(yy=D.yy.values[z], v=Y[z, j], k=K[z] if K is not None else np.nan)); g = x.groupby("yy").agg(n=("v", "size"), v=("v", "mean"), k=("k", "mean"))
            if K is None:
                kz = b & f & a0 & (sv > 0) & zk; g["k"] = pd.Series(Y[kz, j]).groupby(D.yy.values[kz]).mean().reindex(g.index); g["kn"] = pd.Series(kz[kz]).groupby(D.yy.values[kz]).size().reindex(g.index)
            else: g["kn"] = g.n
            g = g[(g.n >= MIN) & g.k.notna()]; g["fark"] = g.v - g.k
            for d, (t0, t1) in DONEM.items():
                q = g[(g.index >= t0[:4]) & (g.index < t1[:4])]; v = q.fark.values
                if len(v) < 2: continue
                c = [np.delete(v, i).mean() for i in range(len(v))]; lo, hi = H7.aralik(v); TB[ad, k, kn, d] = q
                sat.append(dict(durum=ad, olcu=k, kiyas=kn, donem=d, hisse_gun=int(q.n.sum()), kiyas_adet=int(q.kn.sum()), yariyil=len(v), sinyal=q.v.mean(), kiyas_ort=q.k.mean(), fark=v.mean(), alt95=lo, ust95=hi, arti_yy=int((v > 0).sum()), tek_min=min(c), tek_max=max(c), p=H6.isaret(v)))


def main():
    H, F = yukle(); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); me = json.load(open(os.path.join(PY, "dip_tepe", "model", "on_meta.json")))[f"hisse_{YON}20"]; y = np.quantile(H.p, np.linspace(0, 1, 101)); a = H.tarih >= "2001-01-01"
    print(f"skor {len(H)} satır, {H.tarih.min().date()}…{H.tarih.max().date()} | %95 eşik canlı {me['esik']:.3f}, yeniden {y[95]:.3f} | yüzdelik korelasyonu {np.corrcoef(y, me['yuzdelikler'])[0, 1]:.4f}")
    yy = H[H.s & a].groupby("yy").size(); print("sinyalli hisse-gün", int((H.s & a).sum()), f"(%{100 * H.s[a].mean():.1f}) | fon", int((F.s & (F.tarih >= '2001-01-01')).sum()), "| yarıyıl", len(yy), "≥30:", int((yy >= MIN).sum()), yy.to_dict())
    if "--denetim" in sys.argv: canli_esitlik(); return
    for D in (H, F): D["isabet"] = 100 * D.isabet; D["arti"] = np.where(D.getiri.notna(), 100. * (D.getiri > 0), np.nan)
    i = H.sort_values(["ticker", "evren", "gun"]); ig = i[i.s]; ilk = pd.Series(False, H.index); ilk[ig.index[(ig.ticker != ig.ticker.shift()) | (ig.gun.diff() > 60)]] = True
    z = H[H.s & a & (H.isabet == 100)].kalan; print("isabet edenlerde dibe kalan gün: çeyrekler", z.quantile([.25, .5, .75]).tolist(), "| hisse-gün isabeti", round(H.isabet[H.s & a].mean(), 1), "tüm günler", round(H.isabet[a].mean(), 1))
    sat, TB = [], {}; olc("ana", H, H.s, sat, TB)
    for e in (1, 2): D = H[H.evren == e].reset_index(drop=True); olc(f"evren{e}", D, D.s, sat, TB, OLCU[:2])
    olc("ilk gün", H, ilk, sat, TB, OLCU[:2]); olc("fonlar", F, F.s, sat, TB, OLCU[:2])
    R = pd.DataFrame(sat); R.to_csv(os.path.join(SON, "abd_hisseon20_ozet.csv"), index=False, float_format="%.5g"); print(R.round(4).to_string(index=False))
    al = lambda k, kn: R[(R.durum == "ana") & (R.olcu == k) & (R.kiyas == kn) & (R.donem == "2001-26")].iloc[0].p
    p = sorted([(al("isabet", "evren"), "H1 isabet>evren"), (al("isabet", "oynaklık eşi"), "H2 isabet>oynaklık eşi"), (al("getiri", "evren"), "H3 getiri>evren")]); m = 0
    for i, (x, ad) in enumerate(p): m = max(m, min(1, (3 - i) * x)); print("Holm", ad, round(m, 5))
    J = pd.concat({f"{k}_{kn}": TB["ana", k, kn, "2001-26"].fark for k in OLCU[:2] for kn in ("evren", "oynaklık eşi", "basit")}, axis=1); J.to_csv(os.path.join(SON, "abd_hisseon20_yariyil.csv"), float_format="%.2f"); print(J.round(1).to_string())


if __name__ == "__main__":
    etiket_hazirla() if "--etiket" in sys.argv else egit() if "--egit" in sys.argv else main()
