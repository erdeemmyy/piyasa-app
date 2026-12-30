"""#21 risk21bc bağımsız tekrarı: #60'taki IWM − SPY etkin log farkından piyasa payını (beta) ayır.
Hesaplar donem_tek_koruma_kontrol ile aynı (temiz RV ilk alarmı, taze 500 $, 20 başlangıç; 2016-19 ve 2021-25 ayrı; her tek yarım dönem kaldırılır).
Kendi Decimal defterimiz (ilk_alarm.defter2 ile aynı emir mantığı; nav'ı defter2 ile birebir denetlenir) gerçekleşen ağırlığı da verir:
  a[k] = k. işlemden (fiyat p[k+1]) SONRAKİ hisse payı; getiri g[k] = p[k+2]/p[k+1] − 1 (ertesi işlem fiyatına).
β_t = SPY'ye göre IWM eğimi, sabit terimli OLS, t'den ÖNCEKİ 252 günlük basit getiriler (t−252 … t−1); g[k] için β, getirinin bittiği gün (p[k+2]).
Ayrıştırma (×100, log puan): fark = log(IWM kural/IWM al-tut) − log(SPY kural/SPY al-tut)
  piyasa = Σ (Δa_IWM·β − Δa_SPY)·r_SPY  (Δa = kural payı − al-tut payı, aynı gün)    artık = fark − piyasa
  özgül = Σ Δa_IWM·(r_IWM − β·r_SPY)    maliyet = (net − brüt)_IWM − (net − brüt)_SPY, brüt = Σ log(1 + a·g) farkı    bileşik = artık − özgül − maliyet
Ölçüt (üçüncü taraf): artık > 0 hem kaldırmasız hem her tek kaldırmada, aynı ≥15/20 başlangıçta, İKİ dönemde de.
Çalıştır: python3 -I beta_ayristirma_kontrol.py yahoo.csv > ../sonuc/beta_ayristirma.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    T = runpy.run_path(os.path.join(BURA, "donem_tek_koruma_kontrol.py"), run_name="tek")
BT, gun, defter2, d, donemler = T["BT"], T["gun"], T["defter2"], T["d"], T["donemler"]
K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def defter_pay(fiyat, w, sabit=D("1.50"), oran=D("0.001")):
    nakit, q = D(500), D(0); nav = [500.]; pay = []; eski = None
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i]))); h = D(repr(float(w[i]))) if i < len(w) else D(0)
        if h != eski:
            fk = h * (nakit + q * f - sabit) - q * f; sg = 1 if fk > 0 else -1
            adet = (abs(fk) / (f * (1 + sg * oran * h))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = K(abs(adet) * f); nakit -= sg * br + K(sabit + oran * br); q += adet; eski = h
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi bakiye")
        v = nakit + q * f; nav.append(float(v)); pay.append(float(q * f / v))
    return np.array(nav), np.array(pay[:-1])          # son satıştan sonraki pay yok


# β: önceki 252 gün, sabit terimli OLS (np.linalg.lstsq), her sınama günü için ayrı
r = d[["SPY", "IWM"]].pct_change(fill_method=None)
ri = {t: i for i, t in enumerate(r.index)}


def beta(t):
    i = ri[t]; x = r.SPY.values[i - 252:i]; y = r.IWM.values[i - 252:i]
    assert len(x) == 252 and np.isfinite(x).all() and np.isfinite(y).all()
    A = np.c_[np.ones(252), x]; return np.linalg.lstsq(A, y, rcond=None)[0][1]


BETA = pd.Series({t: beta(t) for t in gun}, dtype=float)
t0 = gun[gun >= pd.Timestamp("2021")][0]; i0 = ri[t0]
print(f"β zamanlaması örneği {t0:%Y-%m-%d}: β = {BETA[t0]:.6f}, kullanılan getiriler {r.index[i0 - 252]:%Y-%m-%d} … {r.index[i0 - 1]:%Y-%m-%d} (t dahil değil); "
      f"t dahil edilseydi {np.polyfit(r.SPY.values[i0 - 251:i0 + 1], r.IWM.values[i0 - 251:i0 + 1], 1)[0]:.6f}")


def ayir(idx, w, h):
    out = {}
    for fon in ("IWM", "SPY"):
        p = d[fon].loc[idx].to_numpy(); g = p[2:] / p[1:-1] - 1
        nk, ak = defter_pay(p[1:], w); nh, ah = defter_pay(p[1:], h)
        assert np.array_equal(nk, defter2(p[1:], w)[0]) and len(ak) == len(g)
        out[fon] = dict(net=np.log(nk[-1] / nh[-1]), da=ak - ah, g=g, brut=(np.log1p(ak * g) - np.log1p(ah * g)).sum())
    I, S_ = out["IWM"], out["SPY"]; rs = S_["g"]; b = BETA.loc[idx].to_numpy()[2:]
    fark = I["net"] - S_["net"]; piy = ((I["da"] * b - S_["da"]) * rs).sum(); art = fark - piy
    ozg = (I["da"] * (I["g"] - b * rs)).sum(); mal = (I["net"] - I["brut"]) - (S_["net"] - S_["brut"])
    return 100 * np.array([fark, piy, art, ozg, mal, art - ozg - mal])


AD = ["fark", "piyasa", "artık", "özgül", "maliyet", "bileşik"]
for lo, hi in (("2016", "2019"), ("2021", "2025")):
    Zp = gun[(gun >= pd.Timestamp(lo)) & (gun <= pd.Timestamp(hi + "-12-31"))]; S = []
    for j in range(20):
        idx = Zp[j:]; n = len(idx) - 2; wt = kural_agirlik(BT.loc[idx].to_numpy()[:n])[0]; h = np.ones(n)
        S.append(dict(j=j, kald="kaldırmasız", **dict(zip(AD, ayir(idx, wt, h)))))
        for a, e in donemler(wt):
            w = wt.copy(); w[a:e] = 1.0; S.append(dict(j=j, kald=f"{idx[a + 1]:%Y-%m-%d}", **dict(zip(AD, ayir(idx, w, h)))))
    Tb = pd.DataFrame(S)
    print(f"\n#### {lo}-{hi}: {len(Tb)} senaryo; kaldırma başına başlangıç sayısı " + ", ".join(f"{k} {v}" for k, v in Tb.groupby("kald").size().items()))
    print("medyan (log puan ×100): " + " / ".join(AD))
    for k, g in Tb.groupby("kald"):
        print(f"   {k:12s} " + " / ".join(f"{v:+9.5f}" for v in g[AD].median()))
    print(f"her senaryoda artık > 0 olan başlangıç {int((Tb.groupby('j').artık.min() > 0).sum())}/20; kaldırmasız artık > 0 {int((Tb[Tb.kald == 'kaldırmasız'].artık > 0).sum())}/20; "
          f"toplam denetimi: en büyük |artık − özgül − maliyet − bileşik| {np.abs(Tb.artık - Tb.özgül - Tb.maliyet - Tb.bileşik).max():.1e}")

# Zamanlama duyarlılığı (yalnız kaldırmasız, 2021-25 ve 2016-19): β t dahil / payı bir gün geç kullanmak piyasa payını ne kadar oynatır.
BETA_T = pd.Series({t: np.polyfit(r.SPY.values[ri[t] - 251:ri[t] + 1], r.IWM.values[ri[t] - 251:ri[t] + 1], 1)[0] for t in gun})
print("\nzamanlama duyarlılığı, kaldırmasız piyasa payı medyanı: doğru / β t dahil (ileriye bakan) / pay bir gün geç (a[k−1])")
for lo, hi in (("2016", "2019"), ("2021", "2025")):
    Zp = gun[(gun >= pd.Timestamp(lo)) & (gun <= pd.Timestamp(hi + "-12-31"))]; v = []
    for j in range(20):
        idx = Zp[j:]; n = len(idx) - 2; wt = kural_agirlik(BT.loc[idx].to_numpy()[:n])[0]; h = np.ones(n); x = {}
        for fon in ("IWM", "SPY"):
            p = d[fon].loc[idx].to_numpy(); ak = defter_pay(p[1:], wt)[1]; ah = defter_pay(p[1:], h)[1]; x[fon] = (ak - ah, p[2:] / p[1:-1] - 1)
        rs = x["SPY"][1]; b0 = BETA.loc[idx].to_numpy()[2:]; b1 = BETA_T.loc[idx].to_numpy()[2:]; dI, dS = x["IWM"][0], x["SPY"][0]
        v.append([((dI * b0 - dS) * rs).sum(), ((dI * b1 - dS) * rs).sum(), ((dI[:-1] * b0[1:] - dS[:-1]) * rs[1:]).sum()])
    print(f"   {lo}-{hi}: " + " / ".join(f"{100 * z:+.5f}" for z in np.median(v, 0)))
