"""Kripto formasyon çizimleri: ders kitabı şekli + hacim paneli.

- Fincan-kulp / çanak: yumuşak U kase ve ayrı kulp eğrisi (formasyon.plot_rounded)
- İkili dip/tepe, OBO/TOBO: pivotları birleştiren kalın çizgi, boyun (formasyon.plot_bull)
- Üçgen / kama / dikdörtgen: iki sınır çizgisi, aradaki alan dolgulu, dokunuş noktaları
Tümüne eklenenler: EMA200 (ince gri), hacim panelinde 20 mumluk medyan hacim çizgisi
ve kırılım mumunun hacim çubuğu vurgulu + "Kırılım hacmi 2,3x" etiketi.
"""
import contextlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mplfinance as mpf

import teknik as T
F = T.F
_orj_plot = mpf.plot
_CTX = {}


def _sarmal(sub, *a, **kw):
    if _CTX:
        kw["style"] = _stil()
    out = _orj_plot(sub, *a, **kw)
    if not kw.get("returnfig") or not _CTX:
        return out
    fig, axes = out
    ax, axv = axes[0], axes[2]
    ema = _CTX["ema200"].reindex(sub.index)
    ax.plot(np.arange(len(sub)), ema.values, color="#8c959f", lw=1.0, ls="-", alpha=0.8, zorder=2)
    ax.text(len(sub) - 1, ema.iloc[-1], " EMA200", color="#8c959f", fontsize=8, va="center")
    vmed = _CTX["vmed"].reindex(sub.index)
    axv.plot(np.arange(len(sub)), vmed.values, color="#57606a", lw=1.1, ls=(0, (4, 2)))
    ax.set_xlim(ax.get_xlim()[0], len(sub) + 10)     # sağda etiketlere yer
    if _CTX.get("bilgi"):
        _bilgi_kutusu(ax, sub, _CTX["bilgi"])
    ts = _CTX.get("ts")
    if ts is not None and ts in sub.index:
        x = sub.index.get_loc(ts)
        v = sub["Volume"].iloc[x]
        axv.bar([x], [v], width=0.8, color=_CTX["renk"], zorder=5)
        sag = x > len(sub) - 15
        axv.annotate(f'Kırılım hacmi {_CTX["rh"]:.1f}x', (x, v), (x - 2 if sag else x + 2, v),
                     fontsize=8.5, color=_CTX["renk"], va="top", ha="right" if sag else "left",
                     bbox=dict(boxstyle="round,pad=0.2", fc="white", ec=_CTX["renk"], lw=0.8))
    return fig, axes


@contextlib.contextmanager
def _hacimli(df, p):
    g = T.gostergeler(df)
    k = p.get("kirilim_idx")
    _CTX.clear()
    _CTX.update(ema200=g["ema200"], vmed=g["vmed20"],
                ts=df.index[k] if k is not None else None,
                rh=float(g["rhacim"].iloc[k]) if k is not None else np.nan,
                renk="#1a7f37" if p["yon"] == "long" else "#cf222e")
    mpf.plot = _sarmal
    try:
        yield g
    finally:
        mpf.plot = _orj_plot
        _CTX.clear()


def _stil():
    mc = mpf.make_marketcolors(up="#9fd3b0", down="#f2a7a7", edge="inherit",
                               wick="#b0b0b0", volume={"up": "#cfe8d7", "down": "#f6d0d0"})
    mc["vcedge"] = {"up": "#b5dcc2", "down": "#efbcbc"}
    return mpf.make_mpf_style(base_mpf_style="yahoo", marketcolors=mc, gridstyle=":", gridcolor="#eaeef2")


def _bilgi_kutusu(ax, sub, bilgi):
    """Bilgi kutusu grafiğin hemen üstünde (mumların üzerine binmez)."""
    ax.text(0.0, 1.015, bilgi, transform=ax.transAxes, va="bottom", ha="left",
            fontsize=8.5, family="monospace", zorder=10, linespacing=1.35,
            bbox=dict(boxstyle="round", fc="#f6f8fa", ec="#d0d7de"))


