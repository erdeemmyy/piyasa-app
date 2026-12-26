"""#21 denetimi · üçüncü taraf risk21n (dinamik VIX hedef bloklarının dairesel kaydırılması) bağımsız tekrarı.
python3 -I kaydirma_kontrol.py yahoo.csv
Tahminler dagilim_kontrol'den; sıra bayrağı p_t ≥ önceki 252 tahminin %80'i (np.quantile). Başlangıç j=0..19.
Hedef: her 20 seansın ilk kararında bayrak → %50, değilse %100; ağırlık w_i, i→i+1 getirisini taşır; işlem i kapanışında (t+1 kapanışı = ilk fiyat).
Kaydırma: yalnız TAM 20'lik bloklar dairesel kaydırılır, kısmi son blok sabit; %50 gün sayısı korunur.
Kendi Decimal defterimiz: hedef ücret sonrası, pay 1e-6 aşağı, brüt/ücret kuruşa (banker's), son gün tasfiye.
Yerel düşüş: aynı NAV'ın 2016-19 ve 2021-25 parçalarında en büyük düşüş (yeniden başlatma yok).
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, d = G["P"], G["d"]
pv = P.p_vix.to_numpy()
bay = np.zeros(len(pv), bool)
for i in range(252, len(pv)):
    bay[i] = pv[i] >= np.quantile(pv[i - 252:i], 0.8)
bay = pd.Series(bay, index=P.index)
K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def defter(fiyat, w):
    if len(w) != len(fiyat) - 1:
        raise ValueError("uzunluk")
    nakit, q = D(500), D(0); nav = [500.]; emir = 0; eski = None
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i])))
        hedef = D(repr(float(w[i]))) if i < len(w) else D(0)
        if hedef != eski:
            fark = hedef * (nakit + q * f - D("1.5")) - q * f; sg = 1 if fark > 0 else -1
            u = (abs(fark) / (f * (1 + sg * D("0.001") * hedef))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = K(abs(u) * f); nakit -= sg * br + K(D("1.5") + D("0.001") * br); q += u; emir += 1; eski = hedef
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi")
        nav.append(float(nakit + q * f))
    if q != 0:
        raise RuntimeError("tasfiye")
    return np.array(nav), emir


def dd(a):
    return 100 * (a / np.maximum.accumulate(a) - 1).min()


S = []
for j in range(20):
    Z = P.loc["2016":].iloc[j:]
    fiyat = d.SPY.loc[Z.index].to_numpy()[1:]; n = len(fiyat) - 1
    bloklar = np.where(bay.loc[Z.index].to_numpy()[:n:20], 0.5, 1.0)
    w = np.repeat(bloklar, 20)[:n]; tam = n // 20
    nav, emir = defter(fiyat, w)
    yil = Z.index[1:].year if False else Z.index.year            # nav[0]=500 başlangıç, nav[k]=Z.index[k] kapanışı
    parca = lambda a: (dd(a[:len(Z)][yil < 2020]), dd(a[:len(Z)][yil >= 2021]))
    gercek = (nav[-1], dd(nav), emir, *parca(nav))
    kay = []
    for h in range(1, tam):
        alt = w.copy(); alt[:20 * tam] = np.repeat(np.roll(bloklar[:tam], h), 20)
        if alt.sum() != w.sum() or not np.array_equal(alt[20 * tam:], w[20 * tam:]):
            raise RuntimeError("kısmi blok / %50 gün sayısı")
        v, e = defter(fiyat, alt); kay.append((v[-1], dd(v), e, *parca(v)))
    kay = np.array(kay); ayni = kay[kay[:, 2] == emir]
    S.append(dict(son=gercek[0], dd=gercek[1], emir=emir, k_son=np.median(kay[:, 0]), k_dd=np.median(kay[:, 1]),
                  a_son=np.median(ayni[:, 0]), a_dd=np.median(ayni[:, 1]), n_ayni=len(ayni), kismi=n - 20 * tam,
                  p1=gercek[3] - np.median(kay[:, 3]), p2=gercek[4] - np.median(kay[:, 4])))
S = pd.DataFrame(S)
print("ilk başlangıç:", S.iloc[0][["son", "dd", "emir", "k_son", "k_dd", "kismi", "n_ayni"]].round(3).to_dict())
for on, ad in (("k", "tüm kaydırmalar"), ("a", "eşit emir sayılı")):
    ws, wd = S.son > S[on + "_son"], S.dd > S[on + "_dd"]
    print(f"{ad}: son {ws.sum()}/20, düşüş {wd.sum()}/20, birlikte {(ws & wd).sum()}/20; medyan fark son {np.median(S.son - S[on + '_son']):+.2f} $, "
          f"düşüş {np.median(S.dd - S[on + '_dd']):+.2f} puan")
print(f"yerel düşüş daha sığ: 2016-19 {(S.p1 > 0).sum()}/20, 2021-25 {(S.p2 > 0).sum()}/20; kısmi blok uzunlukları {sorted(set(S.kismi))}")
print("kaydırma medyan düşüşü (başlangıç başına, benzersiz):", sorted(set(S.k_dd.round(3))), "; gerçek düşüş aralığı",
      round(S.dd.min(), 2), "…", round(S.dd.max(), 2))
