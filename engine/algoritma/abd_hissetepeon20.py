"""Gece 2 Oca 2027 — hipotez: '20 gün içinde tepe uyarısı' (hisse, önceden modeli tepe20; ekranda 'Tepe / büyük hareket uyarısı' listesine karışıyor) veren hisselerde
20 işlem günü içinde gerçekten tepe dönüşü geliyor mu; bu, aynı günün bütün hisselerinden, oynaklığı eşit hisselerden ve basit listelerden daha sık mı; uyarıdan sonra getiri DÜŞÜK mü?

  python algoritma/abd_hissedip60.py --veri          (özellik paneli → /tmp/hd; önce bu)
  python algoritma/abd_hissetepeon20.py --etiket     (tepe20 etiketi; ~1 dk)
  python algoritma/abd_hissetepeon20.py --egit       (yıllık ileri yürüyüş, ~6 dk; arka planda. etiket/skor dosyaları /tmp/hd/*_tepe.*; abd_hisseon20 *_dip.* kullanır, yön uyuşmazsa durur)
  python algoritma/abd_hissetepeon20.py --denetim    (sinyal sayısı, canlı skor dağılımı, canlı kodla eşitlik; SONUÇ yazmaz)
  python algoritma/abd_hissetepeon20.py              (tam çalışma)

ÖN KAYIT (bu çalışmada hiçbir isabet ya da getiri hesaplanmadan yazıldı)
- Model, eşik, yıllık yeniden eğitim, birim (takvim yarıyılı, ≥30 sinyalli hisse-gün, eşit ağırlık), işaret çevirme p'si, oynaklık eşi ve olc() kodu abd_hisseon20.py ile AYNI; tek fark hedef:
  (t, t+20] içinde %20 zigzag TEPE dönüşü (tepeden sonra en az %20 düşüş). %20 eşiği varsayım (depoda yazılı değil).
- Önceden bilinen (kör değil): engine.py notunda 'tepe20 %28, baz %7' yazıyor (bizde üretilmedi, baz tanımı farklı olabilir); 'tepe bölgesi' sinyali getiride bilgi vermiyor, yalnız büyük hareket (31 Ara); dip20 %41/%12 (1 Oca).
- GETİRİ = t+1 kapanışından t+61 kapanışına. 'dusus' = −getiri (H3 yönü: uyarı sonrası getiri evrenden DÜŞÜK).
- Kıyaslar: evren; oynaklık eşi; üç basit liste, her gün sinyal sayısı kadar hisse: (a) zirveye en yakın = 60 günlük zirveye uzaklığı en az, eşitlikte 60 günlük getirisi en yüksek; (b) en çok yükselen = 60 günlük getirisi en yüksek;
  (c) en oynak = vol60'ı en yüksek.
- Üç p Holm ile: H1 isabet − evren > 0; H2 isabet − oynaklık eşi > 0; H3 dusus − evren > 0. Ortak koşullar: 2001-26'da ve iki yarıda (2001-13 / 2014-26) artı, Holm p < 0,05, tek yarıyıl çıkınca işaret dönmüyor, iki alt evrende artı.
- 'Uyarı hedefini tutturuyor': H1. 'Oynaklığın ötesinde bilgi': H2. 'Düşüş haber veriyor': H3 VE dusus − (a), (b), (c) 2001-26'da ve iki yarıda artı, p < 0,05.
- 'Basit listelerden iyi': isabet − (a), (b) ve (c)'nin ÜÇÜ de 2001-26'da ve iki yarıda artı, p < 0,05.
- Yanlılık: evren bugün yaşayan şirketler; tepeden sonra batanlar yok → tepe isabeti biraz düşük, uyarı sonrası getiri YUKARI kayar (H3'ün aleyhine). H3'ün geçmemesi bu yüzden kesin red değildir.
- Bilgi (ölçüt değil): artıda olma, yoldaki en kötü nokta, kümenin ilk günü, fonlar, tepeye kalan gün, yarıyıl tablosu.
- Karar: motora kural bağlanmaz (ekran listesi sınaması). Yalnız metin önerisi yazılır; ekranı bu kol değiştirmez."""
import json, os, sys
if __name__ == "__main__" and "--egit" in sys.argv: os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
import abd_hisseon20 as S
S.YON = "tepe"; H6, HD, SON = S.H6, S.HD, S.SON
OLCU = ["isabet", "dusus", "getiri", "arti", "asagi", "vol60"]; BASIT = {"yakin": "zirveye en yakın", "yukselen": "en çok yükselen", "oynak": "en oynak"}
DON = ("2001-26", "2001-13", "2014-26")


def sirala(D):
    """Basit listelerin gün içi sırası (0 = ilk seçilen). Değeri eksik olan satır NaN: seçilmez."""
    g = D.gun.values; d, r, v = D.dd60.to_numpy(float), D.r60.to_numpy(float), D.vol60.to_numpy(float); C = {}
    for ad, k in (("yakin", (-r, -d)), ("yukselen", (-r,)), ("oynak", (-v,))):
        q = np.empty(len(D)); q[np.lexsort(k + (g,))] = np.arange(len(D), dtype=float); q[~np.isfinite(np.sum(k, axis=0))] = np.nan; C[ad] = q
    return C


def hazirla():
    H, F = S.yukle(); return H, F


