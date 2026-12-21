"""Değerleme puanı ("kendi geçmişine göre ucuz mu pahalı mı", 0-100) — S&P 500, açık veriyle yeniden kurulum ve sınama.

  python algoritma/deger/deger_endeks.py

Veri: girdi/sp500_aylik.csv = R. Shiller aylık S&P verisi (github.com/datasets/s-and-p-500, data/data.csv; açık lisans).
Günlük fiyat ^GSPC (algoritma/veri/abd_uzun.pkl), nakit DTB3 (piyasa_yonu/data/fred.csv).

BAKIŞ HATASI ÖNLEMİ: aylık kazanç (E) ve temettü (D) Shiller'de çeyrek değerlerinin aralarına dağıtılmış hâli; çeyrek kazancı
çeyrek bitiminden ~1-2 ay sonra açıklanır. E ve D'yi 6 AY gecikmeli kullanıyoruz (ay m sonunda yalnız E[m-6] bilinir sayılır),
TÜFE 1 ay, uzun faiz aynı ay. Puan ay sonu hesaplanır, ertesi işlem gününden itibaren uygulanır.
Yüzdelik: her ay yalnız o aya kadarki geçmişle (genişleyen pencere, 1900'den, en az 240 ay) ve ayrıca kayan 20 yıllık pencere.
Not: veri bugünkü sürüm (geriye dönük düzeltilmiş olabilir); Shiller fiyatı ay ortalaması → biz ay sonu ^GSPC kapanışı kullanıyoruz.

Ölçütler (yüksek = pahalı): F/K (son 12 ay), CAPE (10 yıllık reel ortalama kazanç), temettü verimi (ters), kazanç verimi − 10 yıllık faiz (ters).
Puan = ölçüt yüzdeliklerinin ortalaması, 0-100. Bölgeler: 0-20 ucuz, 20-80 normal, 80-100 pahalı (gösterge tanımı)."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ALG = os.path.dirname(BURA); ENG = os.path.dirname(ALG); sys.path[:0] = [ALG, ENG]
import tara2 as T2, buyume_trend as BT, dt_poz

GEC_E = 6; MALIYET = 0.001; P = dt_poz.PAR["piyasa"]
OLCUT = ["pe", "cape", "dy_ters", "ey_fark_ters"]


def aylik():
    s = pd.read_csv(os.path.join(BURA, "girdi", "sp500_aylik.csv"), parse_dates=["Date"], index_col="Date")
    s.index = s.index.to_period("M")
    return s


def gunluk():
    g = T2.uzun_abd().Close.dropna(); g.index = pd.to_datetime(g.index); return g


def olcutler(s, g):
    """Ay sonu (m) itibarıyla bilinen ölçütler; fiyat = ay sonu ^GSPC (1961 öncesi Shiller ay ortalaması)."""
    pm = g.groupby(g.index.to_period("M")).last()
    p = s.SP500.copy(); p.loc[pm.index.intersection(p.index)] = pm.reindex(p.index).dropna()
    E = s.Earnings.shift(GEC_E); Dv = s.Dividend.shift(GEC_E); cpi = s["Consumer Price Index"].shift(1)
    reE = (s.Earnings * s["Consumer Price Index"].iloc[-1] / s["Consumer Price Index"]).shift(GEC_E)
    reP = p * cpi.iloc[-1] / cpi
    O = pd.DataFrame(index=s.index)
    O["fiyat"] = p; O["pe"] = p / E
    O["cape"] = reP / reE.rolling(120, min_periods=120).mean()
    O["dy_ters"] = -(Dv / p)
    O["ey_fark_ters"] = -((E / p) - s["Long Interest Rate"] / 100)
    O.loc[O.pe <= 0, "pe"] = np.nan
    return O


def yuzdelik(x, pencere=None, en_az=240, bas="1900-01"):
    """Her ay: değerin o aya kadarki (dahil) geçmiş içindeki yüzdeliği, 0-100. Gelecek veri kullanılmaz."""
    x = x[x.index >= pd.Period(bas, "M")]; v = x.values; out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if np.isnan(v[i]): continue
        a = 0 if pencere is None else max(0, i - pencere + 1); h = v[a:i + 1]; h = h[~np.isnan(h)]
        if len(h) >= (en_az if pencere is None else min(en_az, pencere)): out[i] = 100.0 * (h < v[i]).mean() + 50.0 * (h == v[i]).mean()
    return pd.Series(out, index=x.index)


def minmaks(x, pencere=None, en_az=240, bas="1900-01"):
    """Pencere içindeki en düşük-en yüksek arasında konum, 0-100 (yalnız geçmiş + bugün)."""
    x = x[x.index >= pd.Period(bas, "M")]; v = x.values; out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if np.isnan(v[i]): continue
        a = 0 if pencere is None else max(0, i - pencere + 1); h = v[a:i + 1]; h = h[~np.isnan(h)]
        if len(h) >= (en_az if pencere is None else min(en_az, pencere)) and h.max() > h.min(): out[i] = 100 * (v[i] - h.min()) / (h.max() - h.min())
    return pd.Series(out, index=x.index)


SABIT = "yuzdelik·10y"   # denetim #20: 10 aday içinden doğrulama noktalarına bakılarak seçildi → KALİBRASYON sayılır ve bu tanım sabitlenir
OLCUT2 = ["pe", "cape", "ey_fark_ters"]     # açıklamadaki bileşenlerden ücretsiz geçmişi olanlar (ileriye dönük F/K ve fiyat/satış endeks için yok)


def varyantlar(O):
    V = {}
    for yon in ("yuzdelik", "minmaks"):
        f = yuzdelik if yon == "yuzdelik" else minmaks
        for pen, ad, bas in ((None, "gen1900", "1900-01"), (None, "gen1950", "1950-01"), (120, "10y", "1900-01"), (240, "20y", "1900-01"), (360, "30y", "1900-01")):
            V[f"{yon}·{ad}"] = pd.concat([f(O[k], pencere=pen, bas=bas) for k in OLCUT2], axis=1).mean(axis=1, skipna=False)
    return pd.DataFrame(V)


def dogrulama(V):
    """Açıklamadaki doğrulama noktaları: Eyl 2008 ≈ 0, 2013-2026 aylıkta 0-20'ye hiç girmemiş, bugün 76,2."""
    rows = []
    for k in V:
        x = V[k]; m = x[(x.index >= pd.Period("2013-01", "M"))]
        rows.append(dict(varyant=k, eyl2008=round(x.get(pd.Period("2008-09", "M"), np.nan), 1), mar2009=round(x.get(pd.Period("2009-03", "M"), np.nan), 1),
                         en_dusuk_2013_26=round(m.min(), 1), bugun=round(x.dropna().iloc[-1], 1),
                         hata=round(abs(x.get(pd.Period("2008-09", "M"), np.nan) - 0) + abs(x.dropna().iloc[-1] - 76.2) + max(0, 20 - m.min()), 1)))
    return pd.DataFrame(rows).sort_values("hata")


