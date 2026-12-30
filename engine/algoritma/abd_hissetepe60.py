"""Gece 31 Ara 2026 — hipotez: hisse kartındaki 'tepe uyarısı satış sinyali değil, büyük hareket riskidir' cümlesi, ayrı dönemler sayılınca doğru mu;
ve uyarı, hissenin zaten bilinen oynaklığının ötesinde bir şey söylüyor mu?

  python algoritma/abd_hissedip60.py --veri      (özellik paneli → /tmp/hd, ~2 dk; önce bu)
  python algoritma/abd_hissetepe60.py --etiket   (tepe etiketi + 60 günlük yol ölçüleri → /tmp/hd/tepe.pkl, <1 dk)
  python algoritma/abd_hissetepe60.py --egit     (2000-2026 yıllık ileri yürüyüş → /tmp/hd/oos_tepe.pkl, ~7 dk; arka planda)
  python algoritma/abd_hissetepe60.py --denetim  (yalnız sinyal sayısı ve canlı modelle skor dağılımı; SONUÇ yazmaz)
  python algoritma/abd_hissetepe60.py            (tam çalışma)
  python algoritma/abd_hissetepe60.py --ek       (SONUÇTAN SONRA eklenen tanı, ölçüt değil: eşlerin oynaklığı sinyalliden %5 düşük kaldığı için iki yanlı eşleme)

ÖN KAYIT (hiçbir isabet, getiri ya da hareket sonucu hesaplanmadan yazıldı)
- Model: canlı hisse_tepe modelinin aynısı (özellikler, zigzag %20 / ±10 gün / %6 tepe etiketi, gbm, leaf 300, negatiflerin %30'u; 365 hisse, 1990+). Canlı modelin örnek-dışı skoru
  depoda yok; her yıl yalnız o yıldan önce kesinleşmiş etiketlerle yeniden eğitilir. Makro veri depodaki önbellektir (son gün 11 Ara 2026; FRED kapalı).
- Sinyal = skor, o günden ÖNCEKİ bütün örnek-dışı skorların %95 yüzdeliğini aşıyor (abd_hissedip60.nedensel_esik). Sayım 2001'den başlar.
- Önceden bilinen (kör değil): kartta yazan 'uyarıda %20 azaltmak getiriyi artırmadı' ve dip sinyalinin 30 Ara sonuçları. Bu sınamanın sayıları bilinmiyordu.
- Giriş t+1 kapanışı, pencere t+1…t+61 kapanışları (60 işlem günü). HAREKET = 100·ln(penceredeki en yüksek kapanış / en düşük kapanış) (yönsüz). GETİRİ = t+61 / t+1.
  YUKARI = girişe göre en iyi getiri, AŞAĞI = girişe göre en kötü getiri.
- BİRİM = takvim yarıyılı; değeri içindeki sinyalli hisse-günlerinin ortalama farkı, en az 30 hisse-gün, EŞİT ağırlık. p = yarıyıl farklarının işaretini çevirme (20.000), tek yanlı.
- Kıyas 1 (evren): aynı günün bütün hisseleri. Kıyas 2 (oynaklık eşi): aynı gün sinyal vermeyen, son 60 günlük oynaklığı (vol60) en yakın 5 hissenin ortalaması. Eşler sonuç bilinmeden seçilir.
- Üç p Holm ile düzeltilir: H1 hareket − evren > 0; H2 hareket − oynaklık eşi > 0; H3 getiri − evren < 0.
- 'Büyük hareket riskidir' DOĞRU: H1 2001-26'da ve iki yarıda (2001-13 / 2014-26) artı, Holm p < 0,05, tek yarıyıl çıkınca işaret dönmüyor, iki alt evrende artı; AYRICA iki yönlü: YUKARI ve AŞAĞI
  hareketin ikisi de iki yarıda evrenden büyük. Yalnız bir yön büyükse 'iki yönlü değil' yazılır.
- 'Oynaklığın ötesinde bilgi var': aynı koşullar H2 için.
- 'Satış sinyali değildir' YANLIŞ sayılır: getiri farkı 2001-26'da ve iki yarıda eksi, Holm p < 0,05 (H3). Tutmazsa cümle ÇÜRÜTÜLMEDİ denir (kanıtlandı değil); %95 aralık (yarıyıl bootstrap) verilir.
- Yanlılık: evren bugün yaşayan şirketler; düşüp batanlar yok → tepe uyarısından sonraki düşüşler olduğundan AZ görünür, getiri farkı yukarı kayar. H3'ün tutmaması bu yüzden zayıf kanıttır.
- Bilgi (ölçüt değil): tepe etiketi isabeti, artıda olma, oynaklık eşine göre getiri / yukarı / aşağı, göreli oynaklık, kümenin ilk günü, 26 fon.
- Karar: motora kural bağlanmaz (ekran cümlesi sınaması). Geçmezse metin düzeltmesi önerilir; ekranı bu kol değiştirmez."""
import json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
if __name__ == "__main__" and "--egit" in sys.argv: os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
import abd_hissedip60 as H6
HD, PY, SON, T, DONEM, MIN = H6.HD, H6.PY, H6.SON, H6.T, H6.DONEM, H6.MIN
UFUK, ES = 60, 5


