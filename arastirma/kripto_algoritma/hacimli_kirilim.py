"""Hacimli kırılım kuralının işlem olarak sınaması: kapanış 60 (ya da 20) günlük zirvenin üstünde + hacim 20 günlük medyanın ≥3 katı.
Giriş ertesi açılış; stop giriş − k×ATR14; çıkış stop ya da H gün sonunda kapanış; gidiş-dönüş %0,3 maliyet.
Bir coinde sinyal sonrası H gün yeni sinyal alınmaz. Kıyas: aynı coinde, aynı dönem yarısında, aynı çıkış kuralıyla 10 rastgele giriş."""
import os, sys, numpy as np, pandas as pd
K = os.path.dirname(os.path.abspath(__file__))
D = pd.read_pickle(os.path.join(K, 'veri', 'genis.pkl')); F = pd.read_pickle(os.path.join(K, 'veri', 'ozellik.pkl'))
MAL = 0.003; RNG = np.random.default_rng(3)

def cik(d, j, k_atr, atr, H):
    O, Hh, L, C = d.Open.values, d.High.values, d.Low.values, d.Close.values; n = len(d)
    if j >= n or j + H > n: return None
    g = O[j]; st = g * (1 - k_atr * atr)
    for x in range(j, j + H):
        if L[x] <= st: return (min(O[x], st) if x > j else st) / g - 1 - MAL
    return C[j + H - 1] / g - 1 - MAL

def sina(mask, H=30, k_atr=2.5, ad=''):
    S = F[mask].sort_values('t'); out = []
    for c, g in S.groupby('coin'):
        d = D[c][~D[c].index.duplicated()]; ix = d.index; son = None
        hav = F[(F.coin == c)]
        for _, s in g.iterrows():
            if son is not None and (s.t - son).days < H: continue
            j = ix.get_loc(s.t) + 1; r = cik(d, j, k_atr, s.atr, H)
            if r is None: continue
            son = s.t
            hv = hav[(hav.donem == s.donem)]
            rs = []
            for t2, a2 in hv[['t', 'atr']].sample(min(10, len(hv)), random_state=int(RNG.integers(1e9))).values:
                x = cik(d, ix.get_loc(t2) + 1, k_atr, a2, H)
                if x is not None: rs.append(x)
            out.append(dict(coin=c, t=s.t, donem=s.donem, ret=r, rast=np.mean(rs) if rs else np.nan, kor=s.kor, btc50=s.btc50))
    T = pd.DataFrame(out); T['ay'] = T.t.dt.to_period('M'); T['fark'] = T.ret - T.rast
    o = []
    for p in ('2018-21', '2022-26', '2025-26'):
        X = T[T.donem == p] if p != '2025-26' else T[T.t.dt.year >= 2025]
        m = X.groupby('ay').fark.mean()
        o.append(dict(kural=ad, H=H, donem=p, islem=len(X), ay=len(m), getiri=100 * X.ret.mean(), medyan=100 * X.ret.median(), rastgele=100 * X.rast.mean(),
                      fark=100 * X.fark.mean(), t_ay=m.mean() / m.std() * np.sqrt(len(m)) if len(m) > 2 else np.nan, kazanan=100 * (X.ret > 0).mean()))
    return o, T

R = []; 
kural = {
 'kırılım60+hacim3x, BTC>SMA50': F.kir60 & (F.vkat >= 3) & F.btc50,
 'kırılım20+hacim3x, BTC>SMA50': F.kir20 & (F.vkat >= 3) & F.btc50,
 'kırılım60+hacim3x, BTC<SMA50': F.kir60 & (F.vkat >= 3) & ~F.btc50,
 'kırılım60+hacim3x+kor<0,5, BTC<SMA50': F.kir60 & (F.vkat >= 3) & ~F.btc50 & (F.kor < 0.5),
 'kırılım60+hacim3x+kor<0,5, BTC>SMA50': F.kir60 & (F.vkat >= 3) & F.btc50 & (F.kor < 0.5),
 'son 7 gün ≥ +%40 (pompayı kovalamak), BTC>SMA50': (F.r7 >= 0.4) & F.btc50,
}
TT = {}
for ad, m in kural.items():
    for H in (7, 30):
        o, T = sina(m.values, H=H, ad=ad); R += o; TT[(ad, H)] = T
O = pd.DataFrame(R).round(2); pd.set_option('display.width', 250); print(O.to_string(index=False))
O.to_csv(os.path.join(K, 'sonuclar', 'hacimli_kirilim.csv'), index=False)
T = TT[('kırılım60+hacim3x, BTC>SMA50', 30)]; T.to_csv(os.path.join(K, 'sonuclar', 'hacimli_kirilim_islemler.csv'), index=False)
print(T.groupby(T.t.dt.year).agg(n=('ret', 'size'), getiri=('ret', lambda x: round(100 * x.mean(), 1)), rast=('rast', lambda x: round(100 * x.mean(), 1)), kazanan=('ret', lambda x: round(100 * (x > 0).mean()))).T.to_string())
