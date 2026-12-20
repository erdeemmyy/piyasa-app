"""Denetim issue #19 madde 4: pozisyon kartı etiketi gerçek ağırlıkla çelişiyor mu, geçmişte kaç gün?
Ağırlık ve kural değişmez; yalnız etiket. Motor dosyaları okunur.

  python algoritma/denetim19/etiket_say.py [eski_dt_poz.py]

1. Canlı yol (yon.py: gün = busday_count, son 50/20 kapanış ortalaması), ^GSPC + büyüme-trend v1 sinyali, 1961-…
   Ekranın bugünkü eşlemesi (main app.js dtPoz 'kk') ile kart başlığı gerçek ağırlıkla çelişen günler sayılır.
2. Yeni dt_poz.etiket ile aynı günlerde çelişki kalmadığı ve ağırlığın eskisiyle bayt bayt aynı olduğu doğrulanır
   (eski dosya verilirse: git show origin/main:engine/dt_poz.py > /tmp/dt_poz_main.py)."""
import os, sys, importlib.util, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ALG = os.path.dirname(BURA); ENG = os.path.dirname(ALG); sys.path[:0] = [ALG, ENG]
import tara2 as T2, buyume_trend as BT, dt_poz

P = dt_poz.PAR["piyasa"]; A2 = round((1 - P["a"]) * 100); B2 = round((1 - P["a"] - P["b"]) * 100)


def ekran_kk(w, kod, azalt60, artti):
    """main docs/app.js dtPoz (piyasa, pz.length>2) eşlemesinin Python karşılığı."""
    w100 = round(w * 100); kk = kod
    if kod in ("dip_al", "dip_bekle", "donus") and azalt60 is False: kk = "tam"
    elif kod == "dip_al" and w100 < 100 and artti is False:
        kk = "tepe_dusus" if w100 == B2 else "tepe_azalt" if w100 == A2 else "bekle"
    return kk


def celisik(w, kk, ta):
    """Kart başlığı/metni gerçek durumla çelişiyor mu: w<1 iken 'tam'/'dönüş'/'bekleniyor'; w=1 iken azaltma; uyarı sürerken 'uyarı sona erdi'."""
    if w < 1 and kk in ("tam", "donus", "dip_bekle"): return "w<1 iken tam/dönüş"
    if w >= 1 and kk in ("tepe_azalt", "tepe_dusus", "bekle"): return "w=1 iken azaltma"
    if w < 1 and kk == "bekle" and ta: return "uyarı sürerken 'uyarı sona erdi'"
    return None


def yol(mod, c, idx, tepe, dip):
    d = {}; R = []
    for i in range(len(c)):
        g = int(np.busday_count("2000-01-03", str(idx[i].date())))
        lo = c[max(0, i - 49): i + 1]; lk = c[max(0, i - 19): i + 1]
        r = mod.adim(d, g, float(c[i]), float(lo.mean()), float(lk.mean()), bool(tepe[i]), bool(dip[i]), P["a"], P["b"], P["c"], P["K"])
        r["ta"] = (g - d.get("lt", -10 ** 9)) <= P["K"]; r["tepe"] = bool(tepe[i]); r["dip"] = bool(dip[i]); R.append(r)
    return pd.DataFrame(R, index=idx)


def main():
    G = T2.uzun_abd().Close.dropna(); u, kay = BT.unrate()
    tg, dg, *_ = BT.sinyaller(G, u, surum=1)
    print(f"^GSPC {G.index[0].date()} … {G.index[-1].date()}, {len(G)} seans, işsizlik kaynağı: {kay}")
    print(f"aynı gün tepe ve dip: {int((tg & dg).sum())} gün (büyüme-trend tanımında dip = … & ~tepe)")
    D = yol(dt_poz, G.values, G.index, tg.values, dg.values)
    D["kk"] = [ekran_kk(r.w, r.kod, r.azalt60, r.artti) for r in D.itertuples()]
    D["cel_eski"] = [celisik(r.w, r.kk, r.ta) for r in D.itertuples()]
    D["cel_yeni"] = [celisik(r.w, r.etiket, r.ta) for r in D.itertuples()]
    m = D.cel_eski.notna()
    print(f"\n1. BUGÜNKÜ EKRAN: çelişkili gün {int(m.sum())} / {len(D)}")
    for k, n in D.loc[m, "cel_eski"].value_counts().items(): print(f"   {k}: {n}")
    if m.any():
        print("   tarihler (w, kod, azalt60, artti → ekran):")
        for t, r in D[m].iterrows(): print(f"   {t.date()}  w={r.w:.3f} kod={r.kod} azalt60={r.azalt60} artti={r.artti} tepe_bugün={r.tepe} dip_bugün={r.dip} → '{r.kk}'  [{r.cel_eski}]")
    # ChatGPT'nin tam vakası: ilk azaltma günü (azalt60=False) ve kod dip_al, w<1
    v = (D.kod == "dip_al") & (D.w < 1) & (~D.azalt60)
    print(f"   issue vakası (w<1, kod=dip_al, azalt60=False): {int(v.sum())} gün")
    print(f"\n2. YENİ ETİKET: çelişkili gün {int(D.cel_yeni.notna().sum())}; etiket≠bugünkü ekran {int((D.etiket != D.kk).sum())} gün")
    for t, r in D[D.etiket != D.kk].iterrows(): print(f"   {t.date()}  w={r.w:.3f} ekran '{r.kk}' → etiket '{r.etiket}'")
    if len(sys.argv) > 1:
        sp = importlib.util.spec_from_file_location("dt_poz_eski", sys.argv[1]); E = importlib.util.module_from_spec(sp); sp.loader.exec_module(E)
        DE = yol(E, G.values, G.index, tg.values, dg.values)
        ayni = bool((DE.w.values == D.w.values).all() and (DE.kod.values == D.kod.values).all() and (DE.azalt60.values == D.azalt60.values).all() and (DE.artti.values == D.artti.values).all())
        print(f"\n3. Eski dt_poz ile w/kod/azalt60/artti bayt bayt aynı: {ayni} ({len(D)} gün)")
    # eski model sinyali yolu (yon.py ^GSPC_onceki) için tepe+dip aynı gün olabilir: sentetik rastgele sınama testte


if __name__ == "__main__":
    main()
