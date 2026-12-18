"""Formasyon taraması (TrendSpider tarzı, sade çizim). SINANMAMIŞ BİLGİ: AL önerisi değildir, al-sat kurallarına girmez.

Bulunanlar (günlük mum):
  kama/üçgen  Düşen kama, yükselen kama, daralan (simetrik) üçgen, yükselen üçgen, alçalan üçgen.
              Üst çizgi pencerenin en yüksek tepesinden başlar ve sonraki tepelerin üst zarfıdır (hiçbir tepe çizginin üstünde kalmaz);
              alt çizgi diplerin alt zarfının en uzun kenarıdır. İki çizgi daralıyor olmalı. Kırılım: kapanışın çizgiyi 0,1 ATR aşması (son 5 mum).
  bayrak      Sert yükselişten (direk ≥ %15, ≤ 30 mum) sonra hafif aşağı eğimli dar kanal (patterns2.bayrak, günlük ayar).
  fincan      Fincan–kulp / çanak (canak.bul, kullanıcının formasyon.py kuralları).
  tobo        Ters omuz–baş–omuz (patterns2.detect).
  bosluk      Doldurulmamış fiyat boşluğu (son 60 mum, en az 0,5 ATR).
  ortalama    Yükselen uzun ortalamaya (50 g üssel, 200 g basit, 100 hafta üssel) yukarıdan gelip temas, kapanış ortalamanın üstünde.

Çizim: lines / markers / kutular (kutu = iki yatay sınır + etiket). Renkler tek: çizgi gri-mavi, kırılım dairesi yeşil (aşağı kırılım kırmızı).
"""
import numpy as np, pandas as pd

CIZ = '#94A3B8'; YUK = '#16A34A'; ASA = '#DC2626'; KUTU = '#3A78C9'
SON = 5          # kırılım / temas son kaç mumda aranır
NOT = 'Sınanmamış formasyon taraması: bilgi amaçlıdır, AL önerisi değildir.'


# ---------------------------------------------------------------- yardımcılar
def diziler(df):
    """Bir kez hesaplanan diziler (sınamada tüm geçmiş için bir kez, pencereler dilimlenir)."""
    O, H, L, C = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
    V = df['Volume'].to_numpy(float) if 'Volume' in df else np.zeros(len(C))
    pc = np.r_[C[0], C[:-1]]
    tr = np.maximum(H - L, np.maximum(np.abs(H - pc), np.abs(L - pc)))
    atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    c = pd.Series(C, index=df.index)
    wk = c.resample('W-FRI').last().dropna()
    wema = wk.ewm(span=100, adjust=True, min_periods=60).mean()            # uygulamada 2 yıllık veri var: en az 60 hafta, ağırlıklar normalize
    wema = wema.shift(1).reindex(c.index, method="ffill").to_numpy().copy()        # yalnız biten haftalar (ileriye bakma yok)
    sma200 = c.rolling(200).mean().to_numpy().copy()
    ema50 = c.ewm(span=50, adjust=False).mean().to_numpy().copy(); ema50[:50] = np.nan
    return dict(O=O, H=H, L=L, C=C, V=V, ATR=atr, MA={'50 g üssel ortalama': ema50, '200 g ortalama': sma200, '100 hafta üssel ortalama': wema})


def dilim(A, a, b):
    return {k: (v[a:b] if k != 'MA' else {m: x[a:b] for m, x in v.items()}) for k, v in A.items()}


def _piv(x, N, tepe):
    n = len(x)
    if n < 2 * N + 1: return np.zeros(0, int)
    w = np.lib.stride_tricks.sliding_window_view(x, 2 * N + 1)
    m = (w.max(1) if tepe else w.min(1))
    return np.nonzero(x[N:n - N] == m)[0] + N


def _zarf(idx, y, ust):
    """Noktaların üst (ust=True) ya da alt dış bükey zarfı; idx artan."""
    Z = []
    for i, v in zip(idx, y):
        while len(Z) >= 2:
            (x1, y1), (x2, y2) = Z[-2], Z[-1]
            cr = (x2 - x1) * (v - y1) - (y2 - y1) * (i - x1)
            if (ust and cr >= 0) or (not ust and cr <= 0): Z.pop()
            else: break
        Z.append((int(i), float(v)))
    return Z


