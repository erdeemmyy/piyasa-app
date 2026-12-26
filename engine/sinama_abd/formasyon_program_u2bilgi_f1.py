"""Sınama 55 bilgi koşusu: U2 evreni, başlangıç günü 1; yalnız 'T3 %3 teyit · 2a' ve 'G5 ADX ≥ 25 · 2a' (Genel Müdür isteği, 26 Ara; üç şartla geçmedi etiketiyle raporlanır)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formasyon_program as FP

if __name__ == "__main__":
    FP.SECIM.update({"T3 %3 teyit (3 gün) · 2a", "G5 ADX ≥ 25 · 2a"})
    assert FP.SECIM <= set(FP.ADAY), FP.SECIM - set(FP.ADAY)
    print("U2 bilgi koşusu:", sorted(FP.SECIM), flush=True)
    FP.EA.main("U2", (1,))
