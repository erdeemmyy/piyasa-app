"""#21 denetimi · ChatGPT risk21c 500 $ hesabının bağımsız tekrarı (Decimal).
Çalıştır: python3 -I hesap500.py yahoo.csv pred21c.csv  (yahoo.csv = 87303024:engine/piyasa_yonu/data/yahoo.csv, pred21c.csv = risk21c.py çıktısı)
Kural risk21c ile aynı: 20 seansta bir, p<0,2 → %100 SPY, değilse %50; ağırlık değişince işlem (sinyal t, işlem t+1 kapanışı).
Emir: 1,50 $ + %0,1. Pay 1e-6'ya, büyüklük AŞAĞI (sıfıra doğru) yuvarlanır.
Kipler:
  sonra  : hedef ağırlık ücret SONRASI özsermayeye (risk21c; işlemden sonra ağırlık tam w). Uzlaşılan doğru tanım.
  once   : satışta δ = w·(V − 1,50) − q·f, ücret ayrıca (ara kip).
  once_k : satışta δ = w·V − q·f (kucuk500, f4c196c ile aynı sonuç).
kuruş=True: brüt tutar ve ücret işlemde ve tasfiyede ayrı ayrı 0,01 $'a ROUND_HALF_EVEN.
Uzlaşı (#21, 21 Ara): kuruş·sonra VIX 1885,30 / üç bölge 2001,05; kuruş·once_k 1886,84 / 2002,44 (= kucuk500).
"""
import sys
import pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN, getcontext

getcontext().prec = 28
SAB, ORAN, PAY, KURUS = D("1.50"), D("0.001"), D("0.000001"), D("0.01")


def kr(x, kurus):
    return x.quantize(KURUS, rounding=ROUND_HALF_EVEN) if kurus else x


def hesap(p, s, k, mod, kurus):
    if mod not in ("sonra", "once", "once_k"):
        raise ValueError(f"bilinmeyen kip: {mod}")
    nakit, q, eski, n = D("500"), D("0"), None, 0
    fiyatlar = s.loc[p.index[1]:p.index[-1]]
    if len(fiyatlar) < 2:
        raise ValueError("fiyat yok")
    f = None
    for i, (dt, fx) in enumerate(fiyatlar.items()):
        if not fx > 0:
            raise ValueError(f"geçersiz fiyat {dt}")
        f = D(repr(float(fx)))
        if i % 20 == 0 and i < len(p) - 2:
            w = D(1) if k == "hold" or p[k].iloc[i] < 0.2 else D("0.5")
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