def plot_ucgen(df, p, path, title=None, pad=30, bilgi=None):
    k = p["kirilim_idx"]
    last = len(df) - 1
    s = max(0, p["sol"] - pad)
    e = min(len(df), max(p["sag"], k or last) + pad)
    sub = df.iloc[s:e]
    long_ = p["yon"] != "short"
    teyit = p["durum"] == "teyit"
    main = ("#1a7f37" if long_ else "#cf222e") if teyit else "#9a6700"
    fig, axes = mpf.plot(sub, type="candle", volume=True, style=_stil(), figsize=(12, 6.5),
                         returnfig=True, title=title or p["tip"])
    ax = axes[0]
    off = lambda x: np.asarray(x, dtype=float) - s
    mu, cu, ml, cl = p["cizgi"]
    x_end = k if k is not None else last
    pts = p["noktalar"]
    hx = [x for x, y in pts if abs(y - (mu * x + cu)) <= abs(y - (ml * x + cl))]
    lx = [x for x, y in pts if x not in hx]
    x0 = max(min(hx), min(lx))                      # iki çizginin de kurulduğu yer
    xu = np.linspace(min(hx), x_end, 50); xl = np.linspace(min(lx), x_end, 50)
    ax.plot(off(xu), mu * xu + cu, color="#1f6feb", lw=2.2, zorder=5)
    ax.plot(off(xl), ml * xl + cl, color="#1f6feb", lw=2.2, zorder=5)
    xx = np.linspace(x0, x_end, 50)
    ax.fill_between(off(xx), ml * xx + cl, mu * xx + cu, color="#1f6feb", alpha=0.07, zorder=1)
    # çizgileri kırılımdan sonra kesikli uzat
    xe = np.array([x_end, min(last, x_end + 10)])
    ax.plot(off(xe), mu * xe + cu, color="#1f6feb", lw=1.2, ls=(0, (4, 3)))
    ax.plot(off(xe), ml * xe + cl, color="#1f6feb", lw=1.2, ls=(0, (4, 3)))
    for n, (x, y) in enumerate(p["noktalar"], 1):
        ax.plot(off(x), y, "o", ms=6, mfc="#1f6feb", mec="white", mew=1.2, zorder=6)
    lab = dict(fontsize=9, ha="center", color="#24292f",
               bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d0d7de", lw=0.8))
    h0 = (mu - ml) * x0 + (cu - cl)
    ax.annotate(p["tip"], (off(x0), mu * x0 + cu), (off(x0) - 1, mu * x0 + cu + 0.30 * h0),
                **{**lab, "ha": "left"})
    # yükseklik oku (ölçülen hareket)
    ax.annotate("", (off(x0), mu * x0 + cu), (off(x0), ml * x0 + cl),
                arrowprops=dict(arrowstyle="<->", color="#57606a", lw=1.1))
    if k is not None:
        lvl = p["kenar"]
        ax.plot(off(k), lvl, "o", ms=10, mfc="white", mec=main, mew=2.4, zorder=7)
        ax.annotate("Kırılım", (off(k), lvl), (off(k) + 3, lvl + (-0.45 if long_ else 0.45) * h0),
                    **{**lab, "ha": "left"})
        tgt = p["hedef"]
        ax.annotate("", (off(k), tgt), (off(k), lvl),
                    arrowprops=dict(arrowstyle="-|>", color=main, lw=1.6, linestyle=(0, (3, 3))))
        xr = min(last, k + 15)
        ax.hlines(tgt, off(k) - 3, off(xr), colors=main, lw=1.6)
        ax.text(off(xr), tgt, f" Hedef {_f(tgt)}", color=main, va="center", fontsize=9)
        ax.hlines(p["stop"], off(k) - 3, off(xr), colors="#cf222e",
                  lw=1.2, linestyles=(0, (2, 2)))
        ax.text(off(xr), p["stop"], f' Stop {_f(p["stop"])}', color="#cf222e",
                va="center", fontsize=9)
        lo_, hi_ = ax.get_ylim()
        ax.set_ylim(min(lo_, tgt * 0.98, p["stop"] * 0.98), max(hi_, tgt * 1.02, p["stop"] * 1.02))
    if bilgi:
        _bilgi_kutusu(ax, sub, bilgi)
    fig.savefig(path, dpi=110, bbox_inches="tight")
    plt.close(fig)


def _f(x):
    return f"{x:,.0f}" if x >= 1000 else (f"{x:.2f}" if x >= 1 else f"{x:.4g}")


def ciz(df, p, path, coin="", tf="1d", sinyal=None):
    """Formasyonu tipine göre çizer; bilgi kutusuna sinyal özetini yazar."""
    with _hacimli(df, p) as g:
        k = p.get("kirilim_idx")
        yon = "Formasyon yönü: " + ("yukarı (long)" if p["yon"] == "long" else "aşağı (short)")
        bilgi = None
        if k is not None:
            s = p.get("sinyal_idx", k)
            px = df["Close"].iloc[s]
            risk = abs(px / p["stop"] - 1)
            odul = abs(p["hedef"] / px - 1)
            bilgi = (f"{(sinyal + '  |  ') if sinyal else ''}{yon}  |  sinyal {df.index[s]:%Y-%m-%d %H:%M}\n"
                     f"Giriş~{_f(px)}  Stop {_f(p['stop'])}  Hedef {_f(p['hedef'])}  |  "
                     f"Risk %{100*risk:.1f}  Ödül %{100*odul:.1f}  Ö/R {odul/max(risk,1e-9):.1f}  |  "
                     f"Kırılım hacmi {g['rhacim'].iloc[k]:.1f}x  RSI {g['rsi'].iloc[s]:.0f}  "
                     f"{'EMA200 üstü' if px > g['ema200'].iloc[s] else 'EMA200 altı'}")
        title = f"{coin} {tf} - {p['tip']} ({'kırıldı' if k is not None else 'oluşuyor'})"
        _CTX["bilgi"] = bilgi                  # kutuyu sarmalayıcı çizer
        if "cizgi" in p:
            return plot_ucgen(df, p, path, title=title)
        return F.plot_bull(df, p, path, title=title)


def dosya_adi(s):
    tr = str.maketrans("çğıöşüÇĞİÖŞÜ ", "cgiosuCGIOSU_")
    return s.translate(tr)
