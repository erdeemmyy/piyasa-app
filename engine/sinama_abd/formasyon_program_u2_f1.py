"""Sınama 55: U2 evreni, başlangıç günü 1, yalnız U0'da en az bir günde geçen adaylar (formasyon_program.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import formasyon_program as FP

if __name__ == "__main__":
    FP.SECIM.update(FP.u0_gecen()); print("U2 seçimi:", sorted(FP.SECIM), flush=True)
    if not FP.SECIM: print("U0da geçen aday yok; U2 koşulmadı"); sys.exit(0)
    FP.EA.main("U2", (1,))
