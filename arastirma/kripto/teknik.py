"""Kripto teknik analiz çekirdeği: formasyon tespiti (gerçek zamanlı, ileriye bakmadan),
kırılım, hacim ve trend özellikleri.

Formasyonlar
  Boğa  : ikili dip, TOBO, fincan-kulp, çanak       (../formasyon/formasyon.py)
  Ayı   : ikili tepe, OBO                            (../formasyon/formasyon.py)
  İki yönlü: yükselen/alçalan/simetrik üçgen, dikdörtgen, yükselen/düşen kama (bu dosya)
          Kırılım hangi yöne olursa sinyal o yöndedir (ders kitabı kuralı).

İleriye bakma kontrolü
  Zigzag pivotu, fiyat uç noktadan k*ATR geri dönünce "onaylanır". Formasyonun son
  pivotu onaylanmadan bir tarayıcı formasyonu göremez. Bu yüzden sinyal mumu =
  max(kırılım mumu, son pivotun onay mumu); arada stop ya da hedef görüldüyse veya
  fiyat kırılım seviyesinin gerisine döndüyse sinyal yok sayılır.

Yüzde eşikleri günlük grafik için ders kitabı değerleridir (önceki ABD çalışmasıyla
aynı); 4s ve 1s grafikte medyan ATR oranıyla küçültülür (OLCEK). Ayarlanmadı.
"""
import os, sys
import numpy as np, pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "formasyon"))
import formasyon as F  # noqa: E402

OLCEK = {"1d": 1.0, "4h": 0.31, "1h": 0.135}      # medyan ATR% oranı: %6,9 / %2,1 / %0,93
BEKLE = {"1d": 60, "4h": 60, "1h": 60}             # kırılım için en fazla bekleme (mum)
BOGA = {"İkili dip", "TOBO", "Fincan-kulp", "Çanak"}


# ---------------------------------------------------------------------------
# Zigzag (onay mumu ile)
# ---------------------------------------------------------------------------

def zigzag_onay(df, k=2.5, n_atr=14):
    """F.zigzag ile aynı pivotlar + her pivotun onaylandığı mum: (i, fiyat, 'H'/'L', onay)."""
    a = F.atr(df, n_atr).bfill().values
    hi, lo = df["High"].values, df["Low"].values
    piv, trend, ei, ep = [], 0, 0, hi[0]
    for i in range(1, len(df)):
        if trend >= 0:
            if hi[i] > ep:
                ei, ep = i, hi[i]
            elif ep - lo[i] > k * a[i]:
                piv.append((ei, ep, "H", i)); trend, ei, ep = -1, i, lo[i]
        if trend == -1:
            if lo[i] < ep:
                ei, ep = i, lo[i]
            elif hi[i] - ep > k * a[i]:
                piv.append((ei, ep, "L", i)); trend, ei, ep = 1, i, hi[i]
    return piv


# ---------------------------------------------------------------------------
# Üçgen / dikdörtgen / kama
# ---------------------------------------------------------------------------

