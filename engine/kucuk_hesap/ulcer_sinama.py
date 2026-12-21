"""Ulcer göstergesi vs gerçekleşen oynaklık: sonraki 20 seanstaki düşüş riskini hangisi daha iyi ayırıyor? (issue #17, ChatGPT yorum 7903755724)
Algoritma sınama kolu, 21 Ara 2026. Yalnız araştırma, canlıya bağlı değil.

Veri: ^GSPC günlük kapanış 1985+ (Yahoo, fiyat endeksi; ilk 1 yıl gösterge ısınması), sonuçlar 1990-2026. SPY (temettülü) ile 1994+ tekrar.
Göstergeler t kapanışında bilinir: UI14 = sqrt(ortalama_14((100·(C/max14(C)−1))²)) (ChatGPT indicator_lab ile aynı, kapanış tabanlı),
RV14/RV20 = günlük log getiri std × √252, kendi adaylarım: aşağı yarı oynaklık 20, 252 günlük zirveden uzaklık, VIX (1990+), RV5/RV60 oranı.
Hedef: FDD20 = t+1..t+20 içinde, t'den başlayan koşan zirveye göre en derin düşüş (C_{t+k}/max(C_t..C_{t+k}) − 1). Ayrıca olay FDD20 ≤ −%5.
İstatistik: örtüşen 20 günlük hedef → Newey-West (Bartlett, gecikme 20) t; Spearman sıra korelasyonu (sıra regresyonunun NW t'si);
yarış: −FDD20 ~ z(RV20) + z(UI14) (z = dönem içi standart), NW t; tek başına ve birlikte R².
2020 hariç: hedef penceresi 2020'ye değen her t çıkarılır (t 2019-12-02 .. 2020-12-31).
"""
import os, numpy as np, pandas as pd

BURA = os.path.dirname(os.path.abspath(__file__))


def ulcer(c, n=14):
    dd = 100 * (c / c.rolling(n, min_periods=n).max() - 1)
    return np.sqrt((dd ** 2).rolling(n, min_periods=n).mean())


def rv(c, n):
    return np.log(c).diff().rolling(n, min_periods=n).std() * np.sqrt(252)


def ileri_dusus(c, h=20):
    a = c.values; out = np.full(len(a), np.nan)
    for i in range(len(a) - h):
        w = a[i:i + h + 1]; out[i] = np.min(w / np.maximum.accumulate(w) - 1)
    return pd.Series(out, index=c.index)


def gostergeler(c, vix=None):
    r = np.log(c).diff()
    X = pd.DataFrame(dict(UI14=ulcer(c, 14), RV14=rv(c, 14), RV20=rv(c, 20),
                          ASAGI20=np.sqrt((r.clip(upper=0) ** 2).rolling(20).mean()) * np.sqrt(252),
                          ZIRVE252=-(c / c.rolling(252, min_periods=200).max() - 1),
                          RV5_60=rv(c, 5) / rv(c, 60)), index=c.index)
    if vix is not None:
        X['VIX'] = vix.reindex(c.index).ffill(limit=3)
    X['FDD20'] = ileri_dusus(c, 20); X['OLAY5'] = (X.FDD20 <= -0.05).astype(float).where(X.FDD20.notna())
    return X


def nw_ols(y, X, L=20):
    """OLS + Newey-West (Bartlett) standart hata. y: (n,), X: (n,k) sabit dahil."""
    y = np.asarray(y, float); X = np.asarray(X, float)
    XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b
    S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, L + 1):
        w = 1 - l / (L + 1); G = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None]); S += w * (G + G.T)
    V = XtX @ S @ XtX; r2 = 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))
    return b, b / np.sqrt(np.diag(V)), r2


def donem_olcu(X, adlar):
    d = X.dropna(subset=adlar + ['FDD20'])
    y = -d.FDD20.values; out = {}
    for a in adlar:
        rx = d[a].rank().values; ry = pd.Series(y).rank().values
        b, t, _ = nw_ols(ry, np.c_[np.ones(len(d)), rx])
        z = (d[a] - d[a].mean()) / d[a].std(); _, _, r2 = nw_ols(y, np.c_[np.ones(len(d)), z])
        q = d[a] >= d[a].quantile(0.8)
        out[a] = dict(spearman=round(float(np.corrcoef(rx, ry)[0, 1]), 3), t_nw=round(float(t[1]), 2), r2=round(float(r2), 3),
                      ust20_olay5=round(float(d.OLAY5[q].mean()), 3), alt80_olay5=round(float(d.OLAY5[~q].mean()), 3),
                      ust20_fdd=round(float(100 * d.FDD20[q].mean()), 2))
    za = lambda s: (s - s.mean()) / s.std()
    b, t, r2 = nw_ols(y, np.c_[np.ones(len(d)), za(d.RV20), za(d.UI14)])
    yaris = dict(n=len(d), olay5_orani=round(float(d.OLAY5.mean()), 3), b_RV20=round(float(b[1]), 4), t_RV20=round(float(t[1]), 2),
                 b_UI14=round(float(b[2]), 4), t_UI14=round(float(t[2]), 2), r2_birlikte=round(float(r2), 3))
    return out, yaris


DONEMLER = {'1990-2026': ('1990', '2026'), '1990-2009': ('1990', '2009'), '2010-2026': ('2010', '2026'),
            '1990-99': ('1990', '1999'), '2000-09': ('2000', '2009'), '2010-19': ('2010', '2019'), '2020-26': ('2020', '2026')}


def tablo(X, adlar):
    sonuc = {}
    for ad, (a, b) in DONEMLER.items():
        sonuc[ad] = donem_olcu(X.loc[a:b], adlar)
        if ad in ('1990-2026', '2010-2026', '2020-26'):
            Y = X.loc[a:b]; Y = Y[~((Y.index >= '2019-12-02') & (Y.index <= '2020-12-31'))]
            sonuc[ad + ' (2020 hariç)'] = donem_olcu(Y, adlar)
    return sonuc
