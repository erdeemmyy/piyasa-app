"""Rapor icin ek tablolar ve grafikler (results/ altina)."""
import numpy as np, pandas as pd, warnings, pathlib
warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from phantom_direction import data, features2 as F2, regime as R, backtest as B
RES = pathlib.Path("results")
BLUE, ORANGE, AQUA, GRAY, INK, SUB = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#cccccc",
                     "axes.labelcolor": SUB, "xtick.color": SUB, "ytick.color": SUB, "text.color": INK,
                     "axes.grid": True, "grid.color": "#eeeeee", "grid.linewidth": 0.8, "figure.dpi": 150})
d = data.load("data"); y = d["yahoo"]; y = y[y.SPY.notna()]
Z = pd.read_pickle(RES / "v3.pkl"); full, outs, curves = Z["full"], Z["outs"], Z["curves"]
full = pd.read_pickle(RES / "v4.pkl")["full"]

# 1) Gosterge tablosu: 20 ve 60 gunluk ileri getiri ile sira korelasyonu (IC), 3 alt donem
Xm = R.build_market_X(y, d["fred"], d["fg"], d["news_sffed"])["1994-06-01":]
per = {"1994-2004": ("1994", "2004"), "2005-2015": ("2005", "2015"), "2016-2026": ("2016", "2026")}
rows = []
for c in Xm.columns:
    r = {"gosterge": c}
    for h in (20, 60):
        f = F2.fwd_return(y.SPY, h)
        for k, (a, b) in per.items():
            z = pd.concat([Xm[c], f], axis=1)[a:b].dropna()
            r[f"IC_{h}g_{k}"] = B._rank_corr(z.iloc[:, 0].values, z.iloc[:, 1].values) if len(z) > 500 else np.nan
    v = [r[f"IC_60g_{k}"] for k in per]; v = [x for x in v if not np.isnan(x)]
    r["isaret_tutarli_60g"] = bool(len(v) >= 2 and (all(x > 0 for x in v) or all(x < 0 for x in v)))
    rows.append(r)
pd.DataFrame(rows).to_csv(RES / "gosterge_IC.csv", index=False)

# 2) Grafik: S&P 500 1990-2026, AYI golgesi + FIRSAT bayraklari
fig, ax = plt.subplots(figsize=(11, 4.6))
p = full.fiyat["1990":]
ax.plot(p.index, p.values, color=INK, lw=1.0)
ax.set_yscale("log")
ay = (full.durum == "AYI")["1990":]
st = ay.index[(ay.astype(int).diff() == 1)]; en = ay.index[(ay.astype(int).diff() == -1)]
if len(en) < len(st): en = en.append(pd.DatetimeIndex([ay.index[-1]]))
for a, b in zip(st, en):
    ax.axvspan(a, b, color=ORANGE, alpha=0.28, lw=0)
fb = full.index[full.firsat_bayrak & (full.index >= "1990")]
ax.scatter(fb, p.reindex(fb) * 0.93, marker="^", s=38, color=AQUA, edgecolor="white", linewidth=0.6, zorder=3)
eb = full.index[full.erken_firsat_bayrak & (full.index >= "1990")]
ax.scatter(eb, p.reindex(eb) * 0.86, marker="^", s=38, color=BLUE, edgecolor="white", linewidth=0.6, zorder=3)
ax.scatter([], [], marker="^", s=38, color=BLUE, label="ERKEN FIRSAT (opsiyon, 2007 sonrası)")
ax.scatter([], [], marker="^", s=38, color=AQUA, label="Teyitli FIRSAT")
ax.fill_between([], [], [], color=ORANGE, alpha=0.28, label="AYI durumu")
ax.legend(frameon=False, loc="upper left")
ax.set_title("S&P 500 (log ölçek): sürüm 4 AYI dönemleri ve FIRSAT bayrakları, 1990-2026", loc="left", fontsize=11)
from matplotlib.ticker import NullFormatter; ax.yaxis.set_minor_formatter(NullFormatter()); ax.set_yticks([300, 500, 1000, 2000, 4000, 7000]); ax.set_yticklabels(["300", "500", "1.000", "2.000", "4.000", "7.000"])
fig.tight_layout(); fig.savefig(RES / "grafik_sp500_sinyaller.png"); plt.close(fig)

