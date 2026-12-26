"""#21 denetimi · üçüncü taraf risk21p (kaçan yükseliş / önlenen kayıp ayrıştırması, düşüşte kesme iptali) bağımsız tekrarı.
python3 -I ayristirma_kontrol.py yahoo.csv
Tahminler dagilim_kontrol'den; sıra bayrağı p_t ≥ önceki 252 tahminin %80'i (np.quantile). Ağırlık 20 seans bloklarında %50/%100.
Dönem = hedefin değişmediği ardışık günler (bloklar hedef değişene kadar birleştirilir). Masrafsız, kesirli pay.
Ayrıştırma döngüyle: kural servetinden başla, dönemleri sırayla (ileri) ya da tersten (geri) al-tut çarpanıyla değiştir;
her değiştirmenin servet farkı o dönemin katkısı. Artı = kaçan yükseliş, eksi = önlenen kayıp. İki sıranın ortalaması.
'Düşüş sonrası' = dönemi başlatan karar günü kapanışı 20 seans önceki kapanışın altında.
İptal kuralı: sıra bayrağı varken son 20 seans getirisi eksi ise kesme yapılmaz (tam SPY).
"""
import os, sys, runpy, contextlib, io
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN
sys.argv = [sys.argv[0], sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dagilim_kontrol.py"))
P, d = G["P"], G["d"]
pv = P.p_vix.to_numpy(); bay = np.zeros(len(pv), bool)
for i in range(252, len(pv)):
    bay[i] = pv[i] >= np.quantile(pv[i - 252:i], 0.8)
spy = d.SPY


def dusus_isareti(fiyat, n=20):
    """Kapanış n seans önceki kapanışın altında mı. İlk n satır NaN (negatif indeksle sondan karşılaştırma yok).
    Yalnız geçmişe bakar: t günündeki değer yalnız t ve t−n fiyatına bağlıdır."""
    a = fiyat.to_numpy(dtype=float); o = np.full(len(a), np.nan)
    for k in range(n, len(a)):
        o[k] = float(a[k] < a[k - n])
    return pd.Series(o, index=fiyat.index)


dus = dusus_isareti(spy)
# denetim: sondaki fiyatlar değişince geçmiş işaretler değişmemeli
_boz = spy.copy(); _boz.iloc[-60:] *= 0.5
_a, _b = dus.iloc[:-60], dusus_isareti(_boz).iloc[:-60]
if not (_a.isna().equals(_b.isna()) and (_a.dropna() == _b.dropna()).all()):
    raise RuntimeError("düşüş işareti geleceğe bakıyor")
if dus.iloc[:20].notna().any() or dus.iloc[20:].isna().any():
    raise RuntimeError("ilk 20 satır NaN olmalı")
bay = pd.Series(bay, index=P.index)
K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def defter(fiyat, w, sabit=D("1.50"), oran=D("0.001")):
    nakit, q = D(500), D(0); nav = [500.]; eski = None
    for i in range(len(fiyat)):
        f = D(repr(float(fiyat[i]))); hedef = D(repr(float(w[i]))) if i < len(w) else D(0)
        if hedef != eski:
            fark = hedef * (nakit + q * f - sabit) - q * f; sg = 1 if fark > 0 else -1
            u = (abs(fark) / (f * (1 + sg * oran * hedef))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            br = K(abs(u) * f); nakit -= sg * br + K(sabit + oran * br); q += u; eski = hedef
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi")
        nav.append(float(nakit + q * f))
    return np.array(nav)


def dd(a):
    return 100 * (a / np.maximum.accumulate(a) - 1).min()


T = []
for j in range(20):
    Z = P.loc["2016":].iloc[j:]; fiyat = spy.loc[Z.index].to_numpy()[1:]; n = len(fiyat) - 1
    karar = Z.index[:n:20]
    if dus.loc[Z.index].isna().any():
        raise RuntimeError("karar günlerinde düşüş işareti eksik")
    w_rank = np.repeat(np.where(bay.loc[karar].to_numpy(), .5, 1.), 20)[:n]
    w_veto = np.repeat(np.where(bay.loc[karar].to_numpy() & ~dus.loc[karar].to_numpy().astype(bool), .5, 1.), 20)[:n]
    w_hold = np.ones(n)
    # dönemler (döngüyle)
    donem = []; bas = 0
    for i in range(1, n + 1):
        if i == n or w_rank[i] != w_rank[bas]:
            donem.append((bas, i)); bas = i
    kural = [1 + w_rank[a] * (fiyat[b] / fiyat[a] - 1) for a, b in donem]
    pasif = [fiyat[b] / fiyat[a] for a, b in donem]
    sonra = [bool(dus.loc[Z.index[a]]) for a, b in donem]          # dönemi başlatan karar günü = Z.index[a] (işlem a+1 kapanışında)
    katki = np.zeros((2, len(donem)))
    for yon, sira in enumerate((range(len(donem)), range(len(donem) - 1, -1, -1))):
        f = list(kural); V = 500 * np.prod(f)
        for k in sira:
            f[k] = pasif[k]; V2 = 500 * np.prod(f); katki[yon, k] = V2 - V; V = V2
        if not np.isclose(V, 500 * fiyat[-1] / fiyat[0]):
            raise RuntimeError("teleskop")
    kac = np.maximum(katki, 0).sum(1).mean(); onl = np.maximum(-katki, 0).sum(1).mean()
    m = np.array(sonra)
    kac_s = np.maximum(katki[:, m], 0).sum(1).mean(); onl_s = np.maximum(-katki[:, m], 0).sum(1).mean()
    yarim = np.array([w_rank[a] == .5 for a, b in donem]); gun = np.array([b - a for a, b in donem])
    nets = {k: defter(fiyat, w) for k, w in (("hold", w_hold), ("rank", w_rank), ("veto", w_veto))}
    bedava = {k: defter(fiyat, w, D(0), D(0))[-1] for k, w in (("hold", w_hold), ("rank", w_rank))}
    T.append(dict(kac=kac, onl=onl, kac_s=kac_s, onl_s=onl_s, yarim_gun=gun[yarim].sum(), yarim_gun_s=gun[yarim & m].sum(),
                  net_acik=nets["hold"][-1] - nets["rank"][-1], ek_surt=(nets["hold"][-1] - nets["rank"][-1]) - (bedava["hold"] - bedava["rank"]),
                  yuvarlama=(bedava["hold"] - bedava["rank"]) - (kac - onl), cogunluk=all(np.maximum(katki[y, m], 0).sum() > .5 * np.maximum(katki[y], 0).sum() for y in (0, 1)),
                  v_son=nets["veto"][-1], r_son=nets["rank"][-1], h_son=nets["hold"][-1], v_dd=dd(nets["veto"]), r_dd=dd(nets["rank"]), h_dd=dd(nets["hold"])))
T = pd.DataFrame(T)
print("ortalama: kaçan yükseliş", round(T.kac.mean(), 3), "önlenen kayıp", round(T.onl.mean(), 3), "düşüş sonrası kaçan", round(T.kac_s.mean(), 3),
      "düşüş sonrası önlenen", round(T.onl_s.mean(), 3))
print("net açık", round(T.net_acik.mean(), 3), "= kaçan − önlenen + yuvarlama", round(T.yuvarlama.mean(), 4), "+ ek sürtünme", round(T.ek_surt.mean(), 4))
print("düşüş sonrası payı: kaçan", round(T.kac_s.sum() / T.kac.sum(), 3), "yarım gün", int(T.yarim_gun_s.sum()), "/", int(T.yarim_gun.sum()),
      "; iki sırada da çoğunluk", int(T.cogunluk.sum()), "/20")
w1 = T.v_son > T.r_son; w2 = T.v_dd > T.r_dd
print(f"iptal kuralı vs sıra: son {w1.sum()}/20, düşüş {w2.sum()}/20, birlikte {(w1 & w2).sum()}/20; vs SPY: son {(T.v_son > T.h_son).sum()}/20, "
      f"düşüş {(T.v_dd > T.h_dd).sum()}/20, birlikte {((T.v_son > T.h_son) & (T.v_dd > T.h_dd)).sum()}/20; medyan son {np.median(T.v_son):.2f}")
esit = (T.v_dd - T.h_dd).abs() < 1e-6
print(f"iptal kuralı ile SPY düşüşü eşit (|fark|<1e-6 puan): {esit.sum()}/20; eşitler hariç daha sığ {((T.v_dd > T.h_dd) & ~esit).sum()}/20")