def ucgenler(df, piv, s=1.0, min_height=0.08, flat=0.025, max_wait=60, brk_buf=0.005, wick=0.35,
             min_sure=15, min_ara=3):
    """4 ya da 5 ardışık pivot: tepelerden bir üst, diplerden bir alt çizgi geçer
    (en az 2'şer dokunuş). Eğimler formasyon boyunca yüzde değişimle sınıflanır:
      üst düz + alt yükselen  -> Yükselen üçgen     üst alçalan + alt düz -> Alçalan üçgen
      üst alçalan + alt yükselen -> Simetrik üçgen  ikisi düz            -> Dikdörtgen
      ikisi yükselen, daralan -> Yükselen kama      ikisi alçalan, daralan -> Düşen kama
    Formasyon en az min_sure mum sürer, ardışık pivotlar arası en az min_ara mum.
    Aradaki kapanışlar çizgileri wick*ATR'den fazla aşamaz. Kırılım: kapanış üst
    çizginin (1+buf) üstü -> long, alt çizginin (1-buf) altı -> short; tepe noktasından
    (apex) önce ve son pivottan en fazla max_wait mum sonra. Hedef: başlangıç yüksekliği
    kırılım seviyesine eklenir/çıkarılır. Stop: karşı taraftaki son pivot."""
    cl, hi, lo = df["Close"].values, df["High"].values, df["Low"].values
    a = F.atr(df).bfill().values
    min_height, flat = min_height * s, flat * s
    out = []
    for w in (4, 5):
        for j in range(len(piv) - w + 1):
            seq = piv[j:j + w]
            H = [(x[0], x[1]) for x in seq if x[2] == "H"]
            L = [(x[0], x[1]) for x in seq if x[2] == "L"]
            if len(H) < 2 or len(L) < 2:
                continue
            mu, cu = np.polyfit([x for x, _ in H], [y for _, y in H], 1)
            ml, clw = np.polyfit([x for x, _ in L], [y for _, y in L], 1)
            up = lambda i: mu * i + cu
            dn = lambda i: ml * i + clw
            i0, i1 = seq[0][0], seq[-1][0]
            # ders kitabı: üçgen/kama haftalar sürer; birkaç mumluk çöküş içi "kama" değildir
            if i1 - i0 < min_sure or min(b[0] - a_[0] for a_, b in zip(seq, seq[1:])) < min_ara:
                continue
            mid = (up(i0) + dn(i0)) / 2
            # pivotlar çizgiye yakın olmalı (3 dokunuşta artık <= 0,5 ATR)
            if any(abs(y - up(x)) > 0.5 * a[x] for x, y in H) or any(abs(y - dn(x)) > 0.5 * a[x] for x, y in L):
                continue
            x0 = max(H[0][0], L[0][0])                    # iki çizginin de kurulduğu yer
            h0 = up(x0) - dn(x0)
            if h0 / mid < min_height or up(i1) <= dn(i1):
                continue
            du = (up(i1) - up(i0)) / mid
            dl = (dn(i1) - dn(i0)) / mid
            f_u, f_l = abs(du) < flat, abs(dl) < flat
            daral = (up(i1) - dn(i1)) < 0.85 * h0
            if f_u and dl > flat: tip = "Yükselen üçgen"
            elif f_l and du < -flat: tip = "Alçalan üçgen"
            elif du < -flat and dl > flat: tip = "Simetrik üçgen"
            elif f_u and f_l: tip = "Dikdörtgen"
            elif du > flat and dl > flat and daral and dl > du: tip = "Yükselen kama"
            elif du < -flat and dl < -flat and daral and du < dl: tip = "Düşen kama"
            else:
                continue
            seg = np.arange(i0, i1 + 1)
            if (cl[seg] > up(seg) + wick * a[seg]).any() or (cl[seg] < dn(seg) - wick * a[seg]).any():
                continue
            apex = (clw - cu) / (mu - ml) if mu != ml else np.inf
            son = i1 + max_wait
            if np.isfinite(apex) and apex > i1:
                son = min(son, int(apex))
            onay = seq[-1][3]
            brk, yon = None, None
            for k in range(i1 + 1, min(len(df), son + 1)):
                if cl[k] > up(k) * (1 + brk_buf):
                    brk, yon = k, "long"; break
                if cl[k] < dn(k) * (1 - brk_buf):
                    brk, yon = k, "short"; break
            if brk is None and len(df) - 1 > son:
                continue
            last_k = brk if brk is not None else len(df) - 1
            if yon == "long":
                lvl, stop, hedef = up(brk), L[-1][1], up(brk) + h0
            elif yon == "short":
                lvl, stop, hedef = dn(brk), H[-1][1], dn(brk) - h0
            else:
                lvl, stop, hedef = up(last_k), L[-1][1], up(last_k) + h0
            out.append(dict(tip=tip, yon=yon or "?", sol=i0, sag=i1, noktalar=[(x[0], x[1]) for x in seq],
                            cizgi=(mu, cu, ml, clw), apex=apex, kenar=lvl, stop=stop, hedef=hedef,
                            durum="teyit" if brk is not None else "oluşuyor", kirilim_idx=brk,
                            onay_idx=onay))
    # aynı kırılımı veren pencerelerden en uzununu tut
    out.sort(key=lambda p: (p["kirilim_idx"] or -1, p["yon"], -(p["sag"] - p["sol"])))
    tut, gor = [], set()
    for p in out:
        key = (p["kirilim_idx"], p["yon"]) if p["kirilim_idx"] is not None else (p["sag"], p["tip"])
        if key not in gor:
            gor.add(key); tut.append(p)
    return tut


# ---------------------------------------------------------------------------
# Tüm formasyonlar
# ---------------------------------------------------------------------------

