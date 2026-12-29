"""#21 risk21z bağımsız tekrarı: günlük RV kuralı (ilk alarmda 20 seans %50, R eşik) ile eğitimde (2013-15) sabitlenmiş
ortalama ağırlığın iki pasif sürümünü karşılaştırır.
  sabit-tut : başta bir kez hedef ağırlıkta al, dönem sonuna kadar dokunma (ağırlık kayar)
  yıllık    : her yılın ilk kapanışında hedef ağırlığa dengele (brüt ≤ ücret ise emir atlanır)
Ek olarak: yıl yıl getiri ayrışması ve ağırlık kaymasının katkısı. Kayma için kullanılan geri-hedef / geri-gercek satırları
sınama dönemi bittikten sonra bilinen RV ortalamasını kullanır: geriye dönük, yalnız tanı amaçlı ayrıştırma, zamanlama kazancı değildir.
Bayraklar ve olay verisi ilk_alarm.py'den (runpy, çıktısı bastırılır); defter burada ayrı yazıldı (Decimal, kuruş).
Çalıştır: python3 -I rv_sabit_kontrol.py yahoo.csv > ../sonuc/rv_sabit.txt
Para: Decimal; adet 6 hane aşağı, brüt ve ücret kuruşa ROUND_HALF_EVEN; ücret 1,50 $ + %0,1; ertesi kapanış; faiz yok.
Ölçüt (üçüncü taraf ön tanımı): RV son bakiye > +0,005 $, en büyük düşüş daha hafif (> 1e-6 puan), Sharpe0 daha yüksek;
iki pasif kıyasa karşı aynı başlangıçlarda ≥15/20."""
import sys, os, io, runpy, contextlib
import numpy as np, pandas as pd
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_EVEN

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik
from hesap500 import alim_sinirla

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
spy, R, Zg, defter2 = M["spy"], M["R"], M["Zg"], M["defter2"]
SABIT, ORAN = D("1.50"), D("0.001")
K = lambda v: v.quantize(D("0.01"), rounding=ROUND_HALF_EVEN)


def defter(fiyat, w, dengele):
    """fiyat[k]: k. işlem fiyatı (karar günü k'nın ertesi kapanışı). w[k]: k. karar ağırlığı (len = len(fiyat)-1).
    Emir: hedef değişince ya da dengele[k] günü; son fiyatta tamamı satılır. Dönüş: nav (len fiyat + 1), ağırlık, emir, ücret."""
    nakit, q = D(500), D(0); nav = [500.]; agr = [0.]; eski = None; emir = 0; ucret = D(0); n = len(w)
    for k in range(len(fiyat)):
        f = D(repr(float(fiyat[k]))); son = k == n
        h = D(0) if son else D(repr(float(w[k])))
        if son or h != eski or dengele[k]:
            fk = h * (nakit + q * f - SABIT) - q * f; sg = 1 if fk > 0 else -1
            adet = (abs(fk) / (f * (1 + sg * ORAN * h))).quantize(D("0.000001"), rounding=ROUND_DOWN) * sg
            if son:
                adet = -q
            adet = alim_sinirla(nakit, adet, f, True, SABIT, ORAN)                       # kuruş sınırı: brüt + ücret ≤ nakit (yalnız alım)
            br = K(abs(adet) * f); u = K(SABIT + ORAN * br)
            if br > u or son:
                nakit -= sg * br + u; q += adet; emir += 1; ucret += u
            elif eski is None:
                raise RuntimeError("ilk emir brüt ≤ ücret")
            eski = h
            if nakit < 0 or q < 0:
                raise RuntimeError("eksi bakiye")
        v = nakit + q * f; nav.append(float(v)); agr.append(float(q * f / v) if v > 0 else 0.)
    if q != 0:
        raise RuntimeError("son gün pozisyon kaldı")
    return np.array(nav), np.array(agr), emir, float(ucret)


# eğitim hedefi: 2013-15 günlük RV kuralının ortalama ağırlığı (son iki karar günü uygulanamaz → dışarıda)
egit = R["rv"].loc["2013":"2015"].to_numpy()
HEDEF = float(kural_agirlik(egit)[0][:-2].mean())
print(f"eğitim hedefi (2013-15 günlük RV ortalama ağırlık): {HEDEF:.10f}")


def olc(Zj, nav, agr):
    p = spy.loc[Zj.index].to_numpy(); r = np.diff(nav) / nav[:-1]           # nav[i] = Zj gün i kapanışı (nav[0] = 500 $)
    e = agr[1:-1]; g = np.diff(p[1:]) / p[1:-1]                    # gün 1…L-2 sonu ağırlık ile ertesi gün getirisi
    return dict(son=nav[-1], dd=100 * (nav / np.maximum.accumulate(nav) - 1).min(), sh=np.sqrt(252) * r.mean() / r.std(),
                agr=100 * e.mean(), zam=25200 * np.mean((e - e.mean()) * g))


