"""Yilin birincisini al, bir yil tut: 1995-2026 sinamasi.

Girdi: ilk10.csv (her yil sonunda gercek S&P 500 uyelerinin en cok yukselen 10'u), spy.csv.
Para hesabi Decimal; tutar kurusa ROUND_HALF_EVEN (bankaci yuvarlamasi) ile yuvarlanir.
Kullanim: python3 sinama.py
"""
import csv
import math
import random
import statistics
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

KOK = Path(__file__).parent
BASLANGIC = Decimal("10000")
KURUS = Decimal("0.01")
MALIYET = Decimal("0.002")  # yilda bir al-sat


def oku():
    tablo = {}
    with open(KOK / "ilk10.csv", encoding="utf8") as f:
        for s in csv.DictReader(f):
            tablo.setdefault(int(s["secim_yili"]) + 1, []).append(
                (s["hisse"], Decimal(s["tutma_yili_orani"]), s["yil_icinde_girdi"] == "1"))
    with open(KOK / "spy.csv", encoding="utf8") as f:
        spy = {int(s["yil"]): (Decimal(s["getiri_orani_temettu_dahil"]),
                               s["onceki_yil_sonu_200g_ustunde"] == "1") for s in csv.DictReader(f)}
    if set(tablo) != set(spy) or any(len(v) != 10 for v in tablo.values()):
        raise ValueError("ilk10.csv ile spy.csv yillari uyusmuyor ya da eksik satir var")
    return tablo, spy


def ort(satirlar):
    return sum((s[1] for s in satirlar), Decimal(0)) / len(satirlar)


def ozet(oranlar, spy):
    para = zirve = BASLANGIC
    dusus = Decimal(0)
    for o in oranlar:
        para = (para * o).quantize(KURUS, ROUND_HALF_EVEN)
        zirve = max(zirve, para)
        dusus = min(dusus, para / zirve - 1)
    yillik = (float(para / BASLANGIC) ** (1 / len(oranlar)) - 1) * 100
    gecti = sum(o > s for o, s in zip(oranlar, spy))
    return (f"{para:>16,.0f} $  yillik %{yillik:6.1f}  yil sonu dususu %{float(dusus) * 100:6.1f}  "
            f"SPY'yi gecen yil {gecti}/{len(oranlar)}  zararli yil {sum(o < 1 for o in oranlar)}")


def main():
    tablo, spy = oku()
    yillar = sorted(tablo)
    net = 1 - MALIYET
    kurallar = {
        "SPY": lambda y: spy[y][0],
        "Birinci (gonderideki)": lambda y: tablo[y][0][1] * net,
        "Birinci, yil boyu uye olan": lambda y: next(s[1] for s in tablo[y] if not s[2]) * net,
        "Ilk 3": lambda y: ort(tablo[y][:3]) * net,
        "Ilk 5": lambda y: ort(tablo[y][:5]) * net,
        "Ilk 10": lambda y: ort(tablo[y]) * net,
        "2-10. siradakiler": lambda y: ort(tablo[y][1:]) * net,
        "Birinci, SPY>200g degilse nakit": lambda y: tablo[y][0][1] * net if spy[y][1] else Decimal(1),
        "Ilk 10, SPY>200g degilse nakit": lambda y: ort(tablo[y]) * net if spy[y][1] else Decimal(1),
        "Yarisi SPY yarisi ilk 10": lambda y: (spy[y][0] + ort(tablo[y]) * net) / 2,
    }
    for bas, son in ((1995, 2026), (1995, 2016), (2000, 2016), (2017, 2026)):
        ys = [y for y in yillar if bas <= y <= son]
        print(f"\n{bas}-{son}")
        for ad, f in kurallar.items():
            print(f"  {ad:34}", ozet([f(y) for y in ys], [spy[y][0] for y in ys]))

    print("\nYil yil birinci")
    for y in yillar:
        print(f"  {y} {tablo[y][0][0]:22} {float(tablo[y][0][1] - 1) * 100:7.1f}  SPY {float(spy[y][0] - 1) * 100:6.1f}")

    for ad in ("Birinci (gonderideki)", "Ilk 10"):
        f = kurallar[ad]
        fark = [math.log(float(f(y))) - math.log(float(spy[y][0])) for y in yillar]
        t = statistics.mean(fark) / (statistics.stdev(fark) / math.sqrt(len(fark)))
        r = random.Random(7)
        oran = [float(f(y)) for y in yillar]
        sp = [float(spy[y][0]) for y in yillar]
        n = kotu = yari = kat = 0
        for _ in range(20000):
            idx = [r.randrange(len(yillar)) for _ in range(10)]
            a = math.prod(oran[i] for i in idx)
            n += 1
            kotu += a < math.prod(sp[i] for i in idx)
            yari += a < 1
            kat += a >= 371
        pencere = [(math.prod(oran[i:i + 10]), math.prod(sp[i:i + 10])) for i in range(len(yillar) - 9)]
        print(f"\n{ad}: log fark t={t:.2f}; rastgele 10 yil: SPY altinda %{100 * kotu / n:.0f}, "
              f"zararda %{100 * yari / n:.0f}, 371 kat ve ustu %{100 * kat / n:.2f}; "
              f"ardisik 10 yillik {len(pencere)} pencerenin {sum(a > b for a, b in pencere)}'i SPY'yi gecti")
        for cikan in (1, 2, 3):
            kal = sorted(range(len(oran)), key=lambda i: -oran[i])[cikan:]
            print(f"  en iyi {cikan} yil cikinca yillik %{(math.prod(oran[i] for i in kal) ** (1 / len(kal)) - 1) * 100:.1f}, "
                  f"SPY ayni yillar %{(math.prod(sp[i] for i in kal) ** (1 / len(kal)) - 1) * 100:.1f}")


if __name__ == "__main__":
    main()
