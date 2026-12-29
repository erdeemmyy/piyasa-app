"""#21 denetimi · ChatGPT risk21c 500 $ hesabının bağımsız tekrarı (Decimal).
Çalıştır: python3 -I hesap500.py yahoo.csv pred21c.csv  (yahoo.csv = 87303024:engine/piyasa_yonu/data/yahoo.csv, pred21c.csv = risk21c.py çıktısı)
Kural risk21c ile aynı: 20 seansta bir, p<0,2 → %100 SPY, değilse %50; ağırlık değişince işlem (sinyal t, işlem t+1 kapanışı).
Sinyal TARİHLE okunur; tahmin takvimi fiyat takvimiyle birebir değilse hata (denetim #21, 7917009746).
Emir: 1,50 $ + %0,1. Pay 1e-6'ya, büyüklük AŞAĞI (sıfıra doğru) yuvarlanır.
Kipler:
  sonra  : hedef ağırlık ücret SONRASI özsermayeye (risk21c; işlemden sonra ağırlık tam w). Uzlaşılan doğru tanım.
  once   : satışta δ = w·(V − 1,50) − q·f, ücret ayrıca (ara kip).
  once_k : satışta δ = w·V − q·f (kucuk500, f4c196c ile aynı sonuç).
kuruş=True: brüt tutar ve ücret işlemde ve tasfiyede ayrı ayrı 0,01 $'a ROUND_HALF_EVEN.
Uzlaşı (#21, 21 Ara): kuruş·sonra VIX 1885,30 / üç bölge 2001,05; kuruş·once_k 1886,84 / 2002,44 (= kucuk500).
"""
import sys
import numpy as np
import pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN, getcontext

getcontext().prec = 28
SAB, ORAN, PAY, KURUS = D("1.50"), D("0.001"), D("0.000001"), D("0.01")


def kr(x, kurus):
    return x.quantize(KURUS, rounding=ROUND_HALF_EVEN) if kurus else x


def alim_sinirla(nakit, u, f, kurus=True, sab=SAB, oran=ORAN):
    """Alımda (u > 0) brüt ve ücret AYRI AYRI kuruşa yuvarlandığı için toplam nakdi 1 kuruş aşabilir
    (ör. nakit 16,51 $, brüt 15,00 + ücret 1,52). Aşarsa u, K(u·f) + K(1,50 + 0,001·K(u·f)) ≤ nakit olan EN BÜYÜK
    1e-6 adede indirilir; aşmıyorsa u aynen döner (önceki sonuçlar değişmez). sab/oran: o defterin ücreti (masrafsız = 0). Yalnız Decimal."""
    if u <= 0 or not kurus:
        return u
    br = kr(u * f, True)
    if br + kr(sab + oran * br, True) <= nakit:
        return u
    B = br
    while B > 0 and B + kr(sab + oran * B, True) > nakit:
        B -= KURUS
    if B <= 0:
        return D(0)
    u2 = ((B + KURUS / 2) / f).quantize(PAY, rounding=ROUND_DOWN)
    while u2 > 0 and kr(u2 * f, True) > B:
        u2 -= PAY
    return u2


def takvim_denetle(p, s):
    """Tahmin tarihleri sıralı, benzersiz ve fiyat takviminin [ilk, son] aralığıyla birebir aynı olmalı (eksik satır = sinyal kayması)."""
    if len(p) < 3:
        raise ValueError("tahmin yok")
    if not p.index.is_monotonic_increasing or not p.index.is_unique:
        raise ValueError("tahmin tarihleri sıralı/benzersiz değil")
    if not s.index.is_monotonic_increasing or not s.index.is_unique:
        raise ValueError("fiyat tarihleri sıralı/benzersiz değil")
    takvim = s.loc[p.index[0]:p.index[-1]].index
    if not takvim.equals(p.index):
        eksik = takvim.difference(p.index); fazla = p.index.difference(takvim)
        raise ValueError(f"takvim uyuşmuyor: eksik {len(eksik)} ({list(eksik[:3].date)}), fazla {len(fazla)} ({list(fazla[:3].date)})")


def olasilik_denetle(p, k):
    """Olasılık sütunu sayısal, sonlu ve [0, 1] içinde olmalı (NaN < 0,2 sessizce False döner → %50 seçilirdi; denetim #21 7918812211)."""
    if k not in p.columns:
        raise ValueError(f"sütun yok: {k}")
    x = pd.to_numeric(p[k], errors="coerce").to_numpy(dtype=float)
    kotu = ~np.isfinite(x) | (x < 0) | (x > 1)
    if kotu.any():
        raise ValueError(f"geçersiz olasılık {k}: {int(kotu.sum())} değer, ilk {p.index[kotu][0].date()}")


def hesap(p, s, k, mod, kurus):
    if mod not in ("sonra", "once", "once_k"):
        raise ValueError(f"bilinmeyen kip: {mod}")
    takvim_denetle(p, s)
    if k != "hold":
        olasilik_denetle(p, k)
    nakit, q, eski, n = D("500"), D("0"), None, 0
    gun = p.index
    f = None
    for i in range(1, len(gun)):
        dt, onceki = gun[i], gun[i - 1]                       # işlem dt kapanışı, sinyal önceki seansın tahmini
        fx = s.loc[dt]
        if not fx > 0:
            raise ValueError(f"geçersiz fiyat {dt}")
        f = D(repr(float(fx)))
        if (i - 1) % 20 == 0 and i < len(gun) - 1:
            sinyal = p.at[onceki, k] if k != "hold" else 0.0
            if pd.isna(sinyal):
                raise ValueError(f"sinyal yok {onceki}")
            w = D(1) if k == "hold" or sinyal < 0.2 else D("0.5")
            if w != eski:
                V = nakit + q * f
                delta = w * (V - SAB) - q * f
                if mod == "once_k" and w * V - q * f < 0:
                    delta = w * V - q * f
                if mod == "sonra":
                    bol = f * (1 + (ORAN * w if delta > 0 else -ORAN * w))
                else:
                    bol = f * (1 + ORAN) if delta > 0 else f
                u = (abs(delta) / bol).quantize(PAY, rounding=ROUND_DOWN) * (1 if delta > 0 else -1)
                u = alim_sinirla(nakit, u, f, kurus)
                brut = kr(abs(u) * f, kurus)
                ucret = kr(SAB + brut * ORAN, kurus)
                nakit -= (brut if u > 0 else -brut) + ucret
                q += u; eski = w; n += 1
                if nakit < 0 or q < 0:
                    raise RuntimeError(f"nakit/pay eksiye düştü {dt}")
    brut = kr(q * f, kurus)
    son = nakit + brut - kr(SAB + ORAN * brut, kurus)
    return n + 1, son.quantize(KURUS, rounding=ROUND_HALF_EVEN)


if __name__ == "__main__":
    s = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6).SPY
    p = pd.read_csv(sys.argv[2], index_col=0, parse_dates=True).loc[:"2025"]
    for kurus in (False, True):
        for mod in ("sonra", "once", "once_k"):
            print("kuruş" if kurus else "kesintisiz", mod, {k: hesap(p, s, k, mod, kurus) for k in ("hold", "base", "split")})