def _yay(i, w, y0, h, adim=8):
    """i merkezli, ±w genişliğinde, dibi y0'da, kolları y0+h'ye çıkan küçük yay (TOBO omuzları/baş)."""
    return [(int(round(i + w * t)), float(y0 + h * t * t)) for t in np.linspace(-1, 1, adim + 1)]


# ---------------------------------------------------------------- kama / üçgen
def _ust_cizgi(H, C, ph, a, n, at):
    """a çapasından çıkan üst çizgi: b tepesine giden, arada hiçbir tepe ve kapanış çizginin üstünde kalmayan çizgilerden
    en çok tepeye değeni (eşitlikte en yenisi). Kırılımdan sonraki tepeler çizgiyi dikleştirmesin diye zarf yerine aday tek tek denenir."""
    en = None
    for b in ph:
        if b < a + 15: continue
        mu = (H[b] - H[a]) / (b - a); ara = ph[(ph > a) & (ph < b)]
        if len(ara) and np.max(H[ara] - (H[a] + mu * (ara - a))) > 0.1 * at: continue
        xs = np.arange(a + 1, b)
        if len(xs) and np.any(C[xs] > H[a] + mu * (xs - a) + 0.1 * at): continue
        xs = np.arange(b + 1, n - SON)
        if len(xs) and np.any(C[xs] > H[a] + mu * (xs - a) + 0.1 * at): continue      # son 5 mumdan önce kırılmış çizgi güncel değil
        tk = int(np.sum(np.abs(H[ph[ph <= b]] - (H[a] + mu * (ph[ph <= b] - a))) <= 0.35 * at)) + 1
        if en is None or tk >= en[2]: en = (b, mu, tk)
    return en


def kama_ucgen(A):
    """Birkaç geriye bakış (200/130/80/50 mum) denenir; geçerli formasyonların en uzunu döner."""
    for W in (250, 200, 130, 80, 50):
        try: R = _kama_ucgen(A, W)
        except Exception: R = []
        if R: return R
    return []


_NEDEN = [0]


def _ret(k):
    _NEDEN[0] = k
    return []


def _kama_ucgen(A, W):
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s = max(0, n - W)
    if n - s < 45: return _ret(1)
    at = float(atr[-1])
    if not at > 0: return _ret(2)
    a = s + int(np.argmax(H[s:n - 12]))
    ph = _piv(H, 3, True); ph = ph[(ph > a + 4) & (ph <= n - 4)]
    if len(ph) < 1: return _ret(3)
    u = _ust_cizgi(H, C, ph, a, n, at)
    if u is None: return _ret(4)
    xb, mu, tu = u; xa, ya = a, float(H[a])
    fu = lambda x: ya + mu * (x - xa)
    sonb = xb + 1                                   # alt çizgi üst çizginin bittiği yere kadar olan diplerden (kırılım sonrası dipler karışmasın)
    for j in range(xb + 1, n):
        if C[j] > fu(j) + 0.1 * at: break
        sonb = j
    pl = _piv(L, 3, False); pl = pl[(pl >= a) & (pl <= min(n - 4, sonb))]
    if len(pl) < 2: return _ret(5)
    zl = _zarf(pl, L[pl], False)
    if len(zl) < 2: return _ret(6)
    k = max(range(len(zl) - 1), key=lambda q: zl[q + 1][0] - zl[q][0])
    (xp, yp), (xq, yq) = zl[k], zl[k + 1]; ml = (yq - yp) / (xq - xp)
    if xq - xp < 12: return _ret(7)
    fl = lambda x: yp + ml * (x - xp)
    i0 = max(xa, xp); son = n - 1
    if min(xb, xq) - max(xa, xp) < 10: return _ret(8)                               # iki çizgi aynı dönemi kapsamalı
    g0 = fu(i0) - fl(i0); g1 = fu(son) - fl(son)
    if not (g0 > 2 * at and g1 > 0 and g1 < 0.85 * g0): return _ret(9)     # daralıyor, tepe noktası henüz geçilmemiş
    tl = int(np.sum(np.abs(L[pl] - fl(pl)) <= 0.35 * at))
    if tu < 2 or tl < 2: return _ret(10)
    Lb = son - i0; duz = lambda m: abs(m * Lb) < 0.15 * g0
    if mu < 0 and ml < 0 and not duz(ml): ad, yon = 'Düşen kama', 1
    elif mu > 0 and ml > 0 and not duz(mu): ad, yon = 'Yükselen kama', -1
    elif duz(mu) and ml > 0: ad, yon = 'Yükselen üçgen', 1
    elif mu < 0 and duz(ml): ad, yon = 'Alçalan üçgen', -1
    elif mu < 0 < ml: ad, yon = 'Daralan üçgen', 0
    else: return _ret(11)
    brk = None; by = 0; eski = False
    for j in range(max(xb, xq) + 1, n):                                # son 5 mumdaki en yeni kırılım (yalancı aşağı kırılımdan sonra yukarı kırılım olabilir)
        u_ = C[j] > fu(j) + 0.1 * at and C[j - 1] <= fu(j - 1) + 0.1 * at
        d_ = C[j] < fl(j) - 0.1 * at and C[j - 1] >= fl(j - 1) - 0.1 * at
        if not (u_ or d_): continue
        if j < n - SON: eski = True
        else: brk, by = j, (1 if u_ else -1)
    if brk is None and (eski or not (fl(n - 1) - 0.1 * at <= C[-1] <= fu(n - 1) + 0.1 * at)): return _ret(12)    # eski kırılım: güncel değil
    if brk is None:
        if not (g1 <= 0.45 * g0 or fu(son) - C[-1] <= 0.35 * g1 or C[-1] - fl(son) <= 0.35 * g1): return _ret(13)   # oluşan formasyon: fiyat çizgilerden birine yakın ya da tepe noktasına yakın
        durum, gun = 'oluşuyor', son
    else: durum, gun = 'kırılım', brk
    yon_s = by if brk is not None else yon
    uc = min(son, (brk if brk is not None else son) + 3)
    lines = [dict(p1=(xa, ya), p2=(uc, fu(uc)), color=CIZ, width=1.8), dict(p1=(xp, yp), p2=(uc, fl(uc)), color=CIZ, width=1.8)]
    mk = []
    if brk is not None:
        mk.append(dict(i=brk, position='aboveBar' if by > 0 else 'belowBar', shape='circle', color=YUK if by > 0 else ASA, size=1.6, halka=True))
    return [dict(tur='kama' if 'kama' in ad else 'ucgen', ad=ad, yon=yon_s, durum=durum, gun=int(gun),
                 seviye=float(fu(gun) if yon_s >= 0 else fl(gun)), bas=int(min(xa, xp)), alt=float(fl(gun)), yuk=float(g0), cizim=dict(lines=lines, markers=mk, kutular=[]))]