def yol_olcu(c):
    """t günü için giriş t+1, pencere t+1…t+61 kapanışları. Pencere tamamlanmadıysa NaN."""
    c = np.asarray(c, float); n = len(c); o = np.full((n, 4), np.nan); m = n - UFUK - 1
    if m > 0:
        w = np.lib.stride_tricks.sliding_window_view(c[1:], UFUK + 1); g, hi, lo = w[:, 0], w.max(1), w.min(1)
        o[:m] = np.c_[100 * np.log(hi / lo), 100 * (w[:, -1] / g - 1), 100 * (hi / g - 1), 100 * (lo / g - 1)]
    return o


def _etiket(a):
    t, c = a; H6.yol(); from etiket import etiketle
    L = etiketle(c, 0.20, 10, 0.06); v = 100 * np.log(c).diff().rolling(60).std()      # vol60: son 60 günün günlük oynaklığı (%), yalnız geçmiş
    return pd.DataFrame(np.c_[L.tepe.values, yol_olcu(c.values), v.values], columns=["tepe", "hareket", "getiri", "yukari", "asagi", "vol60"]).assign(tarih=c.index, evren=t[0], ticker=t[1])


def etiket_hazirla():
    H6.yol(); import veri
    kes = pd.read_csv("data/yahoo.csv", index_col=0, parse_dates=True).index[-1]; g = pd.read_pickle("data/endeks_ohlcv.pkl")["^GSPC"].dropna().index; kes = g[g <= kes][-1]
    P = [pd.read_pickle(f"data/{f}.pkl").xs("Close", axis=1, level=1) for f in ("hisse_ohlcv_1990", "hisse2_ohlcv")] + [pd.DataFrame({t: d.Close for t, d in veri._yf(H6.FON, "1990-01-01").items()})]
    # hisse_ohlcv içindeki sembol iki dosyada da varsa panel iki kez içerir; anahtar (evren, ticker, tarih)
    is_ = [((e, t), p[t].dropna()[lambda s: s.index <= kes]) for e, p in zip((1, 2, 9), P) for t in p.columns]
    with ProcessPoolExecutor(4) as ex: R = pd.concat(ex.map(_etiket, [x for x in is_ if len(x[1]) >= 300], chunksize=8), ignore_index=True)
    Q = pd.read_pickle(f"{HD}/q.pkl"); n = len(Q); Q = Q.merge(R, on=["evren", "ticker", "tarih"], how="left", validate="one_to_one"); assert len(Q) == n
    b = Q.evren < 9; k = Q.getiri.notna() & Q.g60.notna()
    print("satır", n, "| etiketi bilinen farkı", int((Q.tepe.isna() != Q.dip.isna())[b].sum()), "| getiri panelle en büyük fark (hisse)", float((Q.getiri - Q.g60)[k & b].abs().max()), "| fon", float((Q.getiri - Q.g60)[k & ~b].abs().max()))
    Q.drop(columns=["mdd60", "zdd60", "g20", "g120"]).to_pickle(f"{HD}/tepe.pkl")


