"""Gece 30 Ara 2026 — hipotez: hisse kartındaki 'Hisse dip sinyalinin geçmişte %30'u gerçek dip bölgesiydi' ve model kartındaki 'Hisselerde … ortalama getiri
yükseliyor ama artıda kalma oranı değişmiyor' cümleleri, birbirine bağlı hisse-günleri yerine ayrı dönemler sayılınca ve aynı günün bütün hisseleriyle kıyaslanınca da doğru mu?

  python algoritma/abd_hissedip60.py --veri      (indirme + özellik paneli → /tmp/hd, ~2 dk)
  python algoritma/abd_hissedip60.py --egit      (2001-2026 yıllık ileri yürüyüş → /tmp/hd/oos.pkl, ~10 dk)
  python algoritma/abd_hissedip60.py --denetim   (yalnız sinyal sayıları ve canlı modelle skor dağılımı; isabet ve GETİRİ yazmaz)
  python algoritma/abd_hissedip60.py             (tam çalışma)
  python algoritma/abd_hissedip60.py --ek        (SONUÇTAN SONRA eklenen tanılar; ölçüt değil: basit kıyasa fark, beta payı, yıl birimi, fonlarda basit kıyas)

ÖN KAYIT (isabet ve getiri hesaplanmadan yazıldı)
- Model: canlı hisse dip modelinin aynısı (piyasa_yonu/dip_tepe: özellikler tahmin._hisse_X, etiket zigzag %20 / ±10 gün / %6, gbm, leaf 300, negatiflerin %30'u), 365 hisse, 1990+.
  Canlı modelin örnek-dışı skor dosyası depoda yok; her yıl yalnız o yıldan önce kesinleşmiş etiketlerle yeniden eğitilir. Makro veri depodaki önbellektir (FRED kapalı).
- Sinyal = skor, o günden ÖNCEKİ bütün örnek-dışı skorların %95 yüzdeliğini aşıyor (nedensel). İlk skor yılı 2000 yalnız eşik için; sayım 2001'den başlar. Canlıdaki sabit eşik (0,95, tüm dönem) bilgi olarak verilir.
- Önceden bilinen (kör değil): ekrandaki %30, 'ortalama getiri yükseliyor' ve 20 Ara kademe sınamasında hisse sinyalinin portföye katkı vermediği. Dönem bazlı sayı, aynı gün farkı, yarılar ve p bilinmiyordu.
- Ölçü: İSABET = gün 'dip' etiketli mi (etiketi kesinleşmeyen günler düşer). GETİRİ = t+1 kapanışından t+61 kapanışına (60 işlem günü).
- BİRİM = takvim yarıyılı (2001-26'da en çok 52). Yarıyılın değeri = içindeki sinyalli hisse-günlerinin ortalaması; en az 30 sinyalli hisse-günü olan yarıyıllar EŞİT ağırlıklı.
  Aynı gün farkı = sinyalli hisse-gün değeri − o günün bütün hisselerinin ortalaması. p = yarıyıl farklarının işaretini çevirme (20.000), tek yanlı; iki p (isabet, getiri) Holm ile düzeltilir.
- '%30 doğru' için: hisse-gün isabeti 2001-26'da ve iki yarıda (2001-13 / 2014-26) %25-35 arasında VE yarıyıl ortalaması en az %25.
- 'Model hisse seçiyor' (isabet) için: aynı gün farkı 2001-26'da ve iki yarıda artı, Holm p < 0,05, tek yarıyıl çıkınca işaret dönmüyor.
- 'Getiri bilgisi var' için: aynı gün getiri farkı 2001-26'da ve iki yarıda artı, Holm p < 0,05, iki alt evrende artı, FONLARDA (26 sektör / ülke fonu; model hisselerle eğitilir, eşik aynı, parametre değişmez)
  artı, tek yarıyıl çıkınca işaret dönmüyor.
- Yanlılık: evren bugün yaşayan şirketler; düşüp batanlar yok. Bu, dip sinyalinin isabetini ve getirisini YUKARI iter. Geçmezse sonuç güçlü, geçerse kanıt zayıf sayılır.
- Bilgi (ölçüt değil): basit kıyas (her gün, sinyal sayısı kadar, 60 günlük zirveden en çok düşen hisse), artıda olma oranı, 60 gündeki en kötü getiri (girişe göre;
  30 Ara düzeltme: eski ad mdd60 zirveden düşüş değildi → en_kotu60; zirveden düşüş zdd60 ayrıca), 20 / 120 gün, sabit eşik, her hissenin sinyal kümesinin ilk günü.
- Karar: motora kural bağlanmaz (ekran cümlesi sınaması). Geçmezse metin düzeltmesi önerilir; ekranı bu kol değiştirmez. Motor dosyası değiştirilmez."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
if __name__ == "__main__" and "--egit" in sys.argv: os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); SON = os.path.join(BURA, "sonuclar"); HD = "/tmp/hd"; T = pd.Timestamp
sys.path[:0] = [BURA, ENG]
import abd_dt_yeniden as DT
PY = DT.PY; YILLAR = range(2000, 2027); MIN = 30
FON = "XLK XLF XLE XLV XLI XLY XLP XLU XLB EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW".split()
DONEM = {"2001-26": ("2001-01-01", "2100-01-01"), "2001-13": ("2001-01-01", "2014-01-01"), "2014-26": ("2014-01-01", "2100-01-01")}


def yol():
    os.chdir(PY); sys.path[:0] = [PY, os.path.join(PY, "dip_tepe"), os.path.join(PY, "hisse")]


def _satir(a):
    """Bir sembolün özellik, etiket ve sonuç satırları (özellikler tahmin.DipTepe._hisse_X ile aynı)."""
    t, ev, df, sp = a; yol(); import ozellik as OZ; from etiket import etiketle
    df = df.dropna(subset=["Close"]); df = df[df.index <= sp.index[-1]]
    if len(df) < 300: return None
    c = df.Close; s = sp.reindex(c.index).ffill(); r = c.pct_change(); sr = s.pct_change(); f = OZ.teknik(df)
    for n in (20, 60, 250): f[f"rel{n}"] = c.pct_change(n) - s.pct_change(n)
    f["beta120"] = r.rolling(120).cov(sr) / sr.rolling(120).var(); f["dd_tum"] = c / c.cummax() - 1
    L = etiketle(c, 0.20, 10, 0.06); bil = np.array([c.index[int(k)].value if k == k else np.iinfo(np.int64).max for k in L.bilinme])
    q = pd.DataFrame(dict(tarih=c.index, ticker=t, evren=ev, dip=L.dip.values, bil=bil))
    for h in (20, 60, 120): q[f"g{h}"] = (100 * (c.shift(-(h + 1)) / c.shift(-1) - 1)).values
    q["mdd60"] = (100 * (c[::-1].rolling(60).min()[::-1].shift(-2) / c.shift(-1) - 1)).values      # ADI ESKİ: girişe (t+1) göre en kötü getiri, t+2…t+61; zirveden düşüş DEĞİL
    cv = c.to_numpy(); zd = np.full(len(cv), np.nan)                                                       # zirveden en derin düşüş: t+1…t+61 yolunda, giriş dahil koşan zirveye göre
    for i in range(len(cv) - 61):
        w = cv[i + 1:i + 62]; zd[i] = 100 * (w / np.maximum.accumulate(w) - 1).min()
    q["zdd60"] = zd
    return q, f.astype("float32"), list(f.columns)


def veri_hazirla():
    os.makedirs(HD, exist_ok=True); DT.veri(); yol(); import ozellik as OZ, veri
    kesim = pd.read_csv("data/yahoo.csv", index_col=0, parse_dates=True).index[-1]
    g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna(); g = g[g.index <= kesim]
    H = [pd.read_pickle(f"data/{f}.pkl") for f in ("hisse_ohlcv_1990", "hisse2_ohlcv")]
    M = OZ.piyasa_ozellik(g, OZ.genislik(pd.concat([h.xs("Close", axis=1, level=1) for h in H], axis=1).reindex(g.index)))
    F = veri._yf(FON, "1990-01-01"); is_ = [(t, i + 1, h[t], g.Close) for i, h in enumerate(H) for t in h.columns.get_level_values(0).unique()] + [(t, 9, F[t], g.Close) for t in F]
    with ProcessPoolExecutor(4) as ex: R = [x for x in ex.map(_satir, is_, chunksize=8) if x]
    Q = pd.concat([x[0] for x in R], ignore_index=True); X = np.concatenate([x[1].values for x in R]); ad = R[0][2] + list(M.columns)
    mi = M.index.get_indexer(Q.tarih); assert (mi >= 0).mean() > .99, "endeks takvimi uyuşmuyor"
    m = mi >= 0; Q, X, mi = Q[m].reset_index(drop=True), X[m], mi[m]
    X = np.where(np.isfinite(X), X, np.nan).clip(-1e6, 1e6); MM = M.values.astype("float64"); MM = np.where(np.isfinite(MM), MM, np.nan).clip(-1e6, 1e6).astype("float32")
    Q.to_pickle(f"{HD}/q.pkl"); np.save(f"{HD}/x.npy", X.astype("float32")); np.save(f"{HD}/m.npy", MM); np.save(f"{HD}/mi.npy", mi); json.dump(ad, open(f"{HD}/ad.json", "w"))
    import joblib; _, Fk = joblib.load(os.path.join(PY, "dip_tepe", "model", "hisse_dip.joblib"))
    print("panel", X.shape, "piyasa özelliği", MM.shape[1], "son gün", Q.tarih.max().date(), "hisse", Q[Q.evren < 9].ticker.nunique(), "fon", Q[Q.evren == 9].ticker.nunique(), "| canlı modelde olup burada olmayan özellik:", [k for k in Fk if k not in ad])


def _yil(yr):
    yol(); from fit import model
    Q = pd.read_pickle(f"{HD}/q.pkl"); X = np.load(f"{HD}/x.npy", mmap_mode="r"); M = np.load(f"{HD}/m.npy"); mi = np.load(f"{HD}/mi.npy")
    t0, t1 = T(f"{yr}-01-01"), T(f"{yr + 1}-01-01"); y = Q.dip.values
    tr = np.flatnonzero((Q.bil.values < t0.value) & ~np.isnan(y) & (Q.evren.values < 9)); r = np.random.default_rng(yr); tr = tr[(y[tr] == 1) | (r.random(len(tr)) < 0.3)]
    te = np.flatnonzero((Q.tarih.values >= np.datetime64(t0)) & (Q.tarih.values < np.datetime64(t1)))
    A = np.hstack([X[tr], M[mi[tr]]]); Fk = (~np.isnan(A)).sum(axis=0) >= 250; m = model("gbm", 300).fit(A[:, Fk], y[tr].astype(int)); del A
    p = m.predict_proba(np.hstack([X[te], M[mi[te]]])[:, Fk])[:, 1]; print(yr, "eğitim", len(tr), "sınama", len(te), time.strftime("%H:%M:%S"), flush=True); return te, p


def egit():
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(_yil, sorted(YILLAR, reverse=True)))
    Q = pd.read_pickle(f"{HD}/q.pkl"); ix = np.concatenate([a for a, _ in R]); O = Q.iloc[ix].copy(); O["p"] = np.concatenate([b for _, b in R])
    X = np.load(f"{HD}/x.npy", mmap_mode="r"); O["dd60"] = X[ix, json.load(open(f"{HD}/ad.json")).index("dd60")]; O.sort_values(["tarih", "ticker"]).reset_index(drop=True).to_pickle(f"{HD}/oos.pkl")


def nedensel_esik(gun, p, q=0.95):
    """Her günün eşiği: yalnız önceki günlerin skorlarının q yüzdeliği (1e-4 aralıklı sayım tablosu)."""
    b = np.clip((p * 10000).astype(int), 0, 9999); say = np.zeros(10000); es = np.full(gun.max() + 1, np.nan); s = np.r_[0, np.flatnonzero(np.diff(gun)) + 1, len(gun)]
    for i in range(len(s) - 1):
        n = say.sum()
        if n >= 500: es[gun[s[i]]] = np.searchsorted(np.cumsum(say), q * n) / 10000 + 1e-4
        say += np.bincount(b[s[i]:s[i + 1]], minlength=10000)
    return es[gun]


def yukle():
    O = pd.read_pickle(f"{HD}/oos.pkl"); O["gun"] = pd.factorize(O.tarih)[0]; h = O.evren < 9; H = O[h].copy(); H["esik"] = nedensel_esik(H.gun.values, H.p.values)
    F = O[~h].copy(); F["esik"] = F.gun.map(H.groupby("gun").esik.first())
    for D in (H, F): D["s"] = D.p >= D.esik; D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2")
    return H, F


def yariyil(D, s, kol, a, b):
    """Yarıyıl tablosu: sinyalli hisse-gün ortalaması, o günün evren ortalaması, fark. Sonucu bilinmeyen satırlar iki tarafta da düşer."""
    m = (D.tarih >= T(a)) & (D.tarih < T(b)) & D[kol].notna(); d = D.loc[m, ["gun", "yy", kol]]; e = d.groupby("gun")[kol].transform("mean"); z = s[m]
    x = pd.DataFrame(dict(yy=d.yy[z], v=d[kol][z], e=e[z])); g = x.groupby("yy").agg(n=("v", "size"), v=("v", "mean"), e=("e", "mean")); g["fark"] = g.v - g.e; return g[g.n >= MIN], x, d[kol].mean()


def isaret(v, n=20000):
    v = np.asarray(v, dtype=float)
    if v.size == 0 or not np.isfinite(v).all(): raise ValueError("isaret: boş ya da sonlu olmayan değer (NaN yarıyıl önce dışlanmalı)")
    z = (np.random.default_rng(20261230).choice([-1, 1], (n, len(v))) * v).mean(axis=1); return (1 + (z >= v.mean() - 1e-12).sum()) / (n + 1)


def sina(g, ters=False, bas=2):
    """Ortalama ve işaret çevirme p'si AYNI sonlu yarıyıllarla; dışlanan (NaN) sayılır, 2'den az kalırsa p verilmez."""
    g = pd.Series(g, dtype=float); s = g[np.isfinite(g)]; dis = len(g) - len(s)
    if len(s) < 2: return f"{len(s)} birim, p yok (dışlanan {dis})"
    t = f"; ters {isaret(-s.values):.3f}" if ters else ""
    return f"{s.mean():+.{bas}f} (p {isaret(s.values):.{4 if bas == 1 else 3}f}{t}; n {len(s)}, dışlanan {dis})"


def yfark(S, B, v, w=None):
    """Yarıyıl farkı: sinyal ortalaması − kıyas ortalaması, indeksler birleşimde HİZALI. Yalnız kıyasta olan (sinyali hiç kalmamış) yarıyıllar sayılır
    ve düşer; kalanlar nS ≥ MIN ile süzülür. Kıyası olmayan yarıyıl NaN kalır, sina() onu dışlar. Dönüş: (seri, yalnız kıyasta olan yarıyıl sayısı)."""
    nS = S.groupby("yy").size(); a = S.groupby("yy")[v].mean()
    kb = B.groupby("yy")[w if w else v].mean() if w else None
    ix = nS.index.union(kb.index) if w else nS.index; n = nS.reindex(ix, fill_value=0)
    g = a.reindex(ix) - (kb.reindex(ix) if w else 0)
    return g[n >= MIN], int((n == 0).sum())


def ozet(ad, D, s, kol, d):
    g, x, tb = yariyil(D, s, kol, *DONEM[d]); r = lambda v: round(float(v), 2)
    if len(g) < 2: return dict(durum=ad, olcu=kol, donem=d, yariyil=len(g)), g
    v = g.fark.values; c = [np.delete(v, i).mean() for i in range(len(v))]
    return dict(durum=ad, olcu=kol, donem=d, hisse_gun=len(x), gun_ort=r(x.v.mean()), gun_fark=r((x.v - x.e).mean()), taban=r(tb), yariyil=len(g), yy_ort=r(g.v.mean()), yy_ayni_gun=r(g.e.mean()), yy_fark=r(v.mean()),
                yy_medyan_fark=r(np.median(v)), arti_yariyil=int((v > 0).sum()), tek_cikinca=f"{min(c):+.2f}…{max(c):+.2f}", p=round(isaret(v), 5)), g


def main():
    H, F = yukle(); pd.set_option("display.width", 280); pd.set_option("display.max_columns", 30)
    me = json.load(open(os.path.join(PY, "dip_tepe", "model", "meta.json")))["hisse_dip"]; y = np.quantile(H.p[H.tarih < "2026-12-12"], np.linspace(0, 1, 101)); a = H.tarih >= "2001-01-01"
    print(f"skor {len(H)} satır, {H.tarih.min().date()}…{H.tarih.max().date()} | %95 eşik canlı {me['esik']:.3f}, yeniden {y[95]:.3f} | yüzdelik korelasyonu {np.corrcoef(y, me['yuzdelikler'])[0, 1]:.4f}")
    print("sinyalli hisse-gün", int((H.s & a).sum()), f"(%{100 * H.s[a].mean():.1f}) | fon", int((F.s & (F.tarih >= '2001-01-01')).sum())); yy = H[H.s & a].groupby("yy").size(); print("yarıyıl", len(yy), "≥30:", int((yy >= MIN).sum()), yy.to_dict())
    if "--denetim" in sys.argv: return
    for D in (H, F):
        D["dip"] = 100 * D.dip
        for h in (20, 60, 120): D[f"a{h}"] = np.where(D[f"g{h}"].notna(), 100. * (D[f"g{h}"] > 0), np.nan)
    n = H.groupby("gun").s.transform("sum"); basit = H.groupby("gun").dd60.rank(method="first") <= n; sabit = H.p >= y[95]
    i = H.sort_values(["ticker", "gun"]); ig = i[i.s]; ilk = pd.Series(False, H.index); ilk[ig.index[(ig.ticker != ig.ticker.shift()) | (ig.gun.diff() > 60)]] = True
    sat = []; TB = {}
    def ek(ad, D, s, kol, dn=DONEM):
        for d in dn: o, g = ozet(ad, D, s, kol, d); sat.append(o); TB[ad, kol, d] = g
    H["en_kotu60"] = H.mdd60; H["zdd60"] = H.zdd60      # mdd60 = girişe göre en kötü getiri (eski ad); zdd60 = zirveden düşüş
    for k in ("dip", "g60", "a60", "en_kotu60", "zdd60"): ek("ana", H, H.s, k)
    for k in ("dip", "g60"):
        for e in (1, 2): D = H[H.evren == e]; ek(f"evren{e}", D, D.s, k)
        ek("fonlar", F, F.s, k)
    for ad, s in (("basit kıyas", basit), ("sabit eşik", sabit), ("ilk gün", ilk)):
        for k in ("dip", "g60", "a60"): ek(ad, H, s, k)
    for k in ("g20", "g120"): ek("ana", H, H.s, k, ["2001-26"])
    R = pd.DataFrame(sat); R.to_csv(os.path.join(SON, "abd_hissedip60_ozet.csv"), index=False); print(R.to_string(index=False))
    al = lambda k: R[(R.durum == "ana") & (R.olcu == k) & (R.donem == "2001-26")].iloc[0].p
    p = sorted([(al("dip"), "isabet"), (al("g60"), "getiri")]); h1 = min(1, 2 * p[0][0]); print("Holm:", p[0][1], round(h1, 5), "|", p[1][1], round(max(h1, p[1][0]), 5))
    J = TB["ana", "dip", "2001-26"].add_prefix("dip_").join(TB["ana", "g60", "2001-26"].add_prefix("g60_"), how="outer"); J.to_csv(os.path.join(SON, "abd_hissedip60_yariyil.csv"), float_format="%.2f"); print(J.round(2).to_string())


def ekler():
    """Sonuçtan sonra eklenen tanılar; ön kayıt ölçütü değildir."""
    H, F = yukle(); Q = pd.read_pickle(f"{HD}/q.pkl")[["tarih", "ticker"]]; Q["beta"] = np.load(f"{HD}/x.npy", mmap_mode="r")[:, json.load(open(f"{HD}/ad.json")).index("beta120")]
    for ad, D in (("hisse", H), ("fon", F)):
        D = D.merge(Q, on=["tarih", "ticker"], how="left", validate="one_to_one")
        # basit kıyas sonuç bilinmeden kurulur (main ile aynı): sinyal sayısı ve sıra BÜTÜN satırlardan; sonucu eksik olanlar sonra düşer.
        n0 = D.groupby("gun").s.transform("sum"); D["b"] = D.groupby("gun").dd60.rank(method="first") <= n0
        E = D[D.g60.notna()]; ne = E.groupby("gun").s.transform("sum"); b_eski = E.groupby("gun").dd60.rank(method="first") <= ne    # eski (ileriye bakan) kurgu, yalnız kıyas için
        a1 = D.tarih >= "2001-01-01"; eks = D.g60.isna() & a1
        print(f"\n{ad}: g60 eksik satır {int(eks.sum())} (sinyalli {int((eks & D.s).sum())}, basit kıyas {int((eks & D.b).sum())}); "
              f"basit kıyas seçimi eski kurguyla farklı olan sonucu bilinen satır {int((E.b != b_eski)[E.tarih >= '2001-01-01'].sum())}")
        D = E.copy(); D["b_eski"] = b_eski; D["dip"] = 100 * D.dip; ev = D.groupby("gun").g60.transform("mean")
        bo = D.beta / D.groupby("gun").beta.transform("mean"); D["bg"] = D.g60 - bo * ev    # beta payı: evren getirisi × göreli beta
        for d, (a, b) in DONEM.items():
            Z = D[(D.tarih >= T(a)) & (D.tarih < T(b))]; S = Z[Z.s]
            (k1, y1), (k0, y0) = yfark(S, Z[Z.b], "g60", "g60"), yfark(S, Z[Z.b_eski], "g60", "g60")
            print(f"   {d}: sinyal − basit kıyas getiri düzeltilmiş {sina(k1, True)}, yalnız kıyasta olan yarıyıl {y1} | eski {sina(k0, True)}, yalnız kıyasta {y0}")
        print(f"\n{ad}: göreli beta sinyal {bo[D.s & (D.tarih >= '2001-01-01')].mean():.2f}, basit kıyas {bo[D.b & (D.tarih >= '2001-01-01')].mean():.2f} | sinyal ile basit kıyas örtüşmesi %{100 * (D.s & D.b).sum() / D.s.sum():.0f}")
        for d, (a, b) in DONEM.items():
            Z = D[(D.tarih >= T(a)) & (D.tarih < T(b))]; S, B = Z[Z.s], Z[Z.b]
            YOK = {}
            def yy(v, w=None): g, yk = yfark(S, B, v, w); YOK[v] = yk; return g
            k, m, i = yy("g60", "g60"), yy("bg"), yy("dip", "dip"); x = (S.g60 - ev[S.index]).groupby(S.tarih.dt.year).agg(["size", "mean"]); x = x[x["size"] >= MIN]["mean"]; bk = (B.g60 - ev[B.index]).groupby(B.yy).mean().reindex(k.index)
            print(f"{d}: yarıyıl {len(k)} | sinyal − basit kıyas getiri {sina(k, True)}, isabet {sina(i, bas=1)} | beta payı düşülmüş fark {sina(m)} | "
                  f"takvim yılı birimi {len(x)} yıl {sina(x)} | basit kıyasın evren farkı {sina(bk)} | yalnız kıyasta olan yarıyıl g60 {YOK['g60']}, dip {YOK['dip']}")


if __name__ == "__main__":
    ekler() if "--ek" in sys.argv else veri_hazirla() if "--veri" in sys.argv else egit() if "--egit" in sys.argv else main()