# 3) Grafik: azami dusus karsilastirmasi (al-tut vs algoritma), 9 endeks
o = pd.read_csv(RES / "v3_ozet.csv"); o = o[o.grup != "sektor"].copy()
lab = ["S&P 500\n2002-26", "S&P 500\n1990-2001", "Nasdaq 100", "Russell 2000", "Gelişmiş\n(EFA)", "Gelişen\n(EEM)", "DAX", "FTSE 100", "Nikkei 225"]
fig, ax = plt.subplots(figsize=(11, 4)); xx = np.arange(len(o)); w = 0.36
b1 = ax.bar(xx - w / 2 - 0.02, -o.altut_MDD * 100, w, color=GRAY, label="Al-tut")
b2 = ax.bar(xx + w / 2 + 0.02, -o.algo_MDD * 100, w, color=BLUE, label="Algoritma (AYI'da nakit)")
for bars in (b1, b2):
    for r_ in bars:
        ax.text(r_.get_x() + r_.get_width() / 2, r_.get_height() + 1, f"{r_.get_height():.0f}", ha="center", fontsize=8.5, color=INK)
ax.set_xticks(xx); ax.set_xticklabels(lab, fontsize=8.5); ax.set_ylabel("Azami düşüş (%)"); ax.grid(axis="x", visible=False)
ax.legend(frameon=False, loc="upper left"); ax.set_title("Zirveden en büyük düşüş: al-tut ve algoritma", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(RES / "grafik_azami_dusus.png"); plt.close(fig)

# 4) Grafik: SPY 2002-2026 birikimli getiri (log)
s = curves["SPY"]; bh = outs["SPY"].fiyat.pct_change().reindex(s.index)
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(s.index, (1 + bh).cumprod(), color=GRAY, lw=1.6, label="Al-tut")
ax.plot(s.index, (1 + s).cumprod(), color=BLUE, lw=1.8, label="Algoritma (AYI'da nakit)")
ax.set_yscale("log"); ax.set_yticks([0.5, 1, 2, 4, 8]); ax.set_yticklabels(["0,5", "1", "2", "4", "8"])
ax.legend(frameon=False, loc="upper left"); ax.set_title("SPY, 1 birimin büyümesi (log ölçek, 2002-2026, işlem maliyeti dahil)", loc="left", fontsize=11)
fig.tight_layout(); fig.savefig(RES / "grafik_getiri_egrisi.png"); plt.close(fig)

# 5) Havuzlanmis olay ozeti (bagimsiz 8 endeks + sektorler)
ev = {t: pd.read_csv(RES / f"v3_{t}_olaylari.csv") for t in ("firsat", "sok")}
out = []
for t, e in ev.items():
    e["rejim"] = np.where(e.onceki_durum == "AYI", "AYI", "NORMAL")
    for g, mask in (("tasarim (SPY 2002-26)", e.grup == "tasarim"), ("bagimsiz 8 endeks", e.grup.str.startswith("bagimsiz")), ("11 sektor", e.grup == "sektor")):
        for rj in ("NORMAL", "AYI"):
            x = e[mask & (e.rejim == rj)]
            out.append({"bayrak": t, "orneklem": g, "rejim": rj, "olay": len(x), "getiri_60g": x.getiri_60g.mean(), "getiri_120g": x.getiri_120g.mean(),
                        "getiri_250g": x.getiri_250g.mean(), "kazanma_120g": (x.getiri_120g.dropna() > 0).mean(), "maxdusus_60g": x.maxdusus_60g.mean()})
po = pd.DataFrame(out); po.to_csv(RES / "v3_olay_ozeti.csv", index=False)
oz = pd.read_csv(RES / "v3_ozet.csv")
for g, m in (("bagimsiz 8 endeks", oz.grup.str.startswith("bagimsiz")), ("11 sektor", oz.grup == "sektor")):
    print(g, "tum gunler 60g/120g:", oz[m].tum_getiri_60g.mean().round(3), oz[m].tum_getiri_120g.mean().round(3), "kazanma120", oz[m].tum_kazanma_120g.mean().round(3))
print(po.round(3).to_string())
print(pd.read_csv(RES / "gosterge_IC.csv").round(2).to_string())