def _yil(yr):
    H6.yol(); from fit import model
    Q = pd.read_pickle(f"{HD}/tepe.pkl"); X = np.load(f"{HD}/x.npy", mmap_mode="r"); M = np.load(f"{HD}/m.npy"); mi = np.load(f"{HD}/mi.npy")
    t0, t1 = T(f"{yr}-01-01"), T(f"{yr + 1}-01-01"); y = Q.tepe.values
    tr = np.flatnonzero((Q.bil.values < t0.value) & ~np.isnan(y) & (Q.evren.values < 9)); r = np.random.default_rng(yr); tr = tr[(y[tr] == 1) | (r.random(len(tr)) < 0.3)]
    te = np.flatnonzero((Q.tarih.values >= np.datetime64(t0)) & (Q.tarih.values < np.datetime64(t1))); del Q
    A = np.hstack([X[tr], M[mi[tr]]]); Fk = (~np.isnan(A)).sum(axis=0) >= 250; m = model("gbm", 300).fit(A[:, Fk], y[tr].astype(int)); del A
    p = m.predict_proba(np.hstack([X[te], M[mi[te]]])[:, Fk])[:, 1]; print(yr, "eğitim", len(tr), "sınama", len(te), time.strftime("%H:%M:%S"), flush=True); return te, p


def egit():
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(_yil, sorted(H6.YILLAR, reverse=True)))
    Q = pd.read_pickle(f"{HD}/tepe.pkl"); ix = np.concatenate([a for a, _ in R]); O = Q.iloc[ix].copy(); O["p"] = np.concatenate([b for _, b in R])
    O.sort_values(["tarih", "ticker"]).reset_index(drop=True).to_pickle(f"{HD}/oos_tepe.pkl")


def es_ortalama(gun, s, vol, Y, k=ES):
    """Sinyalli her satır için aynı gün sinyalsiz, vol'ü en yakın k satırın Y ortalaması (n×m). Eş seçimi yalnız vol ile; sonucu eksik eş ortalamayı NaN yapar. gun sıralı olmalı."""
    E = np.full(Y.shape, np.nan); vf = np.full(len(vol), np.nan); b = np.r_[0, np.flatnonzero(np.diff(gun)) + 1, len(gun)]
    for i in range(len(b) - 1):
        r = np.arange(b[i], b[i + 1]); ok = np.isfinite(vol[r]); S = r[s[r] & ok]; C = r[~s[r] & ok]
        if len(S) == 0 or len(C) < k: continue
        C = C[np.argsort(vol[C], kind="stable")]; j = np.argsort(np.abs(vol[C][None] - vol[S][:, None]), axis=1, kind="stable")[:, :k]; E[S] = Y[C[j]].mean(axis=1); vf[S] = vol[C[j]].mean(axis=1)
    return E, vf


def yukle():
    O = pd.read_pickle(f"{HD}/oos_tepe.pkl"); O["gun"] = pd.factorize(O.tarih)[0]; h = O.evren < 9; H = O[h].copy(); H["esik"] = H6.nedensel_esik(H.gun.values, H.p.values)
    F = O[~h].copy(); F["esik"] = F.gun.map(H.groupby("gun").esik.first())
    for D in (H, F): D["s"] = D.p >= D.esik; D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2")
    return H.reset_index(drop=True), F.reset_index(drop=True)


