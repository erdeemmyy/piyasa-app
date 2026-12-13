"""Portfoy backtest'i: N slot, sinyal t kapanisinda, giris t+1 acilisinda, ATR stopu, sabit tutma suresi.

Varsayimlar (bilerek sade):
- Her slot portfoyun 1/N'i (gunluk sabit agirlik). Bos slot nakit, getirisi 0.
- Stop: giris - k x ATR(t). Gun icinde Low <= stop ise stoptan (gap varsa acilistan) cikilir.
- Hedef (varsa): giris + hedef_R x risk. Ayni gun hem stop hem hedef gorulurse stop varsayilir (kotumser).
- Islem maliyeti: her yon icin `maliyet_bp` (komisyon + kayma), varsayilan 5 bp.
"""
import numpy as np
import pandas as pd


def _islem(O, H, L, C, i, e, tut, stop, hedef, acilista=True, yon=1, cik=None):
    """i hissesi, e ilk elde tutma gunu. acilista=True: e acilisinda alindi; False: bir onceki kapanista.
    cik: tarih x hisse bool dizisi (ornek SuperTrend asagi dondu); d kapanisinda True ise d+1 acilisinda cikilir.
    (cikis_gunu, cikis_fiyati, neden) dondurur."""
    T = C.shape[0]
    son = min(e + tut - 1, T - 1)
    if yon < 0:      # short: stop yukarida, hedef asagida
        for d in range(e, son + 1):
            ilk = (d == e and acilista)
            if stop is not None and H[d, i] >= stop:
                return d, (stop if ilk else max(O[d, i], stop)), "stop"
            if hedef is not None and L[d, i] <= hedef:
                return d, (hedef if ilk else min(O[d, i], hedef)), "hedef"
        return son, C[son, i], "sure"
    for d in range(e, son + 1):
        ilk = (d == e and acilista)
        if stop is not None and L[d, i] <= stop:
            px = stop if ilk else min(O[d, i], stop)
            return d, px, "stop"
        if hedef is not None and H[d, i] >= hedef:
            px = hedef if ilk else max(O[d, i], hedef)
            return d, px, "hedef"
        if cik is not None and d < son and cik[d, i] and np.isfinite(O[d + 1, i]):
            return d + 1, O[d + 1, i], "iz"
    return son, C[son, i], "sure"


def oynaklik_carpani(r, hedef, pencere=126, tavan=1.0, min_gozlem=60):
    """Barroso & Santa-Clara (2015) tipi pozisyon carpani: hedef yillik oynaklik / stratejinin son `pencere`
    gunluk gerceklesen oynakligi, en fazla `tavan` (1.0 = kaldiracsiz). t gunu icin t-1'e kadarki getiriler kullanilir.
    Yeterli gecmis yoksa tavan."""
    vol = r.rolling(pencere, min_periods=min_gozlem).std().shift(1) * np.sqrt(252)
    return (hedef / vol).clip(upper=tavan).fillna(tavan)


def calistir(B, skor, p, N=10, maliyet_bp=5.0, giris_izni=None, rastgele=None, bas=None, bit=None, giris_zamani="acilis", olcek=None):
    """p["oynaklik_hedef"] verilmisse (ornek 0.12) once olceksiz "golge" portfoy calistirilir, onun gerceklesen
    oynakligindan gunluk carpan hesaplanir ve her yeni pozisyon girildigi gunun carpaniyla kucultulur
    (canli kullanimla ayni: pozisyon girerken boyut belirlenir, sonra degismez). Amac yalniz dususu azaltmak."""
    if p.get("oynaklik_hedef") and olcek is None:
        golge = {k: v for k, v in p.items() if k != "oynaklik_hedef"}
        r0, _, _ = _calistir(B, skor, golge, N, maliyet_bp, giris_izni, rastgele, None, bit, giris_zamani, None)
        olcek = oynaklik_carpani(r0, p["oynaklik_hedef"], tavan=p.get("oynaklik_tavan", 1.0))
    return _calistir(B, skor, p, N, maliyet_bp, giris_izni, rastgele, bas, bit, giris_zamani, olcek)


