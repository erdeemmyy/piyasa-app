"""#90 tekrarının veri bağımsız çekirdeği (esit_takvim_kontrol.py kullanır; giriş testi test_ihlal_sinir.py)."""
import numpy as np
from ihlal_ortak import kumeler, donem_ihlalleri, gecerli_ix


def pay_float(F, w, sabit=1.5, oran=0.001):
    """defter_pay'in kayan noktalı eşi (yuvarlamasız): hedef değişince nakit/adet hedefe çekilir, pay = q·f/nav."""
    nakit, q, eski, pay = 500.0, 0.0, None, np.empty(len(F) - 1)
    for i in range(len(F) - 1):
        f, h = F[i], w[i]
        if h != eski:
            fk = h * (nakit + q * f - sabit) - q * f; sg = 1 if fk > 0 else -1
            adet = abs(fk) / (f * (1 + sg * oran * h)) * sg; br = abs(adet) * f
            nakit -= sg * br + sabit + oran * br; q += adet; eski = h
        pay[i] = q * f / (nakit + q * f)
    return pay


def yeniden(s, yil, rng):
    u = np.zeros_like(s)
    for y in np.unique(yil):
        yer = np.flatnonzero(yil == y); v = s[yer]
        bl = [len(x) for x in "".join("1" if e else "0" for e in v).split("0") if x]
        bosluk = len(bl) + 1 - int(v[0]) - int(v[-1]); tam = len(v) - int(v.sum())
        if bosluk <= 1: u[yer] = v; continue
        kes = np.sort(rng.choice(np.arange(1, tam), bosluk - 1, replace=False)); parca = np.diff(np.r_[0, kes, tam])
        if v[0]: parca = np.r_[0, parca]
        if v[-1]: parca = np.r_[parca, 0]
        k, yeni = 0, []
        for i, b in enumerate(bl): yeni += [False] * parca[i] + [True] * b
        yeni += [False] * parca[len(bl)]; assert len(yeni) == len(v); u[yer] = yeni
    return u


def donem_takvim(t, FT, o, kural_agirlik, DP, defter2, rng, N_ALT, FARK, bas=20):
    """t dönem çerçevesi (fiyat, temiz, y, pterm). Net son değer her başlangıçta olay filtresinden bağımsız hesaplanır; değerlendirilecek
    kümesi olmayan başlangıç rastgele takvim karşılaştırmasına ve olay istatistiklerine (gözlenen, ortalama, sıra, eşitlik) girmez; savunma günü,
    net ve 15/20 eşiği (paydası tüm başlangıçlar) aynı. Döner: satırlar, karar, S."""
    ok = (t.temiz & t.y.notna()).to_numpy()
    K = kumeler(np.flatnonzero(ok & (t.y.to_numpy() == 1)))
    ihl, ic, dis = donem_ihlalleri(FT, o, len(t), K); K = [K[k] for k in ic]
    S, NS = [], []; YET = 0
    for j in range(bas):
        b = t.iloc[j:]; n = len(b) - 2; Fb = b.fiyat.to_numpy(); yil = b.index[1:n + 1].year.to_numpy()
        s = kural_agirlik((b.temiz & (b.pterm >= 0.2)).to_numpy()[:n])[0] == 0.5; ix, gec = gecerli_ix(ihl, j); ix = ix[gec]
        NS.append([float(defter2(Fb[1:], 1 - 0.5 * s)[0][-1]), float(defter2(Fb[1:], np.ones(n))[0][-1])])
        if len(ix) == 0: S.append([s.sum(), np.nan, np.nan, np.nan, np.nan, np.nan]); YET += 1; continue   # ihlalden önce pozisyon yok → olay istatistiklerine girmez
        p0 = pay_float(Fb[1:], 1 - 0.5 * s); pd0 = DP(Fb[1:], 1 - 0.5 * s)[1]; FARK.append((np.abs(p0 - pd0).max(), str(t.index[0].year), j, "gözlenen"))
        gozlenen = int((pd0[ix] < 0.6).sum()); alt = []
        for r in range(N_ALT):
            u = yeniden(s, yil, rng); assert u.sum() == s.sum()
            pu = pay_float(Fb[1:], 1 - 0.5 * u)
            if r < 3: FARK.append((np.abs(pu - DP(Fb[1:], 1 - 0.5 * u)[1]).max(), str(t.index[0].year), j, f"r={r}"))
            alt.append(int((pu[ix] < 0.6).sum()))
        alt = np.array(alt); S.append([s.sum(), gozlenen, alt.mean(), np.median(alt), (alt < gozlenen).mean() * 100, (alt == gozlenen).sum()])
    S = np.array(S, float); son, tut = np.median(NS, 0); L = [f"{len(K)} küme (ihlali dönem dışında {dis}); vade net son medyanı {son:.3f} $ (al-tut {tut:.3f})"]
    if YET == bas:
        L.append(f"   değerlendirilecek küme yok ({bas}/{bas} başlangıç) → YETERSİZ VERİ"); return L, "YETERSİZ VERİ", S
    L.append(f"   savunma günü medyan {np.nanmedian(S[:, 0]):.0f}; korunan küme gözlenen {np.nanmedian(S[:, 1]):.0f}, rastgele takvim ortalaması medyanı {np.nanmedian(S[:, 2]):.3f}")
    L.append(f"   geride bırakılan takvim yüzdesi medyan {np.nanmedian(S[:, 4]):.2f} (en az {np.nanmin(S[:, 4]):.2f}, en çok {np.nanmax(S[:, 4]):.2f}); eşitlik medyanı {np.nanmedian(S[:, 5]):.0f}/{N_ALT}")
    gecen = int((S[:, 4] > 95).sum())
    L.append(f"   %95'i geçen başlangıç {gecen}/{bas}" + (f"; değerlendirilecek kümesi olmayan başlangıç {YET} (yetersiz veri)" if YET else ""))
    return L, ("GEÇTİ" if gecen >= 15 else "GEÇMEDİ"), S


def fark_ozet(FARK, SINIR):
    """float/Decimal pay farkı özeti; hiç yol denetlenmediyse bunu söyler (hata vermez)."""
    if not FARK: return "float/Decimal pay farkı: denetlenen yol yok (yetersiz veri)", True
    en = max(FARK)
    return (f"float/Decimal pay farkı: {len(FARK)} yolda (her başlangıçta gözlenen + ilk 3 rastgele) en büyük {en[0]:.6e} ({en[1]}, j={en[2]}, {en[3]}); "
            f"{sum(f[0] > 7e-6 for f in FARK)} yolda > 7e-6; sınır {SINIR:g}"), en[0] < SINIR
