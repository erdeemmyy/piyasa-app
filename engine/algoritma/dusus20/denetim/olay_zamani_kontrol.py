"""#21 risk21ab bağımsız tekrarı: yeni olay tanımında alarmlar zirveden önce mi, ihlalden önce mi yarım pozisyon kuruyor?
Olay (üçüncü taraf ön tanımı): kapanış ≤ önceki 20 kapanışın en yükseği × 0,95 (ihlal günü); önceki 20 günde bu koşul hiç yok;
zirve = o 20 kapanıştaki en yüksek (eşitlikte sonuncusu); 2016-25 içinde ihlal sırası ≥ 20 ve zirve sırası ≥ 20.
Kural: ilk_alarm (R eşik, ilk alarmda 20 seans %50, süre uzamaz). w[k] = Zj gün k kararı, gün k+1 kapanışında uygulanır.
  zirvede yarım   : w[zirve−1] = 0,5 (zirve kapanışında yarım pozisyon kurulu / kuruluyor)
  ihlal öncesi    : w[ihlal−2] = 0,5 (ihlalden önceki kapanışta yarım; ihlal günü getirisi yarım taşınır)
Tepki kuralı: RV alarmı yalnız o gün olay koşulu (≤ %95 × önceki 20 zirve) da doğruysa sayılır.
Olay tarihleri yalnız ölçüm için; kurala girmez. Defter ilk_alarm.defter2 (Decimal, kuruş, 1,50 $ + %0,1).
Çalıştır: python3 -I olay_zamani_kontrol.py yahoo.csv > ../sonuc/olay_zamani.txt"""
import os, io, sys, runpy, contextlib
import numpy as np

BURA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURA)
from ilk_alarm_kural import kural_agirlik, takvim_agirlik, gecer

with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_alarm.py"), run_name="ilk_alarm")
spy, R, Zg, defter2 = M["spy"], M["R"], M["Zg"], M["defter2"]
OZ = ("vix", "rv", "term", "credit", "breadth")

# olay koşulu tüm seride, döngüyle
c = spy.to_numpy(); N = len(c)
asagi = np.zeros(N, bool)
for i in range(20, N):
    asagi[i] = c[i] <= 0.95 * c[i - 20:i].max()
g0 = spy.index.get_loc(Zg.index[0]); Zc = c[g0:g0 + len(Zg)]
olay = []
for k in range(len(Zg)):
    i = g0 + k
    if not asagi[i] or asagi[i - 20:i].any() or k < 20:
        continue
    pen = Zc[k - 20:k]; z = k - 20 + int(np.flatnonzero(pen == pen.max())[-1])
    if z >= 20:
        olay.append((z, k))
olay = np.array(olay)
print(f"olay sayısı {len(olay)}: " + ", ".join(f"{Zg.index[z]:%Y-%m-%d}→{Zg.index[k]:%Y-%m-%d}" for z, k in olay))
if len(olay) and not (np.diff(olay[:, 1]) > 20).all():
    raise RuntimeError("olaylar 20 seanstan yakın")
asagi_Z = asagi[g0:g0 + len(Zg)]


def yol(j, bayr):
    Zj = Zg.iloc[j:]; fiyat = spy.loc[Zj.index].to_numpy()[1:]; n = len(fiyat) - 1
    w, bas = bayr(n)
    nav, emir, uc = defter2(fiyat, w)
    z, k = olay[:, 0] - j, olay[:, 1] - j
    yz = w[z - 1] == 0.5; yi = w[k - 2] == 0.5
    return dict(son=nav[-1], dd=100 * (nav / np.maximum.accumulate(nav) - 1).min(), emir=emir, ucret=uc, zirve=int(yz.sum()),
                once=int(yi.sum()), gec=int((yi & ~yz).sum()), ikisi=int((yi & yz).sum()), yarim=100 * float((w == 0.5).mean()), w=w, bas=bas)


def bayrak(k, j, n, tepki=False):
    b = R[k].loc[Zg.index[j:]].to_numpy()[:n].copy()
    if tepki:
        b = b & asagi_Z[j:j + n]
    return b