def puanlar(O):
    R = {}
    for k in OLCUT:
        R[k + "_gen"] = yuzdelik(O[k]); R[k + "_20y"] = yuzdelik(O[k], pencere=240)
    R = pd.DataFrame(R)
    R["puan_gen"] = R[[k + "_gen" for k in OLCUT]].mean(axis=1, skipna=False)
    R["puan_20y"] = R[[k + "_20y" for k in OLCUT]].mean(axis=1, skipna=False)
    R["pe_gen"] = R["pe_gen"]; return R


def ileri(g, s, cash):
    """Ay sonundan itibaren 1/3/12 ay toplam getiri (temettü dahil, günlük) ve 12 ay içindeki en büyük düşüş."""
    dy = (s.Dividend / s.SP500).reindex(g.index.to_period("M")).values / 252
    r = g.pct_change().fillna(0).values + np.nan_to_num(dy)
    eq = pd.Series(np.cumprod(1 + r), index=g.index)
    son = eq.groupby(eq.index.to_period("M")).last(); F = pd.DataFrame(index=son.index)
    for h in (1, 3, 12): F[f"g{h}"] = 100 * (son.shift(-h) / son - 1)
    pos = pd.Series(np.arange(len(eq)), index=eq.index).groupby(eq.index.to_period("M")).last().values; dd = []
    for k in range(len(pos)):
        if k + 12 >= len(pos): dd.append(np.nan); continue
        w = eq.values[pos[k]:pos[k + 12] + 1]; dd.append(100 * (w / np.maximum.accumulate(w) - 1).min())
    F["dd12"] = dd; return F, pd.Series(r, index=g.index)


