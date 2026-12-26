"""#21 denetimi · üçüncü taraf risk21j (tepe öncesi uyarı, tekrar eden şoklar) bağımsız tekrarı.
python3 -I tepe_kontrol.py yahoo.csv
Kendi yön değişimi (zigzag) kodumuz: yükselişte en yüksek kapanış izlenir; ondan ≥%5 aşağı kapanış = teyitli düşüş (tepe, teyit günü);
düşüşte en düşük kapanış izlenir; ondan ≥%5 yukarı kapanış = yeniden kurulma. Tam seri (2006-) üzerinde, tepesi 2016-25'te olanlar.
Hızlı = teyit tepe+≤20 seans. Geç uyarı = erken yok, tepe…teyit−2 arasında p ≥ 0,20 (ertesi kapanışta, teyitten önce işlem). Erken uyarı = tepeden önceki 5 seansın birinde p ≥ 0,20 (tepe kapanışında işlem mümkün).
Plasebo: tepe konumlarını 2016-25 içinde dairesel kaydır, erken kapsama sayısı gerçek sayıdan küçük olan kaydırma oranı.
Tekrar eden şok = tepe kapanışı önceki 252 seansın en yüksek kapanışının altında (tam toparlanma olmadan gelen düşüş).
Bu ayrım yalnız fiyatın önceki zirveye dönüp dönmediğini gösterir; önceki oynaklığın düşük olduğunu tek başına göstermez.
İlk şok sayısı olayların sayısıdır (13); her model ayrı değerlendirilir (iki modelin sayımı toplanmaz).
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P = G["P"]                                                     # 2013-25 tahminleri
d = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True).sort_index().loc["2006":].dropna(subset=["SPY"]).round(6)
c = d.SPY.loc[:P.index[-1]]
v = c.to_numpy()

olaylar = []; yukari = True; ref = 0
for i in range(1, len(v)):
    if yukari:
        if v[i] >= v[ref]:
            ref = i
        elif v[i] <= 0.95 * v[ref]:
            olaylar.append((ref, i)); yukari = False; ref = i
    else:
        if v[i] <= v[ref]:
            ref = i
        elif v[i] >= 1.05 * v[ref]:
            yukari = True; ref = i
bas = c.index.get_loc(P.loc["2016":].index[0])
teyitli = [(a, b) for a, b in olaylar if a >= bas]
hizli = [(a, b) for a, b in teyitli if b - a <= 20]
print("teyitli", len(teyitli), "hızlı", len(hizli))
gun = c.index
tekrar = {a: v[a] < v[max(0, a - 252):a].max() for a, b in hizli}
print("tekrar eden şok (tepe < önceki 252 seans zirvesi):", sum(tekrar.values()), "/", len(hizli))

Z = P.loc["2016":]
zi = {t: k for k, t in enumerate(Z.index)}
for ad in ("vix", "rv"):
    bayrak = (P["p_" + ad] >= 0.20).reindex(gun).fillna(False).to_numpy()
    if min(a for a, b in hizli) < 5:
        raise RuntimeError("tepe ilk 5 seans içinde: negatif dilim")
    erken = [bayrak[a - 5:a].any() for a, b in hizli]
    gec = [(not bayrak[a - 5:a].any()) and bayrak[a:b - 1].any() for a, b in hizli]   # tepe … teyitten 2 gün önce (işlem teyitten önce yapılabilsin)
    # plasebo: Z içinde kapsama dizisi
    kaps = np.array([bayrak[gun.get_loc(t) - 5:gun.get_loc(t)].any() for t in Z.index])
    konum = np.array([zi[gun[a]] for a, b in hizli]); n = len(Z)
    sayim = np.array([kaps[(konum + s) % n].sum() for s in range(1, n)])
    haric = [e for (a, b), e in zip(hizli, erken) if gun[a].year not in (2020, 2022)]
    ilk = [e for (a, b), e in zip(hizli, erken) if not tekrar[a]]; tk = [e for (a, b), e in zip(hizli, erken) if tekrar[a]]
    print(f"{ad}: erken {sum(erken)}/{len(hizli)}, geç {sum(gec)}, kaçan {len(hizli) - sum(erken) - sum(gec)}; "
          f"plasebo ortalama {sayim.mean():.2f}, geçilen kaydırma oranı {(sayim < sum(erken)).mean():.4f}; "
          f"2020/2022 hariç {sum(haric)}/{len(haric)}; ilk şok {sum(ilk)}/{len(ilk)}, tekrar eden {sum(tk)}/{len(tk)}")
print([(str(gun[a].date()), b - a, "T" if tekrar[a] else "İ") for a, b in hizli])
