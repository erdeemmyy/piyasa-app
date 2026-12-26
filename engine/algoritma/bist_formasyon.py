"""Gece 22 Ara 2026 — hipotez: BIST'te ikili dip ve TOBO (ters omuz-baş-omuz) kırılımı sonraki getiriyi ayırıyor mu?

  python algoritma/bist_formasyon.py bist|abd            (tam çalışma; abd = parametre değiştirmeden başka piyasada doğrulama)
  python algoritma/bist_formasyon.py bist --nedensel     (ileriye bakış denetimi: kesik veriyle aynı sinyal çıkıyor mu)

ÖN KAYIT (sonuç görülmeden yazıldı)
- Tespit: main'deki engine/formasyon.py (b9cb9ba) double_bottoms ve inverse_head_shoulders, varsayılan ayarlar, zigzag k=2,5. Fonksiyonlar değişmez.
  Kaçınma tarafı (ikincil): double_tops_bear, head_shoulders_bear.
- Sinyal günü = max(kırılım günü, son pivotun zigzag onay günü). Kırılım onaydan önce geldiyse formasyon o gün henüz bilinmez.
- Giriş: sinyalin ertesi seansının açılışı. Çıkış: girişten sonraki 20. / 60. seansın kapanışı (giriş seansı 1. seans).
- Ölçü 1 (FARK): aynı giriş gününde bütün evrenin aynı getirisinin ortalamasından fark. Piyasa ve kur etkisi düşer.
- Ölçü 2 (EŞLENİK): aynı gün, son 20 günlük getirisi ve 120 günlük zirveye uzaklığı en yakın 5 hisseden fark (son 5 seansta aynı tip sinyali
  olmayanlar). Formasyonun, sıradan bir 'yükselen hisse'ye göre ne kattığını ölçer.
- t: olaylar takvim bloklarında kümelenir (20g: 2 aylık, 60g: 6 aylık blok).
- Yarılar: BIST 2011-18 / 2019-26, ABD 2003-13 / 2014-26. 1. yarıya yalnız sonucu sınırdan önce biten olaylar girer; aşanlar hiçbir yarıya girmez.
- Şans payı: ikili dip 27 ayar (tolerans × en az yükseklik × k), TOBO 9 ayar (tolerans × k). En iyi ayar 1. yarıda seçilir, 2. yarıda ölçülür;
  aile ortalaması da verilir.
- 'Çalışıyor' demek için: varsayılan ayarda iki yarıda da FARK ve EŞLENİK 20g artı, tüm dönem FARK t ≥ 2,5 ve aile ortalaması iki yarıda da artı.
  Ek bilgi (karar ölçütü değil): kırılım günü hacmi ≥ 1,5 × 50 günlük ortalama olanlar.
- BIST fiyatı TL, bist_kod temizle() ile (Yahoo bölünme hataları). Evren bugünün listesi: batan şirketler yok (hayatta kalma yanlılığı).
Motor dosyası değiştirilmez."""
import os, subprocess, sys, time, types, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from multiprocessing import Pool
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri
from rs_puan import evren
SON = os.path.join(BURA, "sonuclar"); KAYNAK = "b9cb9ba"
TIPLER = ("İkili dip", "TOBO", "İkili tepe", "OBO")
VARS = dict(zip(TIPLER, ("t0.03_h0.08_k2.5", "t0.04_k2.5", "t0.03_h0.08_k2.5", "t0.04_k2.5")))
UFUK = (20, 60)


def _formasyon():
    """main'deki formasyon.py (bu dalda eski sürüm var; kopyalamak yerine sabit sürümden okunur)."""
    r = subprocess.run(["git", "show", f"{KAYNAK}:engine/formasyon.py"], cwd=ENG, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"{KAYNAK} sürümü okunamadı (git fetch origin main gerekir): {r.stderr.strip()}")
    m = types.ModuleType("formasyon_main"); exec(compile(r.stdout, "formasyon.py", "exec"), m.__dict__); return m


F = _formasyon()


def zigzag_onay(df, k):
    """formasyon.zigzag ile aynı pivotlar + her pivotun onaylandığı mum. Aynılık _hisse içinde denetlenir."""
    a = F.atr(df).bfill().values; hi, lo = df.High.values, df.Low.values
    piv, onay, tr, ei, ep = [], [], 0, 0, hi[0]
    for i in range(1, len(df)):
        if tr >= 0:
            if hi[i] > ep: ei, ep = i, hi[i]
            elif ep - lo[i] > k * a[i]:
                piv.append((ei, ep, "H")); onay.append(i); tr, ei, ep = -1, i, lo[i]
        if tr == -1:
            if lo[i] < ep: ei, ep = i, lo[i]
            elif hi[i] - ep > k * a[i]:
                piv.append((ei, ep, "L")); onay.append(i); tr, ei, ep = 1, i, hi[i]
    return piv, onay


