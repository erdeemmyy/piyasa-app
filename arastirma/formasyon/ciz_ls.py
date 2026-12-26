import sys, os; sys.path.insert(0, os.environ.get("FX_KOD", "."))
import pandas as pd
from formasyon import plot_bull
VERI = sys.argv[2] if len(sys.argv) > 2 else "data/abd.pkl"
pan = pd.read_pickle(VERI); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
r = pd.read_csv("bugun_long_short.csv"); pats = pd.read_pickle("bugun_ls_pat.pkl")
for i, ((t, p), row) in enumerate(zip(pats, r.itertuples())):
    df = pan[t].dropna()
    bilgi = (f"{row.yon} | Puan {row.puan:.0f} | {row.durum}\nPotansiyel %{row.potansiyel*100:.1f}  Risk %{row.risk*100:.1f}\n"
             f"Trend şablonu {row.trend_sablonu}/7  Hacim kuruma {row.hacim_kuruma:.2f}\n"
             f"6 ay SPY farkı %{row.getiri_6a*100:.1f}  Zirveye oran {row.zirve_orani:.2f}")
    plot_bull(df, p, f"{out}/{row.yon}_{i+1:02d}_{t}_{p['tip']}.png", title=f"{t} {p['tip']} - {row.yon} ({row.durum})", bilgi=bilgi)
print("ok")
