"""Hisse değerleme puanı (kendi geçmişine göre F/K yüzdeliği, 0-100) ve canlı 2 haftalık / 2 aylık seçimle BİRLİKTE sınama.

  python algoritma/deger/deger_hisse_veri.py   (önce: veri)
  python algoritma/deger/deger_hisse.py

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


def ttm_serisi(q, bol):
    """q: bir hissenin çeyrekleri (bitis, acik_tarih, hbk). Döner: açıklanma tarihlerinde geçerli TTM (bölünme düzeltilmiş)."""
    q = q.copy(); q["bitis"] = pd.to_datetime(q.bitis); q["acik_tarih"] = pd.to_datetime(q.acik_tarih)
    q["hbk"] = [h / np.prod([o for tt, o in bol if tt > a] or [1.0]) for h, a in zip(q.hbk, q.acik_tarih)]
    out = {}
    for d in sorted(q.acik_tarih.unique()):
        v = q[q.acik_tarih <= d].sort_values("bitis").drop_duplicates("bitis", keep="last").tail(4)
        if len(v) < 4 or (v.bitis.iloc[-1] - v.bitis.iloc[0]).days > 300: out[d] = np.nan; continue
        out[d] = (v.hbk.sum(), v.bitis.iloc[-1])
    return out


def puan_serisi(c, ttm):
    """Günlük F/K ve puan. c: kapanış (bölünme düzeltilmiş)."""
    t = pd.Series({k: v for k, v in ttm.items()}).sort_index()
    eps = pd.Series(np.nan, index=c.index); son = pd.Series(pd.NaT, index=c.index)
    for d, v in t.items():
        i = c.index.searchsorted(d, side="right")    # açıklandığı günün ertesinden itibaren
        if isinstance(v, tuple): eps.iloc[i:] = v[0]; son.iloc[i:] = v[1]
        else: eps.iloc[i:] = np.nan; son.iloc[i:] = pd.NaT
    bayat = ((c.index.to_series() - pd.to_datetime(son)).dt.days > 200).values
    eps[bayat] = np.nan
    pe = c / eps; zarar = eps <= 0; pe[zarar] = np.nan
    w = pe.resample("W-FRI").last(); wv = w.values; pz = np.full(len(c), np.nan)
    wi = np.searchsorted(w.index.values, c.index.values, side="left")   # o haftanın cuma değerine kadar (cuma bugünkü günü içerir → yalnız geçmiş + bugün)
    for k in range(len(c)):
        if np.isnan(pe.iloc[k]): continue
        h = wv[:wi[k]]; h = h[~np.isnan(h)]
        if len(h) >= 156: pz[k] = 100 * (h < pe.iloc[k]).mean()
    return pd.DataFrame(dict(pe=pe, puan=pz, zarar=zarar.astype(bool)), index=c.index)


def main():
    H = pd.read_csv(os.path.join(BURA, "girdi", "hbk.csv.gz")); B = pd.read_csv(os.path.join(BURA, "girdi", "bolunme.csv"))
    K = pd.read_pickle(os.path.join(TMP, "kapanis.pkl"))
    bol = {t: [(pd.Timestamp(r.tarih), r.oran) for r in g.itertuples()] for t, g in B.groupby("t")}
    fn = os.path.join(TMP, "hisse_puan.pkl")
    if os.path.exists(fn) and os.path.getmtime(fn) > os.path.getmtime(os.path.join(BURA, "girdi", "hbk.csv.gz")): S = pd.read_pickle(fn); H = H.iloc[:0]
    else: S = {}
    for t, q in H.groupby("t"):
        if t not in K: continue
        S[t] = puan_serisi(K[t], ttm_serisi(q, bol.get(t, [])))
    pd.to_pickle(S, os.path.join(TMP, "hisse_puan.pkl"))
    hv = pd.read_csv(os.path.join(TMP, "ma", "canli_havuz.csv.gz"), parse_dates=["gun"])
    ts = pd.read_csv(os.path.join(TMP, "ma", "islemler_tsaday.csv.gz"), parse_dates=["gun"], usecols=["t", "gun", "kaynak", "R10", "R60"])
    ts = ts[ts.kaynak.str.startswith("canlı:")]
    X = hv.merge(ts.drop_duplicates(["t", "gun", "kaynak"]), on=["t", "gun", "kaynak"], how="left")
    print(f"havuz {len(hv)}, sonucu eşleşen {X.R10.notna().sum()}")
    def bak(r):
        s = S.get(r.t)
        if s is None: return (np.nan, np.nan)
        i = s.index.searchsorted(r.gun, side="right") - 1
        return (np.nan, np.nan) if i < 0 else (s.puan.iloc[i], float(s.zarar.iloc[i]))
    v = np.array([bak(r) for r in X[["t", "gun"]].itertuples()]); X["puan"] = v[:, 0]; X["zarar"] = v[:, 1]
    X["bolge"] = np.select([X.zarar == 1, X.puan < 20, X.puan < 80, X.puan >= 80], ["zarar", "ucuz", "normal", "pahalı"], "veri yok")
    X.to_csv(os.path.join(TMP, "havuz_puanli.csv.gz"), index=False)
    out = []; P_ = lambda *a: out.append(" ".join(str(x) for x in a))
    sys.path.insert(0, os.path.join(TMP, "ma"))
    def sec_hafta(Y, N=3, key="hk"):
        Y = Y[Y.dur != "kapali"].sort_values(["gun", key], ascending=[True, False]).drop_duplicates(["t", "gun"]); return Y[Y.groupby("gun").cumcount() < N]
    def sec_ay(Y, ara=3, key="hk", N=1):
        Y = Y[Y.dur != "kapali"].sort_values(["gun", key], ascending=[True, False]).drop_duplicates(["t", "gun"]); Y = Y[Y.groupby("gun").cumcount() < N]; sec = []; son = -99
        for g, gg in Y.groupby("tp"):
            if g - son >= ara: sec += list(gg.index); son = g
        return Y.loc[sec]
    D = [("2011-01-01", "2026-12-31"), ("2011-01-01", "2018-12-31"), ("2019-01-01", "2026-12-31")]
    X = X[X.gun >= "2011-01-01"]
    P_(f"Puan kapsaması 2011+: havuz satırı {len(X)}, bölge dağılımı {X.bolge.value_counts().to_dict()}")
    for liste, sec, Rk in (("2 HAFTA (R10)", sec_hafta, "R10"), ("2 AY (R60)", sec_ay, "R60")):
        Y = sec(X); P_(f"\n{liste}: canlı seçimde bölgeye göre işlem başı R (ortalama, işlem sayısı) — {' | '.join(a[:4]+'-'+b[:4] for a,b in D)}")
        for z in ["ucuz", "normal", "pahalı", "zarar", "veri yok", "tümü"]:
            q = Y if z == "tümü" else Y[Y.bolge == z]
            P_(f"  {z:9s} " + " | ".join(f"{q[(q.gun>=a)&(q.gun<=b)][Rk].mean():+.3f} ({q[(q.gun>=a)&(q.gun<=b)][Rk].notna().sum()})" for a, b in D))
        P_(f"  filtreli seçim (sıralamadan önce eleme):")
        for ad, m in (("canlı (filtresiz)", np.ones(len(X), bool)), ("pahalı (≥80) çıkar", ~(X.puan >= 80).values),
                      ("pahalı + zarar çıkar", ~((X.puan >= 80) | (X.zarar == 1)).values), ("yalnız ucuz (<20)", (X.puan < 20).values),
                      ("yalnız <50", (X.puan < 50).values), ("zarar çıkar", (X.zarar != 1).values)):
            q = sec(X[m]); yil = 16.0
            P_(f"  {ad:22s} " + " | ".join(f"{q[(q.gun>=a)&(q.gun<=b)][Rk].mean():+.3f} ({q[(q.gun>=a)&(q.gun<=b)][Rk].notna().sum()})" for a, b in D)
               + f"  · R toplamı/yıl {q[Rk].sum()/yil:+.1f}")
    # ---- uzun vade vekili: tüm evren, ay sonu bölge → sonraki 3/12 ay getirisi, evren ortalamasından fark (eşit ağırlık)
    K = pd.read_pickle(os.path.join(TMP, "kapanis.pkl"))
    A = pd.DataFrame({t: K[t].resample("ME").last() for t in S}); Pz = pd.DataFrame({t: S[t].puan.resample("ME").last() for t in S})
    Zr = pd.DataFrame({t: S[t].zarar.astype(float).resample("ME").last() for t in S})
    PE = pd.DataFrame({t: S[t].pe.resample("ME").last() for t in S})
    EYr = (1 / PE).rank(axis=1, pct=True) * 100            # aday A: kazanç verimi evren içi sıra (yüksek = ucuz), kendi geçmişi değil
    A = A[A.index >= "2011-01-01"]; Pz = Pz.reindex(A.index); Zr = Zr.reindex(A.index); EYr = EYr.reindex(A.index)
    P_("\nUZUN VADE VEKİLİ (tüm evren, aylık, eşit ağırlık; sonraki getiri − aynı ayın evren ortalaması, puan; ~bağımsız yıl 16/ 1,3 (3 ay örtüşmesi düzeltilmedi))")
    for h in (3, 12):
        F = (A.shift(-h) / A - 1) * 100; Fx = F.sub(F.mean(axis=1), axis=0)
        for ad, mask in (("kendi geçmişine göre ucuz (<20)", Pz < 20), ("normal (20-80)", (Pz >= 20) & (Pz < 80)), ("pahalı (≥80)", Pz >= 80), ("zarar", Zr == 1),
                         ("[aday A] evren içi en ucuz %20 (kazanç verimi)", EYr >= 80), ("[aday A] evren içi en pahalı %20", EYr <= 20)):
            for a, b in (("2011", "2018"), ("2019", "2026")):
                m = mask & (A.index >= a)[:, None] & (A.index <= b + "-12-31")[:, None]
                ser = Fx.where(m).mean(axis=1).dropna()
                t_ = ser.mean() / (ser.std() / np.sqrt(len(ser) / max(1, h / 1))) if len(ser) > 5 else np.nan
                P_(f"  {h:2d} ay · {ad:44s} {a}-{b}: {ser.mean():+6.2f} (ay {len(ser)}, kaba t {t_:+.1f})")
    open(os.path.join(BURA, "sonuc", "hisse.txt"), "w").write("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    main()