def _sinyal(df, hepsi=True):
    """[(tip, ayar, sinyal mumu, kırılım mumu)]; aynı gün aynı tip ve ayar tek kayıt."""
    out = set()
    for k in ((2.0, 2.5, 3.0) if hepsi else (2.5,)):
        pv, on = zigzag_onay(df, k)
        if pv != F.zigzag(df, k=k): raise AssertionError("zigzag kopyası motorla aynı değil")
        o = {p[0]: c for p, c in zip(pv, on)}
        isler = [("İkili dip", f"t{t:.2f}_h{h:.2f}_k{k}", F.double_bottoms, dict(tol=t, min_height=h))
                 for t in ((.02, .03, .04) if hepsi else (.03,)) for h in ((.06, .08, .12) if hepsi else (.08,))]
        isler += [("TOBO", f"t{t:.2f}_k{k}", F.inverse_head_shoulders, dict(tol=t)) for t in ((.03, .04, .05) if hepsi else (.04,))]
        if k == 2.5: isler += [("İkili tepe", VARS["İkili tepe"], F.double_tops_bear, {}), ("OBO", VARS["OBO"], F.head_shoulders_bear, {})]
        for tip, ad, fn, kw in isler:
            for p in fn(df, pv, **kw):
                b = p["kirilim_idx"]
                if b is not None: out.add((tip, ad, max(int(b), o[p["sag"]]), int(b)))
    return sorted(out)


_G = {}


def _hisse(t):
    d = _G["HS"][t]; v50 = d.Volume.rolling(50).mean().shift(1).values; V = d.Volume.values
    return [(t, tip, ad, d.index[s], bool(v50[b] > 0 and V[b] >= 1.5 * v50[b])) for tip, ad, s, b in _sinyal(d)]


def hazirla(piy):
    ev, bas, bolme, end, ilk = evren(piy); fn = os.path.join(veri.VERI, f"formasyon_{piy}.pkl")
    if os.path.exists(fn): return (*pd.read_pickle(fn), bas, bolme)
    ham = veri._yf(ev, ilk); x = veri._yf([end], ilk)[end]
    if piy == "bist":
        sys.path.insert(0, os.path.join(ENG, "bist_kod")); from bist import veri as bv
        T, kayit = bv.temizle(pd.concat(ham, axis=1)); print(f"  temizleme: {len(kayit)} düzeltme")
        ham = {t: T[t] for t in T.columns.get_level_values(0).unique()}
    HS = {t: d.reindex(d.index.intersection(x.index)).dropna(subset=["Close"]) for t, d in ham.items()}
    HS = {t: d.assign(Volume=d.Volume.fillna(0)) for t, d in HS.items() if len(d) > 300}
    os.makedirs(veri.VERI, exist_ok=True); pd.to_pickle((HS, x), fn); return HS, x, bas, bolme


def nedensel(HS, n=200):
    """Rastgele sinyallerde veri sinyal gününde kesilir: sinyal o gün var olmalı, bir gün önce kesilince olmamalı."""
    r = np.random.default_rng(7); T = sorted(HS); say = var = erken = 0
    while say < n:
        t = T[r.integers(len(T))]; S = _sinyal(HS[t], hepsi=False)
        if not S: continue
        q = S[r.integers(len(S))]; s = q[2]; say += 1
        var += q in _sinyal(HS[t].iloc[:s + 1], hepsi=False); erken += q in _sinyal(HS[t].iloc[:s], hepsi=False)
    print(f"  nedensellik: {say} örnek; sinyal gününde bulunan {var}, bir gün önce bulunan {erken}")
    if var != say or erken: raise SystemExit("İLERİYE BAKIŞ ya da tutarsızlık var")


def olc(HS, x, E, tur):
    """Olaylara giriş günü, getiriler, evren ve eşlenik farkları."""
    ix = x.index; al = lambda a: pd.DataFrame({t: d[a] for t, d in HS.items()}).reindex(ix)
    C, O = al("Close"), al("Open"); Cf = C.ffill(limit=5); kol = {t: j for j, t in enumerate(C.columns)}
    r20 = (Cf / Cf.shift(20) - 1).values; uz = (Cf / Cf.rolling(120, min_periods=100).max() - 1).values
    G = {h: (Cf.shift(-h) / O.shift(-1) - 1).clip(-.95, 3).values for h in UFUK}      # satır = sinyal günü; giriş ertesi açılış
    ORT = {h: np.nanmean(G[h], axis=1) for h in UFUK}
    E = E.copy(); E["i"] = ix.get_indexer(E.tarih); E["j"] = E.t.map(kol)
    sin = {}
    for tip, Y in E.groupby("tip"):
        S = np.zeros(C.shape, bool); S[Y.i.values, Y.j.values] = True; sin[tip] = S
    for h in UFUK:
        E[f"g{h}"] = G[h][E.i, E.j]; E[f"fark{h}"] = E[f"g{h}"] - ORT[h][E.i]
        E[f"bit{h}"] = [ix[i + h] if i + h < len(ix) else pd.NaT for i in E.i]
    es = {h: np.full(len(E), np.nan) for h in UFUK}; bellek = {}
    for n, (i, j, tip) in enumerate(zip(E.i, E.j, E.tip)):
        if (i, j, tip) not in bellek:
            yak = sin[tip][max(0, i - 4):i + 1].any(axis=0); a, b = r20[i], uz[i]
            m = ~yak & np.isfinite(a) & np.isfinite(b) & np.isfinite(G[20][i]); m[j] = False
            if m.sum() < 25 or not (np.isfinite(a[j]) and np.isfinite(b[j])): bellek[i, j, tip] = None
            else:
                u = ((a - a[j]) / np.std(a[m])) ** 2 + ((b - b[j]) / np.std(b[m])) ** 2; u[~m] = np.inf; bellek[i, j, tip] = np.argpartition(u, 5)[:5]
        q = bellek[i, j, tip]
        if q is not None:
            for h in UFUK:
                w = G[h][i, q]
                if np.isfinite(w).any(): es[h][n] = np.nanmean(w)
    for h in UFUK: E[f"es{h}"] = E[f"g{h}"] - es[h]
    return E.drop(columns=["i", "j"])


