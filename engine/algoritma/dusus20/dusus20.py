"""Issue #21: SPY/^GSPC'de t kapanışından sonraki 20 seansın herhangi birinde kapanış ≤ 0,95 × kapanış(t) olasılığı.
Ön kayıt: PLAN.md (commit 7d5ebb5, sınamadan önce). Bu betik planı değiştirmeden uygular.

  python algoritma/dusus20/dusus20.py

Veri: Yahoo ^GSPC (OHLC), ^VIX, SPY (1990-, indirilir, /tmp/dusus20/veri.pkl önbellek; depoya girmez).
İleri yürüyen: 2000'den her yıl başında yeniden kestirim; eğitime yalnız t+20 seansı kestirim gününden ÖNCE olan gözlemler.
Model: lojistik (sklearn, C=1e6 ≈ cezasız; özellikler eğitim ortalaması/sapmasıyla ölçeklenir)."""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
BURA = os.path.dirname(os.path.abspath(__file__)); SON = os.path.join(BURA, "sonuc"); TMP = "/tmp/dusus20"
H, ESIK = 20, 0.95
ANA = ["lvix", "lrvd20", "vrp", "sma200"]
MODELLER = {"M_VIX": ["lvix"], "M_RV20": ["lrv20"], "M_ANA": ANA}
ADAY = {"A1 +aralık oynaklığı (Parkinson20)": ANA + ["lpk20"], "A2 +20g en büyük tek gün düşüşü": ANA + ["maxdus20"],
        "A3 +52h zirveden uzaklık": ANA + ["dd252"], "A4 +RVaşağı60": ANA + ["lrvd60"], "A5 +son 5 gün getirisi": ANA + ["r5"],
        "A6 VIX + 200g uzaklık (yalnız trend)": ["lvix", "sma200"], "A7 VIX + aşağı yarı-sapma": ["lvix", "lrvd20"]}
DONEM = [("2000-2026", "2000-01-01", "2026-12-31"), ("2000-2007", "2000-01-01", "2007-12-31"), ("2008-2016", "2008-01-01", "2016-12-31"),
         ("2017-2026", "2017-01-01", "2026-12-31")]


def veri():
    fn = os.path.join(TMP, "veri.pkl"); os.makedirs(TMP, exist_ok=True)
    if os.path.exists(fn): return pd.read_pickle(fn)
    import yfinance as yf
    X = {}
    for t in ("^GSPC", "^VIX", "SPY"):
        d = yf.download(t, start="1988-01-01", auto_adjust=False, progress=False)
        d.columns = [c[0] if isinstance(c, tuple) else c for c in d.columns]; X[t] = d.dropna(subset=["Close"])
    pd.to_pickle(X, fn); return X


def ozellik(px, vix):
    c = px.Close; r = np.log(c).diff(); F = pd.DataFrame(index=c.index)
    F["lvix"] = np.log(vix.reindex(c.index).ffill())
    rv20 = r.rolling(20).std() * np.sqrt(252); F["lrv20"] = np.log(rv20)
    dn = r.clip(upper=0); F["lrvd20"] = np.log(np.sqrt((dn ** 2).rolling(20).mean() * 252) + 1e-4)
    F["lrvd60"] = np.log(np.sqrt((dn ** 2).rolling(60).mean() * 252) + 1e-4)
    F["vrp"] = F.lvix - np.log(100 * rv20)
    F["sma200"] = c / c.rolling(200).mean() - 1
    F["dd252"] = c / c.rolling(252).max() - 1
    F["maxdus20"] = r.rolling(20).min()
    F["r5"] = c / c.shift(5) - 1
    if "High" in px and (px.High > px.Low).mean() > 0.9:
        pk = (np.log(px.High / px.Low) ** 2) / (4 * np.log(2)); F["lpk20"] = np.log(np.sqrt(pk.rolling(20).mean() * 252) + 1e-4)
    else: F["lpk20"] = np.nan
    gel = pd.concat([c.shift(-k) for k in range(1, H + 1)], axis=1).min(axis=1)
    y = (gel <= ESIK * c).astype(float); y[c.shift(-H).isna()] = np.nan      # sonucu bilinmeyen son 20 seans: boş
    F["y"] = y; F["bit"] = pd.Series(c.index, index=c.index).shift(-H)      # sonucun kesinleştiği gün (t+20)
    return F