def _calistir(B, skor, p, N=10, maliyet_bp=5.0, giris_izni=None, rastgele=None, bas=None, bit=None, giris_zamani="acilis", olcek=None):
    """skor: tarih x hisse (NaN = uygun degil). p: strateji parametreleri.
    giris_izni: tarih -> bool seri (False gunlerde yeni giris yok; ornek piyasa AYI filtresi).
    rastgele: int tohum verilirse skor yerine uygun hisseler arasindan rastgele secim (kiyas).
    giris_zamani: "acilis" (t+1 acilisi, varsayilan) veya "kapanis" (t kapanisi; sinyal kapanistan
    birkac dakika once hesaplanip kapanis emriyle (MOC) girildigi varsayimi)."""
    idx = B["C"].index
    O, H, L, C = (B[k].values for k in ["O", "H", "L", "C"])
    A = B[p["atr"]].values
    S = skor.reindex(index=idx, columns=B["C"].columns).values
    T, M = C.shape
    rng = np.random.default_rng(rastgele) if rastgele is not None else None
    t0 = 0 if bas is None else idx.searchsorted(pd.Timestamp(bas))
    t1 = T - 1 if bit is None else min(T - 1, idx.searchsorted(pd.Timestamp(bit), side="right") - 1)
    izin = None if giris_izni is None else giris_izni.reindex(idx).fillna(True).values

    yon = p.get("yon", 1)
    cik = B[p["cikis"]].reindex(index=idx, columns=B["C"].columns).fillna(False).values.astype(bool) if p.get("cikis") else None
    sek_siniri = p.get("sektor_siniri")
    sektor = B["sektor"].reindex(B["C"].columns).values if (sek_siniri and "sektor" in B) else None
    betam = B["beta252"].values if "beta252" in B else None
    beta_maruz = np.zeros(T)
    acik = {}            # hisse -> cikis gunu
    gun_r = np.zeros(T)  # portfoy gunluk getirisi
    maruz = np.zeros(T)
    kayit = []
    w = p.get("risk_carpani", 1.0) / N
    ol = olcek.reindex(idx).fillna(1.0).values if olcek is not None else np.ones(len(idx))
    c = maliyet_bp / 1e4
    for t in range(t0, t1):
        acik = {i: x for i, x in acik.items() if x > t}     # t gunu ve oncesinde kapananlar cikti
        bos = N - len(acik)
        if bos <= 0 or (izin is not None and not izin[t]):
            continue
        row = S[t]
        uygun = np.where(~np.isnan(row) & ~np.isnan(O[t + 1]) & ~np.isnan(A[t]))[0]
        uygun = [i for i in uygun if i not in acik]
        if not uygun:
            continue
        if rng is not None:
            sec = list(rng.permutation(uygun)[:bos])
        else:
            sec = sorted(uygun, key=lambda i: -row[i])
        if sektor is not None:      # sektor basina en fazla sek_siniri acik pozisyon
            say = {}
            for j in acik:
                say[sektor[j]] = say.get(sektor[j], 0) + 1
            secilen = []
            for i in sec:
                if say.get(sektor[i], 0) < sek_siniri:
                    secilen.append(i); say[sektor[i]] = say.get(sektor[i], 0) + 1
                if len(secilen) >= bos:
                    break
            sec = secilen
        sec = sec[:bos]
        e = t + 1
        for i in sec:
            acilista = giris_zamani == "acilis"
            giris = O[e, i] if acilista else C[t, i]
            if not np.isfinite(giris) or giris <= 0:
                continue
            risk = p["stop_atr"] * A[t, i] if p.get("stop_atr") else None
            stop = giris - yon * risk if risk else None
            hedef = giris + yon * p["hedef_R"] * risk if (risk and p.get("hedef_R")) else None
            d, px, neden = _islem(O, H, L, C, i, e, p["tut"], stop, hedef, acilista, yon, cik if yon > 0 else None)
            wi = w * ol[t]
            b_i = betam[t, i] if (betam is not None and np.isfinite(betam[t, i])) else 1.0
            # gunluk getiri katkilari
            onceki = giris
            for k in range(e, d + 1):
                son = px if k == d else C[k, i]
                if not np.isfinite(son):
                    son = onceki
                gun_r[k] += yon * wi * (son / onceki - 1)
                maruz[k] += wi
                beta_maruz[k] += yon * wi * b_i
                if yon < 0:      # odunc (borrow) maliyeti, kolay odunc alinan hisse varsayimi
                    gun_r[k] -= wi * p.get("odunc_bp_yil", 50) / 1e4 / 252
                onceki = son
            if not acilista:
                maruz[t] += 0  # kapanista alindi; getiri e gununden itibaren sayilir
            gun_r[e] -= wi * c
            gun_r[d] -= wi * c
            acik[i] = d
            kayit.append((idx[t], B["C"].columns[i], idx[e], giris, idx[d], px, neden, yon * (px / giris - 1) - 2 * c))
    islemler = pd.DataFrame(kayit, columns=["sinyal", "hisse", "giris_t", "giris", "cikis_t", "cikis", "neden", "getiri_net"])
    islemler["getiri_brut"] = islemler["getiri_net"] + 2 * c
    r = pd.Series(gun_r, idx).iloc[t0:t1 + 1]
    m = pd.Series(maruz, idx).iloc[t0:t1 + 1]
    m.attrs["beta_maruz"] = pd.Series(beta_maruz, idx).iloc[t0:t1 + 1]   # beta-notr hedge icin
    return r, islemler, m


def beta_notr(r, maruz, piyasa_getiri, maliyet_bp_yil=0.0):
    """Portfoyun gunluk beta maruziyeti kadar SPY short'u (veya long'u) eklenmis getiri.
    Hedge bir gun gecikmeli kurulur (dunku pozisyonlara gore)."""
    bm = maruz.attrs["beta_maruz"].shift(1).fillna(0)
    return r - bm * piyasa_getiri.reindex(r.index).fillna(0) - maliyet_bp_yil / 1e4 / 252 * bm.abs()


def ozet(r, islemler=None, maruz=None):
    r = r.fillna(0)
    yil = len(r) / 252
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (1 / yil) - 1 if yil > 0 else np.nan
    vol = r.std() * np.sqrt(252)
    sharpe = r.mean() / r.std() * np.sqrt(252) if r.std() > 0 else np.nan
    mdd = (eq / eq.cummax() - 1).min()
    o = dict(yillik_getiri=cagr, oynaklik=vol, sharpe=sharpe, azami_dusus=mdd)
    if maruz is not None:
        o["ort_maruziyet"] = maruz.mean()
    if islemler is not None and len(islemler):
        g = islemler["getiri_net"]
        o.update(islem=len(g), isabet=(g > 0).mean(), ort_islem=g.mean(), ort_islem_brut=islemler["getiri_brut"].mean(),
                 kar_faktoru=g[g > 0].sum() / -g[g < 0].sum() if (g < 0).any() else np.nan,
                 stop_orani=(islemler["neden"] == "stop").mean())
    return o
