"""Gece 23 Ara 2026 — hipotez: BIST'te ZAYIF / BEKLE uyarısı, ikili tepe ya da OBO kırılımıyla aynı anda gelince daha mı güçlü?

  python algoritma/zayif_formasyon.py bist|abd             (tam çalışma; abd = parametre değiştirmeden başka piyasada doğrulama)
  python algoritma/zayif_formasyon.py bist --denetim       (ön eleme ve ileriye bakış denetimi; getiri hesaplamaz)

ÖN KAYIT (sonuç görülmeden yazıldı)
- Formasyon: bist_formasyon.py ile aynı (main formasyon.py, varsayılan ayar), sinyal = kırılım ve son pivot onayının sonrası.
  ZAYIF: motorun wl_analyze.analyze() sınıfı, sinyal gününe kadarki 320 günlük veriyle (wl_sinif.py ile aynı çağrı).
- Giriş ertesi seansın açılışı, çıkış 20. / 60. seansın kapanışı. Yarılar ve sınır kuralı bist_formasyon.py ile aynı.
- Soru, 'ikisi birden eksi mi' değil: BİRLİKTE − YALNIZ ZAYIF. Aynı gün ZAYIF olan ama son 20 seansta formasyon sinyali olmayan hisselerin
  ortalamasından fark. Böylece ZAYIF'ın zaten bilinen etkisi düşer. O gün en az 5 böyle hisse yoksa olay sayılmaz.
- ANA ölçü: 20 günlük getirinin aynı günkü bütün evren içindeki yüzdelik sırası (uç değere dayanıklı); yanında ortalama getiri farkı (puan).
- ANA örneklem: ikili tepe ve OBO birlikte (aynı hisse aynı gün tek kayıt). Tip tip sonuç ikincil.
- EŞLENİK: aynı gün yalnız ZAYIF olanlardan, son 20 günlük getirisi ve 120 günlük zirveye uzaklığı en yakın 3 hisse.
- t: takvim bloklarında kümeli (20g: 2 aylık, 60g: 6 aylık).
- Sağlamlık (IZGARA): wl_sinif kaydındaki 20 günde bir tarihlerde ZAYIF olanlar; son N seansta (N = 5, 10, 20, 40) formasyon sinyali olan − olmayan,
  aynı tarih içinde. 36 formasyon ayarı × 4 N = 144 hücre; aile ortalaması ve eksi hücre sayısı. Şans payı: varsayılan ayar, N=20 için etiket her
  tarihte ZAYIF hisseler arasında 5.000 kez karıştırılır (tek yanlı p, tüm dönem sıra farkı).
- 'Daha güçlü' demek için hepsi: ana ölçüde ve getiri farkında iki yarı da eksi, tüm dönem sıra farkı t ≤ −2,5, EŞLENİK iki yarıda eksi,
  ızgara ailesinin ortalaması iki yarıda eksi ve karıştırma p < 0,05. Bir tanesi bile tutmazsa bağlanmaz.
- Uyarı: evren bugünün listesi (batan şirket yok); wl_analyze ayı formasyonunu zaten görüp puanı 10 düşürüyor, yani iki ölçü bağımsız değil.
Motor dosyası değiştirilmez."""
import os, sys, time
import numpy as np, pandas as pd
from multiprocessing import Pool
import bist_formasyon as B
from bist_formasyon import SON, VARS, UFUK, ort_t
from bist_formasyon_ek import _aile
import veri
TIP = ("İkili tepe", "OBO"); ZAYIF = "ZAYIF / BEKLE"; PENCERE = 320; NLER = (5, 10, 20, 40); EN_AZ = 5


def on_eleme(d):
    """ZAYIF için gerekli koşul (wtrend_dn): haftalık kapanış < SMA40 ve SMA40 dört hafta öncesinin altında. analyze() yalnız burada çağrılır."""
    hf = d.index.to_period("W-FRI"); w = d.Close.groupby(hf).last().values; no = pd.factorize(hf)[0]; c = d.Close.values
    k = np.r_[0.0, np.cumsum(w)]; out = np.zeros(len(d), bool)
    for i, h in enumerate(no):
        if h < 44: continue
        simdi = (k[h] - k[h - 39] + c[i]) / 40; once = (k[h - 3] - k[h - 43]) / 40
        out[i] = c[i] < simdi * (1 + 1e-9) and simdi < once * (1 + 1e-9)
    return out


