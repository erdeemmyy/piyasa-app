"""Gece 29 Ara 2026 — hipotez: hisse kartındaki 'Fırsat kuralı 6 ay sonra artıda olma oranını geçmişte %77–81 verdi' cümlesi, hisse-günleri yerine piyasa
olayları sayılınca da taban orandan yüksek mi; kural hisse SEÇİYOR mu, yoksa yalnız piyasanın toparlandığı dönemleri mi yakalıyor?

  python algoritma/abd_firsat126.py --veri      (365 hisse + 26 fon kapanışı → veri/firsat*.pkl, ~1 dk)
  python algoritma/abd_firsat126.py --denetim   (olay tarihleri ve hisse-gün sayıları; GETİRİ yazmaz)
  python algoritma/abd_firsat126.py             (tam çalışma)

ÖN KAYIT (getiriler hesaplanmadan, yalnız olay tarihleri / sayılarına bakılarak yazıldı)
- Kural (engine._hisse_firsat, DEĞİŞTİRİLMEDİ): PİYASA koşulu = (durum AYI değil ve SPY < SMA200) ya da (VIX'in 120 günlük zirvesi ≥ 40 ve yıllık enflasyon ≤ %3);
  HİSSE koşulu = 252 günlük zirveden %20'den fazla aşağıda. Piyasa durumu motorun kendi işleviyle (Engine._run) ve önbellek verisiyle üretilir (FRED kapalı).
- Önceden bilinen (kör değil): hisse-gün oranları %79–81, 1994–2000 %65, taban %65 (engine.py). Olay bazlı sayı, aynı gün farkı, yarılar ve p değerleri bilinmiyordu.
- Ölçü: t+1 kapanışından t+127 kapanışına (126 işlem günü) getiri ve artıda olma oranı. Evren: motorun 365 hissesi (bugün yaşayanlar).
- OLAY = piyasa koşulunun, arası 126 işlem gününden kısa boşluklarla süren tek dönemi. Olayın değeri = o olaydaki bütün aktif hisse-günlerinin ortalaması; olaylar EŞİT ağırlıklı.
- Dönem: 2001-26 ana; yarılar 2001-13 / 2014-26; 1994-2000 ayrı yazılır. Olay başladığı güne göre döneme girer; sonucu dönem sınırını aşan günler düşer.
- İki soru:
  İDDİA: olay ortalaması artıda olma oranı − aynı dönemin bütün hisse-günlerinin oranı (taban). p = piyasa koşulunun bütün dairesel kaymaları (olaylar yeniden kurulur), tek yanlı.
  SEÇİM: aynı gün, kurala uyan hisseler − evrenin tamamı (getiri farkı), olay ortalaması. p = olay işareti çevirme (20.000), tek yanlı. İki p Holm ile düzeltilir.
- 'Cümle olay sayımında da doğru' için: İDDİA farkı 2001-26'da ve iki yarıda artı, Holm p < 0,05, tek olay çıkınca işaret dönmüyor.
- 'Kural hisse seçiyor' için: SEÇİM farkı 2001-26'da ve iki yarıda artı, Holm p < 0,05, iki alt evrende (evren / evren2) ayrı ayrı artı, FONLARDA (9 sektör + 17 ülke fonu; batan şirket
  sorunu çok daha az) artı, tek olay çıkınca işaret dönmüyor.
- Yanlılık: evren bugün yaşayan büyük şirketler. Zirveden çok düşüp batanlar yok; bu, SEÇİM farkını YUKARI iter. Geçmezse sonuç güçlü, geçerse kanıt zayıf sayılır.
- Güç: 2001-26'da en çok 16 olay var; küçük etkiler görülemez. 'Gösterilemedi', 'işe yaramaz' değildir.
- Karar: motora kural bağlanmaz (bu bir ekran cümlesi sınaması). Geçmezse metin düzeltmesi önerilir; ekranı bu kol değiştirmez.
- Bilgi (ölçüt değil): enflasyon > %3 iken olaylar; iki piyasa koşulu ayrı; 63 / 252 gün; olay arası 60; yalnız olayın ilk günü; medyan hisse farkı.
- SONUÇTAN SONRA eklendi (--ek; ölçüt değil, tanı): dönem ve fon p değerleri, 2019-26 (kural 2001-18'de seçilmişti), olayın kaçıncı gününde alındığı, aynı gün evren oranı, bugünkü durum.
Motor dosyası değiştirilmez."""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); PY = os.path.join(ENG, "piyasa_yonu")
sys.path[:0] = [BURA, ENG, PY, os.path.join(PY, "hisse")]
import veri
from evren import TICKERS
from evren2 import SEKTOR2
SON = os.path.join(BURA, "sonuclar"); PKL = os.path.join(veri.VERI, "firsat.pkl"); PKF = os.path.join(veri.VERI, "firsat_fon.pkl"); T = pd.Timestamp; H = ARA = 126
FON = "XLK XLF XLE XLV XLI XLY XLP XLU XLB EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW".split()
DONEM = {"2001-26": ("2001-01-01", None), "2001-13": ("2001-01-01", "2014-01-01"), "2014-26": ("2014-01-01", None), "1994-2000": ("1994-01-01", "2001-01-01")}