S = {}
for k in OZ:
    S[k] = [yol(j, lambda n, k=k, j=j: kural_agirlik(bayrak(k, j, n))) for j in range(20)]
S["tepki"] = [yol(j, lambda n, j=j: kural_agirlik(bayrak("rv", j, n, True))) for j in range(20)]
S["takvim-vix"] = [yol(j, lambda n, j=j: takvim_agirlik(bayrak("vix", j, n))) for j in range(20)]
S["al-tut"] = [yol(j, lambda n: (np.ones(n), [])) for j in range(20)]
md = lambda nm, a: float(np.median([o[a] for o in S[nm]]))
print("\n2016-25, 20 başlangıç medyanı (zirvede/ihlal öncesi yarım: 19 olaydan kaçı)")
print("   kural        son $      düşüş %  emir  ücret $   zirvede  ihlal öncesi  geç(yalnız öncesi)  ikisi  yarım gün %")
for nm in (*OZ, "tepki", "takvim-vix", "al-tut"):
    print(f"   {nm:11s} {md(nm, 'son'):9.3f}  {md(nm, 'dd'):8.3f}  {md(nm, 'emir'):4g}  {md(nm, 'ucret'):7.3f}   {md(nm, 'zirve'):5g}  {md(nm, 'once'):8g}  {md(nm, 'gec'):12g}  {md(nm, 'ikisi'):9g}  {md(nm, 'yarim'):8.3f}")
ayni = sum(np.array_equal(a["w"], b["w"]) for a, b in zip(S["vix"], S["credit"]))
print(f"   kredi ve VIX ağırlık yolu aynı olan başlangıç: {ayni}/20 (bayrak günü farkı {int((R['vix'].loc['2016':] != R['credit'].loc['2016':]).sum())})")
erken = sum(o["zirve"] * 2 >= len(olay) for o in S["rv"])
print(f"   RV erken kapsama (zirvede yarım ≥ olayların yarısı): {erken}/20 → {'GEÇTİ' if erken >= 15 else 'geçmedi'}")

print("\nolay başına (başlangıç 0): zirvede / ihlal öncesi yarım mı, ve en yakın RV blok başlangıcı")
o0 = S["rv"][0]; bas = np.array(o0["bas"])
for z, k in olay:
    onc = bas[bas <= k - 2]; son_bas = Zg.index[onc[-1]].strftime("%Y-%m-%d") if len(onc) else "-"
    print(f"   {Zg.index[z]:%Y-%m-%d} → {Zg.index[k]:%Y-%m-%d}: RV zirvede {'yarım' if o0['w'][z - 1] == .5 else 'tam '}  ihlal öncesi {'yarım' if o0['w'][k - 2] == .5 else 'tam '}"
          f"  son blok kararı ≤ ihlal−2: {son_bas}  | VIX {'Y' if S['vix'][0]['w'][z - 1] == .5 else 'T'}/{'Y' if S['vix'][0]['w'][k - 2] == .5 else 'T'}"
          f"  vade {'Y' if S['term'][0]['w'][z - 1] == .5 else 'T'}/{'Y' if S['term'][0]['w'][k - 2] == .5 else 'T'}")

son = {nm: (np.array([o["son"] for o in S[nm]]), np.array([o["dd"] for o in S[nm]])) for nm in S}
print("\ntepki kuralı (ölçüt: son bakiye > +0,005 $ VE düşüş daha hafif, RV ve takvim VIX'e karşı aynı başlangıçlarda ≥15/20)")
for nm in ("rv", "takvim-vix"):
    a = son["tepki"][0] - son[nm][0] > .005; b = son["tepki"][1] - son[nm][1] > 1e-6
    print(f"   vs {nm:10s}: son {a.sum()}/20, düşüş {b.sum()}/20, ikisi {(a & b).sum()}/20")
kes, ok = gecer(*son["tepki"], [son["rv"], son["takvim-vix"]])
print(f"   ortak {kes}/20 → {'GEÇTİ' if ok else 'geçmedi'}")