def aralik(v, n=20000):
    v = np.asarray(v); r = np.random.default_rng(20261231); return np.percentile(v[r.integers(0, len(v), (n, len(v)))].mean(axis=1), [2.5, 97.5])


OLCU = ["hareket", "getiri", "yukari", "asagi", "tepe", "arti", "vol60"]


def olc(ad, D, s, sat, TB, olcu=OLCU):
    Y = D[olcu].to_numpy(float); s = np.asarray(s); E, _ = es_ortalama(D.gun.values, D.s.values, D.vol60.to_numpy(float), Y)
    for j, k in enumerate(olcu):
        ev = D.groupby("gun")[k].transform("mean").values
        for kn, K in (("evren", ev), ("oynaklık eşi", E[:, j])):
            z = s & np.isfinite(Y[:, j]) & np.isfinite(K) & (D.tarih.values >= np.datetime64("2001-01-01")); x = pd.DataFrame(dict(yy=D.yy.values[z], v=Y[z, j], k=K[z])); g = x.groupby("yy").agg(n=("v", "size"), v=("v", "mean"), k=("k", "mean")); g = g[g.n >= MIN]; g["fark"] = g.v - g.k
            for d, (a, b) in DONEM.items():
                q = g[(g.index >= a[:4]) & (g.index < b[:4])]; v = q.fark.values
                if len(v) < 2: continue
                c = [np.delete(v, i).mean() for i in range(len(v))]; lo, hi = aralik(v); TB[ad, k, kn, d] = q
                sat.append(dict(durum=ad, olcu=k, kiyas=kn, donem=d, hisse_gun=int(q.n.sum()), yariyil=len(v), sinyal=q.v.mean(), kiyas_ort=q.k.mean(), fark=v.mean(), alt95=lo, ust95=hi, arti_yy=int((v > 0).sum()), tek_min=min(c), tek_max=max(c),
                                p_buyuk=H6.isaret(v), p_kucuk=H6.isaret(-v)))


def main():
    H, F = yukle(); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    me = json.load(open(os.path.join(PY, "dip_tepe", "model", "meta.json")))["hisse_tepe"]; y = np.quantile(H.p, np.linspace(0, 1, 101)); a = H.tarih >= "2001-01-01"
    print(f"skor {len(H)} satır, {H.tarih.min().date()}…{H.tarih.max().date()} | %95 eşik canlı {me['esik']:.3f}, yeniden {y[95]:.3f} | yüzdelik korelasyonu {np.corrcoef(y, me['yuzdelikler'])[0, 1]:.4f}")
    yy = H[H.s & a].groupby("yy").size(); print("sinyalli hisse-gün", int((H.s & a).sum()), f"(%{100 * H.s[a].mean():.1f}) | fon", int((F.s & (F.tarih >= '2001-01-01')).sum()), "| yarıyıl", len(yy), "≥30:", int((yy >= MIN).sum()), yy.to_dict())
    if "--denetim" in sys.argv: return
    for D in (H, F): D["tepe"] = 100 * D.tepe; D["arti"] = np.where(D.getiri.notna(), 100. * (D.getiri > 0), np.nan)
    i = H.sort_values(["ticker", "gun"]); ig = i[i.s]; ilk = pd.Series(False, H.index); ilk[ig.index[(ig.ticker != ig.ticker.shift()) | (ig.gun.diff() > 60)]] = True
    sat, TB = [], {}; olc("ana", H, H.s, sat, TB)
    for e in (1, 2): D = H[H.evren == e].reset_index(drop=True); olc(f"evren{e}", D, D.s, sat, TB, OLCU[:4])
    olc("ilk gün", H, ilk, sat, TB, OLCU[:4]); olc("fonlar", F, F.s, sat, TB, OLCU[:4])
    R = pd.DataFrame(sat); R.to_csv(os.path.join(SON, "abd_hissetepe60_ozet.csv"), index=False, float_format="%.5g"); print(R.round(4).to_string(index=False))
    al = lambda k, kn, c: R[(R.durum == "ana") & (R.olcu == k) & (R.kiyas == kn) & (R.donem == "2001-26")].iloc[0][c]
    p = sorted([(al("hareket", "evren", "p_buyuk"), "H1 hareket>evren"), (al("hareket", "oynaklık eşi", "p_buyuk"), "H2 hareket>oynaklık eşi"), (al("getiri", "evren", "p_kucuk"), "H3 getiri<evren")]); m = 0
    for i, (x, ad) in enumerate(p): m = max(m, min(1, (3 - i) * x)); print("Holm", ad, round(m, 5))
    J = pd.concat({f"{k}_{'ev' if kn == 'evren' else 'es'}": TB["ana", k, kn, "2001-26"].fark for k in OLCU[:4] for kn in ("evren", "oynaklık eşi")}, axis=1); J.to_csv(os.path.join(SON, "abd_hissetepe60_yariyil.csv"), float_format="%.2f"); print(J.round(1).to_string())