def indir():
    kap = lambda D: pd.DataFrame({k: v.Close for k, v in D.items()}).sort_index()
    for ad, tk, fn in (("hisse", TICKERS + list(SEKTOR2), PKL), ("fon", FON, PKF)):
        d = kap(veri._yf(tk, "1990-01-01")); pd.to_pickle(d, fn); print(ad, d.shape, d.index[-1].date(), "eksik", [t for t in tk if t not in d])


def piyasa():
    from phantom_direction.engine import Engine
    e = Engine(os.path.join(PY, "data")); e.load(); o = e._run("SPY"); sp = o.fiyat; m = e.ctx.reindex(sp.index, method="ffill")
    k1 = (o.durum != "AYI") & (sp < sp.rolling(200).mean()); k2 = (m.vix_zirve_120g >= 40) & (m.enflasyon_yillik <= 3)
    return pd.DataFrame(dict(k1=k1, k2=k2, k=k1 | k2, enf=m.enflasyon_yillik > 3))


def olaylar(k, ara=ARA):
    """Aktif günlerin sıraları, olay numarası."""
    ix = np.flatnonzero(k); return ix, (np.cumsum(np.r_[0, np.diff(ix) > ara]) if len(ix) else ix)


class Panel:
    """Günlük toplamlar: kurala uyan ve bütün hisseler için sayı, artı sayısı, getiri toplamı."""
    def __init__(self, C, idx, h=H):
        C = C.reindex(idx).ffill(limit=5); Y = 100 * (C.shift(-(h + 1)) / C.shift(-1) - 1); self.zirve = C.rolling(252, min_periods=252).max()
        ok = Y.notna() & self.zirve.notna(); dus = ok & (C / self.zirve - 1 < -0.20); f = lambda M: (M.sum(axis=1).values.astype(float), ((Y > 0) & M).sum(axis=1).values.astype(float), Y.where(M).sum(axis=1).values)
        self.idx, self.h = idx, h; self.a, self.ah, self.ar = f(dus); self.n, self.nh, self.nr = f(ok)
        self.son = np.full(len(idx), np.datetime64("2100-01-01"), dtype="datetime64[ns]"); self.son[:-(h + 1)] = idx.values[h + 1:]
        self.med = (Y.where(dus).median(axis=1) - Y.where(ok).median(axis=1)).values

    def gecerli(self, a, b):
        m = (self.idx >= T(a)) & (self.n > 0); return np.asarray(m & (self.son < np.datetime64(b)) if b else m)

    def taban(self, m): return 100 * self.nh[m].sum() / self.n[m].sum(), self.nr[m].sum() / self.n[m].sum()

    def gunler(self, k, a, b, ara=ARA, ilk=False):
        """Olaylar TAM seride kurulur; dönemde başlayan her olay için (olayın bütün günleri, sayılan günler). olay(), ozet() ve
        kaydirma() hep bunu kullanır (29 Ara düzeltmesi: kaydirma eskiden olayları kesilmiş seride yeniden kuruyordu)."""
        m = self.gecerli(a, b); ix, no = olaylar(np.asarray(k, bool), ara); out = []
        for j in range(no[-1] + 1 if len(ix) else 0):
            g0 = ix[no == j]
            if self.idx[g0[0]] < T(a) or (b and self.idx[g0[0]] >= T(b)): continue
            g = g0[m[g0] & (self.a[g0] > 0)]; g = g[:1] if ilk else g
            if len(g): out.append((g0, g))
        return out

    def olay(self, k, a, b, ara=ARA, ilk=False):
        """Dönemde başlayan her olay için: başlangıç, bitiş, hisse-gün, artı %, getiri, aynı gün evren farkı (artı %, getiri)."""
        out = []
        for g0, g in self.gunler(k, a, b, ara, ilk):
            w = self.a[g] / self.a[g].sum(); oh, orr = 100 * self.nh[g] / self.n[g], self.nr[g] / self.n[g]; ah, ar = 100 * self.ah[g] / self.a[g], self.ar[g] / self.a[g]
            out.append((self.idx[g0[0]], self.idx[g0[-1]], len(g), self.a[g].sum(), w @ ah, w @ ar, w @ (ah - oh), w @ (ar - orr), w @ oh, w @ self.med[g]))
        return pd.DataFrame(out, columns="bas son gun hisse_gun arti getiri arti_fark getiri_fark evren_arti medyan_fark".split())


