"""Sınama 62 (s62_endustri.py): evren U0, başlangıç günleri EA.FAZLAR."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s62_endustri as S

if __name__ == "__main__":
    S.kur(); S.EA.main("U0", S.EA.FAZLAR)
