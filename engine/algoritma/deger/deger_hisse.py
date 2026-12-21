"""Hisse değerleme puanı (kendi geçmişine göre F/K yüzdeliği, 0-100) ve canlı 2 haftalık / 2 aylık seçimle BİRLİKTE sınama.

  python algoritma/deger/deger_hisse_veri.py   (önce: veri)
  python algoritma/deger/deger_hisse.py [--hbk=ceyrek|yillik|net_kar]   (denetim #20 duyarlılığı)

Nokta-zamanlı F/K: d gününde yalnız açıklanma tarihi ≤ d olan çeyrekler; son 4 ardışık çeyrek (ilk ile son çeyrek sonu ≤ 300 gün,
son çeyrek sonu d'den ≤ 200 gün önce). Hisse başı kâr, açıklanma tarihinden SONRAKİ bölünmelerle düzeltilir (fiyat bugünkü pay tabanında).
Puan = bugünkü F/K'nın o hissenin d'ye kadarki haftalık F/K geçmişindeki yüzdeliği (en az 156 hafta); son 12 ay kâr ≤ 0 → 'zarar'.
İşlem sonuçları Motor ABD sınamasından (islemler_tsaday.csv.gz: R10 = 10 gün tutma, R60 = 60 gün, R birimi; kol/motor-abd).
Seçim canlı kuralla aynı (portfoy_mtm.sec_hafta / sec_ay): 2 hafta = her tarama günü hacim oranına göre ilk 3; 2 ay = 3 tarama gününde bir 1. hisse;
SPY<200 & <50g ('kapali') günlerinde AL yok. 'Filtreli' seçenekte değerleme koşulunu sağlamayan aday sıralamadan ÖNCE çıkarılır
(boşalan yere sıradaki aday gelir) → seçilen işlemler değişir; karşılaştırma işlem başı ortalama R ve yıllık işlem sayısıyla.
Yanlılık: evren bugünkü hisseler (batanlar yok), XBRL 2009 sonrası → sınama 2011+."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); TMP = "/tmp/deger"


def _gunluge(c, olaylar):
    """olaylar: {açıklanma tarihi: değer} → günlük seri, açıklandığı günün ERTESİNDEN itibaren geçerli."""
    x = pd.Series(np.nan, index=c.index)
    for d in sorted(olaylar):
        x.iloc[c.index.searchsorted(d, side="right"):] = olaylar[d]
    return x


def ttm(q, bol=None, toplam=True, hisse_basi=None):
    """q: (bitis, acik_tarih, deger). Her açıklanma tarihinde: son 4 ardışık çeyreğin toplamı (toplam=False: son çeyrek), son çeyrek sonu.
    bol verilirse değer, açıklanmasından SONRAKİ bölünmelerle düzeltilir: hisse başı → böl, pay sayısı → çarp."""
    q = q.copy(); q["bitis"] = pd.to_datetime(q.bitis); q["acik_tarih"] = pd.to_datetime(q.acik_tarih)
    hisse_basi = toplam if hisse_basi is None else hisse_basi
    if bol is not None:
        f = np.array([np.prod([o for tt, o in bol if tt > a] or [1.0]) for a in q.acik_tarih])
        q["deger"] = q.deger / f if hisse_basi else q.deger * f
    out = {}
    for d in sorted(q.acik_tarih.unique()):
        v = q[q.acik_tarih <= d].sort_values("bitis").drop_duplicates("bitis", keep="last")
        if toplam:
            v = v.tail(4)
            out[d] = (v.deger.sum(), v.bitis.iloc[-1]) if len(v) == 4 and (v.bitis.iloc[-1] - v.bitis.iloc[0]).days <= 300 else (np.nan, pd.NaT)
        else: out[d] = (v.deger.iloc[-1], v.bitis.iloc[-1])
    return out


def _seri(c, o, gun=200):
    deg = _gunluge(c, {k: v[0] for k, v in o.items()}); son = _gunluge(c, {k: v[1].value if v[1] is not pd.NaT else np.nan for k, v in o.items()})
    bayat = (c.index.values.astype("int64") - son.values) / 864e11 > gun; deg[bayat | np.isnan(son.values)] = np.nan
    return deg


def yuzdelik_h(x, c_index, pencere=None, en_az=156):
    """Günlük değerin, haftalık (cuma) geçmişteki yüzdeliği; pencere hafta sayısı (None = genişleyen)."""
    w = x.resample("W-FRI").last(); wv = w.values; out = np.full(len(x), np.nan); xv = x.values
    wi = np.searchsorted(w.index.values, c_index.values, side="left")
    for k in range(len(x)):
        if np.isnan(xv[k]): continue
        a = 0 if pencere is None else max(0, wi[k] - pencere); h = wv[a:wi[k]]; h = h[~np.isnan(h)]
        if len(h) >= en_az: out[k] = 100 * (h < xv[k]).mean()
    return out


MOD = next((a.split("=")[1] for a in sys.argv if a.startswith("--hbk=")), "ceyrek")
# denetim #20 duyarlılığı: ceyrek = 4 çeyrek HBK toplamı (4. çeyrek yıllıktan türetilmiş, temel tanım);
# yillik = yalnız raporlanan yıllık HBK (türetme yok; 10-K'dan sonra geçerli, 400 güne kadar); net_kar = son 4 çeyrek net kâr / son seyreltilmiş pay
# (net kârın 4. çeyreği toplanabilir; hisse başı çıkarma yok).


def puan_serisi(c, H, G, Py, bol, faiz, HY=None, NK=None, mod="ceyrek"):
    """Günlük F/K, F/S, kazanç verimi − 10y ve puanlar. puan = F/K genişleyen yüzdelik (1. tur);
    puan_mm = son 10 yılda (520 hafta) F/K, F/S, (10y − kazanç verimi) yüzdeliklerinin ortalaması (en az 2 bileşen; açıklamadaki bileşenler,
    ileriye dönük F/K ücretsiz geçmiş olmadığı için yok)."""
    bos = pd.Series(np.nan, index=c.index)
    sat = _seri(c, ttm(G)) if G is not None else bos.copy()
    pay = _seri(c, ttm(Py, bol, toplam=False)) if Py is not None else bos.copy()
    if mod == "ceyrek": eps = _seri(c, ttm(H, bol)) if H is not None else bos.copy()
    elif mod == "yillik": eps = _seri(c, ttm(HY, bol, toplam=False, hisse_basi=True), gun=400) if HY is not None else bos.copy()
    else: eps = (_seri(c, ttm(NK)) / pay) if NK is not None else bos.copy()
    pe = c / eps; zarar = eps <= 0; pe[zarar] = np.nan
    ps = c * pay / sat; ps[sat <= 0] = np.nan
    eyf = -(eps / c - faiz.reindex(c.index, method="ffill").values / 100)
    D = pd.DataFrame(dict(pe=pe, ps=ps, eyf=eyf, zarar=zarar.astype(bool)), index=c.index)
    D["puan"] = yuzdelik_h(pe, c.index)
    P3 = np.vstack([yuzdelik_h(D[k], c.index, pencere=520) for k in ("pe", "ps", "eyf")])
    n = (~np.isnan(P3)).sum(0); D["puan_mm"] = np.where(n >= 2, np.nanmean(np.where(np.isnan(P3), np.nan, P3), axis=0), np.nan)
    for i, k in enumerate(("pe", "ps", "eyf")): D["y_" + k] = P3[i]
    return D


def main():
    H = pd.read_csv(os.path.join(BURA, "girdi", "hbk.csv.gz")); B = pd.read_csv(os.path.join(BURA, "girdi", "bolunme.csv"))
    K = pd.read_pickle(os.path.join(TMP, "kapanis.pkl"))
    bol = {t: [(pd.Timestamp(r.tarih), r.oran) for r in g.itertuples()] for t, g in B.groupby("t")}
    TM = pd.read_csv(os.path.join(BURA, "girdi", "temel.csv.gz")).rename(columns={"acik": "acik_tarih"})
    faiz = pd.read_csv(os.path.join(os.path.dirname(os.path.dirname(BURA)), "piyasa_yonu", "data", "fred.csv"), index_col=0, parse_dates=True).DGS10.ffill()
    Hg = {t: q.rename(columns={"hbk": "deger"}) for t, q in H.groupby("t")}
    Gg = {t: q for t, q in TM[TM.kalem == "gelir"].groupby("t")}; Pg = {t: q for t, q in TM[TM.kalem == "pay"].groupby("t")}
    HYg = {t: q for t, q in TM[TM.kalem == "hbk_yillik"].groupby("t")}; NKg = {t: q for t, q in TM[TM.kalem == "net_kar"].groupby("t")}
    fn = os.path.join(TMP, f"hisse_puan2_{MOD}.pkl")
    if os.path.exists(fn) and os.path.getmtime(fn) > os.path.getmtime(os.path.join(BURA, "girdi", "temel.csv.gz")): S = pd.read_pickle(fn)
    else:
        S = {}
        for t in K:
            if t in Hg or t in Gg: S[t] = puan_serisi(K[t], Hg.get(t), Gg.get(t), Pg.get(t), bol.get(t, []), faiz, HYg.get(t), NKg.get(t), MOD)
        pd.to_pickle(S, fn)
    hv = pd.read_csv(os.path.join(TMP, "ma", "canli_havuz.csv.gz"), parse_dates=["gun"])
    ts = pd.read_csv(os.path.join(TMP, "ma", "islemler_tsaday.csv.gz"), parse_dates=["gun"], usecols=["t", "gun", "kaynak", "R10", "R60"])
    ts = ts[ts.kaynak.str.startswith("canlı:")]
    X = hv.merge(ts.drop_duplicates(["t", "gun", "kaynak"]), on=["t", "gun", "kaynak"], how="left")
    print(f"havuz {len(hv)}, sonucu eşleşen {X.R10.notna().sum()}")
    def bak(r):
        s = S.get(r.t)
        if s is None: return (np.nan, np.nan, np.nan)
        i = s.index.searchsorted(r.gun, side="right") - 1
        return (np.nan, np.nan, np.nan) if i < 0 else (s.puan.iloc[i], s.puan_mm.iloc[i], float(s.zarar.iloc[i]))
    v = np.array([bak(r) for r in X[["t", "gun"]].itertuples()]); X["puan"] = v[:, 0]; X["puan_mm"] = v[:, 1]; X["zarar"] = v[:, 2]
    X.to_csv(os.path.join(TMP, f"havuz_puanli_{MOD}.csv.gz"), index=False)
    out = []; P_ = lambda *a: out.append(" ".join(str(x) for x in a))
    P_("DOĞRULAMA (açıklamadaki örnekler: NVDA 1,5 · MU ve UBER ucuz bölgede). Son veri günü:")
    for t in ("NVDA", "MU", "UBER"):
        q = S.get(t)
        if q is None: P_(f"  {t}: veri yok"); continue
        r = q.dropna(subset=["puan_mm"]).iloc[-1]
        P_(f"  {t} {q.dropna(subset=['puan_mm']).index[-1].date()}: puan_mm {r.puan_mm:.1f} (F/K {r.pe:.1f} → %{r.y_pe:.0f}, F/S {r.ps:.1f} → %{r.y_ps:.0f}, 10y−kazanç verimi → %{r.y_eyf:.0f}) · 1. tur F/K puanı {r.puan:.1f}")
    def sec_hafta(Y, N=3, key="hk"):
        Y = Y[Y.dur != "kapali"].sort_values(["gun", key], ascending=[True, False]).drop_duplicates(["t", "gun"]); return Y[Y.groupby("gun").cumcount() < N]
    def sec_ay(Y, ara=3, key="hk", N=1):
        Y = Y[Y.dur != "kapali"].sort_values(["gun", key], ascending=[True, False]).drop_duplicates(["t", "gun"]); Y = Y[Y.groupby("gun").cumcount() < N]; sec = []; son = -99
        for g, gg in Y.groupby("tp"):
            if g - son >= ara: sec += list(gg.index); son = g
        return Y.loc[sec]
    D = [("2011-01-01", "2026-12-31"), ("2011-01-01", "2018-12-31"), ("2019-01-01", "2026-12-31")]
    X = X[X.gun >= "2011-01-01"]
    for skor, zayri in (("puan_mm", False), ("puan", True)):
        ad_ = "2. TUR: F/K + F/S + (10y − kazanç verimi), son 10 yıl yüzdeliği" if skor == "puan_mm" else "1. TUR: yalnız F/K, genişleyen yüzdelik (zarar ayrı)"
        bolge = np.select(([X.zarar == 1] if zayri else []) + [X[skor] < 20, X[skor] < 80, X[skor] >= 80], (["zarar"] if zayri else []) + ["ucuz", "normal", "pahalı"], "veri yok")
        Xb = X.assign(bolge=bolge)
        P_(f"\n===== {ad_} · 2011+ havuz satırı {len(Xb)}, bölge dağılımı {pd.Series(bolge).value_counts().to_dict()}")
        for liste, sec, Rk in (("2 HAFTA (R10)", sec_hafta, "R10"), ("2 AY (R60)", sec_ay, "R60")):
            Y = sec(Xb); P_(f"\n{liste}: canlı seçimde bölgeye göre işlem başı R (ortalama, işlem sayısı) — {' | '.join(a[:4]+'-'+b[:4] for a,b in D)}")
            for z in ["ucuz", "normal", "pahalı"] + (["zarar"] if zayri else []) + ["veri yok", "tümü"]:
                q = Y if z == "tümü" else Y[Y.bolge == z]
                P_(f"  {z:9s} " + " | ".join(f"{q[(q.gun>=a)&(q.gun<=b)][Rk].mean():+.3f} ({q[(q.gun>=a)&(q.gun<=b)][Rk].notna().sum()})" for a, b in D))
            P_(f"  filtreli seçim (sıralamadan önce eleme):")
            F_ = [("canlı (filtresiz)", np.ones(len(Xb), bool)), ("pahalı (≥80) çıkar", ~(Xb[skor] >= 80).values),
                  ("yalnız ucuz (<20)", (Xb[skor] < 20).values), ("yalnız <50", (Xb[skor] < 50).values), ("ucuz (<20) çıkar", ~(Xb[skor] < 20).values)]
            if zayri: F_ += [("pahalı + zarar çıkar", ~((Xb.puan >= 80) | (Xb.zarar == 1)).values), ("zarar çıkar", (Xb.zarar != 1).values)]
            for ad, m in F_:
                q = sec(Xb[m])
                P_(f"  {ad:22s} " + " | ".join(f"{q[(q.gun>=a)&(q.gun<=b)][Rk].mean():+.3f} ({q[(q.gun>=a)&(q.gun<=b)][Rk].notna().sum()})" for a, b in D)
                   + f"  · R toplamı/yıl {q[Rk].sum()/16.0:+.1f}")
    # ---- uzun vade vekili: tüm evren, ay sonu bölge → sonraki 3/12 ay getirisi, evren ortalamasından fark (eşit ağırlık)
    K = pd.read_pickle(os.path.join(TMP, "kapanis.pkl"))
    A = pd.DataFrame({t: K[t].resample("ME").last() for t in S}); A = A[A.index >= "2011-01-01"]
    M = {k: pd.DataFrame({t: S[t][k].astype(float).resample("ME").last() for t in S}).reindex(A.index) for k in ("puan", "puan_mm", "zarar", "pe")}
    EYr = (1 / M["pe"]).rank(axis=1, pct=True) * 100            # aday A: kazanç verimi evren içi sıra (yüksek = ucuz), kendi geçmişi değil
    P_("\nUZUN VADE VEKİLİ (tüm evren, aylık, eşit ağırlık; sonraki getiri − aynı ayın evren ortalaması, puan; kaba t örtüşmeyi kabaca düzeltir)")
    for h in (3, 12):
        F = (A.shift(-h) / A - 1) * 100; Fx = F.sub(F.mean(axis=1), axis=0)
        for ad, mask in (("2.tur ucuz (<20)", M["puan_mm"] < 20), ("2.tur normal", (M["puan_mm"] >= 20) & (M["puan_mm"] < 80)), ("2.tur pahalı (≥80)", M["puan_mm"] >= 80),
                         ("1.tur ucuz (<20)", M["puan"] < 20), ("1.tur normal (20-80)", (M["puan"] >= 20) & (M["puan"] < 80)), ("1.tur pahalı (≥80)", M["puan"] >= 80), ("zarar", M["zarar"] == 1),
                         ("[aday A] evren içi en ucuz %20 (kazanç verimi)", EYr >= 80), ("[aday A] evren içi en pahalı %20", EYr <= 20)):
            for a, b in (("2011", "2018"), ("2019", "2026")):
                m = mask & (A.index >= a)[:, None] & (A.index <= b + "-12-31")[:, None]
                ser = Fx.where(m).mean(axis=1).dropna()
                t_ = ser.mean() / (ser.std() / np.sqrt(len(ser) / h)) if len(ser) > 5 else np.nan
                P_(f"  {h:2d} ay · {ad:44s} {a}-{b}: {ser.mean():+6.2f} (ay {len(ser)}, kaba t {t_:+.1f})")
    open(os.path.join(BURA, "sonuc", "hisse.txt" if MOD == "ceyrek" else f"hisse_{MOD}.txt"), "w").write("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    main()