def bolge(p):
    return pd.cut(p, [-0.1, 20, 80, 100.1], labels=["ucuz 0-20", "normal 20-80", "pahalı 80-100"])


def bolge_tablosu(R, F, kol, a, b):
    m = (R.index >= pd.Period(a, "M")) & (R.index <= pd.Period(b, "M")); X = R.loc[m, [kol]].join(F)
    X["bolge"] = bolge(X[kol]); rows = []
    for z, q in X.groupby("bolge", observed=False):
        rows.append(dict(bolge=z, ay=len(q), **{f"{h}": round(q[h].mean(), 2) for h in ("g1", "g3", "g12")},
                         arti12=round(100 * (q.g12.dropna() > 0).mean(), 0) if q.g12.notna().any() else np.nan, dd12=round(q.dd12.mean(), 1)))
    rows.append(dict(bolge="tümü", ay=len(X), **{f"{h}": round(X[h].mean(), 2) for h in ("g1", "g3", "g12")},
                     arti12=round(100 * (X.g12.dropna() > 0).mean(), 0), dd12=round(X.dd12.mean(), 1)))
    # sıra korelasyonu ve 12 aylık örtüşmeyi hesaba katan kaba güven: bağımsız 12 aylık blok sayısı
    v = X[[kol, "g12"]].dropna(); rho = v[kol].rank().corr(v.g12.rank()); nb = len(v) / 12
    return pd.DataFrame(rows), rho, nb


def belirsizlik(R, F, kol="puan_mm"):
    """Denetim #20: bölge başına tamamlanmış 12 aylık sonuç sayısı, ortalama, medyan, en düşük, en yüksek, artı payı;
    örtüşmeyen 12 aylık pencere sayısı (ilk aydan itibaren ≥12 ay arayla açgözlü seçim) ve onların ortalaması; dönemlere göre."""
    X = R[[kol]].join(F); X["bolge"] = bolge(X[kol]); rows = []
    for a, b in (("1990-01", "2026-12"), ("1990-01", "2007-12"), ("2008-01", "2026-12")):
        Y = X[(X.index >= pd.Period(a, "M")) & (X.index <= pd.Period(b, "M"))]
        for z in ("ucuz 0-20", "normal 20-80", "pahalı 80-100", "tümü"):
            q = (Y if z == "tümü" else Y[Y.bolge == z]).g12.dropna(); ay = int((Y if z == "tümü" else Y[Y.bolge == z]).shape[0])
            sec, son = [], None
            for m in q.index:
                if son is None or (m - son).n >= 12: sec.append(m); son = m
            ns = q.loc[sec]
            rows.append(dict(donem=f"{a[:4]}-{b[:4]}", bolge=z, ay=ay, n12=len(q), ort=round(q.mean(), 2), medyan=round(q.median(), 2),
                             en_dusuk=round(q.min(), 2), en_yuksek=round(q.max(), 2), arti=round(100 * (q > 0).mean(), 0) if len(q) else np.nan,
                             ortusmez_n=len(ns), ortusmez_ort=round(ns.mean(), 2) if len(ns) else np.nan,
                             yillar=f"{q.index.min().year}-{q.index.max().year}" if len(q) else ""))
    T = pd.DataFrame(rows)
    return ("BELİRSİZLİK (sabit tanım puan_mm; sonraki 12 ay toplam getiri %; n12 = 12 ayı tamamlanmış ay; örtüşmez = ≥12 ay arayla seçilen aylar):\n"
            + T.to_string(index=False) + "\n")


