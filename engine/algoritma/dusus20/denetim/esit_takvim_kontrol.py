"""#21 risk21cf (#90) bağımsız tekrarı: vade (VIX/VIX3M) savunma takviminin zamanlaması, aynı savunma süresini taşıyan rastgele takvimlerden iyi mi?
Her başlangıçta gözlenen 20 seanslık yarım pay durumu (kural_agirlik, p_term ≥ 0,20 temiz gün) yıl yıl ele alınır: her yılda savunma
bloklarının uzunlukları ve sırası, yılın ilk/son gününün durumu korunur; tam risk boşlukları rastgele pozitif bileşimle (eşit olasılıklı)
yeniden dağıtılır. Kendi üretecimiz ve tohumumuz (numpy PCG64, 2027) → sayılar üçüncü tarafınkiyle birebir değil, dağılım olarak karşılaştırılır.
Ölçü: #89 kümelerinin ilk %5 ihlal kapanışından önce gerçekleşen pay < %60 olan küme sayısı; sıra = gözlenenden KESİN az koruyan takvim yüzdesi.
Ölçüt (üçüncü taraf): sıra > %95, ≥ 15/20 başlangıçta, iki dönemde. Pay kayan noktalı kendi defterimizle (Decimal defter_pay ile örnek takvimlerde
karşılaştırılır, en büyük fark yazdırılır, sınır 1e-4; fark kuruş ve 6 hane adet yuvarlamasından); net son değer Decimal defter2.
Çalıştır: python3 -I esit_takvim_kontrol.py yahoo.csv > ../sonuc/esit_takvim.txt"""
import os, io, sys, runpy, contextlib
import numpy as np, pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from takvim_ortak import donem_takvim, fark_ozet

BURA = os.path.dirname(os.path.abspath(__file__))
sys.argv = sys.argv[:2]
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    M = runpy.run_path(os.path.join(BURA, "ilk_ihlal_pay_kontrol.py"), run_name="ihlal")
T, kural_agirlik, DP, defter2 = M["T"], M["kural_agirlik"], M["DP"], M["Y"]["defter2"]
N_ALT = 999; rng = np.random.default_rng(2027)


FARK = []; SINIR = 1e-4   # float/Decimal pay farkı sınırı (eşik 0,60; kuruş ve 6 hane adet yuvarlaması)
for a_, b_ in (("2019", "2022"), ("2023", "2025"), ("2026", "2026")):
    t = T.loc[a_:b_]
    L, karar, _ = donem_takvim(t, T.fiyat.to_numpy(), T.index.get_loc(t.index[0]), kural_agirlik, DP, defter2, rng, N_ALT, FARK)
    print(f"{a_}-{b_}: " + L[0]); [print(x) for x in L[1:]]
satir, ok_ = fark_ozet(FARK, SINIR); print(satir); assert ok_
