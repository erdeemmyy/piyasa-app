import numpy as np
import pandas as pd


def atr(df: pd.DataFrame, n: int = 14) -> pd.Series:
    """Wilder ATR. df: High, Low, Close sütunları."""
    prev = df["Close"].shift()
    tr = pd.concat([df["High"] - df["Low"],
                    (df["High"] - prev).abs(),
                    (df["Low"] - prev).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()


def zigzag(df: pd.DataFrame, k: float = 2.5, n_atr: int = 14) -> list[tuple]:
    """ATR tabanlı zigzag. (index, fiyat, 'H'/'L') listesi döner.
    Yeni pivot, fiyat son uç noktadan k*ATR ters yöne gidince onaylanır."""
    a = atr(df, n_atr).bfill().values
    hi, lo = df["High"].values, df["Low"].values
    pivots, trend = [], 0          # 1 yukarı, -1 aşağı
    ext_i, ext_p = 0, hi[0]
    for i in range(1, len(df)):
        if trend >= 0:
            if hi[i] > ext_p:
                ext_i, ext_p = i, hi[i]
            elif ext_p - lo[i] > k * a[i]:
                pivots.append((ext_i, ext_p, "H"))
                trend, ext_i, ext_p = -1, i, lo[i]
        if trend == -1:
            if lo[i] < ext_p:
                ext_i, ext_p = i, lo[i]
            elif hi[i] - ext_p > k * a[i]:
                pivots.append((ext_i, ext_p, "L"))
                trend, ext_i, ext_p = 1, i, hi[i]
    return pivots  # son uç nokta onaysız olduğu için listede yok


def _close(a: float, b: float, tol: float) -> bool:
    return abs(a - b) / ((a + b) / 2) <= tol


def double_tops(df, pivots, tol=0.03, min_gap=22, min_depth=0.10):
    """İkili tepe: H-L-H, tepeler tol içinde, aradaki dip >= min_depth,
    tepeler arası >= min_gap mum. Kırılım: kapanış < dip."""
    out = []
    for j in range(len(pivots) - 2):
        (i1, p1, t1), (i2, p2, t2), (i3, p3, t3) = pivots[j:j + 3]
        if (t1, t2, t3) != ("H", "L", "H"):
            continue
        if not _close(p1, p3, tol) or i3 - i1 < min_gap:
            continue
        if (min(p1, p3) - p2) / min(p1, p3) < min_depth:
            continue
        after = df["Close"].iloc[i3:]
        brk = after[after < p2]
        status = "teyit" if len(brk) else "oluşuyor"
        target = p2 - (max(p1, p3) - p2)
        out.append(dict(tip="İkili tepe", noktalar=[(i1, p1), (i2, p2), (i3, p3)],
                        boyun=p2, hedef=target, durum=status,
                        kirilim_idx=None if brk.empty else df.index.get_loc(brk.index[0])))
    return out


def head_shoulders(df, pivots, tol=0.015):
    """OBO: H-L-H-L-H, baş en yüksek, omuzlar ve boyun noktaları tol içinde."""
    out = []
    for j in range(len(pivots) - 4):
        seq = pivots[j:j + 5]
        if [s[2] for s in seq] != ["H", "L", "H", "L", "H"]:
            continue
        (a, ls, _), (b, n1, _), (c, hd, _), (d, n2, _), (e, rs, _) = seq
        if not (hd > ls and hd > rs and _close(ls, rs, tol) and _close(n1, n2, tol)):
            continue
        slope = (n2 - n1) / (d - b)
        neck_at = lambda i: n1 + slope * (i - b)
        height = hd - neck_at(c)
        brk = [i for i in range(e, len(df)) if df["Close"].iloc[i] < neck_at(i)]
        out.append(dict(tip="OBO", noktalar=[(x[0], x[1]) for x in seq],
                        boyun=(b, n1, d, n2), hedef_carpani=0.51, yukseklik=height,
                        durum="teyit" if brk else "oluşuyor",
                        kirilim_idx=brk[0] if brk else None))
    return out


def fit_line(idx, prices, df, side="upper", wick_tol=0.25):
    """En küçük kareler çizgisi; aradaki mumlar çizgiyi wick_tol*ATR'den fazla
    aşıyorsa None döner (çizgi geçersiz)."""
    m, c = np.polyfit(idx, prices, 1)
    a = atr(df).values
    for i in range(min(idx), max(idx) + 1):
        y = m * i + c
        if side == "upper" and df["Close"].iloc[i] > y + wick_tol * a[i]:
            return None
        if side == "lower" and df["Close"].iloc[i] < y - wick_tol * a[i]:
            return None
    return m, c


def plot(df, patterns, path="grafik.png"):
    import mplfinance as mpf
    lines, colors = [], []
    for p in patterns[-2:]:                      # en fazla 2 formasyon
        pts = [(df.index[i], v) for i, v in p["noktalar"]]
        lines.append(pts)
        colors.append("green" if p["durum"] == "teyit" else "gray")
    mpf.plot(df, type="candle", volume=True, style="yahoo",
             alines=dict(alines=lines, colors=colors, linewidths=1.5) if lines else None,
             savefig=path)


# ---------------------------------------------------------------------------
# Yuvarlak formasyonlar: fincan-kulp ve çanak (yuvarlak dip)
# ---------------------------------------------------------------------------

def u_shape(closes) -> dict:
    """Bir segmentin U (yuvarlak) mu V (sivri) mi olduğunu ölçer.
    r2: ikinci derece eğri uyumu, vertex: dibin segment içindeki konumu (0-1),
    bottom_frac: kapanışların derinliğin alt %25'inde geçirdiği süre oranı.
    Doğrusal bir V'de bottom_frac ~0.25, belirgin U'da 0.35 ve üstü."""
    y = np.asarray(closes, dtype=float)
    x = np.linspace(0, 1, len(y))
    a, b, c = np.polyfit(x, y, 2)
    fit = a * x**2 + b * x + c
    ss_res, ss_tot = ((y - fit) ** 2).sum(), ((y - y.mean()) ** 2).sum()
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 0.0
    vertex = -b / (2 * a) if a != 0 else 0.5
    rim = min(y[0], y[-1])
    lo = y.min()
    bottom_frac = float((y <= lo + 0.25 * (rim - lo)).mean()) if rim > lo else 0.0
    return dict(a=a, r2=float(r2), vertex=float(vertex), bottom_frac=bottom_frac,
                coef=(a, b, c))


def _vol_ok(df, i, mult=1.5, n=20):
    v = df["Volume"]
    avg = v.rolling(n).mean().iloc[i]
    return bool(avg > 0 and v.iloc[i] >= mult * avg)


def _local_max(high, j, w=5):
    lo, hi_ = max(0, j - w), min(len(high), j + w + 1)
    return high[j] == high[lo:hi_].max()


def cup_with_handle(df, pivots, rim_tol=0.05, cup_min=30, cup_max=130,
                    max_depth_frac=0.67, min_depth=0.08, max_depth=0.50,
                    min_bottom_frac=0.30, min_r2=0.6,
                    handle_min=5, handle_max=35, handle_max_retr=1/3,
                    brk_buf=0.005, prior_lookback=120):
    """Fincan-kulp (StockCharts/O'Neil kuralları, varsayılanlar günlük grafik):
    - Sol kenar: zigzag tepe pivotu. Öncesinde yükseliş olmalı.
    - Sağ kenar: sol kenarın rim_tol (%5) içinde yerel tepe, cup_min-cup_max mum sonra
      (30-130 mum ~ 1,5-6 ay). Aradaki fiyat iki kenarı aşmamalı.
    - Fincan derinliği: önceki yükselişin en fazla 2/3'ü (ideal 1/3, oynak hissede 1/2;
      ABD büyük hisselerinde 1/2 sınırı çoğu gerçek fincanı eledi), mutlak %8-50.
    - U şekli: bottom_frac >= 0.30 ve ikinci derece eğri r2 >= 0.6, dip ortada.
    - Kulp: sağ kenardan sonra 5-35 mum (1-7 hafta), fincan yükselişinin en fazla
      1/3'ü kadar geri çekilme, fincanın üst yarısında kalmalı.
    - Kırılım: kapanış > kulp tepesi (sağ kenar) * (1 + brk_buf).
    - Hedef: fincan derinliği kırılım seviyesine eklenir."""
    hi, lo, cl = df["High"].values, df["Low"].values, df["Close"].values
    out = []
    for (i, left, t) in pivots:
        if t != "H":
            continue
        prior_low = lo[max(0, i - prior_lookback):i + 1].min()
        if left <= prior_low:
            continue
        for j in range(i + cup_min, min(len(df) - 1, i + cup_max) + 1):
            right = hi[j]
            if not _local_max(hi, j) or abs(right - left) / ((right + left) / 2) > rim_tol:
                continue
            between = hi[i + 1:j]
            if between.size and between.max() > min(left, right) * 1.02:
                break                          # kenarları aşan fiyat: bu sol kenar biter
            b_rel = int(lo[i:j + 1].argmin())
            bottom = lo[i + b_rel]
            rim = min(left, right)
            depth = (rim - bottom) / rim
            if not (min_depth <= depth <= max_depth):
                continue
            if (left - bottom) / (left - prior_low) > max_depth_frac:
                continue
            u = u_shape(cl[i:j + 1])
            if u["a"] <= 0 or u["r2"] < min_r2 or u["bottom_frac"] < min_bottom_frac \
                    or not 0.2 <= u["vertex"] <= 0.8:
                continue
            # kulp ve kırılım
            level = right * (1 + brk_buf)
            brk = next((k for k in range(j + 1, min(len(df), j + handle_max + 1))
                        if cl[k] > level), None)
            end = brk if brk is not None else min(len(df), j + handle_max + 1)
            if end - j - 1 < handle_min:
                continue                       # kulp yok veya çok kısa
            if brk is None and len(df) - 1 > j + handle_max:
                continue                       # kulp çok uzadı, kırılım gelmedi
            h_seg = slice(j + 1, end)
            h_low = lo[h_seg].min()
            h_low_i = j + 1 + int(lo[h_seg].argmin())
            if (right - h_low) / (right - bottom) > handle_max_retr:
                continue
            if h_low < bottom + 0.5 * (right - bottom):
                continue
            out.append(dict(
                tip="Fincan-kulp", sol=i, sag=j, dip=i + b_rel, kulp_bitis=end - 1,
                kenar=right, dip_fiyat=bottom, kulp_dip=h_low, kulp_dip_idx=h_low_i, egri=u["coef"],
                u=u, hedef=right + (right - bottom), durum="teyit" if brk is not None else "oluşuyor",
                kirilim_idx=brk, hacim_teyidi=_vol_ok(df, brk) if brk is not None else None,
                noktalar=[(i, left), (i + b_rel, bottom), (j, right)]))
            break                              # bir sol kenara tek fincan
    return _non_overlapping(out)


def rounding_bottom(df, pivots, min_len=60, max_len=300, min_depth=0.10,
                    min_bottom_frac=0.40, min_r2=0.7, brk_buf=0.005, recover=0.5,
                    max_jump=0.8, side_ratio=3.0):
    """Çanak / yuvarlak dip (Bulkowski, StockCharts):
    - Sol dudak: zigzag tepe pivotu; sonra yavaş düşüş, düz dip, yavaş yükseliş.
    - Uzunluk: 60-300 mum (~3-14 ay). Haftalık grafikte daha belirgin.
    - Derinlik >= %10 (öneri). U şekli fincandan daha sıkı: r2 >= 0.7,
      bottom_frac >= 0.40 (dipte daha uzun süre).
    - Kırılım: kapanış sol dudağın üstüne çıkınca.
    - Yanaklar yavaş: 10 mumluk hareket derinliğin %80'ini geçemez ve düşüş ile
      yükseliş süreleri birbirinin en fazla 3 katı olabilir (çöküş-toparlanmayı eler).
    - Kırılım yoksa: fiyat derinliğin en az yarısını geri aldıysa 'oluşuyor'.
    - Hedef: sol dudak - dip yüksekliği kırılıma eklenir (Bulkowski bunu bir
      yüzdeyle çarpar; tam yükseklik iyimser üst sınırdır)."""
    lo, cl = df["Low"].values, df["Close"].values
    out = []
    for (i, left, t) in pivots:
        if t != "H":
            continue
        level = left * (1 + brk_buf)
        brk = next((k for k in range(i + min_len, min(len(df), i + max_len + 1))
                    if cl[k] > level), None)
        if brk is not None and (cl[i + 1:i + min_len] > level).any():
            continue                           # dudak min_len dolmadan aşıldı
        end = brk if brk is not None else min(len(df) - 1, i + max_len)
        if end - i < min_len:
            continue
        seg = slice(i, end + 1)
        b_rel = int(lo[seg].argmin())
        bottom = lo[i + b_rel]
        if (left - bottom) / left < min_depth:
            continue
        if brk is None:
            if end != len(df) - 1:
                continue                       # max_len içinde kırılmadı, çanak değil
            if (cl[-1] - bottom) < recover * (left - bottom):
                continue
        u = u_shape(cl[seg])
        if u["a"] <= 0 or u["r2"] < min_r2 or u["bottom_frac"] < min_bottom_frac \
                or not 0.25 <= u["vertex"] <= 0.75:
            continue
        # yanaklar yavaş olmalı: 10 mumda derinliğin max_jump'ından fazla hareket
        # varsa bu bir çöküş-toparlanma (V), çanak değil
        c = pd.Series(cl[seg])
        if (c.diff(10).abs().max()) > max_jump * (left - bottom):
            continue
        l_len, r_len = max(1, b_rel), max(1, end - i - b_rel)
        if not 1 / side_ratio <= l_len / r_len <= side_ratio:
            continue
        out.append(dict(
            tip="Çanak", sol=i, sag=end, dip=i + b_rel, kenar=left, dip_fiyat=bottom,
            egri=u["coef"], u=u, hedef=left + (left - bottom),
            durum="teyit" if brk is not None else "oluşuyor", kirilim_idx=brk,
            hacim_teyidi=_vol_ok(df, brk) if brk is not None else None,
            noktalar=[(i, left), (i + b_rel, bottom), (end, left if brk is not None else cl[end])]))
    return _non_overlapping(out)


def _non_overlapping(pats):
    """Çakışan formasyonlardan en iyi U uyumuna sahip olanı tutar."""
    pats = sorted(pats, key=lambda p: -p["u"]["r2"] * p["u"]["bottom_frac"])
    kept = []
    for p in pats:
        if all(p["sag"] < q["sol"] or p["sol"] > q["sag"] for q in kept):
            kept.append(p)
    return sorted(kept, key=lambda p: p["sol"])


def _bowl(x, i, b, j, yl, yb, yr, pl, pr):
    """İdeal kase: her yanak y = dip + (kenar - dip) * |t|^p. p büyüdükçe dip
    düzleşir, yanaklar dikleşir (p=2 parabol, p=3-4 belirgin U)."""
    x = np.asarray(x, dtype=float)
    tl = np.clip((b - x) / max(1, b - i), 0, 1)
    tr = np.clip((x - b) / max(1, j - b), 0, 1)
    return np.where(x <= b, yb + (yl - yb) * tl ** pl, yb + (yr - yb) * tr ** pr)


def fit_bowl(df, p):
    """Her yanak için fiyata en iyi uyan üssü (2-4) seçer; 2'nin altı V'ye kayar. Böylece çizim hem
    temiz bir U olur hem de mumların arasından geçer."""
    (i, yl), (b, yb), (j, yr) = p["noktalar"]
    c = df["Close"].to_numpy()
    best = []
    for side, rng in (("l", range(i, b + 1)), ("r", range(b, j + 1))):
        xs = np.array(list(rng))
        errs = {}
        for pw in np.arange(2.0, 4.01, 0.2):
            y = _bowl(xs, i, b, j, yl, yb, yr, pw, pw)
            errs[pw] = np.mean(np.abs(y - c[xs]))
        best.append(min(errs, key=errs.get))
    return best  # [pl, pr]


def curve_points(df, p, n=200):
    """Kaseyi (x, y) noktaları olarak döner; x mum sırasıdır, ondalık olabilir."""
    (i, yl), (b, yb), (j, yr) = p["noktalar"]
    pl, pr = fit_bowl(df, p)
    xs = np.linspace(i, j, n)
    return xs, _bowl(xs, i, b, j, yl, yb, yr, pl, pr)


def _smooth_handle(x0, y0, x1, y1, x2, y2, n=60):
    """Kulp: sağ kenardan kulp dibine ve kırılıma yumuşak (kosinüs) geçiş."""
    t = np.linspace(0, 1, n)
    xa = x0 + (x1 - x0) * t; ya = y1 + (y0 - y1) * (1 + np.cos(np.pi * t)) / 2
    xb = x1 + (x2 - x1) * t; yb = y1 + (y2 - y1) * (1 - np.cos(np.pi * t)) / 2
    return np.r_[xa, xb[1:]], np.r_[ya, yb[1:]]


def plot_rounded(df, p, path="yuvarlak.png", title=None, pad=25):
    """Fincan-kulp / çanak için ders kitabı tarzı çizim:
    - Kase: fiyata uydurulmuş yumuşak U eğrisi, içi hafif dolgulu
    - Kulp: kenardan kulp dibine ve kırılıma yumuşak eğri
    - Boyun/kırılım çizgisi: kesikli yatay çizgi
    - Kırılım noktası, hedef oku ve etiketler"""
    import mplfinance as mpf
    end_i = p.get("kulp_bitis") or p["sag"]
    k = p["kirilim_idx"]
    s = max(0, p["sol"] - pad)
    e = min(len(df), max(end_i, k or 0) + pad)
    sub = df.iloc[s:e]
    teyit = p["durum"] == "teyit"
    main = "#1a7f37" if teyit else "#6e7781"
    mc = mpf.make_marketcolors(up="#9fd3b0", down="#f2a7a7", edge="inherit",
                               wick="#b0b0b0", volume={"up": "#cfe8d7", "down": "#f6d0d0"})
    style = mpf.make_mpf_style(base_mpf_style="yahoo", marketcolors=mc,
                               gridstyle=":", gridcolor="#eaeef2")
    fig, axes = mpf.plot(sub, type="candle", volume=True, style=style,
                         figsize=(12, 6.5), returnfig=True,
                         title=title or f'{p["tip"]} ({p["durum"]})')
    ax = axes[0]
    off = lambda x: np.asarray(x, dtype=float) - s        # tüm df -> alt grafik x
    (i, yl), (b, yb), (j, yr) = p["noktalar"]
    xs, ys = curve_points(df, p)
    ax.plot(off(xs), ys, color=main, lw=3, solid_capstyle="round", zorder=5)
    rim = p["kenar"]
    ax.fill_between(off(xs), ys, rim, where=ys <= rim, color=main, alpha=0.08, zorder=1)
    x_end = (k if k is not None else end_i) + 8
    ax.hlines(rim, off(i), off(min(len(df) - 1, x_end)), colors="#1f6feb",
              linestyles=(0, (6, 4)), lw=1.6, zorder=4)
    ax.text(off(min(len(df) - 1, x_end)), rim, " Kırılım seviyesi\n", color="#1f6feb",
            va="center", fontsize=9)
    lab = dict(fontsize=9, ha="center", color="#24292f",
               bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#d0d7de", lw=0.8))
    span = max(yl, yr) - yb
    ax.annotate("Sol kenar", (off(i), yl), (off(i), yl + 0.10 * span), **lab)
    ax.annotate("Dip", (off(b), yb), (off(b), yb - 0.12 * span), **lab)
    if p["tip"] == "Fincan-kulp":
        hx, hy = p["kulp_dip_idx"], p["kulp_dip"]
        x2 = k if k is not None else end_i
        y2 = rim if k is not None else float(df["Close"].iloc[end_i])
        cx, cy = _smooth_handle(j, yr, hx, hy, x2, y2)
        ax.plot(off(cx), cy, color="#bf8700", lw=2.6, solid_capstyle="round", zorder=5)
        ax.annotate("Sağ kenar", (off(j), yr), (off(j), yr + 0.10 * span), **lab)
        ax.annotate("Kulp", (off(hx), hy), (off(hx), hy - 0.10 * span), **lab)
    elif k is None or k - j > 3:
        ax.annotate("Sağ kenar", (off(j), yr), (off(j), yr + 0.10 * span), **lab)
    if k is not None:
        ax.plot(off(k), rim, "o", ms=9, mfc="white", mec=main, mew=2.2, zorder=6)
        ax.annotate("Kırılım", (off(k), rim), (off(k) + 4, rim - 0.10 * span),
                    **{**lab, "ha": "left"})
        tgt = p["hedef"]
        ax.annotate("", (off(k), tgt), (off(k), rim),
                    arrowprops=dict(arrowstyle="-|>", color=main, lw=1.6,
                                    linestyle=(0, (3, 3))))
        ax.hlines(tgt, off(k) - 3, off(min(len(df) - 1, k + 15)), colors=main, lw=1.6)
        ax.text(off(min(len(df) - 1, k + 15)), tgt, f" Hedef {tgt:.2f}", color=main,
                va="center", fontsize=9)
        lo_, hi_ = ax.get_ylim()
        ax.set_ylim(lo_, max(hi_, tgt + 0.06 * span))
    lo_, hi_ = ax.get_ylim()
    ax.set_ylim(min(lo_, yb - 0.2 * span), hi_)
    fig.savefig(path, dpi=110, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)


def find_rounded(df, k=2.5, **kw):
    """Fincan-kulp ve çanakları birlikte arar. Çakışırsa fincan-kulp tutulur
    (kulp ek bilgi taşır). Dönen liste soldan sağa sıralıdır."""
    pv = zigzag(df, k=k)
    cups = cup_with_handle(df, pv)
    rbs = [r for r in rounding_bottom(df, pv)
           if all(r["sag"] < c["sol"] or r["sol"] > c["sag"] for c in cups)]
    return sorted(cups + rbs, key=lambda p: p["sol"])