def canli_w(g):
    """Canlı piyasa kuralı (büyüme-trend v1 + dt_poz) günlük ağırlık (yon.py canlı yolu)."""
    u, _ = BT.unrate(); tg, dg, *_ = BT.sinyaller(g, u, surum=1)
    c = g.values; d = {}; W = np.empty(len(c))
    for i in range(len(c)):
        k = int(np.busday_count("2000-01-03", str(g.index[i].date())))
        r = dt_poz.adim(d, k, float(c[i]), float(c[max(0, i - 49):i + 1].mean()), float(c[max(0, i - 19):i + 1].mean()),
                        bool(tg.iloc[i]), bool(dg.iloc[i]), P["a"], P["b"], P["c"], P["K"]); W[i] = r["w"]
    return W


def strateji(r, w, cash):
    """w: t kapanışında bilinen hedef → t+1 kapanışında alınır (tara2 ile aynı zamanlama); nakit DTB3; %0,1 tek yön maliyet."""
    ws = np.r_[1.0, 1.0, w[:-2]]; w1 = np.r_[1.0, w[:-1]]; dw = np.abs(np.diff(np.r_[1.0, w1]))
    return ws * r + (1 - ws) * cash - dw * MALIYET


def metr(x, idx, a, b):
    m = (idx >= pd.Timestamp(a)) & (idx <= pd.Timestamp(b) + pd.offsets.MonthEnd(0)); x = x[m]
    eq = np.cumprod(1 + x); y = len(x) / 252
    return f"{100 * (eq[-1] ** (1 / y) - 1):6.2f} / {100 * (eq / np.maximum.accumulate(eq) - 1).min():6.1f} / {x.mean() / x.std() * np.sqrt(252):4.2f}"


