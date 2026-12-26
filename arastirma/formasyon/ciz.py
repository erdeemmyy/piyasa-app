import sys; sys.path.insert(0, ".")
import pandas as pd
from formasyon import plot_bull
pan = pd.read_pickle("data/abd.pkl")
r = pd.read_csv("bugun.csv"); pats = pd.read_pickle("bugun_pat.pkl")
r0 = pd.read_csv("bugun.csv")
out = sys.argv[1]
for rank, (idx, (t, p)) in enumerate(pats.items(), 1):
    row = r.iloc[rank - 1]
    df = pan[t].dropna()
    bilgi = (f"Puan {row.puan:.0f} | {row.durum}\nPotansiyel %{row.potansiyel*100:.1f}  Risk %{row.risk*100:.1f}\n"
             f"Hacim kuruma {row.hacim_kuruma:.2f}  Trend şablonu {row.trend_sablonu}/7\n"
             f"6 ay SPY farkı %{row.getiri_6a*100:.1f}  Zirveye oran {row.zirve_orani:.2f}")
    plot_bull(df, p, f"{out}/{rank:02d}_{t}_{p['tip']}.png", title=f"{t} {p['tip']} ({row.durum})", bilgi=bilgi)
print("ok")