def kaydirma(P, k, a, b, ara=ARA, tum=False):
    """Piyasa koşulunun bütün dairesel kaymaları: olay ortalaması artı oranının tek yanlı p değeri.
    Koşul dönemin geçerli günleri içinde döndürülür, dönem dışı günler yerinde kalır; olaylar her kaymada TAM seride, olay() ile
    aynı tanımla kurulur (dönemden önce başlayan olay sayılmaz). Kayma 0 istatistiği = olay().arti.mean(). Dönüş: p, ort., sapma, ist., kayma sayısı."""
    kf = np.asarray(k, bool); ii = np.flatnonzero(P.gecerli(a, b))
    def ist(q):
        v = [100 * P.ah[g].sum() / P.a[g].sum() for _, g in P.gunler(q, a, b, ara)]; return np.mean(v) if v else np.nan
    def kay(s):
        q = kf.copy(); q[ii] = np.roll(kf[ii], s); return ist(q)
    ks = range(1, len(ii)) if tum else range(ARA, len(ii) - ARA)    # tum=True: sıfır dışındaki BÜTÜN kaymalar (ön kayıt metni); varsayılan: uçlardan 126'şar hariç (yayımlanan sonuç)
    x = ist(kf); z = np.array([kay(s) for s in ks]); z = z[~np.isnan(z)]
    return (1 + (z >= x - 1e-12).sum()) / (len(z) + 1), z.mean(), z.std(), x, len(z)


def isaret(v, n=20000):
    r = np.random.default_rng(20261229); v = np.asarray(v); z = (r.choice([-1, 1], (n, len(v))) * v).mean(axis=1); return (1 + (z >= v.mean() - 1e-12).sum()) / (n + 1)


def ozet(P, k, a, b, **kw):
    O = P.olay(k, a, b, **kw); m = P.gecerli(a, b); th, tr = P.taban(m); d = lambda x: round(float(x), 2)
    gl = [g for _, g in P.gunler(k, a, b, kw.get("ara", ARA), kw.get("ilk", False))]; g = np.concatenate(gl) if gl else np.array([], int)   # sayılan günler (ilk=True: yalnız ilk günler)
    if not len(O): return dict(olay=0), O
    return dict(olay=len(O), hisse_gun=int(P.a[g].sum()), gun_arti=d(100 * P.ah[g].sum() / P.a[g].sum()), olay_arti=d(O.arti.mean()), taban_arti=d(th), iddia=d(O.arti.mean() - th), tabani_gecen=int((O.arti > th).sum()),
                olay_getiri=d(O.getiri.mean()), taban_getiri=d(tr), secim_arti=d(O.arti_fark.mean()), secim_getiri=d(O.getiri_fark.mean()), secim_gecen=int((O.getiri_fark > 0).sum()), secim_medyan=d(O.medyan_fark.mean())), O


