"""Denetim #10 sonrası öneri sınaması (koordinatör, 20 Ara 2026). Motor kuralı DEĞİŞMEZ; dt_poz.adim yalnız okunur, varyantlar burada kopya.
(1) Sorun: tepe uyarısı etkinken (son K günde tepe) adim()'in dip/dönüş bloğu ağırlığı yeniden 1'e (veya dip_al ile yukarı) çekebiliyor.
    buyume_trend'de dip = "kötü değil" (günlerin ~%85'i) olduğundan dmin uzun süre sıfırlanmaz ve dönüş teyidi kolayca doğru olur.
    D1: uyarı etkinken dönüş teyidi ve dip_al çalışmaz (tavan korunur).
    D2: uyarı etkinken yalnız dönüş teyidi çalışmaz (dip_al ile kademeli alım sürer).
(2) Ekran kodları (dip_al / dip_bekle / donus) gün payları ve gösterim koşulu adayları.
GSPC (T2.uzun_abd), sinyal BT.sinyaller (v1), işlem ertesi gün, 10 bp; nakit 0 ve ^IRX ile.
  python algoritma/adim_oneri.py"""
import os, sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, tara2 as T2, buyume_trend as BT, dt_poz

P = dt_poz.PAR["piyasa"]


def adim_v(d, i, c, mu, mk, tepe, dip, a, b, cc, K=10, don=0.03, varyant="mevcut"):
    """dt_poz.adim kopyası; varyant D1/D2 yalnız 'uyarı etkinken' dip/dönüş bloğunu kısar."""
    if varyant == "mevcut": return dt_poz.adim(d, i, c, mu, mk, tepe, dip, a, b, cc, K, don)
    cur = d.get('w', 1.0); kod = 'tam' if cur >= 1 else 'bekle'
    if tepe: d['lt'] = i
    if dip:
        if i - d.get('ld', -10 ** 9) > K: d['dmin'] = c
        d['ld'] = i
    ta = (i - d.get('lt', -10 ** 9)) <= K; da = (i - d.get('ld', -10 ** 9)) <= 2 * K
    if da: d['dmin'] = min(d['dmin'] if d.get('dmin') is not None else c, c)
    if ta:
        dus = bool(mu == mu and c < mu); hed = max(0.0, 1 - a - (b if dus else 0.0))
        if hed < cur: cur = hed
        d['azalt'] = True; kod = 'tepe_dusus' if (dus and b > 0) else 'tepe_azalt'
    elif d.get('azalt') and mu == mu and c > mu: cur = 1.0; d['azalt'] = False; kod = 'tam'
    donus = mk == mk and c > mk and c >= d['dmin'] * (1 + don) if d.get('dmin') is not None else False
    if cur < 1 and da:
        if donus and not ta: cur = 1.0; d['azalt'] = False; kod = 'donus'
        elif dip and not (ta and varyant == "D1"): cur = min(1.0, cur + cc * (1 - cur)); kod = 'dip_al'
    elif cur >= 1 and da and not ta:
        kod = 'donus' if donus else ('dip_al' if dip else 'dip_bekle')
    d['w'] = round(float(cur), 3); return dict(w=d['w'], kod=kod)


def calis(c, tepe, dip, varyant):
    s = pd.Series(c); mu = s.rolling(50, min_periods=25).mean().values; mk = s.rolling(20, min_periods=10).mean().values
    d = dict(w=1.0, lt=-10 ** 9, ld=-10 ** 9, dmin=None, azalt=False); W, KOD = [], []
    for i in range(len(c)):
        r = adim_v(d, i, float(c[i]), mu[i], mk[i], bool(tepe[i]), bool(dip[i]), P["a"], P["b"], P["c"], P["K"], varyant=varyant)
        W.append(r["w"]); KOD.append(r["kod"])
    return np.array(W), np.array(KOD)


