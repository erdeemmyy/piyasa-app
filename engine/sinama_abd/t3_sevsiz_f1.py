"""T3 seviyesiz hariç ek koşusu, U0 başlangıç günü 1 (t3_sevsiz.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3_sevsiz

if __name__ == "__main__":
    t3_sevsiz.calistir(1)