def main():
    out = []; P_ = lambda *a: out.append(" ".join(str(x) for x in a))
    s = aylik(); g = gunluk(); O = olcutler(s, g); R = puanlar(O); F, r = ileri(g, s, None)
    son = R.dropna(subset=["puan_gen"]).index[-1]
    V = varyantlar(O); DG = dogrulama(V); en_iyi = SABIT; R["puan_mm"] = V[en_iyi]
    P_("AÇIKLAMADAKİ BİLEŞENLERLE YENİDEN KURULUM (F/K, CAPE, kazanç verimi − 10y; ileriye dönük F/K ve fiyat/satış endeks için ücretsiz geçmiş yok)")
    P_("Doğrulama noktaları: Eyl 2008 ≈ 0, 2013-2026 hiç <20 değil, bugün 76,2. 'hata' = |Eyl08| + |bugün−76,2| + max(0, 20−en düşük)")
    P_(DG.to_string(index=False)); P_(f"→ sınamalarda 'puan_mm' = {en_iyi} (SABİT; 10 adaydan doğrulama noktalarıyla seçildi = kalibrasyon, bağımsız kanıt değil)\n")
    P_(f"S&P 500 değerleme puanı · veri {s.index[0]}…{s.index[-1]}, kazanç son {s.Earnings.dropna().index[-1]} (6 ay gecikmeli kullanılıyor)")
    P_(f"Bugün ({son}): puan genişleyen {R.puan_gen[son]:.1f}, 20 yıllık {R.puan_20y[son]:.1f}; F/K {O.pe[son]:.1f} (yüzdelik {R.pe_gen[son]:.0f}), CAPE {O.cape[son]:.1f} ({R.cape_gen[son]:.0f})")
    P_(f"  (gösterge ekranında: 76,2/100, F/K 23,55 vs medyan 24,21 — onların F/K'sı ileriye dönük ya da farklı kazanç tanımı olabilir; bizimki son 12 ay, 6 ay gecikmeli)")
    P_(belirsizlik(R, F))
    for kol in ("puan_mm", "puan_gen", "puan_20y", "pe_gen", "cape_gen"):
        for a, b in (("1950-01", "1989-12"), ("1990-01", "2007-12"), ("2008-01", "2026-12"), ("1990-01", "2026-12")):
            T, rho, nb = bolge_tablosu(R, F, kol, a, b)
            P_(f"\n[{kol}] {a[:4]}-{b[:4]} · sonraki 1/3/12 ay toplam getiri % ortalama, 12 ay içinde en büyük düşüş % · sıra korelasyonu (puan, 12 ay) {rho:+.2f}, ~{nb:.0f} bağımsız yıl")
            P_(T.to_string(index=False))
    # ---- canlı piyasa kuralıyla birlikte
    cash = pd.read_csv(os.path.join(ENG, "piyasa_yonu", "data", "fred.csv"), index_col=0, parse_dates=True).DTB3.ffill()
    cash = (cash.reindex(g.index, method="ffill") / 100 / 252).fillna(0).values
    w = canli_w(g); gm = g.index.to_period("M")
    pz = R.puan_gen.shift(1).reindex(gm).values          # ay m'nin puanı m+1 boyunca (ay sonu hesaplandı, ertesi gün uygulanır)
    pz20 = R.puan_20y.shift(1).reindex(gm).values; pzm = R.puan_mm.shift(1).reindex(gm).values
    V = {"canlı kural": w, "al-tut": np.ones(len(w))}
    for ad, p_ in (("mm", pzm), ("gen", pz), ("20y", pz20)):
        V[f"[{ad}] pahalıda (≥80) w≤0,7"] = np.where(p_ >= 80, np.minimum(w, 0.7), w)
        V[f"[{ad}] pahalıda (≥80) w×0,5"] = np.where(p_ >= 80, w * 0.5, w)
        V[f"[{ad}] ucuzda (≤20) w=1"] = np.where(p_ <= 20, 1.0, w)
        V[f"[{ad}] ikisi (≥80 w≤0,7, ≤20 w=1)"] = np.where(p_ <= 20, 1.0, np.where(p_ >= 80, np.minimum(w, 0.7), w))
        V[f"[{ad}] eğim w×(1,5−puan/100)≤1"] = np.minimum(1.0, w * (1.5 - np.nan_to_num(p_, nan=50) / 100))
    sma = g.rolling(200, min_periods=200).mean().values; alt = g.values < sma
    V["[aday B] pahalı (gen ≥80) VE SMA200 altı → w≤0,5"] = np.where((pz >= 80) & alt, np.minimum(w, 0.5), w)
    V["[aday C] ucuz (gen ≤30) VE SMA200 üstü → w=1"] = np.where((pz <= 30) & ~alt, 1.0, w)
    P_("\nCANLI PİYASA KURALIYLA BİRLİKTE (günlük, temettü dahil, nakit DTB3, %0,1 tek yön maliyet) · yıllık % / en büyük düşüş % / Sharpe")
    D = [("1990-01", "2026-11"), ("1990-01", "2007-12"), ("2008-01", "2026-11"), ("1962-01", "1989-12")]
    P_(f"{'seçenek':44s} " + "  |  ".join(f"{a[:4]}-{b[:4]}" for a, b in D))
    for ad, ww in V.items():
        x = strateji(r.values, np.nan_to_num(ww, nan=1.0) if ad != "canlı kural" else ww, cash)
        P_(f"{ad:44s} " + "  |  ".join(metr(x, g.index, a, b) for a, b in D))
    open(os.path.join(BURA, "sonuc", "endeks.txt"), "w").write("\n".join(out) + "\n")
    R.join(O).to_csv(os.path.join(BURA, "sonuc", "endeks_puan.csv"), float_format="%.4f")
    print("\n".join(out))


if __name__ == "__main__":
    main()
