"""Sınama 62 (s62_endustri.py): evren U2, başlangıç günleri (1,)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s62_endustri as S

if __name__ == "__main__":
    S.kur(); S.EA.main("U2", (1,))