def kos(bas, bit, ad, yillik=False):
    Zp = Zg.loc[bas:bit]; out = []
    for j in range(20):
        Zj = Zp.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
        yil = Zj.index.year.to_numpy(); yeni = np.r_[False, yil[1:] != yil[:-1]][1:]   # fiyat[k] = Zj gün k+1
        hic = np.zeros(n + 1, bool)
        wr = kural_agirlik(R["rv"].loc[Zj.index].to_numpy()[:n])[0]
        r = {}
        nav, agr, em, uc = defter(fiyat, wr, hic)
        ref = defter2(fiyat, wr)[0]
        if not np.array_equal(nav, ref):
            raise RuntimeError("defter ilk_alarm.defter2 ile uyuşmuyor")
        r["rv"] = dict(olc(Zj, nav, agr), emir=em, ucret=uc, hedef=100 * wr.mean(), nav=nav)
        for nm, h, dg in (("sabit-tut", HEDEF, hic), ("yillik", HEDEF, yeni), ("hold", 1.0, hic)):
            nav, agr, em, uc = defter(fiyat, np.full(n, h), dg)
            r[nm] = dict(olc(Zj, nav, agr), emir=em, ucret=uc, nav=nav)
        # TANI AMAÇLI, GERİYE DÖNÜK hedef eşlemesi: RV'nin bu yoldaki ortalama hedefi / gerçekleşen ağırlığı ancak dönem bitince bilinir.
        # İşlem yapılabilir kıyas değildir; ölçüt yalnız 2013-15'te dondurulan sabit-tut ve yıllık kıyaslarıyla verilir.
        for nm, h in (("geri-hedef(tanı)", wr.mean()), ("geri-gercek(tanı)", r["rv"]["agr"] / 100)):
            nav, agr, em, uc = defter(fiyat, np.full(n, round(h, 6)), yeni)
            r[nm] = dict(olc(Zj, nav, agr), emir=em, ucret=uc, nav=nav)
        r["_idx"] = Zj.index
        out.append(r)
    md = lambda nm, k: float(np.median([o[nm][k] for o in out]))
    print(f"\n== {ad} ({Zp.index[0]:%Y-%m-%d} … {Zp.index[-1]:%Y-%m-%d}), 20 başlangıcın medyanı ==")
    print("   strateji          son $      düşüş %   Sharpe0  ort.ağırlık %  zamanlama(puan/yıl)  emir  ücret $")
    for nm in ("rv", "sabit-tut", "yillik", "hold", "geri-hedef(tanı)", "geri-gercek(tanı)"):
        print(f"   {nm:17s} {md(nm, 'son'):9.3f}  {md(nm, 'dd'):8.3f}  {md(nm, 'sh'):7.3f}  {md(nm, 'agr'):9.3f}  {md(nm, 'zam'):+10.3f}  {md(nm, 'emir'):6g}  {md(nm, 'ucret'):7.3f}")
    print(f"   RV karar ağırlığı ortalaması (hedef) medyanı {md('rv', 'hedef'):.3f} % (eğitim {100 * HEDEF:.3f} %)")
    kaz = {}
    for nm in ("sabit-tut", "yillik", "hold", "geri-hedef(tanı)", "geri-gercek(tanı)"):
        w = np.array([[o["rv"]["son"] - o[nm]["son"] > .005, o["rv"]["dd"] - o[nm]["dd"] > 1e-6, o["rv"]["sh"] > o[nm]["sh"]] for o in out])
        kaz[nm] = w.all(1)
        print(f"   RV vs {nm:17s}: son {w[:, 0].sum():2d}/20, düşüş {w[:, 1].sum():2d}/20, Sharpe0 {w[:, 2].sum():2d}/20, üçü birden {w.all(1).sum():2d}/20")
    ort = (kaz["sabit-tut"] & kaz["yillik"]).sum()
    print(f"   ortak (sabit-tut VE yıllık, aynı başlangıç): {ort}/20 → {'GEÇTİ' if ort >= 15 else 'geçmedi'} (gereken 15)")
    if yillik:
        print("   yıl yıl (aynı defter içinde yıl getirisi %, 20 başlangıcın medyanı; RV−yıllık farkı ve RV'nin önde olduğu başlangıç sayısı)")
        print("   yıl    RV       yıllık   sabit-tut  al-tut   RV−yıllık  önde  geri-gercek(tanı)  RV−geri-gercek(tanı)")
        for y in range(int(Zp.index[0].year), int(Zp.index[-1].year) + 1):
            sat = {nm: [] for nm in ("rv", "yillik", "sabit-tut", "hold", "geri-gercek(tanı)")}
            for o in out:
                ix = o["_idx"]; m = np.where(ix.year == y)[0]
                if len(m) == 0:
                    continue
                a, b = max(m[0] - 1, 0), m[-1]                    # önceki yıl sonu → bu yıl sonu
                for nm in sat:
                    v = o[nm]["nav"]; sat[nm].append(100 * (v[b] / v[a] - 1))
            d = np.array(sat["rv"]) - np.array(sat["yillik"]); d2 = np.array(sat["rv"]) - np.array(sat["geri-gercek(tanı)"])
            med = {nm: np.median(v) for nm, v in sat.items()}
            print(f"   {y}  {med['rv']:+7.2f}  {med['yillik']:+7.2f}  {med['sabit-tut']:+8.2f}  {med['hold']:+7.2f}  {np.median(d):+8.2f}  {int((d > 0).sum()):2d}/{len(d)}"
                  f"  {med['geri-gercek(tanı)']:+8.2f}  {np.median(d2):+8.2f}")
    return out


kos("2016-01-01", "2025-12-31", "2016-25", yillik=True)
kos("2016-01-01", "2020-12-31", "2016-20 (ayrı 500 $)")
kos("2021-01-01", "2025-12-31", "2021-25 (ayrı 500 $)")