def ileri(F, kol, bas="2000-01-01"):
    P = pd.Series(np.nan, index=F.index); D = F.dropna(subset=kol)
    for yil in range(pd.Timestamp(bas).year, F.index[-1].year + 1):
        k = pd.Timestamp(f"{yil}-01-01")
        tr = D[(D.bit < k) & D.y.notna()]; te = D[(D.index >= k) & (D.index < pd.Timestamp(f"{yil + 1}-01-01"))]
        if len(te) == 0 or tr.y.nunique() < 2: continue
        mu, sd = tr[kol].mean(), tr[kol].std().replace(0, 1)
        m = LogisticRegression(C=1e6, max_iter=2000).fit((tr[kol] - mu) / sd, tr.y)
        P.loc[te.index] = m.predict_proba((te[kol] - mu) / sd)[:, 1]
    return P


def blok_bootstrap(d, blok=60, n=5000, tohum=7):
    """d: günlük Brier farkı dizisi. Hareketli blok bootstrap ortalama için %95 aralık."""
    d = np.asarray(d); N = len(d); rng = np.random.default_rng(tohum); k = int(np.ceil(N / blok)); m = np.empty(n)
    for i in range(n):
        s = rng.integers(0, N - blok + 1, k); m[i] = np.concatenate([d[j:j + blok] for j in s])[:N].mean()
    return np.percentile(m, [2.5, 97.5])


def degerlendir(F, P, ad_listesi, maske_ek=None, baslik=""):
    rows = []
    for dad, a, b in DONEM:
        m = (F.index >= a) & (F.index <= b) & F.y.notna() & P[ad_listesi].notna().all(axis=1)
        if maske_ek is not None: m &= maske_ek
        y = F.y[m]; bv = (P["M_VIX"][m] - y) ** 2
        for ad in ad_listesi:
            bm = (P[ad][m] - y) ** 2; d = (bv - bm).values
            lo, hi = blok_bootstrap(d) if ad != "M_VIX" else (np.nan, np.nan)
            rows.append(dict(donem=dad, model=ad, gun=int(m.sum()), olay_gun=int(y.sum()), siklik=round(y.mean(), 3), brier=round(bm.mean(), 4),
                             bss_vix=round(1 - bm.mean() / bv.mean(), 3), dBrier_x1e4=round(1e4 * d.mean(), 1),
                             ci_alt=round(1e4 * lo, 1), ci_ust=round(1e4 * hi, 1)))
    return pd.DataFrame(rows)


def kalibrasyon(F, P, ad, a="2000-01-01"):
    m = (F.index >= a) & F.y.notna() & P[ad].notna(); x = pd.DataFrame(dict(p=P[ad][m], y=F.y[m]))
    x["dilim"] = pd.qcut(x.p, 10, labels=False, duplicates="drop")
    return x.groupby("dilim").agg(n=("y", "size"), tahmin=("p", "mean"), gozlenen=("y", "mean")).round(3)


def olay_sayisi(F, a, b):
    """Olay başlangıcı sayısı: önceki gün olay değilken olay olan gün. Pencereler örtüşür; bağımsızlık iddiası yok."""
    y = F.y[(F.index >= a) & (F.index <= b)].dropna(); return int(((y == 1) & (y.shift(1) != 1)).sum())