def sinif(t, d, tar, x3):
    from wl_analyze import analyze
    w = d.loc[:tar]
    if len(w) < 270 or w.index[-1] < tar - pd.Timedelta(days=7): return None
    return analyze(t, w.iloc[-PENCERE:], qqq3=float(x3.get(tar, 0.0)))["cls"]


_G = {}


def _zayif_gunler(t):
    """[(tarih, ZAYIF mı)] — hisse o gün işlem gördüyse ve en az 270 günlük verisi varsa."""
    d = _G["HS"][t]; d = d[d.Close > 0]; on = pd.Series(on_eleme(d), index=d.index); out = []
    for tar in _G["gun"]:
        if tar not in on.index or d.index.get_loc(tar) < 269: continue
        out.append((tar, t, bool(on[tar]) and sinif(t, d, tar, _G["x3"]) == ZAYIF))
    return out


def havuz(f, L):
    with Pool(4) as p: return [r for rr in p.map(f, L, chunksize=2) for r in rr]


def matris(HS, x):
    ix = x.index; al = lambda a: pd.DataFrame({t: HS[t][a] for t in sorted(HS)}).reindex(ix)
    C, O = al("Close"), al("Open"); Cf = C.ffill(limit=5)
    G = {h: (Cf.shift(-h) / O.shift(-1) - 1).clip(-.95, 3) for h in UFUK}
    S = {h: 100 * (G[h].rank(axis=1, pct=True) - .5) for h in UFUK}
    return ix, list(C.columns), {h: G[h].values for h in UFUK}, {h: S[h].values for h in UFUK}, (Cf / Cf.shift(20) - 1).values, (Cf / Cf.rolling(120, min_periods=100).max() - 1).values


def yarilar(E, h, bolme):
    return (("tümü", E), ("1. yarı", E[E[f"bit{h}"] < bolme]), ("2. yarı", E[E.tarih >= bolme]))


def denetim(HS, x, x3):
    r = np.random.default_rng(23); T = sorted(HS); z = kac = n = 0; ileri = 0
    while n < 1500:
        t = T[r.integers(len(T))]; d = HS[t]; d = d[d.Close > 0]
        if len(d) < 400: continue
        i = int(r.integers(300, len(d))); c = sinif(t, d, d.index[i], x3); on = on_eleme(d); n += 1; z += c == ZAYIF; kac += c == ZAYIF and not on[i]
        if n % 5 == 0: ileri += on[i] != on_eleme(d.iloc[:i + 1])[-1]
    print(f"  {n} rastgele hisse-gün: ZAYIF {z}; ön elemenin kaçırdığı {kac}; kesik veriyle değişen ön eleme {ileri}/{n//5}")
    if kac or ileri: raise SystemExit("ön eleme güvenilir değil")


def olay_sinama(E, Z, M, bolme):
    """E: varsayılan ayar sinyalleri (t, tip, tarih). Z: olay günlerindeki ZAYIF bilgisi."""
    ix, kol, G, S, r20, uz = M; no = {t: j for j, t in enumerate(kol)}
    FM = np.zeros((len(ix), len(kol)), bool); FM[ix.get_indexer(E.tarih), E.t.map(no)] = True
    ZD = {}
    for tar, Y in Z[Z.z].groupby("tarih"): ZD[tar] = np.array([no[t] for t in Y.t])
    sat = []
    for (tar, t), Y in E.groupby(["tarih", "t"]):
        i, j = ix.get_loc(tar), no[t]; zl = ZD.get(tar, np.array([], int))
        if j not in zl: continue
        yal = np.array([q for q in zl if not FM[max(0, i - 19):i + 1, q].any() and np.isfinite(G[20][i, q])], int)
        if len(yal) < EN_AZ or not np.isfinite(G[20][i, j]): continue
        r = dict(tarih=tar, t=t, tipler="+".join(sorted(set(Y.tip))), kontrol=len(yal))
        u = np.abs(r20[i, yal] - r20[i, j]) / (np.nanstd(r20[i, yal]) + 1e-9) + np.abs(uz[i, yal] - uz[i, j]) / (np.nanstd(uz[i, yal]) + 1e-9)
        es = yal[np.argsort(np.where(np.isfinite(u), u, np.inf))[:3]] if np.isfinite(u).sum() >= 3 else None
        for h in UFUK:
            r[f"bit{h}"] = ix[i + h] if i + h < len(ix) else pd.NaT
            for ad, A in (("g", G[h]), ("s", S[h])):
                kon = A[i, yal]; r[f"{ad}{h}"] = A[i, j]; r[f"{ad}{h}_fark"] = A[i, j] - np.nanmean(kon) if np.isfinite(kon).any() else np.nan
                r[f"{ad}{h}_es"] = A[i, j] - np.nanmean(A[i, es]) if es is not None and np.isfinite(A[i, es]).any() else np.nan
        sat.append(r)
    K = pd.DataFrame(sat); out = []
    for ad, Y in (("birlikte", K), *((tp, K[K.tipler.str.contains(tp)]) for tp in TIP)):
        for h in UFUK:
            for don, W in yarilar(Y, h, bolme):
                r = dict(orneklem=ad, ufuk=h, donem=don, n=int(W[f"g{h}_fark"].notna().sum()))
                for o in ("s", "g"):
                    for e in ("fark", "es"):
                        m, tt = ort_t(W[f"{o}{h}_{e}"] / (100 if o == "s" else 1), W.tarih, 2 if h == 20 else 6); r[f"{o}_{e}"], r[f"{o}_{e}_t"] = m, tt
                out.append(r)
    return K, pd.DataFrame(out).round(2)