def main():
    K = piyasa(); idx = K.index; C = pd.read_pickle(PKL); k = K.k.values; pd.set_option("display.width", 260); pd.set_option("display.max_columns", 30)
    e1, e2 = [t for t in TICKERS if t in C], [t for t in SEKTOR2 if t in C and t not in TICKERS]; P = Panel(C, idx)
    if "--denetim" in sys.argv:
        for d, (a, b) in DONEM.items(): O = P.olay(k, a, b); print(d, "olay", len(O)); print(O[["bas", "son", "gun", "hisse_gun"]].to_string(index=False))
        print("evren", len(e1), "evren2", len(e2)); return
    PF = Panel(pd.read_pickle(PKF), idx); sat = []; ek = lambda ad, d, p, kk, **kw: sat.append(dict(durum=ad, donem=d, **ozet(p, kk, *DONEM[d], **kw)[0]))
    for d in DONEM: ek("ana", d, P, k)
    for ad, p in (("evren", Panel(C[e1], idx)), ("evren2", Panel(C[e2], idx)), ("fonlar", PF)):
        for d in DONEM: ek(ad, d, p, k)
    for ad, kk in (("koşul 1 (SPY<200, ayı değil)", K.k1.values), ("koşul 2 (VIX zirvesi)", K.k2.values), ("enflasyon > %3", (K.k & K.enf).values), ("enflasyon ≤ %3", (K.k & ~K.enf).values)): ek(ad, "2001-26", P, kk)
    for h in (63, 252): ek(f"ufuk {h}", "2001-26", Panel(C, idx, h), k)
    ek("olay arası 60", "2001-26", P, k, ara=60); ek("yalnız ilk gün", "2001-26", P, k, ilk=True)
    R = pd.DataFrame(sat); R.to_csv(os.path.join(SON, "abd_firsat126_ozet.csv"), index=False); print(R.to_string(index=False))
    a, b = DONEM["2001-26"]; O = P.olay(k, a, b); th, _ = P.taban(P.gecerli(a, b)); p1, zo, zs, x, _ = kaydirma(P, k, a, b); p2 = isaret(O.getiri_fark)
    s = sorted([p1, p2]); h = {s[0]: min(1, 2 * s[0]), s[1]: max(min(1, 2 * s[0]), s[1])}
    cik = lambda v: [np.delete(v.values, i).mean() for i in range(len(v))]
    print(f"\nİDDİA: olay artı %{x:.1f} taban %{th:.1f} | kaymış dizilerin ortalaması %{zo:.1f} sapma {zs:.1f} | p {p1:.4f} Holm {h[p1]:.4f} | tek olay çıkınca fark {min(cik(O.arti)) - th:+.1f} … {max(cik(O.arti)) - th:+.1f}")
    print(f"SEÇİM: getiri farkı {O.getiri_fark.mean():+.2f} puan | p {p2:.4f} Holm {h[p2]:.4f} | tek olay çıkınca {min(cik(O.getiri_fark)):+.2f} … {max(cik(O.getiri_fark)):+.2f}")
    OO = pd.concat([P.olay(k, *DONEM["1994-2000"]), O]); OO.to_csv(os.path.join(SON, "abd_firsat126_olay.csv"), index=False, float_format="%.2f"); print(OO.to_string(index=False, float_format="%.2f"))


def ekler():
    """Sonuçtan sonra eklenen tanılar; ön kayıt ölçütü değildir."""
    K = piyasa(); idx = K.index; C = pd.read_pickle(PKL); k = K.k.values; P = Panel(C, idx); PF = Panel(pd.read_pickle(PKF), idx)
    for ad, p in (("hisse", P), ("fon", PF)):
        for d, (a, b) in {**DONEM, "2019-26": ("2019-01-01", None)}.items():
            if d == "1994-2000": continue
            O = p.olay(k, a, b); th, _ = p.taban(p.gecerli(a, b)); q, zo, zs, x, nk = kaydirma(p, k, a, b); qt, *_, nt = kaydirma(p, k, a, b, tum=True)
            print(f"{ad:6s} {d:8s} olay {len(O):2d} artı %{O.arti.mean():.1f} (kayma ist. %{x:.1f}, {nk} kayma) taban %{th:.1f} fark {O.arti.mean() - th:+.1f} p {q:.4f} (bütün {nt} kayma p {qt:.4f}) | aynı gün evren artı %{O.evren_arti.mean():.1f}, artı farkı {O.arti_fark.mean():+.1f} (ters yönde p {isaret(-O.arti_fark):.4f}) | getiri farkı {O.getiri_fark.mean():+.2f} p {isaret(O.getiri_fark):.4f}")
    a, b = DONEM["2001-26"]; m = P.gecerli(a, b); ix, no = olaylar(k); th, _ = P.taban(m); sira = np.concatenate([np.arange((no == j).sum()) for j in range(no[-1] + 1)])
    for lo, hi in ((0, 1), (0, 5), (5, 20), (20, 60), (60, 999)):
        v = [100 * P.ah[g].sum() / P.a[g].sum() for j in range(no[-1] + 1) if len(g := np.array([i for i in ix[(no == j) & (sira >= lo) & (sira < hi)] if m[i] and P.a[i] > 0], int))]
        print(f"olayın {lo + 1}.–{hi}. aktif günü: olay {len(v)} artı %{np.mean(v):.1f} taban %{th:.1f}")
    dd = C.reindex(idx).ffill(limit=5); dd = dd / dd.rolling(252, min_periods=252).max() - 1; s = K.iloc[-1]
    print("bugün", idx[-1].date(), "piyasa koşulu", bool(s.k), "| koşul1", bool(s.k1), "koşul2", bool(s.k2), "enflasyon>3", bool(s.enf), "| %20+ aşağıda hisse", int((dd.iloc[-1] < -0.20).sum()), "/", int(dd.iloc[-1].notna().sum()))


if __name__ == "__main__":
    indir() if "--veri" in sys.argv else ekler() if "--ek" in sys.argv else main()