def iki_yanli(gun, s, vol, Y, tol=0.05):
    """Sinyalli satırın oynaklığının bir altındaki ve bir üstündeki sinyalsiz hisse (ikisi de ±tol içinde) arasında doğrusal ara değer → eşin oynaklığı sinyallininkine EŞİT."""
    E = np.full(Y.shape, np.nan); b = np.r_[0, np.flatnonzero(np.diff(gun)) + 1, len(gun)]
    for i in range(len(b) - 1):
        r = np.arange(b[i], b[i + 1]); ok = np.isfinite(vol[r]); S = r[s[r] & ok]; C = r[~s[r] & ok]
        if len(S) == 0 or len(C) < 2: continue
        C = C[np.argsort(vol[C], kind="stable")]; u = np.searchsorted(vol[C], vol[S], side="right"); z = (u > 0) & (u < len(C)); S, u = S[z], u[z]; A, B = C[u - 1], C[u]
        z = (vol[A] >= vol[S] * (1 - tol)) & (vol[B] <= vol[S] * (1 + tol)); S, A, B = S[z], A[z], B[z]; w = np.where(vol[B] > vol[A], (vol[S] - vol[A]) / np.where(vol[B] > vol[A], vol[B] - vol[A], 1), 0.5)[:, None]; E[S] = (1 - w) * Y[A] + w * Y[B]
    return E


def ekler():
    H, F = yukle(); k = ["hareket", "getiri", "yukari", "asagi", "vol60"]
    for ad, D in (("hisse", H), ("fon", F)):
        Y = D[k].to_numpy(float); E = iki_yanli(D.gun.values, D.s.values, D.vol60.to_numpy(float), Y); a = D.s.values & (D.tarih.values >= np.datetime64("2001-01-01")) & np.isfinite(Y).all(axis=1)
        z = a & np.isfinite(E).all(axis=1); print(f"{ad}: iki yanlı eşlenen %{100 * z.sum() / a.sum():.0f} ({z.sum()} / {a.sum()})")
        x = pd.DataFrame(Y[z] - E[z], columns=k); x["yy"] = D.yy.values[z]; g = x.groupby("yy").agg(["mean", "size"]); g = g[g["hareket"]["size"] >= MIN]
        for d, (t0, t1) in DONEM.items():
            q = g[(g.index >= t0[:4]) & (g.index < t1[:4])]
            for o in k: v = q[o]["mean"].values; lo, hi = aralik(v); print(f"   {d} {o:8s} fark {v.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] artı {int((v > 0).sum())}/{len(v)} p(büyük) {H6.isaret(v):.4f} p(küçük) {H6.isaret(-v):.4f}")


if __name__ == "__main__":
    ekler() if "--ek" in sys.argv else etiket_hazirla() if "--etiket" in sys.argv else egit() if "--egit" in sys.argv else main()