def desenler(df, tf="1d", k=2.5):
    """Tüm formasyonlar, gerçek zamanlı sinyal mumu (sinyal_idx) ile."""
    s = OLCEK[tf]
    w = BEKLE[tf]
    piv = zigzag_onay(df, k=k)
    p3 = [(i, p, t) for i, p, t, _ in piv]
    onay = {i: c for i, _, _, c in piv}
    ps = []
    ps += [dict(x, yon="long", onay_idx=onay[x["sag"]]) for x in
           F.double_bottoms(df, p3, tol=0.03 * s, min_height=0.08 * s, max_wait=w)]
    ps += [dict(x, yon="long", onay_idx=onay[x["sag"]]) for x in
           F.inverse_head_shoulders(df, p3, tol=0.04 * s, max_wait=w)]
    ps += [dict(x, yon="short", onay_idx=onay[x["sag"]]) for x in
           F.double_tops_bear(df, p3, tol=0.03 * s, min_depth=0.08 * s, max_wait=w)]
    ps += [dict(x, yon="short", onay_idx=onay[x["sag"]]) for x in
           F.head_shoulders_bear(df, p3, tol=0.04 * s, max_wait=w)]
    for x in F.cup_with_handle(df, p3, rim_tol=0.05 * s, min_depth=0.08 * s):
        ps.append(dict(x, yon="long", stop=x["kulp_dip"], onay_idx=x["sag"] + 5))
    for x in F.rounding_bottom(df, p3, min_depth=0.10 * s):
        ps.append(dict(x, yon="long", stop=x["dip_fiyat"] + 0.5 * (x["kenar"] - x["dip_fiyat"]),
                       onay_idx=onay.get(x["sol"], x["sol"])))
    ps += ucgenler(df, piv, s=s, max_wait=w)
    cl, hi, lo = df["Close"].values, df["High"].values, df["Low"].values
    out = []
    for p in ps:
        if p["yon"] == "short":                 # ölçülen hareket fiyatın yarısından fazla düşüş öngöremez
            p["hedef"] = max(p["hedef"], 0.5 * p["kenar"])
        k_ = p["kirilim_idx"]
        if k_ is None:
            p["sinyal_idx"] = None; out.append(p); continue
        sig = max(k_, p["onay_idx"])
        if sig > k_:   # formasyon kırılımdan sonra görünür oldu: hâlâ geçerli mi?
            r = slice(k_, sig + 1)
            if p["yon"] == "long":
                bad = lo[r].min() <= p["stop"] or hi[r].max() >= p["hedef"] or cl[sig] <= p["kenar"]
            else:
                bad = hi[r].max() >= p["stop"] or lo[r].min() <= p["hedef"] or cl[sig] >= p["kenar"]
            if bad:
                continue
        if sig >= len(df):
            continue
        p["sinyal_idx"] = sig
        out.append(p)
    return out


# ---------------------------------------------------------------------------
# Göstergeler
# ---------------------------------------------------------------------------

def rsi(c, n=14):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + up / dn)


def gostergeler(df):
    """Her mum için yalnızca geçmişe bakan göstergeler."""
    c, v = df["Close"], df["Volume"]
    g = pd.DataFrame(index=df.index)
    g["ema50"] = c.ewm(span=50, adjust=False).mean()
    g["ema200"] = c.ewm(span=200, adjust=False).mean()
    g["rsi"] = rsi(c)
    g["vmed20"] = v.shift(1).rolling(20).median()            # kırılım mumunu içermez
    g["rhacim"] = v / g["vmed20"]
    obv = (np.sign(c.diff()).fillna(0) * v).cumsum()
    g["obv"] = obv
    g["atr"] = F.atr(df)
    return g


def hacim_ozellik(df, g, p):
    """Kırılım hacmi (medyana oran), formasyon içinde hacim kuruması, OBV yönü."""
    k, s0, s1 = p["kirilim_idx"], p["sol"], p["sag"]
    v = df["Volume"].values
    n = max(3, (s1 - s0) // 3)
    ilk, son = v[s0:s0 + n].mean(), v[max(s0, s1 - n):s1 + 1].mean()
    span = v[s0:k + 1].sum()
    obv = (g["obv"].iloc[k] - g["obv"].iloc[s0]) / span if span > 0 else 0.0
    sgn = 1 if p["yon"] == "long" else -1
    return dict(kirilim_hacmi=float(g["rhacim"].iloc[k]),
                hacim_kuruma=float(son / ilk) if ilk > 0 else np.nan,
                obv_yonu=float(sgn * obv))