def izgara(AE, M, piy, bolme):
    """ZAYIF kayıtlarında (20 günde bir) son N seansta formasyon olan − olmayan. Getiri: ertesi açılıştan 20. seans kapanışı."""
    ix, kol, G, S, *_ = M; no = {t: j for j, t in enumerate(kol)}
    W = pd.read_csv(os.path.join(SON, f"wl_sinif_{piy}_kayit.csv.gz"), parse_dates=["tarih"]); W = W[(W.cls == ZAYIF) & W.t.isin(no) & W.tarih.isin(ix)]
    W = W.assign(i=ix.get_indexer(W.tarih), j=W.t.map(no)); W["s"], W["g"] = S[20][W.i, W.j], 100 * G[20][W.i, W.j]; W = W[W.s.notna() & W.g.notna()]
    W["bit20"] = [ix[i + 20] if i + 20 < len(ix) else pd.NaT for i in W.i]; W = W.reset_index(drop=True)
    def fark(V, f):       # tarih başına (olan − olmayan) farkının, olan sayısıyla ağırlıklı ortalaması
        A = V.assign(f=f).groupby(["i", "f"])[["s", "g"]].mean().unstack().dropna(); n = V.assign(f=f).groupby("i").f.sum().reindex(A.index)
        return [((A[o][True] - A[o][False]) * n).sum() / n.sum() for o in ("s", "g")] + [int(n.sum())] if len(A) else [np.nan, np.nan, 0]
    sat = []; VF = {}
    for (tip, ad), Y in AE.groupby(["tip", "ayar"]):
        F0 = np.zeros((len(ix), len(kol)), np.int32); F0[ix.get_indexer(Y.tarih), Y.t.map(no)] = 1; cs = np.vstack([np.zeros((1, len(kol)), np.int32), F0.cumsum(0)])
        for N in NLER:
            f = (cs[W.i + 1, W.j] - cs[np.maximum(0, W.i + 1 - N), W.j]) > 0
            if ad == VARS[tip]: VF[N] = VF.get(N, False) | f
            for don, m in (("tümü", W.tarih.notna()), ("1. yarı", W.bit20 < bolme), ("2. yarı", W.tarih >= bolme)):
                a, b, n = fark(W[m], f[m.values]); sat.append(dict(tip=tip, ayar=ad, N=N, donem=don, n=n, s_fark=a, g_fark=b))
    O = pd.DataFrame(sat).round(3); r = np.random.default_rng(2312); son, p = {}, {}
    # karıştırma: her tarihte 'olan' sayısı sabit; istatistik fark() ile aynı. Ön kayıtlı olan N=20; diğer N'ler sonuçtan sonra eklendi (bilgi).
    for N in (20, 5, 10, 40):
        vf = VF[N]; son[N] = {don: fark(W[m], vf[m.values]) for don, m in (("tümü", W.tarih.notna()), ("1. yarı", W.bit20 < bolme), ("2. yarı", W.tarih >= bolme))}
        T = np.zeros(5000); top = 0
        for ii in W.groupby("i").indices.values():
            k = int(vf[ii].sum()); m = len(ii)
            if k == 0 or k == m: continue
            v = W.s.values[ii]; a = v[np.argsort(r.random((5000, m)), axis=1)[:, :k]].sum(1); T += k * (a / k - (v.sum() - a) / (m - k)); top += k
        p[N] = (1 + (T / top <= son[N]["tümü"][0]).sum()) / 5001
    return O, son, p