def etiket():
    S.etiket_hazirla(); Q = S.oku("on"); ad = json.load(open(f"{HD}/ad.json")); Q["r60"] = np.load(f"{HD}/x.npy", mmap_mode="r")[:, ad.index(R60)]; S.yaz(Q, "on")


R60 = "r60"


def olcum(ad, D, s, sat, TB, olcu, ekler=True):
    """abd_hisseon20.olc üç basit sırayla; evren/oynaklık satırları yalnız bir kez yazılır."""
    C = sirala(D)
    for i, (k, kn) in enumerate(BASIT.items()):
        if i and not ekler: break
        gec, T = [], {}; S.olc(ad if i == 0 else f"{ad} ", D.assign(dd60=C[k]), s, gec, T, olcu)
        for r in gec:
            b = r["kiyas"].startswith("basit")
            if b or i == 0: yeni = r["kiyas"].replace("basit", kn); sat.append({**r, "durum": ad, "kiyas": yeni}); TB[ad, r["olcu"], yeni, r["donem"]] = T[r["durum"], r["olcu"], r["kiyas"], r["donem"]]


def main():
    H, F = hazirla(); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); me = json.load(open(os.path.join(S.PY, "dip_tepe", "model", "on_meta.json")))["hisse_tepe20"]; y = np.quantile(H.p, np.linspace(0, 1, 101)); a = H.tarih >= "2001-01-01"
    print(f"skor {len(H)} satır, {H.tarih.min().date()}…{H.tarih.max().date()} | %95 eşik canlı {me['esik']:.3f}, yeniden {y[95]:.3f} | yüzdelik korelasyonu {np.corrcoef(y, me['yuzdelikler'])[0, 1]:.4f}")
    yy = H[H.s & a].groupby("yy").size(); print("sinyalli hisse-gün", int((H.s & a).sum()), f"(%{100 * H.s[a].mean():.1f}) | fon", int((F.s & (F.tarih >= '2001-01-01')).sum()), "| yarıyıl", len(yy), "≥30:", int((yy >= S.MIN).sum()), yy.to_dict())
    if "--denetim" in sys.argv: S.canli_esitlik(); return
    for D in (H, F): D["isabet"] = 100 * D.isabet; D["arti"] = np.where(D.getiri.notna(), 100. * (D.getiri > 0), np.nan); D["dusus"] = -D.getiri
    i = H.sort_values(["ticker", "evren", "gun"]); ig = i[i.s]; ilk = pd.Series(False, H.index); ilk[ig.index[(ig.ticker != ig.ticker.shift()) | (ig.evren != ig.evren.shift()) | (ig.gun.diff() > 60)]] = True
    z = H[H.s & a & (H.isabet == 100)].kalan; print("isabet edenlerde tepeye kalan gün: çeyrekler", z.quantile([.25, .5, .75]).tolist(), "| hisse-gün isabeti", round(H.isabet[H.s & a].mean(), 1), "tüm günler", round(H.isabet[a].mean(), 1))
    sat, TB = [], {}; olcum("ana", H, H.s.values, sat, TB, OLCU)
    for e in (1, 2): D = H[H.evren == e].reset_index(drop=True); olcum(f"evren{e}", D, D.s.values, sat, TB, OLCU[:2], False)
    olcum("ilk gün", H, ilk.values, sat, TB, OLCU[:2]); olcum("fonlar", F, F.s.values, sat, TB, OLCU[:2], False)
    R = pd.DataFrame(sat); R.to_csv(os.path.join(SON, "abd_hissetepeon20_ozet.csv"), index=False, float_format="%.5g"); print(R.round(4).to_string(index=False))
    al = lambda k, kn, d="2001-26", dr="ana": R[(R.durum == dr) & (R.olcu == k) & (R.kiyas == kn) & (R.donem == d)].iloc[0]
    HI = {"H1 hedefini tutturuyor": ("isabet", "evren"), "H2 oynaklığın ötesinde": ("isabet", "oynaklık eşi"), "H3 düşüş (ana koşul)": ("dusus", "evren")}; m = 0
    for i, (p, ad) in enumerate(sorted((al(*k).p, ad) for ad, k in HI.items())):
        k = HI[ad]; m = max(m, min(1, (3 - i) * p)); w = al(*k); iki = all(al(*k, d).fark > 0 for d in DON); alt = all(al(*k, dr=f"evren{e}").fark > 0 for e in (1, 2)); tek = w.tek_min > 0
        print(f"{ad}: Holm p {m:.5f} | dönemler artı {iki} | alt evrenler artı {alt} | tek yarıyıl {tek} → {'GEÇTİ' if m < .05 and iki and alt and tek else 'GEÇMEDİ'}")
    for k, ad in (("isabet", "Basit listelerden iyi"), ("dusus", "Düşüş − basit listeler")):
        c = {kn: all(al(k, kn, d).fark > 0 for d in DON) and al(k, kn).p < .05 for kn in BASIT.values()}; print(ad, c, "→", "GEÇTİ" if all(c.values()) else "GEÇMEDİ")
    J = pd.concat({f"{k}_{kn}": TB["ana", k, kn, "2001-26"].fark for k in OLCU[:2] for kn in ("evren", "oynaklık eşi", *BASIT.values())}, axis=1); J.to_csv(os.path.join(SON, "abd_hissetepeon20_yariyil.csv"), float_format="%.2f"); print(J.round(1).to_string())


if __name__ == "__main__":
    etiket() if "--etiket" in sys.argv else S.egit() if "--egit" in sys.argv else main()
