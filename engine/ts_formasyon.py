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

CIZ = '#94A3B8'; YUK = '#16A34A'; ASA = '#DC2626'; KUTU = '#3A78C9'; GRI = '#9CA3AF'   # GRI: Venu tarzı dar bant kutusu (30 Ara), türün rengine boyanmaz
# 19 Ara (erdem: "Otomatik çizilen şeyler hepsi farklı renk olsun", "Trend ve 200 günlük"): her çizim türünün kendi rengi var; uygulamanın kendi
# ortalamaları 200 g mor #A78BFA, 50 g amber #F59E0B, 20 g mavi #3B82F6 (docs/app.js, Tasarım). Ortalama çizimleri aynı ortalamanın rengini alır.
# Kırılım/temas halkaları (yeşil/kırmızı işaret) sinyaldir, olduğu gibi kalır.
TUR_RENK = {'trend': '#0891B2', 'kama': '#DB2777', 'ucgen': '#65A30D', 'fincan': '#94A3B8', 'bayrak': '#808000', 'tobo': '#9A6324',
            'bosluk': '#4338CA', 'bant': '#7C2D12', 'kutu': '#7C2D12', 'zirve': '#64748B', 'avwap': '#FACC15', 'evre': '#C026D3',
            'bb': '#0891B2', 'sikisma': '#0891B2', 'cift': '#0D9488'}
# Açık ve koyu zeminde okunur orta tonlar; yeşil/kırmızı (sinyal, mum) ve uygulamanın ortalama renkleri kullanılmaz. Aynı anda yalnız SEÇİLİ tek çizim
# gösterilir (app.js tsCiz: i===sec); renk paylaşan çiftler kesik çizgiyle ayrılır: kutu (bant ile aynı fiyat aralığı türü), zirve, Bollinger/sıkışma (trend düz).
KESIK = ('kutu', 'zirve', 'bb', 'sikisma')
MA_RENK = {'200': '#A78BFA', '100': '#BE185D', '50': '#F59E0B', '20': '#3B82F6', '30': '#C026D3'}   # 30 hafta = Weinstein evre çizgisi (aynı çizgi, bilerek aynı renk)


def _renk(r, c):
    """Çizimi türünün rengine boyar (her tür ayrı renk). Ortalama/kesişim çizgileri ortalamanın kendi rengini alır."""
    tur = r.get('tur'); ad = r.get('ad', '')
    if tur in ('ortalama', 'kesisim'):
        def ma(l):
            if tur == 'kesisim': return MA_RENK['50'] if l.get('color') == '#F59E0B' else MA_RENK['200']
            for k in ('200', '100', '50', '30', '20'):
                if k in ad: return MA_RENK[k]
            return MA_RENK['200']
        us = tur == 'ortalama' and 'üssel' in ad           # üssel ortalama: aynı dönemin rengi, KESİK (uygulamanın düz 200 g basit ortalamasıyla karışmasın)
        return dict(c, lines=[dict(l, color=ma(l), dashed=True) if us else dict(l, color=ma(l)) for l in c['lines']], kutular=[dict(k, color=ma(k)) for k in c['kutular']])
    col = TUR_RENK.get(tur)
    if col is None: return c
    return dict(c, lines=[l if l.get('sabit') else dict(l, color=col, dashed=True) if tur in KESIK else dict(l, color=col) for l in c['lines']],
                kutular=[k if k.get('color') == GRI else dict(k, color=col) for k in c['kutular']])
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
    ema200 = c.ewm(span=200, adjust=False).mean().to_numpy().copy(); ema200[:200] = np.nan      # 19 Ara: AVGO "200-day EMA"
    return dict(O=O, H=H, L=L, C=C, V=V, ATR=atr, RSI=_rsi(C), MACD=_macd(C),
                MA={'50 g üssel ortalama': ema50, '200 g ortalama': sma200, '200 g üssel ortalama': ema200, '100 hafta üssel ortalama': wema})