def ort_t(s, tar, ay):
    s = s.dropna()
    if len(s) < 20: return np.nan, np.nan
    b = (tar.loc[s.index].dt.year * 12 + tar.loc[s.index].dt.month - 1) // ay; e = (s - s.mean()).groupby(b).sum(); m = len(e)
    se = np.sqrt((e ** 2).sum() * m / (m - 1)) / len(s) if m > 2 else np.nan
    return 100 * s.mean(), s.mean() / se


def ozet(E, bolme):
    sat = []
    for (tip, ad), Y in E.groupby(["tip", "ayar"]):
        for hac, Z in (("hepsi", Y), ("hacimli", Y[Y.hacim])):
            for don in ("tümü", "1. yarı", "2. yarı"):
                r = dict(tip=tip, ayar=ad, hacim=hac, donem=don)
                for h in UFUK:
                    m = {"tümü": Z.tarih.notna(), "1. yarı": Z[f"bit{h}"] < bolme, "2. yarı": Z.tarih >= bolme}[don]
                    W = Z[m]
                    if h == 20: r["n"] = int(W.fark20.notna().sum())
                    for o in ("fark", "es"): r[f"{o}{h}"], r[f"{o}{h}_t"] = ort_t(W[f"{o}{h}"], W.tarih, 2 if h == 20 else 6)
                    if h == 20 and len(W): r["arti20"] = 100 * (W.fark20.dropna() > 0).mean()
                sat.append(r)
    return pd.DataFrame(sat).round(2)


def main():
    piy = sys.argv[1] if len(sys.argv) > 1 else "bist"; t0 = time.time()
    HS, x, bas, bolme = hazirla(piy); print(f"{piy}: {len(HS)} hisse, son veri {x.index[-1].date()} ({time.time()-t0:.0f} sn)", flush=True)
    if "--nedensel" in sys.argv: nedensel(HS); return
    _G["HS"] = HS
    with Pool(4) as p: R = p.map(_hisse, sorted(HS), chunksize=4)
    E = pd.DataFrame([r for rr in R for r in rr], columns=["t", "tip", "ayar", "tarih", "hacim"]); E = E[E.tarih >= bas].reset_index(drop=True)
    E = olc(HS, x, E, piy); E = E[E.fark20.notna()]
    O = ozet(E, bolme); O.to_csv(os.path.join(SON, f"formasyon_{piy}_ozet.csv"), index=False)
    var = E[E.ayar == E.tip.map(VARS)]; var.round(5).to_csv(os.path.join(SON, f"formasyon_{piy}_olay.csv.gz"), index=False, date_format="%Y-%m-%d")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    print(O[O.ayar == O.tip.map(VARS)].drop(columns="ayar").to_string(index=False))
    for tip in ("İkili dip", "TOBO"):
        Q = O[(O.tip == tip) & (O.hacim == "hepsi")].pivot(index="ayar", columns="donem", values=["fark20", "es20", "fark60", "es60"])
        for o in ("fark20", "es20", "fark60", "es60"):
            q = Q[o].dropna(); s = q["1. yarı"].idxmax()
            print(f"  {tip} {o}: aile ort 1y {q['1. yarı'].mean():+.2f} / 2y {q['2. yarı'].mean():+.2f}; artı ayar {int((q['1. yarı']>0).sum())}, {int((q['2. yarı']>0).sum())} / {len(q)}; 1y'de seçilen {s}: {q.loc[s,'1. yarı']:+.2f} → {q.loc[s,'2. yarı']:+.2f}")
    v = var[var.tip.isin(["İkili dip", "TOBO"])]
    print((100 * v.pivot_table(index=v.tarih.dt.year, columns="tip", values=["fark20", "es20"])).round(1).to_string()); print(f"  bitti {time.time()-t0:.0f} sn")


if __name__ == "__main__":
    main()