def main():
    G = T2.uzun_abd(); c = G.Close; idx = c.index; u, _ = BT.unrate()
    tepe, dip, *_ = BT.sinyaller(c, u, surum=1); tv, dv = tepe.values, dip.values
    irx = veri._yf(["^IRX"], "1960-01-01")["^IRX"].Close; rf = (irx.reindex(idx).ffill().fillna(0).values / 100) / 252
    rg = np.r_[0.0, c.values[1:] / c.values[:-1] - 1]
    son3 = (idx[-1] - pd.Timedelta(days=365 * 3)).strftime("%Y-%m-%d")
    DON = [("1963-72", "1963-01-01", "1973-01-01"), ("1973-82", "1973-01-01", "1983-01-01"), ("1983-92", "1983-01-01", "1993-01-01"),
           ("1993-2000", "1993-01-01", "2001-01-01"), ("2001-13", "2001-01-01", "2014-01-01"), ("2014-26", "2014-01-01", None),
           ("son 3 yıl", son3, None), ("1990-2026", "1990-01-01", None), ("2001-2026", "2001-01-01", None)]
    ta = pd.Series(tv).rolling(P["K"] + 1, min_periods=1).max().astype(bool).values
    out = [f"Veri {idx[0].date()}…{idx[-1].date()} GSPC (fiyat endeksi), v1 sinyali, 10 bp, işlem ertesi gün."]
    R = {}
    for v in ("mevcut", "D1", "D2"):
        W, KOD = calis(c.values, tv, dv, v); ws = np.r_[1.0, 1.0, W[:-2]]
        R[v] = (W, KOD, T2.getiri(rg, W), T2.getiri(rg, W) + (1 - ws) * rf)
        m01 = idx >= "1990-01-01"
        out.append(f"{v}: uyarı etkin gün {int((ta & m01).sum())}, bunlarda w=1 {int((ta & m01 & (W >= 1)).sum())}, ort. w {W[ta & m01].mean():.3f}; "
                   f"w<1 gün payı (1990+) %{100*(W[m01] < 1).mean():.1f}")
    R["al-tut"] = (None, None, rg, rg)
    for nk, ad in ((2, "nakit 0"), (3, "nakit ^IRX")):
        out.append(f"\n=== {ad}: yıllık % / en büyük düşüş % / Sharpe ===")
        out.append("dönem | " + " | ".join(("al-tut", "mevcut", "D1", "D2")))
        for dn, a, b in DON:
            h = []
            for v in ("al-tut", "mevcut", "D1", "D2"):
                m = T2.donem(R[v][nk], idx, a, b); h.append(f"{m['yillik']:.2f} / {m['mdd']:.1f} / {m['sharpe']:.2f}")
            out.append(f"{dn} | " + " | ".join(h))
    # (2) ekran kodları: 1990+ gün payları ve gösterim koşulu adayları
    m01 = idx >= "1990-01-01"
    for v in ("mevcut", "D1"):
        W, KOD = R[v][0], R[v][1]
        pay = {k: 100 * np.mean(KOD[m01] == k) for k in ("tam", "tepe_azalt", "tepe_dusus", "bekle", "dip_al", "dip_bekle", "donus")}
        out.append(f"\n{v} kod payı (1990+): " + ", ".join(f"{k} %{x:.1f}" for k, x in pay.items()))
        dipk = np.isin(KOD, ["dip_al", "dip_bekle", "donus"])
        w60 = pd.Series(W < 1).rolling(60, min_periods=1).max().astype(bool).values
        t60 = pd.Series(tv).rolling(61, min_periods=1).max().astype(bool).values
        for ad, kos in (("yalnız w<1 iken", W < 1), ("son 60 seansta w<1 olduysa", w60), ("son 60 seansta tepe uyarısı olduysa", t60)):
            g = dipk & kos
            out.append(f"   gösterim '{ad}': dip/dönüş kodu gün payı %{100*g[m01].mean():.1f} (şimdi %{100*dipk[m01].mean():.1f}); "
                       f"dip_al %{100*(g & (KOD=='dip_al'))[m01].mean():.1f}, donus %{100*(g & (KOD=='donus'))[m01].mean():.1f}")
        # sonraki 60 seans getirisi: kod gösterildiği günler vs tüm günler
        f60 = pd.Series(c.values).shift(-60).values / c.values - 1
        for ad, g in (("tüm günler", np.ones(len(c), bool)), ("dip/dönüş kodu (şimdiki)", dipk), ("dip/dönüş + son 60 seansta w<1", dipk & w60), ("dip/dönüş + w<1", dipk & (W < 1))):
            k = g & m01 & ~np.isnan(f60)
            out.append(f"   sonraki 60 seans S&P getirisi, {ad}: ort %{100*np.nanmean(f60[k]):.2f}, artı %{100*np.mean(f60[k] > 0):.0f}, n={k.sum()}")
    # dün (son gün) durumu
    for v in ("mevcut", "D1"):
        out.append(f"son gün {idx[-1].date()} {v}: w={R[v][0][-1]}, kod={R[v][1][-1]}, tepe={bool(tv[-1])}, uyarı etkin={bool(ta[-1])}")
    print("\n".join(out)); open(os.path.join(T2.SON, "adim_oneri.txt"), "w").write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