def main():
    piy = sys.argv[1] if len(sys.argv) > 1 else "bist"; t0 = time.time(); HS, x, bas, bolme = B.hazirla(piy); x3 = x.Close / x.Close.shift(63) - 1
    print(f"{piy}: {len(HS)} hisse, son veri {x.index[-1].date()}", flush=True)
    if "--denetim" in sys.argv: denetim(HS, x, x3); return
    B._G["HS"] = HS; fn = os.path.join(veri.VERI, f"zayif_formasyon_{piy}.pkl")
    if os.path.exists(fn): AE, Z = pd.read_pickle(fn)
    else:
        AE = pd.DataFrame(havuz(_aile, sorted(HS)), columns=["t", "tip", "ayar", "tarih", "hacim"]); AE = AE[(AE.tarih >= bas) & AE.tarih.isin(x.index)].reset_index(drop=True)
        E = AE[AE.ayar == AE.tip.map(VARS)]; _G.update(HS=HS, x3=x3)
        ol = {t: set(Y.tarih) for t, Y in E.groupby("t")}; _G["ol"] = ol
        z0 = pd.DataFrame(havuz(_olay_zayif, sorted(ol)), columns=["tarih", "t", "z"]); _G["gun"] = sorted(z0[z0.z].tarih.unique())
        print(f"  olay {len(z0)}, sinyal gününde ZAYIF {int(z0.z.sum())}, kontrol günü {len(_G['gun'])} ({time.time()-t0:.0f} sn)", flush=True)
        Z = pd.DataFrame(havuz(_zayif_gunler, sorted(HS)), columns=["tarih", "t", "z"]); pd.to_pickle((AE, Z), fn)
    M = matris(HS, x); E = AE[AE.ayar == AE.tip.map(VARS)]
    K, O = olay_sinama(E, Z, M, bolme); O.to_csv(os.path.join(SON, f"zayif_formasyon_{piy}_ozet.csv"), index=False); K.round(5).to_csv(os.path.join(SON, f"zayif_formasyon_{piy}_olay.csv.gz"), index=False, date_format="%Y-%m-%d")
    A, son, p = izgara(AE, M, piy, bolme); A.to_csv(os.path.join(SON, f"zayif_formasyon_{piy}_izgara.csv"), index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); print(O.to_string(index=False))
    b = K.groupby("tarih")[["s20", "g20"]].mean(); print(f"  birlikte olanların ham 20g sırası {K.s20.mean():+.2f}, kontrol başına ort. {K.kontrol.mean():.0f} hisse, {len(b)} gün")
    for o in ("s_fark", "g_fark"):
        for N in (*NLER, None):
            q = A if N is None else A[A.N == N]; d = {k: q[q.donem == k][o].dropna() for k in ("1. yarı", "2. yarı")}
            print(f"  ızgara {o} N={N or 'hepsi'}: aile ort " + " / ".join(f"{v.mean():+.2f} (eksi {int((v<0).sum())}/{len(v)})" for v in d.values()))
    for N in son: print(f"  ızgara varsayılan N={N}{'' if N == 20 else ' (ek)'} [sıra, getiri, n]:", {k: [round(float(q), 2) for q in v] for k, v in son[N].items()}, f"karıştırma p={p[N]:.4f}")
    y = K.groupby(K.tarih.dt.year).agg(n=("s20", "size"), s=("s20_fark", "mean"), g=("g20_fark", "mean")); print("  yıl yıl (n, sıra farkı, getiri farkı):", "; ".join(f"{i} {int(v.n)} {v.s:+.1f} {100*v.g:+.1f}" for i, v in y.iterrows()))
    print(f"  bitti {time.time()-t0:.0f} sn")


def _olay_zayif(t):
    d = _G["HS"][t]; d = d[d.Close > 0]; on = pd.Series(on_eleme(d), index=d.index)
    return [(g, t, bool(on.get(g, False)) and sinif(t, d, g, _G["x3"]) == ZAYIF) for g in sorted(_G["ol"][t])]


if __name__ == "__main__":
    main()