def main():
    X = veri(); out = []; P_ = lambda *a: out.append(" ".join(str(x) for x in a))
    for seri, px in (("^GSPC", X["^GSPC"]), ("SPY", X["SPY"])):
        F = ozellik(px, X["^VIX"].Close)
        bilinen = F.y.dropna().index[-1]
        P_(f"\n######## {seri} · {F.index[0].date()}…{F.index[-1].date()} · sonucu bilinen son gün {bilinen.date()} · olay: 20 seansta kapanış ≤ %95")
        P = pd.DataFrame({ad: ileri(F, kol) for ad, kol in {**MODELLER, **ADAY}.items()})
        for dad, a, b in DONEM: P_(f"  {dad}: olay günü payı {F.y[(F.index>=a)&(F.index<=b)].mean():.3f}, olay başlangıcı sayısı {olay_sayisi(F, a, b)}")
        P_("\nANA KARŞILAŞTIRMA (ön kayıtlı). dBrier_x1e4 = (Brier_VIX − Brier_model)×10⁴, + = model VIX'ten iyi; ci = blok bootstrap %95 (60 seans, 5000)")
        T = degerlendir(F, P, list(MODELLER)); P_(T.to_string(index=False))
        m2020 = ~((F.index >= "2020-01-01") & (F.index <= "2020-12-31"))
        P_("\n2020 HARİÇ (ön kayıtlı tanım: tahmin günü 2020'de olanlar dışarıda)"); P_(degerlendir(F, P, list(MODELLER), m2020).to_string(index=False))
        # Duyarlılık (denetim #21): hedef penceresi 2020'ye değen günler de dışarıda (t ≤ 2020-12-31 ve t+20 ≥ 2020-01-01)
        m2020p = ~((F.index <= "2020-12-31") & (F.bit >= pd.Timestamp("2020-01-01"))).values
        T3 = degerlendir(F, P, list(MODELLER), m2020p)
        P_("\n2020 HARİÇ · PENCERE DAHİL (duyarlılık; t+1…t+20 2020'ye değen günler de dışarıda)"); P_(T3.to_string(index=False))
        t3 = T3[(T3.model == "M_ANA") & (T3.donem == "2000-2026")].iloc[0]
        P_(f"  c ölçütü pencere tanımıyla: BSS {t3.bss_vix} → {'tutar' if t3.bss_vix > 0 else 'tutmaz'}")
        a = T[(T.model == "M_ANA")]; t0 = a[a.donem == "2000-2026"].iloc[0]
        T2 = degerlendir(F, P, list(MODELLER), m2020); t2 = T2[(T2.model == "M_ANA") & (T2.donem == "2000-2026")].iloc[0]
        kosul = dict(a_aralik_0_disinda=bool(t0.ci_alt > 0), b_alt_donemlerin_hepsinde_iyi=bool((a[a.donem != "2000-2026"].dBrier_x1e4 > 0).all()),
                     c_2020_haric_bss_pozitif=bool(t2.bss_vix > 0))
        P_(f"\nÖN KAYITLI KARAR ({seri}): {kosul} → {'VIX’TEN İYİ' if all(kosul.values()) else 'VIX’TEN İYİ SAYILMAZ'}")
        for ad in ("M_VIX", "M_RV20", "M_ANA"):
            P_(f"\nKalibrasyon {ad} (2000-, 10 dilim):"); P_(kalibrasyon(F, P, ad).to_string())
        P_("\nADAY FİKİRLER (ayrı; ana karara girmez, çoklu deneme → şans payı var):")
        P_(degerlendir(F, P, ["M_VIX", "M_ANA"] + list(ADAY)).query("model not in ['M_VIX']").to_string(index=False))
        P.join(F[["y"]]).to_csv(os.path.join(SON, f"tahmin_{seri.strip('^').lower()}.csv.gz"), float_format="%.5f")
    open(os.path.join(SON, "sonuc.txt"), "w").write("\n".join(out) + "\n"); print("\n".join(out))


if __name__ == "__main__":
    main()