# ---------------------------------------------------------------- bayrak (günlük)
def bayrak(A):
    """Boğa bayrağı (günlük): ≤25 mumda en az %15 yükselen direğin tepesinden sonra 4-20 mumluk, aşağı eğimli ya da yatay dar kanal;
    geri çekilme direğin yarısını aşmaz. Üst çizgi tepeden çıkar, bayrak mumlarının tepelerinin üstünde kalır; alt çizgi ona paralel, diplerin altında.
    Kırılım: kapanışın üst çizgiyi 0,1 ATR aşması (son 5 mum). (patterns2.bayrak kırılım mumunu yeni tepe sayıp kırılımı göremiyordu.)"""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 60 or not at > 0: return []
    s0 = n - 30; ip = s0 + int(np.argmax(H[s0:n - 4]))
    g = max(0, ip - 25); ib = g + int(np.argmin(L[g:ip + 1])); direk = H[ip] - L[ib]
    if ip - ib < 3 or direk / L[ib] < 0.15: return []
    mu = -np.inf; brk = None; son = n - 1
    for j in range(ip + 1, n):
        if j - ip >= 4 and mu > -np.inf and C[j] > H[ip] + mu * (j - ip) + 0.1 * at: brk = j; son = j - 1; break
        mu = max(mu, (H[j] - H[ip]) / (j - ip))
    m = son - ip
    if m < 4 or m > 20 or mu > 0.05 * at: return []
    if brk is not None and brk < n - SON: return []
    k = np.arange(ip + 1, son + 1); fu = lambda x: H[ip] + mu * (x - ip)
    alt0 = float(np.min(L[k] - mu * (k - ip)))                      # paralel alt çizgi
    fl = lambda x: alt0 + mu * (x - ip)
    if (H[ip] - L[k].min()) / direk > 0.5: return []               # geri çekilme direğin yarısını aşmamalı
    if fu(son) - fl(son) > 0.5 * direk: return []                  # kanal dar olmalı
    if brk is None and not (fl(son) - 0.1 * at <= C[-1] <= fu(son) + 0.1 * at): return []
    uc = min(n - 1, (brk if brk is not None else n - 1) + 2)
    lines = [dict(p1=(ip, float(H[ip])), p2=(uc, float(fu(uc))), color=CIZ, width=1.8),
             dict(p1=(ip, float(fl(ip))), p2=(uc, float(fl(uc))), color=CIZ, width=1.8)]
    mk = [dict(i=brk, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return [dict(tur='bayrak', ad='Boğa bayrağı', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(brk if brk is not None else n - 1),
                 seviye=float(fu(brk if brk is not None else n - 1)), bas=int(ib), cizim=dict(lines=lines, markers=mk, kutular=[]))]


# ---------------------------------------------------------------- fincan–kulp / çanak
def _fincan_yayi(L, at, x_l, x_r, kenar, dip_x=None):
    """Sol kenardan sağ kenara fiyatın ALTINDAN geçen tek, simetrik, yuvarlak yay (TrendSpider tarzı parabol).
    İki ucu kenar seviyesinde ve kenarların biraz dışında (sağ uç son mumdan sonraya, boş alana taşabilir: mum sırası > son mum).
    Derinlik: yayın orta %90'ında hiçbir dip yayın altında kalmaz; uçlarda yay ancak mumların altında kaldığı yerden başlar."""
    n = len(L); e = max(3.0, 0.12 * (x_r - x_l)); a_, b_ = x_l - e, x_r + e
    xc = (a_ + b_) / 2.0; w = (b_ - a_) / 2.0
    xs = np.arange(max(0, int(np.ceil(a_))), n); u2 = ((xs - xc) / w) ** 2; ic = u2 <= 0.8
    lo = float(L[x_l:x_r + 1].min()); der = max(kenar - lo, 1e-9)
    y0 = lo - max(0.06 * der, 0.3 * at)
    if ic.any(): y0 = min(y0, float(np.min((L[xs[ic]] - 0.05 * at - kenar * u2[ic]) / (1 - u2[ic]))))
    f = lambda x: y0 + (kenar - y0) * ((x - xc) / w) ** 2
    # sol uç: yayın mumların altında kesintisiz kaldığı ilk mumdan başlar
    sol = [x for x in xs if x <= xc]
    bas = int(np.ceil(a_)) if a_ >= 0 else 0
    for x in reversed(sol):
        if f(x) > L[x] + 0.1 * at: bas = x + 1; break
    # sağ uç: veride yay mumların altında kalır; son mumdan sonra kenar seviyesine kadar boş alanda sürer
    son = int(np.floor(b_))
    for x in [x for x in xs if x > xc]:
        if f(x) > L[x] + 0.1 * at: son = x - 1; break
    X = np.arange(bas, son + 1)
    if len(X) < 3: X = np.arange(max(0, x_l), x_r + 1)
    adim = max(1, len(X) // 60)
    pts = [(int(x), float(f(x))) for x in X[::adim]]
    if pts[-1][0] != int(X[-1]): pts.append((int(X[-1]), float(f(X[-1]))))
    return pts


def _fincan_ciz(L, at, x_l, x_r, kenar, brk, kulp, n, kay=0):
    yay = _fincan_yayi(L, at, x_l, x_r, kenar)
    lines = [dict(p1=(x1 + kay, y1), p2=(x2 + kay, y2), color=CIZ, width=2.2) for (x1, y1), (x2, y2) in zip(yay[:-1], yay[1:])]
    if kulp:
        for (x1, y1), (x2, y2) in zip(kulp[:-1], kulp[1:]):
            lines.append(dict(p1=(x1 + kay, y1), p2=(x2 + kay, y2), color=CIZ, width=1.8))
    uc = min(n - 1, (brk if brk is not None else n - 1) + 2)
    kut = [dict(i1=x_l + kay, i2=uc + kay, alt=float(kenar - 0.4 * at), ust=float(kenar + 0.1 * at), color=KUTU, text='')]   # kenar seviyesi ince bant
    mk = [dict(i=brk + kay, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return dict(lines=lines, markers=mk, kutular=kut)


def yuvarlak_dip(A, W=260):
    """Fincan / yuvarlak dip (canak.bul'un kaçırdığı geniş fincanlar için, APP örneği): sağdaki direnç = dipten sonraki en yüksek tepe;
    sol kenar = dipten önce bu seviyeye son ulaşılan mum. Derinlik %12-60, dip ortada (%20-80), kapanışların ≥%30'u fincanın alt yarısında (V değil)."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s = max(0, n - W); at = float(atr[-1])
    if n - s < 60 or not at > 0: return []
    b = s + int(np.argmin(L[s:n - 8]))
    if n - 1 - b < 10: return []
    R = float(H[b:n - 1].max()) if b < n - 1 else 0
    sol = np.nonzero(H[s:b] >= R)[0]
    if not len(sol): return []
    x_l = s + int(sol[-1]); span = n - 1 - x_l
    if b - x_l < 15 or span < 35: return []
    der = (R - L[b]) / R
    if not (0.12 <= der <= 0.6): return []
    if not (0.2 <= (b - x_l) / span <= 0.8): return []
    orta = (R + L[b]) / 2
    if np.mean(C[x_l:n] < orta) < 0.3: return []
    brk = None
    for j in range(max(b + 1, n - SON), n):
        if C[j] > R + 0.1 * at and C[j - 1] <= R + 0.1 * at: brk = j; break
    if brk is None:
        if C[-1] > R + 0.1 * at or C[-1] < R - 0.2 * (R - L[b]): return []      # eskiden kırılmış ya da kenardan uzak
    x_r = brk if brk is not None else n - 1
    return [dict(tur='fincan', ad='Fincan (yuvarlak dip)', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(x_r), seviye=R, bas=int(x_l),
                 cizim=_fincan_ciz(L, at, x_l, x_r, R, brk, None, n))]


def fincan(df, A=None):
    import canak
    A = A if A is not None else diziler(df)
    g = df.iloc[-430:]; kay = len(df) - len(g); n = len(g); out = []
    Lg = A['L'][kay:]; at = float(A['ATR'][-1])
    try: R = canak.bul(g, None)
    except Exception: R = []
    for p in R:
        if p['state'] in ('başarısız', 'arşiv'): continue
        brk = p['brk']
        if brk is not None and brk < n - SON: continue
        if brk is None and p['end'] < n - 15: continue
        eg = p['egri']; kenar = float(p['bp'])
        dip = min(y for _, y in eg); ku = p.get('kulp') or []
        if ku and kenar - min(y for _, y in ku) > 0.5 * (kenar - dip): continue      # kulp fincan derinliğinin yarısından derin: fincan sayılmaz
        x_l, x_r = int(eg[0][0]), int(eg[-1][0])
        kulp = None
        if len(ku) >= 3:                                      # kulp: iki kısa düz çizgi (kenar → kulp dibi → son nokta)
            dk = min(ku[1:-1] or ku, key=lambda q: q[1]); kulp = [ku[0], dk, ku[-1]]
        out.append(dict(tur='fincan', ad=p['name'], yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int((brk if brk is not None else n - 1) + kay),
                        seviye=kenar, bas=int(p['start']) + kay, cizim=_fincan_ciz(Lg, at, x_l, x_r, kenar, brk, kulp, n, kay)))
    if not out:
        try: out = yuvarlak_dip(A)
        except Exception: out = []
    return out[:1]


# ---------------------------------------------------------------- ters OBO
def tobo(df, A):
    import patterns2 as P2
    g = df.iloc[-200:]; kay = len(df) - len(g); n = len(g); at = float(A['ATR'][-1]); out = []
    for N in (5, 3):
        try: R = [p for p in P2.detect(g, N) if p['type'] == 'ihs']
        except Exception: continue
        for p in R:
            brk = p['brk']
            if p['state'] in ('başarısız', 'arşiv'): continue
            if brk is not None and brk < n - SON: continue
            if brk is None and p['end'] < n - 20: continue
            (s1, y1), (n1, yn1), (hd, yh), (n2, yn2), (s2, y2) = p['pts']
            lines = []
            for i, y, w in ((s1, y1, (n1 - s1) * 0.6), (hd, yh, min(hd - n1, n2 - hd) * 0.6), (s2, y2, (s2 - n2) * 0.6)):
                w = max(2.0, w); h = max(at * 1.2, 0.35 * (min(yn1, yn2) - y))
                yay = _yay(i, w, y - 0.25 * at, h)
                lines += [dict(p1=(x1 + kay, a1), p2=(x2 + kay, a2), color=CIZ, width=2.0) for (x1, a1), (x2, a2) in zip(yay[:-1], yay[1:]) if x2 > x1]
            (a, ya), (b, yb) = p['neck']; m = (yb - ya) / max(1, b - a); uc = min(n - 1, (brk if brk is not None else n - 1) + 3)
            lines.append(dict(p1=(a + kay, ya), p2=(uc + kay, ya + m * (uc - a)), color=CIZ, width=1.2, dashed=True))
            mk = [dict(i=brk + kay, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
            out.append(dict(tur='tobo', ad='Ters omuz–baş–omuz', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int((brk if brk is not None else n - 1) + kay),
                            seviye=float(p['bp']), bas=int(s1 + kay), cizim=dict(lines=lines, markers=mk, kutular=[])))
            return out
    return out


# ---------------------------------------------------------------- doldurulmamış boşluk
def bosluk(A, geri=60):
    H, L, C, at = A['H'], A['L'], A['C'], A['ATR']; n = len(C); out = []
    if n < geri + 2: return out
    for i in range(n - 1, n - geri - 1, -1):
        a = float(at[i - 1])
        if L[i] - H[i - 1] >= 0.5 * a and (i == n - 1 or L[i + 1:].min() > H[i - 1]):
            alt, ust, yon, ad = float(H[i - 1]), float(min(L[i:].min(), L[i])), 1, 'Doldurulmamış yukarı boşluk'
        elif L[i - 1] - H[i] >= 0.5 * a and (i == n - 1 or H[i + 1:].max() < L[i - 1]):
            alt, ust, yon, ad = float(max(H[i:].max(), H[i])), float(L[i - 1]), -1, 'Doldurulmamış aşağı boşluk'
        else: continue
        out.append(dict(tur='bosluk', ad=ad, yon=yon, durum='açık', gun=int(i), seviye=alt if yon > 0 else ust, bas=int(i - 1), alt=alt, yuk=None,
                        cizim=dict(lines=[], markers=[], kutular=[dict(i1=i - 1, i2=n - 1, alt=alt, ust=ust, color=KUTU, text='Doldurulmamış boşluk')])))
        if len(out) >= 2: break
    return out


# ---------------------------------------------------------------- uzun ortalamaya temas
def ortalama(A, geri=250):
    L, C = A["L"], A["C"]; n = len(C); out = []
    for ad, M in A['MA'].items():
        if n < 60 or not np.isfinite(M[-1]): continue
        def temas(k):
            m = M[k]
            if k < 60 or not (np.isfinite(m) and np.isfinite(M[k - 50])): return False
            ust = C[k - 60:k] > M[k - 60:k]                 # yükselen trendde geri çekilme: son 60 mumun %80'i ortalamanın üstünde
            return (m > M[k - 20] > M[k - 50] and L[k] <= m * 1.01 and C[k] >= m * 0.995 and ust.mean() >= 0.8
                    and np.nanmax(C[k - 30:k] / M[k - 30:k]) >= 1.08)
        son = [k for k in range(n - SON, n) if temas(k)]
        if not son: continue
        k = son[-1]
        gecmis = [j for j in range(max(21, n - geri), n) if temas(j)]
        sec = []
        for j in gecmis:                                   # aynı temas bölgesinde tek daire
            if not sec or j - sec[-1] > 10: sec.append(j)
        mk = [dict(i=j, position='belowBar', shape='circle', color=YUK if j == sec[-1] else CIZ, size=1.4, halka=True) for j in sec]
        lines = [dict(p1=(j, float(M[j])), p2=(j + 1, float(M[j + 1])), color=KUTU, width=1.6) for j in range(max(0, n - geri), n - 1) if np.isfinite(M[j]) and np.isfinite(M[j + 1])]
        out.append(dict(tur='ortalama', ad=ad + ' teması', yon=1, durum='temas', gun=int(k), seviye=float(M[k]), bas=int(max(0, n - geri)),
                        cizim=dict(lines=lines, markers=mk, kutular=[]), ma=ad))
    return out


# ---------------------------------------------------------------- tümü
def tara(df, A=None, cizimli=True):
    """df: günlük OHLCV (DatetimeIndex). Dönen kayıtlarda gun/bas mum sırasıdır (df içinde)."""
    df = df.dropna(subset=['Close'])
    if len(df) < 120: return []
    A = A if A is not None else diziler(df); R = []
    for f in (lambda: kama_ucgen(A), lambda: bayrak(A), lambda: fincan(df, A), lambda: tobo(df, A), lambda: bosluk(A), lambda: ortalama(A)):
        try: R += f()
        except Exception: pass
    if not cizimli:
        for r in R: r.pop('cizim', None)
    return R


def tarihle(R, df, fmt=lambda i: i.strftime('%Y-%m-%d')):
    """Mum sıralarını tarihe çevirir (uygulamaya yazılacak biçim)."""
    ix = df.index; n = len(ix)
    def d(i):                                            # son mumdan sonrası (fincan yayının sağ ucu): iş günü olarak ileri
        i = int(i)
        if i <= n - 1: return fmt(ix[max(0, i)])
        return fmt(ix[-1] + pd.offsets.BDay(i - (n - 1)))
    out = []
    for r in R:
        z = dict(r); z['gun'] = d(r['gun']); z['bas'] = d(r['bas'])
        c = r.get('cizim')
        if c:
            z['cizim'] = dict(lines=[dict(l, p1=(d(l['p1'][0]), round(float(l['p1'][1]), 4)), p2=(d(l['p2'][0]), round(float(l['p2'][1]), 4))) for l in c['lines']],
                              markers=[dict({k: v for k, v in m.items() if k != 'i'}, time=d(m['i'])) for m in c['markers']],
                              kutular=[dict(k, i1=d(k['i1']), i2=d(k['i2'])) for k in c['kutular']])
        out.append(z)
    return out


# ---------------------------------------------------------------- uygulama (gece taraması)
def _anahtar(ad, yon):
    return ad + (' (yukarı)' if yon > 0 else ' (aşağı)' if yon < 0 else '')


def uygulama(t, df):
    """Bir hisse için (detay sayfası çizimi, liste satırları). Liste: son 5 mumda kırılım / temas / yeni boşluk ve oluşmakta olan formasyonlar."""
    df = df.dropna(subset=['Close'])
    R = tara(df)
    if not R: return None, []
    n = len(df); c = float(df.Close.iloc[-1]); V = df['Volume'].to_numpy(float) if 'Volume' in df else None; sat = []
    for r in R:
        g = r['gun']
        if r['tur'] in ('bosluk', 'ortalama') and g < n - SON: continue          # eski boşluk yalnız grafikte kalır
        hk = None
        if V is not None and g >= 20:
            o = float(np.mean(V[g - 20:g]))
            hk = round(float(V[g] / o), 2) if o > 0 else None
        sat.append(dict(t=t, ad=r['ad'], tur=r['tur'], yon=int(r['yon']), durum=r['durum'], gun=df.index[g].strftime('%Y-%m-%d'),
                        seviye=round(float(r['seviye']), 4), fiyat=round(c, 4), uzak=round((c / r['seviye'] - 1) * 100, 1) if r['seviye'] > 0 else None,
                        hacim_kat=hk, anahtar=_anahtar(r['ad'], r['yon'])))
    return {'not': NOT, 'liste': tarihle(R, df)}, sat


def ozet(L, tarih=None):
    """summary.json için: liste + her formasyonun geçmiş sonucu (sinama_abd/sonuc_ts.json, 1990-2026)."""
    import os, json
    S = {}
    try: S = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sinama_abd', 'sonuc_ts.json')))
    except Exception: pass
    A = S.get('ad', {})
    for x in L:
        z = A.get(x['anahtar'])
        x['gecmis'] = None if not z or z.get('n', 0) < 30 else dict(n=z['n'], r20=z.get('r20'), fark20=z.get('fark20'), kazan20=z.get('kazan20'), tutarli=z.get('tutarli'))
    sira = {'kırılım': 0, 'temas': 1, 'açık': 2, 'oluşuyor': 3}
    L = sorted(L, key=lambda x: (sira.get(x['durum'], 9), -int(x['gun'].replace('-', '')), -(x['hacim_kat'] or 0)))
    return {'not': NOT, 'tarih': tarih, 'sayi': len(L), 'liste': L[:400], 'sinama': dict(tarih=S.get('tarih'), temel=S.get('temel'),
                aciklama='Geçmiş: 1990-2026, olaydan 20 işlem günü sonraki ortalama getiri (%), aynı hisselerin rastgele günlerine göre fark ve kazanma oranı. '
                          'tutarli: dört on yılın her birinde fark aynı yönde. Evren bugünkü liste (hayatta kalma yanlılığı).')}