def _rsi(C, n=14):
    """Wilder RSI(14) (uygulamadaki RSI paneliyle aynı tanım)."""
    d = np.diff(C, prepend=C[0]); u = pd.Series(np.clip(d, 0, None)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    v = pd.Series(np.clip(-d, 0, None)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    with np.errstate(divide='ignore', invalid='ignore'): r = 100 - 100 / (1 + u / v)
    r[v == 0] = 100.0; r[:n] = np.nan
    return r


def _macd(C):
    """MACD çizgisi (12/26 üssel; uygulamadaki MACD paneliyle aynı tanım)."""
    c = pd.Series(C)
    m = (c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()).to_numpy().copy(); m[:26] = np.nan
    return m


def diziler_h(df):
    """Haftalık mumlar için diziler: 100 hafta üssel ve 200 hafta basit ortalama (TrendSpider AVGO / NVDA örnekleri)."""
    O, H, L, C = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
    V = df['Volume'].to_numpy(float) if 'Volume' in df else np.zeros(len(C))
    pc = np.r_[C[0], C[:-1]]
    tr = np.maximum(H - L, np.maximum(np.abs(H - pc), np.abs(L - pc)))
    atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    c = pd.Series(C)
    e100 = c.ewm(span=100, adjust=False).mean().to_numpy().copy(); e100[:100] = np.nan
    s200 = c.rolling(200).mean().to_numpy().copy()
    e50 = c.ewm(span=50, adjust=False).mean().to_numpy().copy(); e50[:50] = np.nan            # 19 Ara: RKLB "50-week EMA"
    s30 = c.rolling(30).mean().to_numpy().copy()                                               # PLTR "30-week SMA" (Weinstein evreleri)
    return dict(O=O, H=H, L=L, C=C, V=V, ATR=atr, RSI=_rsi(C), MACD=_macd(C), S30=s30,
                MA={'100 hafta üssel ortalama': e100, '200 hafta ortalama': s200, '50 hafta üssel ortalama': e50, '30 hafta ortalama': s30})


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


def kama_ciz(A):
    """YALNIZ ÇİZİM için kama/üçgen (19 Ara, TrendSpider setinde haftalık düşen kamaların 4/16'sı, yükselen kamaların 0/9'u bulunuyordu).
    Önce kama_ucgen (2 haftalık AL kuralının kullandığı tanım, abd_liste.formasyon_kurulumu; DEĞİŞMEDİ). O bir şey bulmazsa _kama_serbest:
    üst çizgi pencerenin en yüksek tepesinden başlamak zorunda değil; yalnız yükselen kama alınır (TrendSpider 0/9 → 4/9; 717 hissede +94 çizim). Bu sonuçlar `tanim='cizim'` taşır; AL kuralına ve
    işlem listesindeki formasyon gerekçesine girmez (onlar yalnız kama_ucgen'den gelir). AL'a alınması ayrı sınama konusu (Motor ABD)."""
    R = kama_ucgen(A)
    if R: return R
    for W in (250, 200, 130, 80, 50):
        try: R = _kama_serbest(A, W)
        except Exception: R = []
        if R and R[0]['ad'] == 'Yükselen kama': return R     # yalnız eski tanımın yapısı gereği bulamadığı tür (üst çizgi en yüksek tepeden başlıyor);
    return []                                                  # diğer türleri de eklemek 717 hissenin 249'una yeni çizim ekliyordu (kalabalık)


def _cizgi_sec(X, Y, piv, s, n, at, ust, k=15):
    """Pivotlardan geçen, aradaki tüm mumların (son SON mum hariç) üstünde (ust) ya da altında kalan, en az 2 pivota değen çizgiler;
    en çok değen, sonra en uzun ilk k aday."""
    A = []; uc = n - SON
    for ii in range(len(piv)):
        for jj in range(ii + 1, len(piv)):
            i, j = int(piv[ii]), int(piv[jj])
            if j - i < 8: continue
            m = (Y[j] - Y[i]) / (j - i); xs = np.arange(i, uc); f = Y[i] + m * (xs - i)
            if ust and np.any(X[i:uc] > f + 0.15 * at): continue
            if not ust and np.any(X[i:uc] < f - 0.15 * at): continue
            pp = piv[piv >= i]; dk = pp[np.abs(Y[pp] - (Y[i] + m * (pp - i))) <= 0.35 * at]
            if len(dk) < 2: continue
            A.append(((len(dk), uc - i), i, float(Y[i]), m, len(dk), int(dk[-1])))
    A.sort(key=lambda z: z[0], reverse=True)
    return A[:k]


def _kama_serbest(A, W):
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s = max(0, n - W); at = float(atr[-1])
    if n - s < 45 or not at > 0: return []
    ph = _piv(H, 3, True); ph = ph[(ph >= s) & (ph <= n - 4)]
    pl = _piv(L, 3, False); pl = pl[(pl >= s) & (pl <= n - 4)]
    if len(ph) < 2 or len(pl) < 2: return []
    son = n - 1; en = None
    for _, xa, ya, mu, tu, ju in _cizgi_sec(H, H, ph, s, n, at, True):
        for _, xp, yp, ml, tl, jl in _cizgi_sec(L, L, pl, s, n, at, False):
            i0 = max(xa, xp)
            if min(ju, jl) - i0 < 10: continue                              # iki çizgi aynı dönemi kapsamalı (ikisi de i0'dan sonra değiyor)
            g0 = (ya + mu * (i0 - xa)) - (yp + ml * (i0 - xp)); g1 = (ya + mu * (son - xa)) - (yp + ml * (son - xp))
            if not (g0 > 2 * at and g1 > 0 and g1 < 0.85 * g0): continue    # daralıyor, tepe noktası geçilmemiş
            p = (tu + tl, son - i0)
            if en is None or p > en[0]: en = (p, xa, ya, mu, xp, yp, ml, i0, g0, g1)
    if en is None: return []
    _, xa, ya, mu, xp, yp, ml, i0, g0, g1 = en
    fu = lambda x: ya + mu * (x - xa); fl = lambda x: yp + ml * (x - xp)
    Lb = son - i0; duz = lambda m: abs(m * Lb) < 0.15 * g0
    if mu < 0 and ml < 0 and not duz(ml): ad, yon = 'Düşen kama', 1
    elif mu > 0 and ml > 0 and not duz(mu): ad, yon = 'Yükselen kama', -1
    elif duz(mu) and ml > 0: ad, yon = 'Yükselen üçgen', 1
    elif mu < 0 and duz(ml): ad, yon = 'Alçalan üçgen', -1
    elif mu < 0 < ml: ad, yon = 'Daralan üçgen', 0
    else: return []
    brk = None; by = 0
    for j in range(n - SON, n):
        u_ = C[j] > fu(j) + 0.1 * at and C[j - 1] <= fu(j - 1) + 0.1 * at
        d_ = C[j] < fl(j) - 0.1 * at and C[j - 1] >= fl(j - 1) - 0.1 * at
        if u_ or d_: brk, by = j, (1 if u_ else -1)
    if brk is None:
        if not (fl(son) - 0.1 * at <= C[-1] <= fu(son) + 0.1 * at): return []
        if not (g1 <= 0.45 * g0 or fu(son) - C[-1] <= 0.35 * g1 or C[-1] - fl(son) <= 0.35 * g1): return []
        durum, gun = 'oluşuyor', son
    else: durum, gun = 'kırılım', brk
    yon_s = by if brk is not None else yon
    uc = min(son, (brk if brk is not None else son) + 3)
    lines = [dict(p1=(xa, ya), p2=(uc, fu(uc)), color=CIZ, width=1.8), dict(p1=(xp, yp), p2=(uc, fl(uc)), color=CIZ, width=1.8)]
    mk = [dict(i=brk, position='aboveBar' if by > 0 else 'belowBar', shape='circle', color=YUK if by > 0 else ASA, size=1.6, halka=True)] if brk is not None else []
    return [dict(tur='kama' if 'kama' in ad else 'ucgen', ad=ad, yon=yon_s, durum=durum, gun=int(gun), tanim='cizim',
                 seviye=float(fu(gun) if yon_s >= 0 else fl(gun)), bas=int(min(xa, xp)), alt=float(fl(gun)), yuk=float(g0), cizim=dict(lines=lines, markers=mk, kutular=[]))]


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


# ---------------------------------------------------------------- düşen trend çizgisi kırılımı (19 Ara, QQQ/MU örnekleri)
def trend_kirilim(A):
    """Düşen trend çizgisi (direnç) kırılımı / temas, TrendSpider tarzı tek çizgi: pencerenin en yüksek tepesinden çıkan, sonraki tepelere
    en az iki kez daha değen (toplam ≥3 temas) ve arada hiçbir tepe ve kapanışın üstünde kalmadığı çizgi (_ust_cizgi).
    Kırılım: son 5 mumda kapanışın çizgiyi 0,1 ATR aşması (önceki kapanış altında). Kırılım yoksa fiyat çizginin 0,5 ATR altına kadar
    yaklaşmışsa 'temas'. Kama/üçgen bulunduysa (iki çizgili) bu tek çizgi ayrıca çizilmez (tara)."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 60 or not at > 0: return []
    for W in (250, 160, 100, 60):
        s = max(0, n - W); a = s + int(np.argmax(H[s:n - 12]))
        if n - 1 - a < 30: continue
        ph = _piv(H, 3, True); ph = ph[(ph > a + 4) & (ph <= n - 4)]
        if not len(ph): continue
        u = _ust_cizgi(H, C, ph, a, n, at)
        if u is None: continue
        xb, mu, tu = u
        if tu < 3 or mu >= 0 or xb - a < 20: continue
        f = lambda x: float(H[a]) + mu * (x - a)
        if (H[a] - f(n - 1)) < 3 * at: continue                         # çizgi gerçekten düşmeli
        brk = None
        for j in range(max(xb + 1, n - SON), n):
            if C[j] > f(j) + 0.1 * at and C[j - 1] <= f(j - 1) + 0.1 * at: brk = j
        if brk is None and not (f(n - 1) - 0.5 * at <= C[-1] <= f(n - 1) + 0.1 * at): continue
        uc = min(n - 1, (brk if brk is not None else n - 1) + 3)
        mk = [dict(i=brk, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
        return [dict(tur='trend', ad='Düşen trend çizgisi', yon=1, durum='kırılım' if brk is not None else 'temas', gun=int(brk if brk is not None else n - 1),
                     seviye=float(f(brk if brk is not None else n - 1)), bas=int(a), temas=int(tu),
                     cizim=dict(lines=[dict(p1=(a, float(H[a])), p2=(uc, f(uc)), color=CIZ, width=2.0)], markers=mk, kutular=[]))]
    return []


# ---------------------------------------------------------------- eski direnç, yeni destek bandı (19 Ara, SPY örneği)
def yatay_bant(A, geri=300):
    """Rol değişimi bandı: en az üç ayrı tepenin (aralarında ≥10 mum) 0,6 ATR içinde buluştuğu eski direnç; fiyat sonra bandın en az
    2 ATR üstünde kapandı, en az 4 ATR yükseldi ve son 5 mumda yukarıdan gelip banda değdi (dip bandın üst sınırının 0,3 ATR altına kadar indi), kapanış bandın
    alt sınırının üstünde. Çizim: tek yarı saydam bant (ilk tepeden bugüne) + eski tepelerde ve bugünkü temasta küçük daireler."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 120 or not at > 0: return []
    s = max(0, n - geri); ph = _piv(H, 5, True); ph = ph[(ph >= s) & (ph < n - 30)]
    son = range(n - SON, n); en = None
    for i in ph:
        g = [j for j in ph if abs(H[j] - H[i]) <= 0.6 * at]
        g2 = []
        for j in sorted(g):
            if not g2 or j - g2[-1] >= 10: g2.append(j)
        if len(g2) < 3: continue
        ust = float(max(H[j] for j in g2)); alt = float(min(H[j] for j in g2)) - 0.2 * at
        k0 = g2[-1]
        yuk = np.nonzero(C[k0:n - SON] > ust + 2 * at)[0]
        if not len(yuk): continue
        k1 = k0 + int(yuk[0])
        if np.any(C[k1:n - SON] < alt): continue                        # yukarı çıktıktan sonra bandın altında kapanmamış
        if H[k1:n - SON].max() < ust + 4 * at: continue                  # bandın belirgin üstüne çıkıp geri gelmiş olmalı
        t = [j for j in son if L[j] <= ust + 0.3 * at and C[j] >= alt]
        if not t or C[-1] < alt: continue
        if en is None or len(g2) > len(en[0]) or (len(g2) == len(en[0]) and ust > en[1]): en = (g2, ust, alt, t[-1])
    if en is None: return []
    g2, ust, alt, tj = en
    mk = [dict(i=int(j), position='aboveBar', shape='circle', color=CIZ, size=1.0, halka=True) for j in g2] + \
         [dict(i=int(tj), position='belowBar', shape='circle', color=YUK, size=1.4, halka=True)]
    return [dict(tur='bant', ad='Eski direnç yeni destek', yon=1, durum='temas', gun=int(tj), seviye=ust, bas=int(g2[0]),
                 cizim=dict(lines=[], markers=mk, kutular=[dict(i1=int(g2[0]), i2=n - 1, alt=alt, ust=ust, color=KUTU, text='')]))]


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
    kut = [dict(i1=int(ip), i2=int(son), alt=float(L[ip:son + 1].min()), ust=float(H[ip]), color=GRI, text='', uzat=False)]   # 30 Ara: Venu gibi bayrağın dar bandı gri kutu
    return [dict(tur='bayrak', ad='Boğa bayrağı', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(brk if brk is not None else n - 1),
                 seviye=float(fu(brk if brk is not None else n - 1)), bas=int(ib), cizim=dict(lines=lines, markers=mk, kutular=kut))]


# ---------------------------------------------------------------- fincan–kulp / çanak
def _fincan_yayi(L, at, x_l, x_r, kenar, H=None, son_x=None, en_dar=40):
    """TrendSpider tarzı fincan yayı (19 Ara, erdem: "İlk 3 ve DPZ kötü, sana attıklarımda böyle mi çizmiş").
    TrendSpider (APP, SOFI, MSFT, ANT, PLTR görüntüleri): TEK, SİMETRİK, düzgün U. Sol kenarda kenar seviyesinden başlar, iki kenarın tam ortasında
    en derin yerine iner, sağ kenarda yine kenar seviyesine çıkar; yay mumların altından geçer (kenarlara yakın kollar mumların içinden geçebilir).
    Sağ kenar: dipten sonra fiyatın kenara (derinliğin %10'u içinde) döndüğü ilk mum; dönmediyse fincan yok. En az `en_dar` mum genişlik (günlük 50).
    Çizim en geç son mumda / kırılım mumunda (son_x) biter: geleceğe uzanmaz (erdem: "son anda bir kırılım gibi bir şey var, olmasın").
    Dönen: (noktalar, sağ kenar x) ya da şekil fincan değilse (yay dibin çok altına inmek zorunda, V, çift dip) None."""
    n = len(L); x_l = max(0, int(x_l)); x_r = min(n - 1, int(x_r)); K = float(kenar)
    if x_r - x_l < 6: return None
    seg = np.arange(x_l, x_r + 1); Ls = L[seg].astype(float)
    xd = int(seg[int(np.argmin(Ls))]); lo = float(L[xd]); der = K - lo
    if not der > 0: return None
    Hh = H if H is not None else L
    don = [x for x in range(xd + 1, n) if Hh[x] >= K - 0.10 * der]
    if not don: return None                                      # sağ taraf kenara dönmedi: fincan henüz yok (yay boşlukta yarım kalmasın)
    x_rr = don[0]
    if x_rr - x_l < en_dar or not (0.1 <= (xd - x_l) / max(1, x_rr - x_l) <= 0.9): return None    # dip neredeyse kenarda: fincan değil
    xm = (x_l + x_rr) / 2.0; hw0 = (x_rr - x_l) / 2.0; us = 2
    son = min(int(son_x) if son_x is not None else n - 1, x_rr, n - 1)
    X = np.arange(x_l, son + 1); Lx = L[X].astype(float); tol = 0.05 * at
    # erdem: "Dümdüz çanak çiz, eğik olmasın" + "Değmesin, üstüne oturt" + Genel Müdür (TrendSpider farkı): TEK simetrik yay, sol kenar tepesinden
    # sağ kenara kadar (iki ucu kenar seviyesinde); fincanın alt kısmında hiçbir mumu kesmez, dibi en düşük mumların hemen altında.
    # 19 Ara (Genel Müdür, TrendSpider APP/SOFI/NVDA/MSFT ile göz göze): TEK parça, yumuşak, simetrik yay (parabol ailesi, köşe ya da düz taban yok).
    # Dibi en düşük mumun hemen altında (y0), alt %60'ı hiçbir mumu kesmez; kesmemek için yayın merkezi dibe doğru biraz kayabilir ve yay kenarların
    # biraz dışından başlayıp bitebilir (TrendSpider APP'de de sağ kol kenarın dışına uzanıyor). Kenarlara en yakın (merkez ortada, genişlik
    # kenardan kenara) uyan seçilir. Dar ve derin (sivri) şekil fincan sayılmaz: yay genişliği derinlik oranının 150 katı mumdan az olamaz.
    y0 = lo - max(0.02 * der, 0.2 * at); hK = K - y0
    if 2 * hw0 < 150 * der / K: return None                       # AGLT, AKAM, NRG gibi sivri U: fincan değil
    s0_ = max(0, x_l - int(hw0)); XX = np.arange(s0_, son + 1).astype(float); LL = L[s0_:son + 1].astype(float)
    en = None
    for us in (2.0, 2.5):
        for k_ in np.linspace(1.0, 1.6, 7):
            hw = hw0 * k_
            for dc in np.linspace(-0.3, 0.3, 13):
                c = xm + dc * hw0
                if c - hw > x_l + 0.1 * hw0 or c + hw < x_rr - 0.1 * hw0: continue     # yay iki kenara da ulaşmalı
                yv = y0 + hK * np.abs((XX - c) / hw) ** us; ic = (yv < y0 + 0.6 * hK) & (np.abs(XX - c) <= hw)
                if ic.any() and not bool(np.all(LL[ic] + tol >= yv[ic])): continue
                puan = abs(dc) + 0.5 * (k_ - 1.0) + (0.15 if us > 2 else 0.0)
                if en is None or puan < en[0]: en = (puan, c, hw, us)
    if en is None: return None                                    # tek yumuşak yay mumları kesmeden çizilemiyor: V, kutu ya da çanak değil
    _, c, hw, us = en
    s1 = max(0, x_l - (x_rr - x_l))
    if x_l - s1 > 5 and abs(float(np.min(L[s1:x_l])) - lo) <= 0.15 * der: return None     # solda aynı seviyede bir dip daha var: çift dibin yarısı (DPZ)
    dip = Lx <= lo + 0.5 * der                                    # V değil: fincan süresinin en az %30u alt yarıda (yuvarlak dip)
    if dip.sum() < max(10, 0.3 * len(X)): return None
    ia = np.nonzero(dip)[0]                                       # sol kenar yuvarlak: kenardan alt yarıya bir iki mumluk çöküş (FFIV) değil
    if ia[0] < 0.08 * (x_rr - x_l): return None
    if len(X) > 2:                                                # tek mumda derinliğin %45’inden fazla çöküş (FFIV, FTNT, IRTC): fincan değil
        Lf = L[X].astype(float)
        if float(np.max(Lf[:-1] - Lf[1:])) > 0.45 * der: return None
    alt = np.nonzero(Lx <= lo + 0.15 * der)[0]                    # çift dip (W) değil: iki ayrı dip arasında derinliğin %55'inden fazla yükseliş
    if len(alt) >= 2 and alt[-1] - alt[0] >= 0.2 * len(X):
        Hx = Hh[X].astype(float); i1 = alt[0]; i2 = alt[-1]
        if float(np.max(Hx[i1:i2 + 1])) >= lo + 0.45 * der: return None
    f = lambda x: y0 + hK * abs((x - c) / hw) ** us
    sc = min(n - 1, int(son_x) if son_x is not None else n - 1, int(np.floor(c + hw)))   # sağ kol kenar seviyesine (ya da kırılım/son muma) kadar
    xs = max(0, int(np.ceil(c - hw))); Xc = np.arange(xs, max(son, sc) + 1); son = max(son, sc)
    adim = max(1, len(Xc) // 60)
    pts = [(int(x), float(min(K, f(x)))) for x in Xc[::adim]]
    xc = int(round(c))
    if xs <= xc <= son and all(q[0] != xc for q in pts): pts = sorted(pts + [(xc, float(f(xc)))])
    if pts[-1][0] != int(son): pts.append((int(son), float(min(K, f(son)))))
    return pts, int(x_rr)


def _kulp_yayi(L, at, x0, x1, kenar, son_x):
    """Kulp: sağ kenardan sonraki küçük geri çekilme, TrendSpider'daki gibi küçük ayrı bir U (SOFI, ANT). Simetrik; merkez kulp dibinde,
    sağ kol en geç son mumda biter."""
    x0 = int(x0); x1 = min(int(x1), int(son_x))
    if x1 - x0 < 2: return []
    xd = x0 + int(np.argmin(L[x0:x1 + 1])); lo = float(L[xd]); K = float(kenar)
    if not K > lo: return []
    hw = max(2.0, float(xd - x0), float(x1 - xd)); y0 = lo - 0.15 * at    # küçük, yumuşak U (TrendSpider SOFI kulpu), dik çizgi değil
    f = lambda x: y0 + (K - y0) * ((x - xd) / hw) ** 2
    return [(int(x), float(min(K, f(x)))) for x in range(x0, x1 + 1)]


def _fincan_ciz(L, at, x_l, x_r, kenar, brk, kulp, n, kay=0, H=None, en_dar=40):
    son = (brk if brk is not None else n - 1)
    r = _fincan_yayi(L, at, x_l, x_r, kenar, H, son, en_dar)
    if r is None: return None
    yay, x_rr = r
    lo = min(y for _, y in yay)
    if x_rr < son - 1 and float(np.min(L[x_rr:son + 1])) < kenar - 0.35 * (kenar - lo): return None     # sağ kenardan sonraki düşüş fincan derinliğinin üçte birini aşıyor: kulp değil çift dip (DPZ, HD)
    lines = [dict(p1=(x1 + kay, y1), p2=(x2 + kay, y2), color=CIZ, width=2.2) for (x1, y1), (x2, y2) in zip(yay[:-1], yay[1:])]
    if kulp and x_rr < son:                                    # kulp ayrı küçük yay (gri, ince)
        ky = _kulp_yayi(L, at, x_rr, son, kenar, son)
        lines += [dict(p1=(x1 + kay, y1), p2=(x2 + kay, y2), color=CIZ, width=1.6) for (x1, y1), (x2, y2) in zip(ky[:-1], ky[1:])]
    uc = min(n - 1, son + 2)
    kut = [dict(i1=x_l + kay, i2=uc + kay, alt=float(kenar - 0.4 * at), ust=float(kenar + 0.1 * at), color=KUTU, text='')]   # kenar seviyesi ince bant
    mk = [dict(i=brk + kay, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return dict(lines=lines, markers=mk, kutular=kut)


def _kulp_iki(L, H, at, x0, x1, y_bas):
    """Kulp yayı (19 Ara, ChatGPT denetimi #3: tek ortak yarı genişlik kısa kolu ana yaydan ve son fiyattan koparıyordu; 360 yapay örnekte 155
    kopukluk, 185 uzak bitiş). İki yarı ayrı genişlikte: sol uç ana yayın bittiği noktada (x0, y_bas) başlar, dip kulpun en düşük mumunun hemen
    altında, sağ uç son mumun tepesinde (x1, H[x1]) biter. Her yarı y = dip + (uç − dip)·u², dipte yatay teğet."""
    x0 = int(x0); x1 = int(x1)
    if x1 - x0 < 2: return []
    xd = x0 + 1 + int(np.argmin(L[x0 + 1:x1 + 1])); y0 = float(L[xd]) - 0.15 * at
    ust_s = float(y_bas); ust_r = float(H[x1])
    def f(x):
        if x <= xd: hw, ust = max(1, xd - x0), ust_s
        else: hw, ust = max(1, x1 - xd), ust_r
        return y0 + (ust - y0) * (abs(x - xd) / hw) ** 2
    return [(x, float(f(x))) for x in range(x0, x1 + 1)]


_UYUM = [9.0, 9.0, 9.0]
_CIFT = [False]   # çift dip süzgeci: TrendSpider NVDA ve MSFT fincanlarını da eliyor (ikisinde de ortada tepe olan iki dip), kapalı
_YAY_ADIM = [0.0, 0.03, 0.06, 0.1, 0.15, 0.2, 0.25]     # dip en çok derinliğin %25'si kadar aşağı alınabilir; olmazsa fincan gösterilmez (erdem: "öylesine çizme, düzgün çiz")


def _ts_yay(L, at, a, r, lo, Ka, K, son, log=False, tam=True, Kr=None):
    """TrendSpider yayı (APP, NVDA, MSFT, SOFI): tek parça, köşesiz U. 19 Ara 3. biçim (erdem "bazıları yarım kalmış" + Genel Müdür "uçlar
    kenarda VE dip en düşük mumların hemen altında; parabol yapamıyor, kova da olmasın"):
    - Sol uç her zaman sol kenarda kenar seviyesinden (a, Ka) başlar. Sağ uç fiyat kenara döndüyse sağ kenarda (r) kenar seviyesinde, dönmediyse
      son mumda biter (geleceğe uzamaz).
    - Dip (yayın en alt noktası) en düşük mumun hemen altında; yatay yeri kenarlar arasının %30-70'i.
    - İki yarı ayrı: her yarı y = dip + (kenar − dip)·|u|^p, p 2 (parabol) ile 3,5 (tabanı yayvan U) arası; her yarıda mumları kesmeyen
      (yayın alt yarısında; en çok 2 mum ya da %8 fitil) en yuvarlak (en küçük p) seçilir. Üst kollar TrendSpider'daki gibi mumlardan geçebilir. Dipte iki yarının eğimi sıfır, birleşim köşesiz.
    - Hiçbir p ile kesmeden olmuyorsa dip adım adım aşağı alınır (en çok derinliğin %35'i); olmazsa kase değil (None).
    log=True: aylık grafikte oranlar logaritmik (SOFI). Dönen: (noktalar, yarı genişlik) ya da None."""
    tr = (lambda v: float(np.log(max(v, 1e-9)))) if log else float
    geri = (lambda v: float(np.exp(v))) if log else float
    Lt = np.log(np.maximum(L.astype(float), 1e-9)) if log else L.astype(float)
    lo_t, Ka_t = tr(lo), tr(Ka); der = Ka_t - lo_t
    Kr_t = tr(Kr) if Kr is not None else Ka_t        # sağ uç seviyesi (19 Ara INSM: sağ kol son fiyatta biter, kenara çıkmaz)
    if not der > 0 or r - a < 4: return None
    m = max(0.02 * der, (0.2 * at / max(lo, 1e-9)) if log else 0.2 * at); tol = (0.05 * at / max(lo, 1e-9)) if log else 0.05 * at
    xr = int(r) if tam else int(son)
    if xr - a < 4: return None
    w = xr - a; PS = (2.0, 2.25, 2.5, 2.75, 3.0)     # 3'ün üstü tabanı düzleştirip kovaya yaklaştırıyordu (ATEN/IDXX/MSFT)

    def yari(x0, x1, c, y0, sol):
        """Bu yarı için mumları kesmeyen en küçük üs (ya da None). sol: c'den sola, x0..c; değilse c..x1."""
        X = np.arange(x0, x1 + 1).astype(float); LX = Lt[x0:x1 + 1]; hw = (c - x0) if sol else (x1 - c)
        if hw < 1: return 2.0
        u = np.abs(X - c) / hw; ic = u < 0.97
        k = max(2, int(0.08 * ic.sum()))             # en çok %8 mumun fitili yayın altına sarkabilir
        for pp in PS:
            yv = y0 + ((Ka_t if sol else Kr_t) - y0) * u[ic] ** pp
            alt = yv < lo_t + 0.5 * der                     # yayın alt yarısı mumları kesmez; üst kollar kenara çıkarken mumların içinden geçebilir (TrendSpider MSFT/NVDA)
            if int(np.sum((yv > LX[ic] + tol) & alt)) <= k: return pp
        return None

    en = None
    for y0 in lo_t - m - der * np.array(_YAY_ADIM):
        for c in a + w * np.linspace(0.30, 0.70, 17):
            ci = int(round(c))
            pl_ = yari(a, ci, c, y0, True)
            if pl_ is None: continue
            pr_ = yari(ci, xr, c, y0, False)
            if pr_ is None: continue
            p = (pl_ + pr_ + abs(pl_ - pr_), abs(c - (a + xr) / 2.0))    # en yuvarlak, iki yarı birbirine yakın, dip ortaya yakın
            if en is None or p < en[0]: en = (p, c, pl_, pr_)
        if en is not None: break
    if en is None: return None
    _, c, pl_, pr_ = en
    def f(x):
        hw = (c - a) if x <= c else (xr - c); pp = pl_ if x <= c else pr_
        return geri(y0 + ((Ka_t if x <= c else Kr_t) - y0) * min(1.0, abs(x - c) / max(hw, 1e-9)) ** pp)
    xe = min(int(son), xr)
    Xa = np.arange(a, xe + 1); Fa = np.array([tr(f(x)) for x in Xa]); dib = Fa < lo_t + 0.5 * der
    _UYUM[0] = float(np.median((Lt[a:xe + 1][dib] - Fa[dib]) / der)) if dib.any() else 9.0   # alt yarıda mumların yaya ortanca uzaklığı (derinlik payı)
    _UYUM[1] = float((lo_t - y0) / der)
    _UYUM[2] = float(np.mean(Fa > Lt[a:xe + 1] + tol))                                       # yayın mumların içinden/üstünden geçtiği mum oranı (tüm yay)                                                        # yay dibinin en düşük mumun altındaki payı
    Xc = np.arange(a, xe + 1); adim = max(1, len(Xc) // 60)
    pts = [(int(x), f(x)) for x in Xc[::adim]]
    xc = int(round(c))
    if a <= xc <= xe and all(q[0] != xc for q in pts): pts = sorted(pts + [(xc, f(xc))])
    if pts[-1][0] != xe: pts.append((xe, f(xe)))
    return pts, (xr - a) / 2.0


def _benzerlik(yay, H, L, log=False):
    """Fiyat yayın biçimini ne kadar izliyor (19 Ara, Genel Müdür 223 denetimi + erdem "hâlâ biçimsiz çizilmiş grafikler var"). Dönen sözlük:
    ben   yayın en alt noktasından ikiye bölünür; her yarıda mumların orta fiyatı ((yüksek+düşük)/2) ile yay arasındaki korelasyon, küçüğü
          (1: fiyat yayla aynı biçimde iniyor ve çıkıyor; yatay bant / W'de düşük).
    sap   yumuşatılmış orta fiyatın yaydan sapmasının (ortanca fark çıkarılmış) %90'lık değeri, derinlik payı (yatay bant, dağınık sağ taraf).
    tepe  yayın alt %40'ında yumuşatılmış tepelerin yayın en çok ne kadar üstüne çıktığı, derinlik payı (W: ortada kenara yakın tepe).
    dip   en düşük mumun derinliğin %15'i içindeki mum sayısı (1-2: tek mumluk iğne dip).
    v     U uyum hatası / V uyum hatası (orta fiyat; >2: V biçimi).
    uc    yayın son noktasının o mumun tepesinden ne kadar yukarıda bittiği, derinlik payı (sağ kol fiyatın üstünde bitiyor).
    Yarıda 4'ten az mum ya da düz seri varsa o yarının korelasyonu 1 sayılır."""
    tr = (lambda v: np.log(np.maximum(np.asarray(v, float), 1e-9))) if log else (lambda v: np.asarray(v, float))
    xs = np.array([q[0] for q in yay], float); ys = tr([q[1] for q in yay])
    X = np.arange(int(xs[0]), int(xs[-1]) + 1)
    if len(X) < 8: return dict(v=0.0, ben=1.0, sap=0.0, tepe=0.0, dip=99, uc=0.0)
    Y = np.interp(X, xs, ys); Hx = tr(H[X]); Lx = tr(L[X]); M = (Hx + Lx) / 2.0; ib = int(np.argmin(Y))
    lo = float(np.min(Lx)); der = max(float(np.max(ys)) - lo, 1e-9)
    def k(a, b):
        if len(a) < 4 or not (np.std(a) > 0 and np.std(b) > 0): return 1.0
        return float(np.corrcoef(a, b)[0, 1])
    w = max(3, len(X) // 15)
    Ms = pd.Series(M).rolling(w, center=True, min_periods=1).mean().to_numpy()
    Hs = pd.Series(Hx).rolling(w, center=True, min_periods=1).mean().to_numpy()
    fark = Ms - Y; sap = float(np.percentile(np.abs(fark - np.median(fark)), 90)) / der
    orta = Y < lo + 0.4 * der
    tepe = float(np.max((Hs - Y)[orta])) / der if orta.any() else 0.0
    c = int(X[ib]); hl = max(c - X[0], 1); hr = max(X[-1] - c, 1); u = np.where(X <= c, (X - c) / hl, (X - c) / hr)
    def sse(f_):
        A_ = np.c_[np.ones(len(X)), f_]; b_ = np.linalg.lstsq(A_, M, rcond=None)[0]; return float(np.sum((M - A_ @ b_) ** 2))
    v = sse(u ** 2) / max(sse(np.abs(u)), 1e-12)               # V ölçüsü: orta fiyata U (u²) uyumu hatası / V (|u|) uyumu hatası; V'de büyük
    return dict(v=v, ben=min(k(M[:ib + 1], Y[:ib + 1]), k(M[ib:], Y[ib:])), sap=sap, tepe=tepe,
                dip=int(np.sum(Lx <= lo + 0.15 * der)), uc=float(Y[-1] - Hx[-1]) / der)


def ts_fincan(A, W=260, en_az=40, en_cok=0.65, log=False, oran=150.0, N=5, son_k=SON, fiyat=0.8, bos_en=0.1, ben_en=0.65, uc_en=0.1, sik=True):
    """TrendSpider kuralıyla fincan (19 Ara, erdem: "TrendSpider'a göre kural güncelle", "Attıklarıma bak"). Gönderdiği APP, NVDA, MSFT, SOFI
    fincanlarından çıkan kural:
    - Sol kenar bir tepe (a); dip ondan sonraki en düşük mum; derinlik %18-65 (NVDA %20 en sığı), genişlik günlükte ≥40 mum (aylık logaritmik grafikte %85'e kadar, SOFI 2021-2023).
    - Sağ taraf kenara TAM dönmek zorunda değil: derinliğin %75'ini geri alması yeter (NVDA: 237 zirve, sağ tepe 227). Sağ taraf kenarı aşabilir
      (MSFT, SOFI): sağ kenar, fiyatın kenar bölgesine ilk döndüğü mum.
    - Dipteki iniş çıkışlar serbest: iki dipli kase (MSFT nisan + haziran) tek yayın altındaysa fincandır. V (alt yarıda süre %25'ten az) ve tek
      mumda derinliğin %45'inden fazla çöküş fincan değil.
    - Kulp: sağ kenardan sonraki geri çekilme (derinliğin en çok %65'i; NVDA "refill", SOFI CEO alımı, MSFT yükselen üçgen kutusu).
    - Kenar (kırılım seviyesi) = sol tepe ile sağ taraftaki en yüksek seviyenin büyüğü (NVDA tüm zaman zirvesi, MSFT 512 kutusu).
    - Birden çok aday varsa önce sağ tarafı kenara tam dönen, sonra en geniş seçilir.
    - Yay: _ts_yay (tek parça parabol, dibe sarılır). Günlükte sivri (genişlik < derinlik oranı × `oran` mum) fincan sayılmaz.
    Son 5 mumda kapanış kenarı geçtiyse 'kırılım'; daha önce geçip gittiyse eski fincan, gösterilmez."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s0 = max(0, n - W); at = float(atr[-1])
    if n - s0 < max(30, 2 * en_az) or not at > 0: return []
    P = sorted(set([int(i) for i in _piv(H, N, True) if s0 <= i <= n - en_az] + [s0 + int(np.argmax(H[s0:s0 + N + 1]))]))
    P = [(a, float(H[a]), 1) for a in P]
    if n - 30 > s0 + 10:                                          # TrendSpider APP: kenar = son haftaların direnci (kutu), sol kenar dipten önce
        K2 = float(np.max(H[n - 30:n - SON])); b2 = s0 + int(np.argmin(L[s0:n - 30]))     # bu seviyenin son görüldüğü mum (tepe olmak zorunda değil)
        sol = np.nonzero(H[s0:b2] >= K2)[0]
        if len(sol): P.append((s0 + int(sol[-1]), K2, 0))
    en = None
    for a, Ka, tepe in P:
        ust = np.nonzero(H[a + 1:n] > Ka)[0]; e = a + 1 + int(ust[0]) if len(ust) else n
        if e - a < 6: continue
        b = a + int(np.argmin(L[a:e])); lo = float(L[b])
        der = Ka - lo; dk = (np.log(Ka / lo) if log else der / Ka) if lo > 0 else 9
        if not (0.18 <= (der / Ka) and dk <= (np.log(1 / (1 - en_cok)) if log else en_cok)): continue
        tam = np.nonzero(H[b + 1:n] >= Ka - 0.05 * der)[0]          # sağ kenar: fiyat kenara tam döndüyse orası (APP: dipten sonraki ani sıçrama
        don = tam if len(tam) else np.nonzero(H[b + 1:n] >= Ka - 0.25 * der)[0]   # kenar değil); dönmediyse derinliğin %75'ini geri aldığı ilk mum (NVDA)
        if not len(don): continue
        r = b + 1 + int(don[0])
        if r - a < en_az or not (0.15 <= (b - a) / (r - a) <= 0.85): continue
        if oran and (r - a) < oran * der / Ka: continue           # dar ve derin: sivri
        seg = L[a:r + 1].astype(float)
        if np.mean(seg <= lo + 0.5 * der) < 0.25 or np.mean(seg <= lo + 0.33 * der) < 0.15: continue   # V (SNPS gibi sivri dip)
        s1 = max(0, a - (r - a))
        if a - s1 > 5 and abs(float(np.min(L[s1:a])) - lo) <= 0.15 * der: continue   # solda aynı seviyede bir dip daha: çift dibin yarısı (DPZ)
        if float(np.max(seg[:-1] - seg[1:])) > 0.45 * der: continue    # tek mum çöküşü
        if _CIFT[0]:
            Hs = H[a:r + 1].astype(float); w_ = r - a; ib = b - a
            sol_d = seg[:max(1, ib - max(2, w_ // 10))]; sag_d = seg[min(len(seg) - 1, ib + max(2, w_ // 10)):]
            for dd in (sol_d, sag_d):                                  # dibin bir yanında aynı seviyede ikinci dip ve arada derinliğin yarısını aşan tepe: çift dip (CHWY, CMCSA)
                if len(dd) < 3: continue
                j2 = int(np.argmin(dd)); x2 = (j2 if dd is sol_d else ib + max(2, w_ // 10) + j2)
                if float(dd[j2]) <= lo + 0.15 * der:
                    i1, i2 = sorted((ib, x2))
                    if i2 - i1 > 3 and float(np.max(Hs[i1:i2 + 1])) > lo + 0.5 * der: x2 = None; break
            else: x2 = 0
            if x2 is None: continue
        z = (lambda v: float(np.log(max(v, 1e-9)))) if log else float   # aylık logaritmik grafikte oranlar log fiyatla (SOFI)
        if (z(C[-1]) - z(lo)) < fiyat * (z(Ka) - z(lo)): continue    # fiyat fincanın üst kısmında (günlük %20, NVDA %82, MSFT, APP kenarda; aylık SOFI %70)
        if n - 1 - r > max(10, 0.35 * (r - a)): continue          # sağ kenardan bu yana fincan süresinin %35'inden uzun (TrendSpider kulpları %23-26): eski fincan
        sag = H[r:max(r + 1, n - son_k)]
        K = max(Ka, float(np.max(sag)))
        if z(K) - z(Ka) > 0.25 * (z(Ka) - z(lo)): continue             # sağ taraf sol kenarın çok üstüne çıkmış: kenarlar eşit değil, fincan değil (ALKS, BRZE, SAIL)
        if (z(C[-1]) - z(lo)) < 0.6 * (z(K) - z(lo)): continue      # kenara göre de fincanın üst kısmında (RRC gibi kenarı aşıp geri düşen değil)
        if r < n - SON and z(K) - z(float(np.min(L[r:n]))) > 0.65 * (z(K) - z(lo)): continue    # kulp derinliğin %65'inden derin: fincan bozulmuş (NVDA kulpu %62)
        if r < n - son_k - 1 and float(np.max(C[r:n - son_k])) > K + 0.1 * at: continue  # kenar çoktan geçilmiş: eski fincan
        brk = None
        for j in range(max(r, n - son_k), n):                      # kırılım penceresi: günlük 5 mum; aylıkta 12 ay (TrendSpider XLE 12 yıllık fincan)
            if C[j] > K + 0.1 * at and C[j - 1] <= K + 0.1 * at: brk = j; break
        if brk is None and C[-1] > K + 0.1 * at: continue
        son = brk if brk is not None else n - 1
        kulp = False                                              # kulp: sağ kenardan (r) sonra en az 4 mum, derinliğin %10'undan fazla geri çekilme, en düşük mum
        if son - r >= 4:                                          # son mum değil ve fiyat kulp düşüşünün en az yarısını geri almış (gerçek küçük U; ChatGPT #3)
            xk = r + 1 + int(np.argmin(L[r + 1:son + 1])); dk_ = float(H[r]) - float(L[xk])
            kulp = float(L[xk]) < K - 0.1 * (K - lo) and dk_ > 0 and (not sik or (xk < son and float(np.max(H[xk:son + 1])) - float(L[xk]) >= 0.5 * dk_))
            # haftalık/aylıkta (sik=False) geri dönüş şartı yok: TrendSpider SOFI aylık kulpu hâlâ düşüşte çizilmiş
        tam_ = bool(len(tam)) or kulp                             # kulp varsa ana yay sağ kenarda (r) biter, kulp aynı aralığı ikinci kez çizmez
        Kr0 = min(K, float(H[r])) if kulp else None               # ve sağ uç fiyatın ulaştığı tepede (ulaşılmamış kenara yapay dönüş yok)
        y = _ts_yay(L, at, a, r, lo, K, K, son, log, tam=tam_, Kr=Kr0)   # yayın iki ucu kırılım bandında (K; SOFI sol uç bandın altında kalıyordu)
        if y is None: continue
        yay, _ = y; uy = _UYUM[0]; bos = _UYUM[1]; kes = _UYUM[2]
        if uy > 0.4 or bos > bos_en: continue
        bz = _benzerlik(yay, H, L, log)
        if sik and bz['uc'] > uc_en:                              # sağ kol fiyatın üstünde bitiyor (INSM, ATEN, RMD): sağ yarı son mumun tepesinde biter
            xe_ = min(son, r if tam_ else son)
            y2 = _ts_yay(L, at, a, r, lo, K, K, son, log, tam=tam_, Kr=min(K, float(H[xe_])))
            if y2 is not None: y, yay, bz = y2, y2[0], _benzerlik(y2[0], H, L, log); uy, bos = _UYUM[0], _UYUM[1]
        if sik and bz['dip'] < 3:                                 # dip tek mumluk iğne (WWD): yay mum gövdelerinin oturduğu dibe; iğnenin fitili yayın altında kalır
            G = np.minimum(A['O'], C).astype(float); lob = float(np.min(G[a:r + 1]))
            if lob > lo and z(K) - z(lob) >= 0.15 * (z(K) - z(lo)):
                y2 = _ts_yay(L, at, a, r, lob, K, K, son, log, tam=tam_, Kr=(min(K, float(H[min(son, r if tam_ else son)])) if bz['uc'] > uc_en else Kr0))
                if y2 is not None:
                    b2 = _benzerlik(y2[0], H, G, log)
                    if b2['dip'] >= 3: y, yay, bz = y2, y2[0], dict(_benzerlik(y2[0], H, L, log), dip=b2['dip']); uy, bos = _UYUM[0], _UYUM[1]
        ben = bz['ben']           # sik: aşağıdaki dört süzgeç yalnız günlükte (haftalık/aylıkta mum az, AVGO/INTC/SHOP/PLTR düşüyordu)
        if ben < ben_en: continue                                 # fiyat yayın biçimini izlemiyor: yatay bant / W (MPWR 0,33), yatay seyirden ani V (CSCO 0,50),
                                                                  # sivri iniş + dalgalı çıkış (ANET 0,45). TrendSpider APP 0,70-0,78, NVDA 0,69, SOFI ≥0,82, CCL 0,67
        if sik and bz['sap'] > 0.4: continue                              # fiyat yaydan dağınık sapıyor: yatay bant (CELH, BAH, CPNG 0,40-0,44; iyiler ≤0,38, TrendSpider ≤0,29)
        if sik and bz['tepe'] > 0.62 and bz['sap'] > 0.3: continue        # fincanın ortasında kenara yaklaşan tepe + sapma: W / dalgalı bant (TLN, CPNG)
        if sik and bz['v'] > 2.0: continue                                # V: fiyat iki düz kolla iniyor-çıkıyor, U değil (yapay V örneklerinde ≥2,1; gerçek 27 fincanda ≤1,73,
                                                                  # TrendSpider APP 0,99-1,01, NVDA 1,02; ChatGPT #3 negatif kontrolü)
        if sik and bz['dip'] < 3: continue                                # dip tek mumluk iğne (WWD); TrendSpider APP 7, NVDA 15
        if sik and bz['uc'] > uc_en: continue                             # sağ kol son mumun tepesinin üstünde bitiyor (INSM 0,16, ATEN, RMD; TrendSpider APP 0,05)
        geri_al = min(1.0, (z(float(np.max(H[r:n]))) - z(lo)) / (z(Ka) - z(lo)))
        puan = (round(geri_al, 1), r - a)                         # önce kenara tam dönen (MSFT: ekim 553 yerine 513-519 kenarı), sonra en geniş (APP temmuz rafı)
        if en is None or puan > en[0]: en = (puan, a, r, K, brk, kulp, yay, son, uy, bos, kes, ben)
    if en is None: return []
    _, a, r, K, brk, kulp, yay, son, uy, bos, kes, ben = en
    lines = [dict(p1=p1, p2=p2, color=CIZ, width=2.2) for p1, p2 in zip(yay[:-1], yay[1:])]
    if kulp:
        ky = _kulp_iki(L, H, at, yay[-1][0], son, yay[-1][1])
        lines += [dict(p1=p1, p2=p2, color=CIZ, width=1.6) for p1, p2 in zip(ky[:-1], ky[1:])]
    kut = [dict(i1=int(a), i2=int(min(n - 1, son + 2)), alt=float(K - 0.4 * at), ust=float(K + 0.1 * at), color=KUTU, text='')]
    mk = [dict(i=int(brk), position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return [dict(tur='fincan', ad='Fincan–kulp' if kulp else 'Fincan (yuvarlak dip)', yon=1, durum='kırılım' if brk is not None else 'oluşuyor',
                 gun=int(son), seviye=float(K), bas=int(a), uyum=round(uy, 3), bosluk=round(bos, 3), kesme=round(kes, 3), benzerlik=round(ben, 2), cizim=dict(lines=lines, markers=mk, kutular=kut))]


def fincan_olusuyor(A, W=260, en_az=40, der_en=0.12, der_cok=0.50, log=False, sik=True, gen_en=65, cokus=0.6):
    """Kırılmamış fincan (30 Ara, erdem @Venu_7_ grafikleri: "kırılımda önce gösteriyor"; BB, FFIV, SHOP, NTAP, P). ts_fincan sağ tarafın
    derinliğin %75'ini geri almasını bekliyor; Venu fincanı daha erken, fiyat sağ kolu tırmanırken çiziyor. Kural:
    - Sol kenar a: sonrasında fiyatın (H) bir daha üstüne çıkmadığı tepe; kenar K = H[a]. Dip b: a'dan sonraki en düşük mum.
    - Derinlik %12-50 (günlük), sol yarı ≥ en_az/2 mum, dip sol kenardan bu yana sürenin %30-75'inde (sağ kol başlamış, V değil).
    - Fiyat derinliğin en az %50'sini geri almış, kapanış hâlâ kenarın altında (kırılmadı). Sol kenardan önce yükseliş var (kenar, önceki
      60 mumun dibinin en az %20 üstü).
    - Yay simetrik U: dip en düşük mumun hemen altında, sağ yarı sol yarıyla aynı genişlikte; yay son mumda biter (geleceğe uzamaz),
      kırılım seviyesi kesik yatay çizgi. Alt yarıda mumları kesmeyen en yuvarlak üs; olmuyorsa fincan değil. Biçim süzgeçleri ts_fincan'ınki
      (_benzerlik: ben ≥0,6, v ≤2, sap ≤0,4).
    Genişlik: dibe kadar olan mum sayısı / derinlik oranı günlükte ≥80, haftalıkta ≥55 (daha darı sivri V görünüyordu). Aylıkta kullanılmıyor
    (aylık grafik test düzeneğinde çizilemedi, görmeden açılmadı). Yalnız çizim; AL-SAT'a girmez. durum hep 'oluşuyor'."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s0 = max(0, n - W); at = float(atr[-1])
    if n - s0 < en_az + 10 or not at > 0: return []
    tr = (lambda v: np.log(np.maximum(np.asarray(v, float), 1e-9))) if log else (lambda v: np.asarray(v, float))
    geri = (lambda v: float(np.exp(v))) if log else float
    Ht, Lt = tr(H), tr(L)
    en = None
    for a in [int(i) for i in _piv(H, 5, True) if s0 <= i < n - en_az]:
        K = float(H[a])
        if float(np.max(C[a + 1:n])) > K * 1.01 or float(np.max(H[a + 1:n])) > K * 1.04: continue   # kenar geçilmedi (SHOP: fitil kenarı aştı, kapanış altında)
        b = a + int(np.argmin(L[a:n])); lo = float(L[b])
        if not lo > 0: continue
        der = K - lo; Kt, lot = float(tr(K)), float(tr(lo)); dt = Kt - lot
        if not (der_en <= der / K <= der_cok): continue
        w = n - 1 - a
        if w < en_az or w > 0.6 * W or b - a < en_az // 2 or not (0.30 <= (b - a) / w <= 0.75): continue   # çok uzun (DG, GXO, ULTA): yay yükselen trende dönüşüyor
        seg = L[a:n].astype(float)
        if np.mean(seg <= lo + 0.5 * der) < 0.25 or np.mean(seg <= lo + 0.33 * der) < 0.15: continue   # V (KEYS, VKTX, META: sivri dip)
        if float(tr(C[-1])) - lot < 0.5 * dt: continue
        if n - 1 - b < 0.5 * (b - a): continue                          # sağ kol henüz kısa (KEYS): dipten bu yana sol yarının en az yarısı kadar mum
        g0 = max(0, a - 60)
        if a - g0 < 10 or K < 1.2 * float(np.min(L[g0:a])): continue
        s1 = max(0, a - w)
        if float(np.max(H[s1:a])) > K * 1.02: continue                  # kenar önceki yükselişin tepesi olmalı (AFRM, RMBS: düşüş içindeki ara tepe)
        if float(np.max(np.abs(np.diff(L[a:n].astype(float))))) > cokus * der: continue    # tek mum çöküşü (FFIV ekim boşluğu %49: 0,6 ile çizilir)
        s2 = max(0, a - (b - a))
        if a - s2 > 3:                                                  # W: kenarın solunda aynı seviyede dip VE ondan önce kenar seviyesinde tepe
            d1 = s2 + int(np.argmin(L[s2:a]))                           # (DPZ, CMCSA; negatif kontrol W). Dipten yükselişle gelen kenar (BB, SHOP) W değil.
            s3 = max(0, d1 - 2 * (b - a))
            if abs(float(L[d1]) - lo) <= 0.15 * der and d1 > s3 and float(np.max(H[s3:d1])) >= K - 0.15 * der: continue
        # Venu yayı: tepesi direnç seviyesinde, kolları mumların DIŞINDAN geçen tek yumuşak U. Sol kol kenar tepesinin solunda direnci keser,
        # sağ kol çoğunlukla son mumdan sonra (gelecekte) direnç seviyesine ulaşır. Her yarı için mumları kesmeyen EN DAR genişlik seçilir.
        m_ = max(0.02 * dt, float(tr(lo + 0.2 * at)) - lot); y0 = lot - m_; ust = lot + 0.85 * dt; tol = 0.02 * dt
        XX = np.arange(a, n).astype(float); LXX = Lt[a:n]
        def yarim(c, sol, pp):
            """Bu yarıda mumları (kenar tepesinden sonra) kesmeyen en dar yarı genişlik ya da None."""
            m = (XX <= c) if sol else (XX >= c)
            Xs, Ls = XX[m], LXX[m]
            if not len(Xs): return None
            d_ = np.abs(Xs - c)
            en_k = max(2.0, float(d_.max()) * (1.0 if not sol else 1.0))
            for hw_ in np.linspace(en_k * 0.6, en_k * 3.0, 49):
                Y_ = y0 + (Kt - y0) * np.minimum(d_ / hw_, 1.0) ** pp
                bolge = Y_ < ust
                if int(np.sum((Y_ > Ls + tol) & bolge)) <= 1: return float(hw_)
            return None
        ok = None
        for dc in np.linspace(-0.15, 0.15, 7):
            c = b + dc * (n - 1 - a)
            if not (a < c < n - 1): continue
            for pp in (2.0, 2.5, 3.0, 3.5):
                hl = yarim(c, True, pp); hr = yarim(c, False, pp)
                if hl is None or hr is None: continue
                hl = max(hl, c - a)                                         # sol kol kenar tepesinde ya da solunda direnci keser
                hr = max(hr, 0.5 * hl); hl = max(hl, hr / 1.6)              # tek U: iki yarı benzer genişlikte
                Yn = y0 + (Kt - y0) * min(1.0, (n - 1 - c) / hr) ** pp
                p_ = hl + hr + 0.5 * abs(hr - hl) + (float(Lt[-1]) - Yn) / dt * (n - 1 - a)   # dar, simetrik, sağ kol son muma yakın
                if ok is None or p_ < ok[0]: ok = (p_, pp, c, hl, hr)
        if ok is None: continue
        _, pp, c, hl, hr = ok
        fy = lambda x: geri(y0 + (Kt - y0) * min(1.0, abs(x - c) / (hl if x <= c else hr)) ** pp)
        xl = int(np.floor(c - hl)); xr = int(np.ceil(c + hr))
        if float(tr(fy(n - 1))) < float(Lt[-1]) - 0.40 * dt: continue    # sağ kol fiyatın çok altında (INSM boşluklu sıçrama, WING)
        if xr - (n - 1) > 1.0 * (n - 1 - a): continue                      # yay geleceğe çok uzuyor
        adim = max(1, (xr - xl) // 70)
        xs = sorted(set(list(range(max(0, xl), n, adim)) + [max(0, xl), int(round(c)), n - 1]))
        yay = [(x, fy(x)) for x in xs if x <= n - 1]
        if xl < 0: yay[0] = (0, fy(0))
        pc = min(pp, 2.5)                                                 # şekil sınaması 2,5 üslü yayla (düz tabanlı 3-3,5 yayda yükselen sağ kol "orta tepe" sayılırdı)
        fc = lambda x: geri(y0 + (Kt - y0) * min(1.0, abs(x - c) / (hl if x <= c else hr)) ** pc)
        bz = _benzerlik([(x, fc(x)) for x, _ in yay if x >= a], H, L, log)
        if bz['ben'] < 0.6 or bz['v'] > 1.6 or (sik and bz['sap'] > 0.4) or bz['dip'] < 3: continue
        if (b - a) / (der / K) < gen_en or bz['tepe'] > 0.8: continue    # dar ve derin = sivri (VKTX, MTSI; haftalık GD, HEI, TLN, WWD); ortada kenara yakın tepe: W (PG)
        # Şekil sınaması yukarıdaki dar yayla yapıldı; ÇİZİM Venu gibi geniş: sol kol kenar tepesinin solunda (P 1,8, NTAP 1,4, SHOP 1,2 kat),
        # sağ kol son mumdan sonra direnci keser. Genişleyen yay yalnız aşağı/dışarı açılır, mumları kesmez.
        # Sağ taraf kenar seviyesine zaten ulaşıp geri çekildiyse (kulp oluşuyor) sağ kol o tepede biter, ileri uzamaz.
        rp = b + int(np.argmax(H[b:n])); kulp = float(H[rp]) >= K - 0.12 * der and rp <= n - 4 and float(np.min(L[rp:n])) < float(H[rp]) - 0.15 * der
        if kulp and float(C[-1]) < float(H[rp]) - 0.35 * der: continue   # kenardan sonra sert düşüş: tas değil (MSFT, FANG haftalık)
        # ÇİZİM Venu gibi: TEK, SİMETRİK, pürüzsüz yay (iki yarı aynı genişlik, dip iki ucun ortasında). Sol uç kenar tepesinde ya da solunda,
        # sağ uç son mumdan sonra (kulpta sağ tepede). Yay mumların altından geçer; bunun için çok genişlemesi gerekiyorsa çizilmez.
        sag = rp if kulp else n - 1
        mk = XX <= sag
        enx = None
        for pd in (2.0, 2.3, 2.6, 3.0):
            for cc in np.linspace(a + 0.25 * (sag - a), a + 0.75 * (sag - a), 21):
                h0 = max(cc - a, (sag - cc) * (1.0 if kulp else 1.15))
                for h in h0 * np.linspace(1.0, 2.0, 41):
                    Yd = y0 + (Kt - y0) * np.minimum(np.abs(XX - cc) / h, 1.0) ** pd
                    if int(np.sum((Yd > LXX + tol) & (Yd < ust) & mk)) <= 1: break
                else: continue
                if cc + h - (n - 1) > 0.8 * (n - 1 - a): continue          # yay geleceğe çok uzuyor
                Ys = Yd[mk]; alt = Ys < lot + 0.5 * dt
                if not alt.any(): continue
                bos = float(np.median((LXX[mk][alt] - Ys[alt]) / dt))       # tabanda mumlar ile yay arası boşluk (derinlik payı)
                p_ = h / (sag - a) + 2.0 * bos
                if enx is None or p_ < enx[0]: enx = (p_, cc, h, pd, bos)
        if enx is None: continue
        _, c, hh, pp, bos = enx
        if bos > 0.30: continue                                           # yay mumlardan uzak: tas gibi durmuyor (PG, WWD haftalık)
        hl = hr = hh
        fy = lambda x: geri(y0 + (Kt - y0) * min(1.0, abs(x - c) / hh) ** pp)
        xl = int(np.floor(c - hl)); xr = int(np.ceil(c + hr))
        adim = max(1, (xr - xl) // 70)
        xs = sorted(set(list(range(max(0, xl), n, adim)) + [max(0, xl), int(round(c)), n - 1]))
        yay = [(x, fy(x)) for x in xs if x <= n - 1]
        if xl < 0: yay[0] = (0, fy(0))
        ileri = [(x, fy(x)) for x in range(n, xr, adim)] + [(xr, K)] if xr > n - 1 else []
        if xr <= n - 1: yay = [q for q in yay if q[0] <= xr] + [(xr, K)]
        a_ = max(0, xl)
        puan = w
        if en is None or puan > en[0]: en = (puan, a_, K, yay, sorted(set(ileri)), xr)
    if en is None: return []
    _, a, K, yay, ileri, xr = en
    gecmis = yay[:]; gelecek = ([yay[-1]] + ileri) if ileri else []
    YAY, DIR = '#4B5563', '#22AB94'                                   # Venu: ince koyu yay, ince yeşil direnç (tür rengiyle boyanmaz: sabit)
    lines = [dict(p1=p1, p2=p2, color=YAY, width=1.6, sabit=True) for p1, p2 in zip(gecmis[:-1], gecmis[1:])]
    lines += [dict(p1=p1, p2=p2, color=YAY, width=1.6, dashed=True, sabit=True) for p1, p2 in zip(gelecek[:-1], gelecek[1:])]   # son mumdan sonrası: kesik
    uc = max(int(xr), n - 1) + max(3, (n - 1 - a) // 12)
    lines.append(dict(p1=(int(a), K), p2=(uc, K), color=DIR, width=1.2, sabit=True))   # direnç: tek ince yeşil çizgi, yayın sağından biraz öteye
    dolgu = dict(pts=[(int(x), float(y)) for x, y in (gecmis + gelecek[1:])], ust=float(K))   # yay ile direnç arası açık renk dolgu (Venu); app.js tsCiz çizer
    return [dict(tur='fincan', ad='Fincan (yuvarlak dip)', yon=1, durum='oluşuyor', gun=int(n - 1), seviye=float(K), bas=int(a),
                 cizim=dict(lines=lines, markers=[], kutular=[], dolgu=dolgu))]


def dar_bant(A, en_az=6, en_cok=25, yuk=0.20, yakin=0.90):
    """Zirveye yakın dar bant (30 Ara, erdem @Venu_7_ LSCC, SAIL, LFTO, IBM: "en güçlü hisseler dar bantlarda konsolide oluyor"). Yükselişten
    sonra son en_az-en_cok mumun yüksek-düşük aralığı ≤ 2 ATR ve ≤ %10; bant tepesi 1 yıllık zirvenin %90'ı içinde; bandın öncesindeki 60 mumun
    dibinden en az %20 yukarıda. Çizim: gri kutu; bant içinde tepeler düşüyorsa kısa düşen çizgi (bayrak üst çizgisi). Kapanış bandın tepesini
    son 5 mumda 0,1 ATR geçtiyse 'kırılım', fiyat bantta ise 'oluşuyor'. Yalnız çizim; AL-SAT'a girmez."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 120 or not at > 0: return []
    for m in range(0, SON):                                          # m: bant bittikten sonraki mum sayısı (0 = bant sürüyor)
        e = n - 1 - m; en = None
        for k in range(en_az, en_cok + 1):
            s = e - k + 1
            if s < 70: break
            hi, lo = float(np.max(H[s:e + 1])), float(np.min(L[s:e + 1])); ats = float(atr[s])
            if hi - lo > 2.0 * ats or (hi - lo) / hi > 0.10: break
            en = (s, hi, lo)
        if en is None: continue
        s, hi, lo = en
        if hi < yakin * float(np.max(H[max(0, n - 250):n])): continue
        if hi < (1 + yuk) * float(np.min(L[s - 60:s])): continue
        brk = None
        if m > 0:
            for j in range(e + 1, n):
                if C[j] > hi + 0.1 * at: brk = j; break
            if brk is None: continue                                 # bant bittiyse kırılım şart (aşağı çıkış çizilmez)
        elif not (lo <= C[-1] <= hi + 0.1 * at): continue
        kut = [dict(i1=int(s), i2=int(e), alt=lo, ust=hi, color=GRI, text='', uzat=False)]
        lines = []
        ip = s + int(np.argmax(H[s:e + 1]))
        if e - ip >= 3:
            mu = max((H[j] - H[ip]) / (j - ip) for j in range(ip + 1, e + 1))
            if mu < 0: lines.append(dict(p1=(int(ip), float(H[ip])), p2=(int(e), float(H[ip] + mu * (e - ip))), color=YUK, width=1.8))
        mk = [dict(i=int(brk), position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
        return [dict(tur='dar', ad='Dar bant (zirveye yakın)', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(brk if brk is not None else n - 1),
                     seviye=hi, bas=int(s), cizim=dict(lines=lines, markers=mk, kutular=kut))]
    return []


def u_fincan(A, W=260, en_az=25):
    """TrendSpider tarzı fincan bulucu (19 Ara; APP, SOFI, MSFT, NVDA örnekleri, canak.bul bunları kaçırıyordu): sol kenar, sonrasında fiyatın
    (son 5 mum hariç) bir daha üstüne çıkmadığı bir tepe; dip ondan sonraki en düşük mum (derinlik %10-60, en az `en_az` mum); fiyat derinliğin
    en az %60'ını geri almış. Yay ve süzgeç _fincan_yayi'de (simetrik düzgün U; yamuk, V ve çift dip elenir). Sağ kenara ulaşıp geri çekildiyse
    kulp ayrı küçük yayla çizilir. Son 5 mumda kapanış kenarı geçtiyse 'kırılım'. En eski (en geniş) geçerli fincan seçilir."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s0 = max(0, n - W); at = float(atr[-1])
    if n - s0 < 60 or not at > 0: return []
    P = [(int(i), float(H[i])) for i in _piv(H, 5, True) if s0 <= i <= n - en_az]
    if n - 30 > s0 + 10:                                          # TrendSpider MSFT: kenar = son haftaların direnci (kutu); sol kenar dipten önce bu seviyenin son görüldüğü mum
        K2 = float(np.max(H[n - 30:n - SON])); b2 = s0 + int(np.argmin(L[s0:n - 30]))
        sol = np.nonzero(H[s0:b2] >= K2)[0]
        if len(sol): P.append((s0 + int(sol[-1]), K2))
    for a, K in P:
        if a + 1 < n - SON and float(np.max(H[a + 1:n - SON])) > K * 1.02 and K != P[-1][1]: continue     # kenar sonradan aşılmış: kenar değil
        b = a + int(np.argmin(L[a:n])); lo = float(L[b]); der = K - lo
        if not (0.10 <= der / K <= 0.60) or b - a < 8 or n - 1 - b < 5: continue
        if C[-1] < lo + 0.5 * der: continue
        brk = None
        for j in range(max(b + 1, n - SON), n):
            if C[j] > K + 0.1 * at and C[j - 1] <= K + 0.1 * at: brk = j; break
        if brk is None and C[-1] > K + 0.1 * at: continue
        don = [x for x in range(b + 1, n) if H[x] >= K - 0.10 * der]
        kulp = bool(don) and don[0] < (brk if brk is not None else n - 1) - 2 and float(np.min(L[don[0]:n])) < K - 0.15 * der
        cz = _fincan_ciz(L, at, a, n - 1, K, brk, kulp, n, H=H, en_dar=40 if en_az >= 25 else 16 if en_az >= 12 else 10)
        if cz is None: continue
        return [dict(tur='fincan', ad='Fincan–kulp' if kulp else 'Fincan (yuvarlak dip)', yon=1, durum='kırılım' if brk is not None else 'oluşuyor',
                     gun=int(brk if brk is not None else n - 1), seviye=K, bas=int(a), cizim=cz)]
    return []


def yuvarlak_dip(A, W=260):
    """Fincan / yuvarlak dip (canak.bul'un kaçırdığı geniş fincanlar için, APP örneği): sağdaki direnç = dipten sonraki en yüksek tepe;
    sol kenar = dipten önce bu seviyeye son ulaşılan mum. Derinlik %12-60, dip ortada (%20-80), kapanışların ≥%30'u fincanın alt yarısında (V değil)."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s = max(0, n - W); at = float(atr[-1])
    if n - s < 60 or not at > 0: return []
    b = s + int(np.argmin(L[s:n - 8]))
    if n - 1 - b < 10: return []
    R = float(H[b:n - SON].max()) if b < n - SON else 0      # 19 Ara: son 5 mum hariç (kırılım mumu kenarı yükseltmesin)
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
    cz = _fincan_ciz(L, at, x_l, x_r, R, brk, None, n, H=H)
    if cz is None: return []
    return [dict(tur='fincan', ad='Fincan (yuvarlak dip)', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(x_r), seviye=R, bas=int(x_l), cizim=cz)]


def zirve_fincani(A, W=240):
    """Tepeden fincan (aylık/haftalık; GLD/XLE "monthly" örnekleri): sol kenar pencerenin en yüksek tepesi (en az 24 mum önce), dip ondan sonraki
    en düşük mum, kenar = sol tepe ile sağ taraftaki en yüksek tepenin büyüğü (son 5 mum hariç). Derinlik %15-70, dip ortada (%15-85),
    sağ taraf kenarın en az %85'ine dönmüş. Son 5 mumda kapanış kenarı geçtiyse 'kırılım', fiyat kenara derinliğin %20'si kadar yakınsa 'oluşuyor'."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); s = max(0, n - W); at = float(atr[-1])
    if n - s < 40 or not at > 0: return []
    a = s + int(np.argmax(H[s:n - 24]))
    b = a + int(np.argmin(L[a:n - SON]))
    if b - a < 6 or n - 1 - b < 6: return []
    if H[b:n - SON].max() > 1.05 * H[a]: return []                      # kenar çoktan aşılmış (eski kırılım)
    R = float(max(H[a], H[b:n - SON].max()))
    der = (R - L[b]) / R
    if not (0.15 <= der <= 0.7) or H[b:n].max() < R - 0.15 * (R - L[b]): return []
    if not (0.15 <= (b - a) / (n - 1 - a) <= 0.85): return []
    brk = None
    for j in range(n - SON, n):
        if C[j] > R + 0.1 * at and C[j - 1] <= R + 0.1 * at: brk = j
    if brk is None and not (R - 0.2 * (R - L[b]) <= C[-1] <= R + 0.1 * at): return []
    x_r = brk if brk is not None else n - 1
    cz = _fincan_ciz(L, at, a, x_r, R, brk, None, n, H=H, en_dar=16 if W >= 250 else 10)
    if cz is None: return []
    return [dict(tur='fincan', ad='Fincan (yuvarlak dip)', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(x_r), seviye=R, bas=int(a), cizim=cz)]


def fincan(df, A=None):
    import canak
    A = A if A is not None else diziler(df)
    try:                                                        # 19 Ara: önce TrendSpider kuralı (erdem "TrendSpider'a göre kural güncelle")
        return ts_fincan(A) or fincan_olusuyor(A)               # 30 Ara: kırılmamış fincan (Venu); 19 Ara (erdem "öylesine çizme, düzgün çiz"): günlükte yalnız TrendSpider kuralı;
    except Exception: return []                                 # eski canak/u_fincan/yuvarlak_dip yedekleri farklı yay çiziyordu (aşağıdaki kod kullanılmıyor)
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
        cz = _fincan_ciz(Lg, at, x_l, x_r, kenar, brk, kulp or bool(ku), n, kay, H=A['H'][kay:])
        if cz is None: continue                               # düzgün U değil (yamuk, V, çift dip): fincan sayılmaz
        out.append(dict(tur='fincan', ad=p['name'], yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int((brk if brk is not None else n - 1) + kay),
                        seviye=kenar, bas=int(p['start']) + kay, cizim=cz))
    if not out:
        try: out = u_fincan(A) or yuvarlak_dip(A)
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
            for i, y, w in ((s1, y1, 0.3 * (hd - s1)), (hd, yh, 0.3 * min(hd - s1, s2 - hd)), (s2, y2, 0.3 * (s2 - hd))):   # yaylar TrendSpider'daki gibi geniş (19 Ara)
                w = max(2.0, w); h = max(at * 1.2, 0.35 * (min(yn1, yn2) - y))
                yay = _yay(i, w, y - 0.25 * at, h)
                lines += [dict(p1=(x1 + kay, a1), p2=(x2 + kay, a2), color=CIZ, width=2.0) for (x1, a1), (x2, a2) in zip(yay[:-1], yay[1:]) if x2 > x1]
            (a, ya), (b, yb) = p['neck']; m = (yb - ya) / max(1, b - a); uc = min(n - 1, (brk if brk is not None else n - 1) + 3)
            lines.append(dict(p1=(a + kay, ya), p2=(uc + kay, ya + m * (uc - a)), color=CIZ, width=1.2, dashed=True))
            mk = [dict(i=brk + kay, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
            out.append(dict(tur='tobo', ad='Ters omuz–baş–omuz', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int((brk if brk is not None else n - 1) + kay),
                            seviye=float(p['bp']), bas=int(s1 + kay), cizim=dict(lines=lines, markers=mk, kutular=[])))
            return out
    return out or tobo2(A)


def tobo2(A):
    """Ters OBO, TrendSpider tarzı (19 Ara, MU örneği; patterns2.detect bulamadığında): son 60-140 mumda en düşük dip baş, iki yanındaki
    bölgenin en düşük dipleri omuzlar. Omuzlar başın en az 1,5 ATR üstünde, omuzlar arası en az 20 mum, birbirine yakın (fark, baş derinliğinin %40'ı + 1 ATR içinde),
    her omuz kendi tarafındaki boyun tepesinin en az 1 ATR altında; sağ ve sol kol süreleri birbirinin 0,4-2,5 katı.
    Boyun: iki tepeyi birleştiren çizgi. Kırılım: son 5 mumda kapanışın boyun çizgisini 0,1 ATR aşması; yoksa fiyat sağ omuz ile boyun
    arasındaysa 'oluşuyor'. Çizim: üç küçük yay (omuzlar ve baş) + kesik boyun çizgisi."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 80 or not at > 0: return []
    for W in (60, 90, 120, 140):
        s = n - W; hd = s + int(np.argmin(L[s:n - 8]))
        if hd - s < 8: continue
        a1 = max(s, hd - 45); s1 = a1 + int(np.argmin(L[a1:hd - 4])); s2 = hd + 5 + int(np.argmin(L[hd + 5:n - 2]))
        if s1 <= s + 1 or s2 >= n - 3: continue
        if not (L[s1] == L[max(0, s1 - 3):s1 + 4].min() and L[s2] == L[s2 - 3:min(n, s2 + 4)].min()): continue
        y1, yh, y2 = float(L[s1]), float(L[hd]), float(L[s2])
        if min(y1, y2) < yh + 1.5 * at or s2 - s1 < 20: continue           # baş belirgin, formasyon en az 20 mum
        if abs(y1 - y2) > 0.4 * (min(y1, y2) - yh) + at: continue
        if not 0.4 <= (s2 - hd) / max(1, hd - s1) <= 2.5: continue
        n1 = s1 + 1 + int(np.argmax(H[s1 + 1:hd])); n2 = hd + 1 + int(np.argmax(H[hd + 1:s2]))
        if H[n1] < y1 + at or H[n2] < y2 + at: continue
        m = (H[n2] - H[n1]) / max(1, n2 - n1); fn = lambda x: float(H[n1]) + m * (x - n1)
        if np.any(C[s2:n - SON] > np.array([fn(j) for j in range(s2, n - SON)]) + 0.1 * at): continue      # eski kırılım
        brk = None
        for j in range(max(s2 + 1, n - SON), n):
            if C[j] > fn(j) + 0.1 * at and C[j - 1] <= fn(j - 1) + 0.1 * at: brk = j
        if brk is None and not (y2 <= C[-1] <= fn(n - 1) + 0.1 * at): continue
        lines = []
        for i, y, w in ((s1, y1, 0.3 * (hd - s1)), (hd, yh, 0.3 * min(hd - s1, s2 - hd)), (s2, y2, 0.3 * (s2 - hd))):   # yaylar TrendSpider'daki gibi geniş (19 Ara)
            w = max(2.0, w); h = max(at * 1.2, 0.35 * (min(H[n1], H[n2]) - y))
            yay = _yay(i, w, y - 0.25 * at, h)
            lines += [dict(p1=(x1, a1_), p2=(x2, a2_), color=CIZ, width=2.0) for (x1, a1_), (x2, a2_) in zip(yay[:-1], yay[1:]) if x2 > x1]
        uc = min(n - 1, (brk if brk is not None else n - 1) + 3)
        lines.append(dict(p1=(n1, float(H[n1])), p2=(uc, fn(uc)), color=CIZ, width=1.2, dashed=True))
        mk = [dict(i=brk, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
        return [dict(tur='tobo', ad='Ters omuz–baş–omuz', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(brk if brk is not None else n - 1),
                     seviye=fn(brk if brk is not None else n - 1), bas=int(s1), cizim=dict(lines=lines, markers=mk, kutular=[]))]
    return []


# ---------------------------------------------------------------- ikili / üçlü dip ve tepe, flama (25 Ara, erdem: el kitabı "eksik olanları ekle")
def _cift(A, tepe, N=5, en_az=10, en_cok=120, geri=250, onu=60):
    """İkili/üçlü dip (tepe=True: ikili/üçlü tepe), Elearnmarkets el kitabı 4.2-4.3: fiyat aynı destek (direnç) seviyesini iki ya da üç kez
    sınar ve geçemez; giriş boyun çizgisinin kırılması. Tanım (bizim sayılarımız, kitap sayı vermiyor):
    - Dipler: ardışık N-mumluk pivot dipler; hepsi ortalamalarına max(0,75 ATR, %3) yakın; aralarında en az `en_az`, en çok `en_cok` mum.
    - Aradaki tepeler diplerin en az max(2 ATR, %6) üstünde; dipler arasında seviyenin altına sarkan mum yok.
    - Kitap: "sürmüş bir trendden sonra" -> ilk dipten önceki `onu` mumda fiyat boyunun en az formasyon yüksekliği kadar üstündeydi.
    - Boyun: aradaki tepelerin en yükseği (yatay). Kırılım: son 5 mumda kapanış boyun + 0,1 ATR üstüne çıktı; yoksa fiyat dip ile boyun
      arasında ve boyuna yaklaşmışsa (yüksekliğin üst çeyreği) 'oluşuyor'. Kapanış seviyenin altına indiyse (tepede üstüne çıktıysa) formasyon bozulmuştur, çizilmez.
    Önce üçlü, sonra ikili denenir. Sınanmamış: yalnız çizim, AL-SAT kuralına bağlı değil."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 4 * N + en_az or not at > 0: return []
    sg = -1.0 if tepe else 1.0
    lo, hi, cl = (-H, -L, -C) if tepe else (L, H, C)
    s0 = max(0, n - geri); P = [int(i) for i in _piv(lo, N, False) if s0 <= i <= n - 1 - 2]
    for k in (3, 2):
        if len(P) < k: continue
        D = P[-k:]
        if any(not (en_az <= b - a <= en_cok) for a, b in zip(D[:-1], D[1:])): continue
        y = float(np.mean(lo[D])); tol = max(0.75 * at, 0.03 * abs(y))
        if any(abs(float(lo[d]) - y) > tol for d in D): continue
        if float(np.min(lo[D[0]:n])) < y - tol: continue                       # seviyenin altına sarkma: destek kırılmış
        T = [a + int(np.argmax(hi[a:b + 1])) for a, b in zip(D[:-1], D[1:])]
        K = float(max(hi[t] for t in T)); yuk = max(2 * at, 0.06 * abs(y))
        if any(float(hi[t]) - y < yuk for t in T): continue
        b0 = max(0, D[0] - onu)
        if D[0] - b0 < 5 or float(np.max(hi[b0:D[0]])) < K + (K - y): continue   # önce trend yoktu: ilk dipten önce fiyat en az formasyon yüksekliği kadar yukarıdaydı
        p0 = b0 + int(np.argmax(hi[b0:D[0]]))
        if np.any(cl[D[-1]:max(D[-1], n - SON)] > K + 0.1 * at): continue       # boyun çoktan kırılmış: eski formasyon
        brk = None
        for j in range(max(D[-1] + 1, n - SON), n):
            if cl[j] > K + 0.1 * at and cl[j - 1] <= K + 0.1 * at: brk = j; break
        if brk is None and not (K - 0.25 * (K - y) <= cl[-1] <= K + 0.1 * at): continue   # oluşuyor: yalnız fiyat boyuna yaklaştıysa (yüksekliğin üst çeyreği)
        if brk is None and n - 1 - D[-1] > en_cok: continue
        son = brk if brk is not None else n - 1
        nok = [z for d, t in zip(D, T + [None]) for z in ([(d, lo[d])] + ([(t, hi[t])] if t is not None else []))] + [(son, cl[son])]
        lines = [dict(p1=(int(a), sg * float(ya)), p2=(int(b), sg * float(yb)), color=CIZ, width=1.8) for (a, ya), (b, yb) in zip(nok[:-1], nok[1:])]
        uc = min(n - 1, son + 3)
        lines.append(dict(p1=(int(D[0]), sg * K), p2=(int(uc), sg * K), color=CIZ, width=1.2, dashed=True))
        mk = [dict(i=int(brk), position='belowBar' if tepe else 'aboveBar', shape='circle', color=ASA if tepe else YUK, size=1.6, halka=True)] if brk is not None else []
        ad = ('Üçlü' if k == 3 else 'İkili') + (' tepe' if tepe else ' dip')
        return [dict(tur='cift', ad=ad, yon=-1 if tepe else 1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(son), seviye=sg * K, bas=int(p0),
                     cizim=dict(lines=lines, markers=mk, kutular=[]))]
    return []


def cift(A, N=5, en_az=10, en_cok=120, geri=250, onu=60):
    """İkili/üçlü dip; yoksa ikili/üçlü tepe (ikisi birden çıkarsa dip)."""
    for tepe in (False, True):
        try: R = _cift(A, tepe, N, en_az, en_cok, geri, onu)
        except Exception: R = []
        if R: return R
    return []


def flama(A):
    """Boğa flaması (el kitabı 4.5): bayraktaki gibi sert yükselen direk (≤25 mumda en az %15), ardından 4-20 mumluk, birbirine yaklaşan iki
    çizgi (üstü alçalan, altı yükselen) arasında küçük üçgen. Üst çizgi direğin tepesinden çıkar ve flama mumlarının tepelerinin üstünde kalır;
    alt çizgi ilk dipten çıkar, diplerin altında kalır. Geri çekilme direğin yarısını aşmaz; flama sonunda genişlik başlangıcın en çok %60'ı.
    Kırılım: son 5 mumda kapanış üst çizgiyi 0,1 ATR aştı. Kitap: 1-4 hafta ideal, en çok 12 hafta (günlükte 20 mumla sınırlı)."""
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
    if m < 4 or m > 20 or not mu < -0.02 * at: return []
    if brk is not None and brk < n - SON: return []
    q = ip + 1 + int(np.argmin(L[ip + 1:ip + 1 + max(1, m // 2)]))            # alt çizginin çapası: flamanın ilk yarısındaki en düşük dip
    if son - q < 3: return []
    ml = min((L[j] - L[q]) / (j - q) for j in range(q + 1, son + 1))
    if not ml > 0.02 * at: return []
    fu = lambda x: H[ip] + mu * (x - ip); fl = lambda x: L[q] + ml * (x - q)
    if (H[ip] - L[ip + 1:son + 1].min()) / direk > 0.5: return []
    gb, gs = fu(q) - fl(q), fu(son) - fl(son)
    if not (0 < gs <= 0.6 * gb): return []
    if brk is None and not (fl(son) - 0.1 * at <= C[-1] <= fu(son) + 0.1 * at): return []
    uc = min(n - 1, (brk if brk is not None else n - 1) + 2)
    lines = [dict(p1=(ip, float(H[ip])), p2=(uc, float(fu(uc))), color=CIZ, width=1.8), dict(p1=(q, float(L[q])), p2=(uc, float(fl(uc))), color=CIZ, width=1.8)]
    mk = [dict(i=brk, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return [dict(tur='bayrak', ad='Boğa flaması', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(brk if brk is not None else n - 1),
                 seviye=float(fu(brk if brk is not None else n - 1)), bas=int(ib), cizim=dict(lines=lines, markers=mk, kutular=[]))]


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
            return (m > M[k - 20] > M[k - 50] and L[k] <= m * 1.01 and C[k] >= m * 0.97 and ust.mean() >= 0.8     # 19 Ara: kapanış %3'e kadar altında
                    and np.nanmax(C[k - 30:k] / M[k - 30:k]) >= 1.08)                                                   # (TrendSpider MU/SNDK 50 g sarkmaları)
        son = [k for k in range(n - SON, n) if temas(k)]
        gecmis = [j for j in range(max(60, n - geri), n) if temas(j)]
        sec = []
        for j in gecmis:                                   # aynı temas bölgesinde tek daire
            if not sec or j - sec[-1] > 10: sec.append(j)
        destek = not son and '200' in ad and len(sec) >= 3 and C[-1] >= M[-1] and M[-1] > M[-21]   # TrendSpider AVGO/GOOG 200 g: güncel temas yok, geçmişte ≥3 temas,
        if not son and not destek: continue                                              # fiyat yükselen ortalamanın üstünde → 'destek'
        k = son[-1] if son else n - 1
        mk = [dict(i=j, position='belowBar', shape='circle', color=YUK if (son and j == sec[-1]) else CIZ, size=1.4, halka=True) for j in sec]
        lines = [dict(p1=(j, float(M[j])), p2=(j + 1, float(M[j + 1])), color=KUTU, width=1.6) for j in range(max(0, n - geri), n - 1) if np.isfinite(M[j]) and np.isfinite(M[j + 1])]
        out.append(dict(tur='ortalama', ad=ad + ' teması', yon=1, durum='temas' if son else 'destek', gun=int(k), seviye=float(M[k]), bas=int(max(0, n - geri)),
                        cizim=dict(lines=lines, markers=mk, kutular=[]), ma=ad))
    d = [r for r in out if r['durum'] == 'destek']
    if len(d) > 1:                                            # birden çok ortalama destek: en çok temas edilen kalır (ortalama_h gibi)
        en = max(d, key=lambda r: len(r['cizim']['markers'])); out = [r for r in out if r['durum'] != 'destek' or r is en]
    if any(r['durum'] == 'temas' for r in out): out = [r for r in out if r['durum'] == 'temas']
    return out


# ---------------------------------------------------------------- RSI uyumsuzluğu (19 Ara, GOOG / ASML örnekleri)
def _piv_ss(x, sol, sag, tepe):
    """x[i], [i-sol, i+sag] aralığının en küçüğü (tepe: en büyüğü) ise pivot; i+sag mumunda görülür (sağda daha az mumla erken pivot)."""
    n = len(x); w = sol + sag + 1
    if n < w: return np.zeros(0, int)
    v = np.lib.stride_tricks.sliding_window_view(x, w)
    m = v.max(1) if tepe else v.min(1)
    return np.nonzero(x[sol:n - sag] == m)[0] + sol


def _uyumsuzluk(A, R, geri, esik, ad, pane, sag_poz=2):
    """Pozitif uyumsuzluk: son ~70 mumda fiyatın iki ya da üç dibi (2 mumluk pivot, aralarında ≥4 mum) giderek alçalırken RSI(14) o diplerde
    her seferinde en az 4 puan yükseliyor; ilk dipte RSI ≤ 35, son dip pencerenin en düşüğü ve son 12 mum içinde, fiyat o dibin üstünde.
    Negatif uyumsuzluk tersi (tepeler yükselir, RSI düşer, ilk tepede RSI ≥ 65, son tepe pencerenin en yükseği). Çizim: fiyat diplerini (tepelerini) birleştiren kesik çizgi; Detaylı grafikte RSI panelinde
    RSI diplerini (tepelerini) birleştiren kesik çizgi (pane='rsi'). Durum 'oluşuyor': yön önerisi değil, bilgi."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < geri + 20 or not at > 0: return []
    out = []
    for yon in (1, -1):
        sg = sag_poz if yon > 0 else 2                     # 21 Ara (erdem, TrendSpider ORCL haftalık): RSI pozitif uyumsuzluğu dipten 1 mum sonra görülür (2 sol / 1 sağ pivot)
        P = _piv_ss(L, 2, sg, False) if yon > 0 else _piv(H, 2, True); P = P[(P >= n - geri) & (P <= n - 1 - sg)]
        sec = []
        for i in P[::-1]:                                  # en yeniden geriye: fiyat dipleri alçalan, RSI yükselen zincir
            if not np.isfinite(R[i]): break
            if not sec: sec.append(i); continue
            j = sec[-1]
            if j - i < 4: continue
            fy = (L[i] > L[j]) if yon > 0 else (H[i] < H[j])
            ry = (R[i] < R[j] - esik) if yon > 0 else (R[i] > R[j] + esik)
            if fy and ry: sec.append(i)
            if len(sec) == 3: break
        if len(sec) < 2: continue
        sec = sec[::-1]; ilk, son = sec[0], sec[-1]
        if son < n - 12: continue
        if yon > 0 and ((pane == 'rsi' and R[ilk] > 35) or (pane == 'macd' and R[ilk] >= 0) or C[-1] < L[son] or L[son] > L[n - geri:].min()): continue      # son dip pencerenin en düşüğü
        if yon < 0 and ((pane == 'rsi' and R[ilk] < 65) or (pane == 'macd' and R[ilk] <= 0) or C[-1] > H[son] or H[son] < H[n - geri:].max()): continue
        Y = L if yon > 0 else H
        lines = [dict(p1=(int(a), float(Y[a])), p2=(int(b), float(Y[b])), color=YUK if yon > 0 else ASA, width=1.6, dashed=True) for a, b in zip(sec[:-1], sec[1:])]
        lines += [dict(p1=(int(a), float(R[a])), p2=(int(b), float(R[b])), color=YUK if yon > 0 else ASA, width=1.6, dashed=True, pane=pane) for a, b in zip(sec[:-1], sec[1:])]
        out.append(dict(tur=pane, ad=ad + (' pozitif uyumsuzluğu' if yon > 0 else ' negatif uyumsuzluğu'), yon=yon, durum='oluşuyor', gun=int(son),
                        seviye=float(Y[son]), bas=int(ilk), cizim=dict(lines=lines, markers=[], kutular=[])))
    return out


def rsi_uyumsuzluk(A, geri=70):
    return _uyumsuzluk(A, A['RSI'], geri, 4, 'RSI', 'rsi', sag_poz=1)   # Motor ABD sınama 36 "taze" tanımı: olay kalitesi canlıyla aynı (günlük 20g +1,16 t 4,5; haftalık +2,34 t 2,4)


def macd_uyumsuzluk(A, geri=70):
    """MACD uyumsuzluğu (19 Ara, AVGO/AAPL örnekleri): RSI'daki kuralla aynı; MACD çizgisi diplerde yükselir (tepelerde düşer), adım ≥ 0,25 ATR,
    ilk dipte MACD sıfırın altında (ilk tepede üstünde). Çizgi Detaylı grafikte MACD panelinde (pane='macd')."""
    at = float(A['ATR'][-1])
    if not at > 0: return []
    return _uyumsuzluk(A, A['MACD'], geri, 0.25 * at, 'MACD', 'macd')


# ---------------------------------------------------------------- sabitlenmiş VWAP (19 Ara, MU örneği)
def _avwap(A, geri):
    """Son ~130 / 90 / 60 mumun (sırayla denenir) en yüksek tepesinden (en az 15 mum önce) sabitlenmiş VWAP: tepeden bugüne tipik fiyat × hacim / hacim.
    Düşüşten sonra fiyat bu çizgiye alttan geldiğinde direnç olarak izlenir (TrendSpider: "October highs aVWAP").
    Kırılım: son 5 mumda kapanışın çizgiyi 0,1 ATR aşması (önceki kapanış altında). Temas: kapanış çizginin 0,5 ATR altına kadar yaklaştı.
    Tepe en az 30 mum önce, tepeden sonra en az 5 ATR düşüş ve kapanışların ≥%80'i çizginin altında (yoksa çizgi fiyatla iç içe). Çizim: tepeden bugüne mavi eğri + kırılımda daire."""
    H, L, C, V, atr = A['H'], A['L'], A['C'], A['V'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 60 or not at > 0 or not np.nansum(V[-geri:]) > 0: return []
    s = max(0, n - geri); a = s + int(np.argmax(H[s:n - 15]))
    tp = (H[a:] + L[a:] + C[a:]) / 3.0; v = np.where(np.isfinite(V[a:]), V[a:], 0.0)
    cv = np.cumsum(v)
    if not cv[-1] > 0: return []
    vw = np.cumsum(tp * v) / np.where(cv > 0, cv, np.nan)
    f = lambda j: float(vw[j - a])
    if H[a] - L[a:].min() < 5 * at or n - 1 - a < 30: return []
    ara = np.arange(a + 5, n - SON)
    if len(ara) < 15 or np.mean(C[ara] < vw[ara - a]) < 0.8: return []      # tepeden sonra fiyat çoğunlukla çizginin altında kalmış (düşüş)
    brk = None
    for j in range(max(a + 2, n - SON), n):
        if C[j] > f(j) + 0.1 * at and C[j - 1] <= f(j - 1) + 0.1 * at: brk = j
    if brk is not None and C[-1] < f(n - 1) - 0.1 * at: brk = None                # kırılımdan sonra yeniden altına döndü: temas sayılır
    if brk is None and not (f(n - 1) - 0.5 * at <= C[-1] <= f(n - 1) + 0.1 * at): return []
    if brk is None and np.any(C[n - SON:] > np.array([f(j) for j in range(n - SON, n)]) + 0.1 * at): return []
    adim = max(1, (n - a) // 80); xs = list(range(a, n, adim)) + ([n - 1] if (n - 1 - a) % adim else [])
    lines = [dict(p1=(x1, f(x1)), p2=(x2, f(x2)), color=KUTU, width=1.8) for x1, x2 in zip(xs[:-1], xs[1:]) if np.isfinite(f(x1)) and np.isfinite(f(x2))]
    mk = [dict(i=brk, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return [dict(tur='avwap', ad='Tepeden sabitlenmiş VWAP', yon=1, durum='kırılım' if brk is not None else 'temas', gun=int(brk if brk is not None else n - 1),
                 seviye=f(brk if brk is not None else n - 1), bas=int(a), cizim=dict(lines=lines, markers=mk, kutular=[]))]


def avwap(A):
    for g in (130, 90, 60):
        try: R = _avwap(A, g)
        except Exception: R = []
        if R: return R
    return []


# ---------------------------------------------------------------- Bollinger, sıkışma, yıl zirvesi, boşluk VWAP (19 Ara, TrendSpider Instagram gönderileri)
def _bb(C, k=20, m=2.0):
    c = pd.Series(C); o = c.rolling(k).mean(); sd = c.rolling(k).std(ddof=0)
    return o.to_numpy(), (o + m * sd).to_numpy(), (o - m * sd).to_numpy()


def _bant_cizgi(x0, n, Y, renk, adim=2):
    xs = list(range(x0, n, adim)) + ([n - 1] if (n - 1 - x0) % adim else [])
    return [dict(p1=(a, float(Y[a])), p2=(b, float(Y[b])), color=renk, width=1.2, dashed=True) for a, b in zip(xs[:-1], xs[1:]) if np.isfinite(Y[a]) and np.isfinite(Y[b])]


def bollinger_alt(A, geri=120):
    """Bollinger alt bandı teması (MU "support at the bottom of the BBs"): yükselen 200 g ortalamanın üstünde, son 5 mumda dip alt banda (20, 2σ)
    değdi ve kapanış bandın içinde kaldı. Çizim: son ~120 mumda üst/alt bant (kesik) + bantta tepki verilen yerlerde daireler (aralarında ≥10 mum)."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C)
    if n < 220: return []
    M = A['MA'].get('200 g ortalama')
    if M is None or not (np.isfinite(M[-1]) and np.isfinite(M[-21]) and M[-1] > M[-21] and C[-1] > M[-1]): return []
    o, u, a = _bb(C)
    t = lambda j: np.isfinite(a[j]) and L[j] <= a[j] and C[j] > a[j]
    son = [j for j in range(n - SON, n) if t(j)]
    if not son: return []
    x0 = max(20, n - geri); T = []
    for j in range(x0, n):
        if t(j) and (not T or j - T[-1] >= 10): T.append(j)
    if T[-1] != son[-1] and son[-1] - T[-1] < 10: T[-1] = son[-1]
    mk = [dict(i=j, position='belowBar', shape='circle', color=YUK if j == T[-1] else CIZ, size=1.3, halka=True) for j in T]
    lines = _bant_cizgi(x0, n, u, KUTU) + _bant_cizgi(x0, n, a, KUTU)
    return [dict(tur='bb', ad='Bollinger alt bandı teması', yon=1, durum='temas', gun=int(son[-1]), seviye=float(a[son[-1]]), bas=int(x0),
                 cizim=dict(lines=lines, markers=mk, kutular=[]))]


def sikisma(A, geri=60):
    """Sıkışma (NBIS "Squeezing"): Bollinger bantları (20, 2σ) Keltner kanalının (20, 1,5 ATR) içine girdi: en az 6 mumdur sürüyor ve bugün de
    sürüyorsa 'oluşuyor'; son 5 mumda bittiyse ve kapanış üst bandın üstündeyse 'kırılım'. Çizim: sıkışma dönemini kapsayan kutu + bantlar."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C)
    if n < 80: return []
    o, u, a = _bb(C)
    kc = pd.Series(C).ewm(span=20, adjust=False).mean().to_numpy()
    sq = np.isfinite(u) & (u < kc + 1.5 * atr) & (a > kc - 1.5 * atr)
    j = n - 1; brk = None
    if not sq[j]:
        for k in range(n - 1, n - SON - 1, -1):
            if sq[k - 1] and not sq[k] and C[k] > u[k] and C[-1] > o[-1]: brk = k; break
        if brk is None: return []
        j = brk - 1
    b = j
    while b > 0 and sq[b - 1]: b -= 1
    if j - b + 1 < 6: return []
    x0 = max(20, b - 20)
    ust = float(H[b:j + 1].max()); alt = float(L[b:j + 1].min())
    mk = [dict(i=brk, position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return [dict(tur='sikisma', ad='Sıkışma (Bollinger Keltner içinde)', yon=1 if brk is not None else 0, durum='kırılım' if brk is not None else 'oluşuyor',
                 gun=int(brk if brk is not None else n - 1), seviye=ust, bas=int(b),
                 cizim=dict(lines=_bant_cizgi(x0, n, u, CIZ) + _bant_cizgi(x0, n, a, CIZ), markers=mk,
                            kutular=[dict(i1=int(b), i2=int(j), alt=alt, ust=ust, color=KUTU, text='')]))]


def yil_zirvesi(A, geri=250):
    """52 haftalık zirve (PLTR "breaking out to its highest price of 2026", AAPL "pressing the ceiling"): önceki ~250 mumun en yüksek tepesi
    (en az 20 mum önce). Son 5 mumda kapanış bunun 0,1 ATR üstüne çıktıysa 'kırılım'; fiyat tavanın 0,5 ATR altına kadar geldiyse ve bu
    seviyeye en az iki kez (aralarında ≥10 mum) değildiyse 'temas' (tavana dayanma). Çizim: tavan seviyesinde ince bant + tepelerde daireler."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 120 or not at > 0: return []
    s = max(0, n - geri - SON); a = s + int(np.argmax(H[s:n - SON]))
    if a > n - 20: return []
    R = float(H[a]); brk = None
    for j in range(n - SON, n):
        if C[j] > R + 0.1 * at and C[j - 1] <= R + 0.1 * at: brk = j
    if brk is not None and C[-1] < R - 0.3 * at: brk = None
    T = [a]
    for j in range(a + 10, n - SON):
        if H[j] >= R - 0.5 * at and j - T[-1] >= 10: T.append(j)
    if brk is None:
        if not (R - 0.5 * at <= max(H[n - SON:]) and C[-1] <= R + 0.1 * at and len(T) >= 2): return []
    mk = [dict(i=int(j), position='aboveBar', shape='circle', color=CIZ, size=1.0, halka=True) for j in T]
    if brk is not None: mk.append(dict(i=int(brk), position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True))
    return [dict(tur='zirve', ad='52 hafta zirvesi', yon=1, durum='kırılım' if brk is not None else 'temas', gun=int(brk if brk is not None else n - 1),
                 seviye=R, bas=int(a), cizim=dict(lines=[], markers=mk, kutular=[dict(i1=int(a), i2=n - 1, alt=R - 0.4 * at, ust=R + 0.1 * at, color=KUTU, text='')]))]


def avwap_bosluk(A, geri=150):
    """Boşluktan sabitlenmiş VWAP (bilanço boşluğu / halka arz VWAP'ının yerine): son ~150 mumdaki en büyük yukarı boşluk günü (açılış önceki tepenin
    ≥1,5 ATR üstünde, hacim 20 günlük ortalamanın ≥2 katı, en az 15 mum önce). O günden bugüne VWAP; fiyat üstünde kalmış ve son 5 mumda
    çizgiye 0,5 ATR yaklaştı ya da değdiyse 'temas' (destek). Çizim: mavi eğri + temas dairesi."""
    H, L, C, O, V, atr = A['H'], A['L'], A['C'], A['O'], A['V'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 60 or not at > 0 or not np.nansum(V[-geri:]) > 0: return []
    en = None
    for j in range(max(21, n - geri), n - 15):
        o20 = np.nanmean(V[j - 20:j])
        g = O[j] - H[j - 1]
        if o20 > 0 and V[j] >= 2 * o20 and g >= 1.5 * atr[j - 1] and (en is None or g / atr[j - 1] > en[1]): en = (j, g / atr[j - 1])
    if en is None: return []
    a = en[0]; tp = (H[a:] + L[a:] + C[a:]) / 3.0; v = np.where(np.isfinite(V[a:]), V[a:], 0.0); cv = np.cumsum(v)
    if not cv[-1] > 0: return []
    vw = np.cumsum(tp * v) / np.where(cv > 0, cv, np.nan); f = lambda j: float(vw[j - a])
    if np.mean(C[a:n] >= vw) < 0.8: return []
    t = [j for j in range(n - SON, n) if L[j] <= f(j) + 0.5 * at and C[j] >= f(j) - 0.1 * at]
    if not t or C[-1] < f(n - 1) - 0.1 * at: return []
    adim = max(1, (n - a) // 80); xs = list(range(a, n, adim)) + ([n - 1] if (n - 1 - a) % adim else [])
    lines = [dict(p1=(x1, f(x1)), p2=(x2, f(x2)), color=KUTU, width=1.8) for x1, x2 in zip(xs[:-1], xs[1:])]
    mk = [dict(i=int(a), position='belowBar', shape='circle', color=CIZ, size=1.2, halka=True), dict(i=int(t[-1]), position='belowBar', shape='circle', color=YUK, size=1.4, halka=True)]
    return [dict(tur='avwap', ad='Boşluktan sabitlenmiş VWAP', yon=1, durum='temas', gun=int(t[-1]), seviye=f(t[-1]), bas=int(a), cizim=dict(lines=lines, markers=mk, kutular=[]))]


def evre_h(A):
    """Weinstein evreleri (PLTR "Back to Stage 2"; haftalık, 30 hafta ortalama). Ortalamanın 10 haftalık eğimi ±%2 içinde ise yatay:
    yatay + önceden düşüş = Evre 1 (taban), yükselen + fiyat üstünde = Evre 2 (yükseliş), yatay + önceden yükseliş = Evre 3 (tepe),
    düşen + fiyat altında = Evre 4 (düşüş). Son mumdaki evre geçerli (yeni geçiş dahil); son 5 haftada Evre 2'ye geçildiyse 'kırılım', yoksa 'sürüyor'.
    Çizim: 30 hafta ortalaması evre rengiyle (2 yeşil, 3 turuncu, 4 kırmızı, 1 gri) ve evre başlangıçlarında küçük etiket."""
    C, M = A['C'], A['S30']; n = len(C)
    if n < 60 or not np.isfinite(M[-11]): return []
    E = np.zeros(n, int); onc = 0
    for k in range(40, n):
        if not (np.isfinite(M[k]) and np.isfinite(M[k - 10])): continue
        e = M[k] / M[k - 10] - 1
        if e > 0.02 and C[k] > M[k]: E[k] = 2; onc = 2
        elif e < -0.02 and C[k] < M[k]: E[k] = 4; onc = 4
        elif abs(e) <= 0.02: E[k] = 1 if onc == 4 else 3 if onc == 2 else 0
        else: E[k] = E[k - 1]
    for k in range(41, n):                                  # 2 haftadan kısa evreler bir öncekine katılır (titreşim olmasın)
        if E[k] != E[k - 1] and k + 2 < n and not (E[k + 1] == E[k] and E[k + 2] == E[k]): E[k] = E[k - 1]
    ev = int(E[-1])
    if ev == 0: return []
    b = n - 1
    while b > 0 and E[b - 1] == ev: b -= 1
    if n - b < 1: return []                                 # 19 Ara: yeni geçiş de gösterilir (TrendSpider PLTR "Back to Stage 2", CAT Evre 4, TSLA)
    RENK = {1: CIZ, 2: YUK, 3: '#F59E0B', 4: ASA}
    x0 = max(0, n - 260); lines = []
    for k in range(max(x0, 41), n - 1):
        if np.isfinite(M[k]) and np.isfinite(M[k + 1]) and E[k] in RENK:
            lines.append(dict(p1=(k, float(M[k])), p2=(k + 1, float(M[k + 1])), color=RENK[E[k]], width=2.2))
    ya = float(M[b]) - max(1.5 * float(A['ATR'][-1]), 0.06 * float(M[b]))   # 226: yazı ortalama çizgisinin altında (üstte "Giriş · H1" fiyat etiketine değiyordu, CCL haftalık)
    kut = [dict(i1=b, i2=min(n - 1, b + 1), alt=ya, ust=ya, color='transparent', text='Evre %d' % ev, uzat=False)] if b >= x0 and np.isfinite(M[b]) else []
    # 223: yalnız şimdiki evrenin başlangıcı yazılır (önceki kural 8 mumdan yakın geçişi atlayıp eski evreyi yazıyordu: CCL ad "Evre 2", yazı "Evre 1")
    AD = {1: 'Evre 1 (taban)', 2: 'Evre 2 (yükseliş)', 3: 'Evre 3 (tepe)', 4: 'Evre 4 (düşüş)'}
    return [dict(tur='evre', ad='Weinstein ' + AD[ev], yon=1 if ev == 2 else -1 if ev == 4 else 0, durum='kırılım' if ev == 2 and b >= n - SON else 'sürüyor',
                 gun=int(b), seviye=float(M[-1]), bas=int(b), cizim=dict(lines=lines, markers=[], kutular=kut[-1:]))]   # yalnız son evre değişimi yazılır (221 CCL haftalık etiketler üst üste biniyordu)


# ---------------------------------------------------------------- 19 Ara 2. parti (TrendSpider gönderileri 1961-2019)
def yukselen_trend(A):
    """Yükselen trend çizgisi desteği (QQQ "Test #1/#2", AMZN aylık IPO'dan çizgi, MU haftalık kanal): pencerenin en düşük dibinden çıkan, sonraki diplere
    en az iki kez daha değen (≥3 temas) ve arada hiçbir dip ve kapanışın altında kalmadığı çizgi (düşen trend çizgisinin aynası).
    Son 5 mumda dip çizgiye 0,35 ATR yaklaştı ve kapanış üstündeyse 'temas'; kapanış çizginin 0,1 ATR altına indiyse 'kırılım' (aşağı, yon −1)."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 60 or not at > 0: return []
    for W in (250, 160, 100, 60):
        s = max(0, n - W); a = s + int(np.argmin(L[s:n - 12]))
        if n - 1 - a < 30: continue
        pl = _piv(-L, 3, True); pl = pl[(pl > a + 4) & (pl <= n - 4)]
        if not len(pl): continue
        u = _ust_cizgi(-L, -C, pl, a, n, at)
        if u is None: continue
        xb, mu, tu = u; mu = -mu
        if tu < 3 or mu <= 0 or xb - a < 20: continue
        f = lambda x: float(L[a]) + mu * (x - a)
        if f(n - 1) - L[a] < 3 * at: continue
        brk = None
        for j in range(max(xb + 1, n - SON), n):
            if C[j] < f(j) - 0.1 * at and C[j - 1] >= f(j - 1) - 0.1 * at: brk = j
        if brk is not None and C[-1] > f(n - 1): brk = None
        t = [j for j in range(n - SON, n) if L[j] <= f(j) + 0.35 * at and C[j] >= f(j) - 0.1 * at]
        des = brk is None and not t                       # 19 Ara (erdem: "trend varsa öyle çiz"): fiyat çizginin üstünde sürüyorsa da çizilir ('destek')
        if des and not (C[-1] > f(n - 1) and np.all(L[xb:n] >= np.array([f(j) for j in range(xb, n)]) - 0.1 * at)): continue
        g = brk if brk is not None else (t[-1] if t else xb)
        uc = min(n - 1, g + 3) if brk is not None else n - 1
        mk = [dict(i=int(g), position='belowBar', shape='circle', color=ASA if brk is not None else YUK if not des else CIZ, size=1.5, halka=True)]
        return [dict(tur='trend', ad='Yükselen trend çizgisi', yon=-1 if brk is not None else 1, durum='kırılım' if brk is not None else 'temas' if not des else 'destek', gun=int(g),
                     seviye=float(f(g)), bas=int(a), temas=int(tu), cizim=dict(lines=[dict(p1=(a, float(L[a])), p2=(uc, f(uc)), color=CIZ, width=2.0)], markers=mk, kutular=[]))]
    return []


def dip_trendi(A, W=250):
    """Dipten yükselen destek çizgisi (19 Ara, erdem CCL: "trend varsa öyle çiz, değmesin, üstüne oturt"): pencerenin en düşük dibinden başlar,
    sonraki dipler çizginin üstünde kalacak şekilde en dik çizgi (dibe ve en az bir sonraki dibe değer, en az 15 mum sonra). Mumları kesmez.
    Yükseliş en az 3 ATR. yukselen_trend (≥3 temas) bulamadığında kullanılır. Son 5 mumda değdiyse 'temas', kapanış altına indiyse 'kırılım', yoksa 'destek'."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 60 or not at > 0: return []
    s0 = max(0, n - W); a = s0 + int(np.argmin(L[s0:n - 20]))
    if n - 1 - a < 30: return []
    x = np.arange(a + 15, n - SON)
    if not len(x): return []
    eg = (L[x] - L[a]) / (x - a); k = int(np.argmin(eg)); mu = float(eg[k]); xb = int(x[k])
    if mu <= 0: return []
    f = lambda j: float(L[a]) + mu * (j - a)
    if f(n - 1) - L[a] < 3 * at or np.any(L[a:n - SON] < np.array([f(j) for j in range(a, n - SON)]) - 0.02 * at): return []
    brk = None
    for j in range(n - SON, n):
        if C[j] < f(j) - 0.1 * at and C[j - 1] >= f(j - 1) - 0.1 * at: brk = j
    t = [j for j in range(n - SON, n) if L[j] <= f(j) + 0.35 * at and C[j] >= f(j) - 0.1 * at]
    g = brk if brk is not None else (t[-1] if t else xb)
    uc = min(n - 1, g + 3) if brk is not None else n - 1
    mk = [dict(i=int(xb), position='belowBar', shape='circle', color=CIZ, size=1.3, halka=True)] + \
         ([dict(i=int(g), position='belowBar', shape='circle', color=ASA if brk is not None else YUK, size=1.5, halka=True)] if (brk is not None or t) else [])
    return [dict(tur='trend', ad='Yükselen trend çizgisi', yon=-1 if brk is not None else 1, durum='kırılım' if brk is not None else 'temas' if t else 'destek', gun=int(g),
                 seviye=float(f(g)), bas=int(a), temas=2, cizim=dict(lines=[dict(p1=(a, float(L[a])), p2=(uc, f(uc)), color=CIZ, width=2.0)], markers=mk, kutular=[]))]


def avwap_dip(A, geri=260):
    """Dipten sabitlenmiş VWAP ("2025 lows aVWAP", "August lows aVWAP", "NVIDIA holds the AVWAP"): pencerenin en düşük dibinden (en az 30 mum önce) bugüne VWAP.
    Fiyat çoğunlukla üstünde kaldıysa: son 5 mumda çizgiye 0,5 ATR yaklaşıp üstünde kapandıysa 'temas' (destek), altına kapandıysa 'kırılım' (aşağı, "GONE")."""
    H, L, C, V, atr = A['H'], A['L'], A['C'], A['V'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < 80 or not at > 0 or not np.nansum(V[-geri:]) > 0: return []
    s = max(0, n - geri); a = s + int(np.argmin(L[s:n - 30]))
    tp = (H[a:] + L[a:] + C[a:]) / 3.0; v = np.where(np.isfinite(V[a:]), V[a:], 0.0); cv = np.cumsum(v)
    if not cv[-1] > 0: return []
    vw = np.cumsum(tp * v) / np.where(cv > 0, cv, np.nan); f = lambda j: float(vw[j - a])
    if H[a:].max() - L[a] < 5 * at or np.mean(C[a + 5:n - SON] >= vw[5:n - SON - a]) < 0.8: return []
    brk = None
    for j in range(n - SON, n):
        if C[j] < f(j) - 0.1 * at and C[j - 1] >= f(j - 1) - 0.1 * at: brk = j
    if brk is not None and C[-1] > f(n - 1): brk = None
    t = [j for j in range(n - SON, n) if L[j] <= f(j) + 0.5 * at and C[j] >= f(j) - 0.1 * at]
    if brk is None and not t: return []
    g = brk if brk is not None else t[-1]
    adim = max(1, (n - a) // 80); xs = list(range(a, n, adim)) + ([n - 1] if (n - 1 - a) % adim else [])
    lines = [dict(p1=(x1, f(x1)), p2=(x2, f(x2)), color=KUTU, width=1.8) for x1, x2 in zip(xs[:-1], xs[1:])]
    mk = [dict(i=int(a), position='belowBar', shape='circle', color=CIZ, size=1.2, halka=True), dict(i=int(g), position='belowBar', shape='circle', color=ASA if brk is not None else YUK, size=1.4, halka=True)]
    return [dict(tur='avwap', ad='Dipten sabitlenmiş VWAP', yon=-1 if brk is not None else 1, durum='kırılım' if brk is not None else 'temas', gun=int(g), seviye=f(g), bas=int(a),
                 cizim=dict(lines=lines, markers=mk, kutular=[]))]


def kesisim(A):
    """Altın kesişim / ölüm kesişimi (TSLA "golden cross"): 50 g ortalama 200 g ortalamayı son 5 mumda yukarı (aşağı) kesti. Çizim: iki ortalama (son ~150 mum) + kesişim dairesi."""
    C = A['C']; n = len(C)
    if n < 260: return []
    c = pd.Series(C); m50 = c.rolling(50).mean().to_numpy(); m200 = c.rolling(200).mean().to_numpy()
    k = None
    for j in range(n - SON, n):
        if np.isfinite(m200[j - 1]) and (m50[j] - m200[j]) * (m50[j - 1] - m200[j - 1]) < 0: k = j
    if k is None: return []
    yon = 1 if m50[k] > m200[k] else -1
    x0 = max(200, n - 150)
    lines = _bant_cizgi(x0, n, m50, '#F59E0B', 3) + _bant_cizgi(x0, n, m200, CIZ, 3)
    for l in lines: l['dashed'] = False
    return [dict(tur='kesisim', ad='Altın kesişim (50/200)' if yon > 0 else 'Ölüm kesişimi (50/200)', yon=yon, durum='kırılım', gun=int(k), seviye=float(m200[k]), bas=int(x0),
                 cizim=dict(lines=lines, markers=[dict(i=int(k), position='aboveBar', shape='circle', color=YUK if yon > 0 else ASA, size=1.4, halka=True)], kutular=[]))]


def yatay_kutu(A, en_az=24, oran=0.45, geri=240):
    """Uzun yatay bant / sıkışma kutusu (MSFT "17 Years Sideways", TSLA aylık 3 / 5,5 yıllık kutular): son 5 mumdan önce biten, en az `en_az` mum süren ve
    tepe-dip farkı orta fiyatın `oran` katını geçmeyen en uzun dönem. Son 5 mumda kapanış kutunun üstüne çıktıysa 'kırılım'; fiyat hâlâ kutunun içindeyse
    ve kutu en az `en_az` mumdur sürüyorsa 'oluşuyor'. Çizim: kutu."""
    H, L, C, atr = A['H'], A['L'], A['C'], A['ATR']; n = len(C); at = float(atr[-1])
    if n < en_az + 10 or not at > 0: return []
    son = n - SON; s0 = max(0, n - geri)
    b = son - 1; a = b; hi = H[b]; lo = L[b]
    while a - 1 >= s0:
        h2, l2 = max(hi, H[a - 1]), min(lo, L[a - 1])
        if (h2 - l2) / ((h2 + l2) / 2) > oran: break
        a -= 1; hi, lo = h2, l2
    if b - a + 1 < en_az: return []
    brk = None
    for j in range(son, n):
        if C[j] > hi + 0.1 * at and C[j - 1] <= hi + 0.1 * at: brk = j
    if brk is None:
        if not (lo <= C[-1] <= hi + 0.1 * at) or H[son:].max() > hi * 1.02: return []
    mk = [dict(i=int(brk), position='aboveBar', shape='circle', color=YUK, size=1.6, halka=True)] if brk is not None else []
    return [dict(tur='kutu', ad='Uzun yatay bant', yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(brk if brk is not None else n - 1), seviye=float(hi), bas=int(a),
                 cizim=dict(lines=[], markers=mk, kutular=[dict(i1=int(a), i2=int(b), alt=float(lo), ust=float(hi), color=KUTU, text='', uzat=False)]))]


# ---------------------------------------------------------------- tümü
def tara(df, A=None, cizimli=True):
    """df: günlük OHLCV (DatetimeIndex). Dönen kayıtlarda gun/bas mum sırasıdır (df içinde)."""
    df = df.dropna(subset=['Close'])
    if len(df) < 120: return []
    A = A if A is not None else diziler(df); R = []
    for f in (lambda: kama_ciz(A), lambda: bayrak(A) or flama(A) or dar_bant(A), lambda: fincan(df, A), lambda: tobo(df, A), lambda: cift(A), lambda: bosluk(A), lambda: ortalama(A)):
        try: R += f()
        except Exception: pass
    if not any(r['tur'] in ('kama', 'ucgen') for r in R):        # iki çizgili formasyon yoksa tek düşen trend çizgisi (19 Ara)
        try: R += trend_kirilim(A)
        except Exception: pass
    try: R += yatay_bant(A)
    except Exception: pass
    for f in (lambda: rsi_uyumsuzluk(A), lambda: avwap(A), lambda: macd_uyumsuzluk(A), lambda: bollinger_alt(A), lambda: sikisma(A),
              lambda: yil_zirvesi(A), lambda: avwap_bosluk(A), lambda: yukselen_trend(A) or dip_trendi(A), lambda: avwap_dip(A), lambda: kesisim(A)):        # 19 Ara
        try: R += f()
        except Exception: pass
    if not cizimli:
        for r in R: r.pop('cizim', None)
    return R


def tarihle(R, df, fmt=lambda i: i.strftime('%Y-%m-%d'), haftalik=False, aylik=False, ileri=None):
    """Mum sıralarını tarihe çevirir (uygulamaya yazılacak biçim). ileri: gün içi mumlarda son mumdan sonrası için bir mumun süresi (Timedelta)."""
    ix = df.index; n = len(ix)
    def d(i):                                            # son mumdan sonrası (fincan yayının sağ ucu): iş günü (haftalıkta hafta) olarak ileri
        i = int(i)
        if i <= n - 1: return fmt(ix[max(0, i)])
        if ileri is not None: return fmt(ix[-1] + ileri * (i - (n - 1)))
        return fmt(ix[-1] + (pd.DateOffset(months=i - (n - 1)) if aylik else pd.Timedelta(weeks=i - (n - 1)) if haftalik else pd.offsets.BDay(i - (n - 1))))
    out = []
    for r in R:
        z = dict(r); z['gun'] = d(r['gun']); z['bas'] = d(r['bas'])
        c = r.get('cizim')
        if c:
            c = _renk(r, c)                                  # her tür kendi renginde (erdem 19 Ara)
            z['cizim'] = dict(lines=[dict(l, p1=(d(l['p1'][0]), round(float(l['p1'][1]), 4)), p2=(d(l['p2'][0]), round(float(l['p2'][1]), 4))) for l in c['lines']],
                              markers=[dict({k: v for k, v in m.items() if k != 'i'}, time=d(m['i'])) for m in c['markers']],
                              kutular=[dict(k, i1=d(k['i1']), i2=d(k['i2'])) for k in c['kutular']])
            if c.get('dolgu'):                                   # fincan yayı dolgusu (30 Ara, Venu): noktalar + üst sınır (direnç)
                z['cizim']['dolgu'] = dict(c['dolgu'], pts=[(d(x), round(float(y), 4)) for x, y in c['dolgu']['pts']])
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


# ---------------------------------------------------------------- haftalık grafik (19 Ara: NVDA 200 hafta, AVGO 100 hafta, INTC haftalık fincan)
def ortalama_h(A, son=3):
    """Haftalık uzun ortalamaya temas (100 hafta üssel, 200 hafta basit). Temas haftası: ortalama 20 hafta öncesinden yüksek (yükselen),
    önceki 12 haftanın ≥%75'i ortalamanın üstünde, haftanın dibi ortalamanın %2 üstüne kadar indi ve kapanış ortalamanın en çok %8 altında
    (NVDA gibi altına sarkma sayılır). Geçmiş temaslar (aralarında ≥10 hafta) küçük gri daire, son 3 haftadaki temas yeşil daire.
    Güncel temas yoksa, geçmişte en az 4 temas varsa ve fiyat ortalamanın en çok %10 üstündeyse 'destek' olarak çizilir (AVGO örneği)."""
    L, C = A['L'], A['C']; n = len(C); out = []
    for ad, M in A['MA'].items():
        if n < 60 or not np.isfinite(M[-1]): continue
        def temas(k):
            m = M[k]
            if k < 32 or not (np.isfinite(m) and np.isfinite(M[k - 20])): return False
            return m > M[k - 20] and L[k] <= m * 1.02 and C[k] >= m * 0.92 and np.mean(C[k - 12:k] > M[k - 12:k]) >= 0.75
        T = []
        for k in range(32, n):
            if not temas(k): continue
            if T and k - T[-1] < 10: T[-1] = k                       # aynı temas bölgesi: en yeni hafta
            else: T.append(k)
        guncel = bool(T) and T[-1] >= n - son
        if not guncel and (len(T) < 4 or not M[-1] <= C[-1] <= 1.10 * M[-1]): continue     # geçmiş destek: ≥4 temas ve fiyat ortalamanın %10 üstüne kadar
        mk = [dict(i=k, position='belowBar', shape='circle', color=YUK if (guncel and k == T[-1]) else CIZ, size=1.4, halka=True) for k in T]
        bas = max(0, int(np.argmax(np.isfinite(M))))
        adim = max(1, (n - bas) // 150); xs = list(range(bas, n, adim)) + ([n - 1] if (n - 1 - bas) % adim else [])
        lines = [dict(p1=(x1, float(M[x1])), p2=(x2, float(M[x2])), color=KUTU, width=1.8) for x1, x2 in zip(xs[:-1], xs[1:])]
        k = T[-1] if T else n - 1
        out.append(dict(tur='ortalama', ad=ad + ' teması', yon=1, durum='temas' if guncel else 'destek', gun=int(k if guncel else n - 1), seviye=float(M[n - 1]),
                        bas=int(bas), cizim=dict(lines=lines, markers=mk, kutular=[]), ma=ad))
    d = [r for r in out if r['durum'] == 'destek']
    if len(d) > 1:                                            # birden çok ortalama destek: en çok temas edilen kalır
        en = max(d, key=lambda r: len(r['cizim']['markers'])); out = [r for r in out if r['durum'] != 'destek' or r is en]
    return out


def fincan_h(df, A, tf='w'):
    """Haftalık fincan–kulp / çanak (canak.bul, haftalık mum ayarı 'w'); çizim günlüktekiyle aynı (tek yay + kenar bandı + kırılım dairesi)."""
    import canak
    n = len(df); at = float(A['ATR'][-1]); out = []
    try: R = canak.bul(df, tf)
    except Exception: R = []
    for p in R:
        if p['state'] in ('başarısız', 'arşiv'): continue
        brk = p['brk']
        if brk is not None and brk < n - 3: continue
        if brk is None and p['end'] < n - 6: continue
        eg = p['egri']; kenar = float(p['bp']); dip = min(y for _, y in eg); ku = p.get('kulp') or []
        if ku and kenar - min(y for _, y in ku) > 0.5 * (kenar - dip): continue
        kulp = None
        if len(ku) >= 3:
            dk = min(ku[1:-1] or ku, key=lambda q: q[1]); kulp = [ku[0], dk, ku[-1]]
        cz = _fincan_ciz(A['L'], at, int(eg[0][0]), int(eg[-1][0]), kenar, brk, kulp or bool(ku), n, H=A['H'], en_dar=16 if tf == 'w' else 10)
        if cz is None: continue
        out.append(dict(tur='fincan', ad=p['name'], yon=1, durum='kırılım' if brk is not None else 'oluşuyor', gun=int(brk if brk is not None else n - 1),
                        seviye=kenar, bas=int(p['start']), cizim=cz))
    return out[:1]


def tara_h(df):
    """Haftalık mumlar (uygulamadaki H grafiği, ~10 yıl): uzun ortalama teması, fincan, kama/üçgen, düşen trend çizgisi, eski direnç bandı,
    RSI uyumsuzluğu. Kırılım/temas penceresi aynı (son 5 mum = 5 hafta). Sınanmamış bilgi."""
    df = df.dropna(subset=['Close'])
    if len(df) < 120: return []
    A = diziler_h(df); R = []
    for f in (lambda: ortalama_h(A), lambda: ts_fincan(A, W=260, en_az=12, oran=0, N=3, fiyat=0.7, bos_en=0.18, sik=False) or fincan_h(df, A) or u_fincan(A, W=260, en_az=12) or zirve_fincani(A, W=260) or fincan_olusuyor(A, W=260, en_az=20, sik=False, gen_en=35), lambda: kama_ciz(A), lambda: cift(A, N=3, en_az=4, en_cok=60, geri=260, onu=30), lambda: rsi_uyumsuzluk(A), lambda: evre_h(A), lambda: macd_uyumsuzluk(A),
              lambda: yukselen_trend(A), lambda: avwap_dip(A), lambda: yatay_kutu(A, 52, 0.35, 400)):
        try: R += f()
        except Exception: pass
    if not any(r['tur'] in ('kama', 'ucgen') for r in R):
        try: R += trend_kirilim(A)
        except Exception: pass
    try: R += yatay_bant(A)
    except Exception: pass
    return R


def uygulama_h(t, df):
    """Haftalık grafik çizimi (mtf/<T>.json içindeki ts_w). Tarih biçimi günlükle aynı ('YYYY-AA-GG'; arayüz haftalık mum zamanına çevirir)."""
    df = df.dropna(subset=['Close']); R = tara_h(df)
    if not R: return None
    return {'not': NOT, 'liste': tarihle(R, df, haftalik=True)}


def tara_a(df):
    """Aylık mumlar (GLD/XLE, SOFI aylık fincan örnekleri): fincan (canak aylık ayarı), kama/üçgen, düşen trend çizgisi, eski direnç bandı."""
    df = df.dropna(subset=['Close'])
    if len(df) < 60: return []
    A = diziler_h(df); R = []
    for f in (lambda: ts_fincan(A, W=300, en_az=8, en_cok=0.85, log=True, oran=0, N=2, son_k=12, fiyat=0.7, bos_en=0.18, sik=False) or fincan_h(df, A, 'mo') or u_fincan(A, W=200, en_az=8) or zirve_fincani(A) or fincan_olusuyor(A, W=300, en_az=16, der_cok=0.85, log=True, sik=False, gen_en=40), lambda: kama_ciz(A), lambda: cift(A, N=2, en_az=3, en_cok=48, geri=200, onu=24)):
        try: R += f()
        except Exception: pass
    if not any(r['tur'] in ('kama', 'ucgen') for r in R):
        try: R += trend_kirilim(A)
        except Exception: pass
    try: R += yatay_bant(A, geri=200)
    except Exception: pass
    for f in (lambda: yukselen_trend(A), lambda: yatay_kutu(A, 36, 0.5, 250)):
        try: R += f()
        except Exception: pass
    return R


def uygulama_a(t, df):
    """Aylık grafik çizimi (mtf/<T>.json içindeki ts_mo)."""
    df = df.dropna(subset=['Close']); R = tara_a(df)
    if not R: return None
    return {'not': NOT, 'liste': tarihle(R, df, aylik=True)}


# ---------------------------------------------------------------- gün içi grafik (19 Ara, erdem: "Şunu hepsine uygula artık", "Bir daha eksik olmasın")
def diziler_i(df):
    """Gün içi mumlar (15 dk, 1 saat, 4 saat) için diziler. Ortalamalar mum sayısıyla adlandırılır (50 mumluk üssel, 200 mumluk basit)."""
    O, H, L, C = (df[k].to_numpy(float) for k in ('Open', 'High', 'Low', 'Close'))
    V = df['Volume'].to_numpy(float) if 'Volume' in df else np.zeros(len(C))
    pc = np.r_[C[0], C[:-1]]
    tr = np.maximum(H - L, np.maximum(np.abs(H - pc), np.abs(L - pc)))
    atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().to_numpy()
    c = pd.Series(C)
    e50 = c.ewm(span=50, adjust=False).mean().to_numpy().copy(); e50[:50] = np.nan
    s200 = c.rolling(200).mean().to_numpy().copy()
    return dict(O=O, H=H, L=L, C=C, V=V, ATR=atr, RSI=_rsi(C), MACD=_macd(C),
                MA={'50 mumluk üssel ortalama': e50, '200 mumluk ortalama': s200})


def tara_i(df):
    """Gün içi mumlar: kama/üçgen, bayrak, ters OBO, ortalama teması, trend çizgileri, yatay bant, RSI/MACD uyumsuzluğu, sıkışma, VWAP'lar, 50/200 kesişimi.
    Fincan (günlük ayarlı), boşluk (her gece açılışı boşluk sayılırdı), 52 hafta zirvesi gün içinde aranmaz. Sınanmamış bilgi."""
    df = df.dropna(subset=['Close'])
    if len(df) < 120: return []
    A = diziler_i(df); R = []
    for f in (lambda: kama_ciz(A), lambda: bayrak(A) or flama(A) or dar_bant(A), lambda: tobo(df, A), lambda: cift(A), lambda: ortalama(A)):
        try: R += f()
        except Exception: pass
    if not any(r['tur'] in ('kama', 'ucgen') for r in R):
        try: R += trend_kirilim(A)
        except Exception: pass
    try: R += yatay_bant(A)
    except Exception: pass
    for f in (lambda: rsi_uyumsuzluk(A), lambda: macd_uyumsuzluk(A), lambda: sikisma(A), lambda: avwap(A), lambda: yukselen_trend(A),
              lambda: avwap_dip(A), lambda: kesisim(A)):
        try: R += f()
        except Exception: pass
    return R


def uygulama_i(t, df):
    """Gün içi grafik çizimi (mtf/<T>.json içindeki ts_m15 / ts_h1 / ts_h4). Zamanlar unix saniye (gün içi mumlarla aynı)."""
    df = df.dropna(subset=['Close'])
    if len(df) < 120: return None
    R = tara_i(df)
    if not R: return None
    adim = pd.Series(df.index[-60:]).diff().median()
    if not isinstance(adim, pd.Timedelta) or pd.isna(adim) or adim <= pd.Timedelta(0): adim = pd.Timedelta(hours=1)
    return {'not': NOT, 'liste': tarihle(R, df, fmt=lambda i: int(pd.Timestamp(i).timestamp()), ileri=adim)}
