"""ABD swing kodunu (../swing) BIST verisine uyarlar. Fiyatlar USD bazinda; piyasa = XU100 (USD)."""
import os, sys
import numpy as np, pandas as pd
SW = os.environ.get("PF_SWING_DIR", "/mnt/project-files/swing")
if SW not in sys.path:
    sys.path.insert(0, SW)
from swing import stratejiler as st, backtest as bt   # noqa: E402
from .evren import SEKTOR

st.MIN_FIYAT = 0.0              # USD fiyat esigi BIST'te anlamsiz (kurus hisseler cok)
st.MIN_DOLAR_HACIM = 1e6        # 20g ort. islem hacmi >= 1 milyon USD
MALIYET_BP = 15.0               # yon basina: komisyon+BSMV ~5-10 bp + makas/kayma


def hazirla(px, ek, kur, durum=None):
    xu = ek["XU100.IS"].ffill() / kur
    xb = ek["XBANK.IS"].ffill() / kur
    C = px["Close"]
    F = pd.DataFrame({t: (xb if SEKTOR.get(t) == "BANKA" else xu) for t in C.columns}, index=C.index)
    B = st.hazirla(px, F, xu, durum=durum, sektor=SEKTOR)
    return B, xu
