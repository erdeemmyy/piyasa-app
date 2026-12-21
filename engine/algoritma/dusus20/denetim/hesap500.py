"""#21 denetimi · ChatGPT risk21c 500 $ hesabının bağımsız tekrarı (Decimal). Kural risk21c ile aynı: 20 seansta bir, p<0,2 → %100 SPY, değilse %50; ağırlık değişince işlem.
Çalıştır: python3 -I hesap500.py yahoo.csv pred21c.csv  (yahoo.csv = 87303024:engine/piyasa_yonu/data/yahoo.csv, pred21c.csv = risk21c.py çıktısı)
Emir: 1,50 $ + %0,1. Pay 1e-6'ya, büyüklük AŞAĞI (sıfıra doğru) yuvarlanır. Mod 'sonra': hedef ağırlık ücret SONRASI özsermayeye; 'once': ücret öncesine."""
import sys, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN, getcontext
KURUS = False
getcontext().prec = 28
SAB, ORAN, PAY = D("1.50"), D("0.001"), D("0.000001")
def hesap(p, s, k, mod):
    nakit, q, eski, n = D("500"), D("0"), None, 0
    fiyatlar = s.loc[p.index[1]:p.index[-1]]
    for i, (dt, f) in enumerate(fiyatlar.items()):
        f = D(repr(float(f)))
        if i % 20 == 0 and i < len(p) - 2:
            w = D(1) if k == "hold" or p[k].iloc[i] < 0.2 else D("0.5")
            if w != eski:
                V = nakit + q * f
                delta = w * (V - SAB) - q * f
                if mod == "sonra":
                    bol = f * (1 + (ORAN * w if delta > 0 else -ORAN * w))
                else:
                    bol = f * (1 + ORAN) if delta > 0 else f
                u = (abs(delta) / bol).quantize(PAY, rounding=ROUND_DOWN) * (1 if delta > 0 else -1)
                brut = abs(u) * f; ucret = SAB + brut * ORAN
                if KURUS: brut, ucret = brut.quantize(D("0.01"), rounding=ROUND_HALF_EVEN), ucret.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)
                nakit -= (brut if u > 0 else -brut) + ucret; q += u; eski = w; n += 1
                assert nakit >= 0 and q >= 0, (dt, nakit, q)
        son = nakit + q * f
    son -= SAB + ORAN * q * f
    return n + 1, son.quantize(D("0.01"))
s = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6).SPY
p = pd.read_csv(sys.argv[2], index_col=0, parse_dates=True).loc[:"2025"]
for KURUS in (False, True):
  for mod in ("sonra", "once"):
    print("kuruş" if KURUS else "kesintisiz", mod, {k: hesap(p, s, k, mod) for k in ("hold", "base", "split")})
