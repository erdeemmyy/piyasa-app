"""Motor-ABD sınaması 36 (erdem 21 Ara: "Bullish rsi ekler misiniz uygulamaya", TrendSpider ORCL haftalık örneği).
RSI(14) uyumsuzluğu 1990-2026, bugünkü ~575 hisse (batanlar yok: hayatta kalma yanlılığı var).
Tanımlar (fiyat dibi alçalırken RSI dibi yükselir = pozitif; tersi negatif):
  canli  : uygulamadaki ts_formasyon._uyumsuzluk ile birebir (pivot 2 mum, son dip en az 2 mum önce, 70 mum pencere, RSI adımı ≥4, ilk dipte RSI ≤35,
           son dip pencerenin en düşüğü ve son 12 mumda, fiyat son dibin üstünde). Önce ts_formasyon.rsi_uyumsuzluk ile örnekte birebir aynı mı diye denetlenir.
  taze   : aynı kural, ama dip pivotu 2 sol / 1 sağ mum (TrendSpider ORCL gibi son dipten bir mum sonra görülür).
  gizli  : gizli pozitif uyumsuzluk (fiyat dibi yükselir, RSI dibi alçalır), yalnız kapanış 50 mum ortalamanın üstündeyken (yükselen trendde geri çekilme).
  negatif: negatif uyumsuzluk (tepe yükselir, RSI tepesi düşer, ilk tepede RSI ≥65).
Günlük ve haftalık (W-FRI mumları, 70 hafta pencere) ayrı. Olay = tanımın o son dip (tepe) için İLK görüldüğü gün; giriş o günün kapanışı.
Ölçüler:
  A) İleri getiri 20 / 60 işlem günü; fark = olay getirisi − aynı hissenin aynı on yıldaki tüm günlerinin ortalaması; ayrıca − SPY aynı pencere.
     On yıl ve SPY durumu (normal / acik / kapali) kırılımı; t = aylık ortalamaların t'si (aynı ay içi bağımlılık).
  B) İşlem sonucu R: kapanışta AL, stop son dip − 0,2 ATR (risk 1-3,5 ATR; haftalıkta 1,5-6), hedefler TE gibi; R10 = 2 hafta kuralı, R60 = 2 ay odaklı kuralı (%0,2 maliyet).
  C) Portföy (portfoy_mtm sürüm 5, açılış girişi, bono, %0,2): canlı havuz (canli_havuz.csv.gz, 3 günde bir tarama) + pozitif uyumsuzluk olayları
     (aynı tarama günleri, olay son 3 mumda, evren süzgeci ve h2p ≥ 0,10 canlı havuzla aynı). Ayrıca kendi adayım: negatif uyumsuzluk son 10 günde
     görüldüyse canlı AL'ı alma. Plasebo: aday sayısı kadar rastgele hisse-günü (stop son 10 günün dibi) 5 tekrar.
  D) Bugün: verinin son mumunda (dondurulmuş kopya 18 Ara) hâlâ geçerli uyumsuzluklar (bugun_son_mum) ve son 21 günde görülenler ayrı.
Düzeltme (ChatGPT denetimi issue #2 yorum 7901426099, 21 Ara): plasebo aday ile aynı süzgeçten geçer ve her aday türü için aynı aydan aynı sayıda çekilir
  (3 tekrar, eksik raporlanır); pozitif oran paydasında yalnız sonucu ölçülmüş olaylar (n20/n60 ayrı); bugün listesi son mumda yeniden değerlendirilir.
Çıktı: sonuc_rsi_uyum.json, rsi_uyum_olay.csv.gz."""
import os, sys, json, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import ts_formasyon as F0
import ts_aday_sinama as TA
import portfoy_mtm as PM
from tarihsel_sinama import veri
TE = TA.TE
GERI_G, GERI_H = 70, 70


def piv(x, sol, sag, tepe):
    """x[i], [i-sol, i+sag] aralığının en küçüğü (tepe: en büyüğü) ise pivot; i+sag günü görülür."""
    n = len(x); w = sol + sag + 1
    if n < w: return np.zeros(0, int)
    v = np.lib.stride_tricks.sliding_window_view(x, w)
    m = v.max(1) if tepe else v.min(1)
    return np.nonzero(x[sol:n - sag] == m)[0] + sol


def tespit(j, P, X, R, C, geri, sag, tur, esik=4.0, ma=None):
    """j gününde (j dahil veri) uyumsuzluk varsa (ilk, son) döner. P: X'in pivotları (tüm seri, sıralı).
    tur: 'poz' (X=L), 'neg' (X=H), 'gizli' (X=L). Mantık ts_formasyon._uyumsuzluk ile aynı (canlı tanımda sag=2)."""
    a = np.searchsorted(P, j - geri + 1); b = np.searchsorted(P, j - sag, side='right')   # canlı: P >= n-geri, P <= n-3 (n-1=j)
    Q = P[a:b]
    if len(Q) < 2: return None
    sec = []
    for i in Q[::-1]:
        if not np.isfinite(R[i]): break
        if not sec: sec.append(i); continue
        k = sec[-1]
        if k - i < 4: continue
        if tur == 'poz': ok = X[i] > X[k] and R[i] < R[k] - esik
        elif tur == 'neg': ok = X[i] < X[k] and R[i] > R[k] + esik
        else: ok = X[i] < X[k] and R[i] > R[k] + esik            # gizli: eski dip daha düşük fiyat, daha yüksek RSI
        if ok: sec.append(i)
        if len(sec) == 3: break
    if len(sec) < 2: return None
    ilk, son = sec[-1], sec[0]
    if son < j - 11: return None
    lo = j - geri + 1
    if tur == 'poz':
        if R[ilk] > 35 or C[j] < X[son] or X[son] > X[lo:j + 1].min(): return None
    elif tur == 'neg':
        if R[ilk] < 65 or C[j] > X[son] or X[son] < X[lo:j + 1].max(): return None
    else:
        if C[j] < X[son] or ma is None or not np.isfinite(ma[j]) or C[j] <= ma[j]: return None
    return int(ilk), int(son)


def temiz(o):
    """Katı JSON için: NaN/sonsuz → None (ChatGPT #2, yorum 7903605054); numpy sayıları düz Python sayısına."""
    if isinstance(o, dict): return {str(k): temiz(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [temiz(v) for v in o]
    if isinstance(o, (np.bool_,)): return bool(o)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (float, np.floating)): return float(o) if np.isfinite(o) else None
    return o


def yaz_json(out, yol):
    with open(yol, 'w') as f: json.dump(temiz(out), f, ensure_ascii=False, indent=1, default=str, allow_nan=False)


# 'canli' = 237'ye kadarki çizim (2 sol / 2 sağ mum); 'taze' = 238'den beri uygulamadaki çizim (2 sol / 1 sağ mum, ts_formasyon.rsi_uyumsuzluk sag_poz=1).
TANIM = {'canli': ('poz', 2), 'taze': ('poz', 1), 'gizli': ('gizli', 2), 'negatif': ('neg', 2)}


def olaylar(H, L, C, R, geri, bas, ma):
    """Her tanım için olay listesi: (gün j, ilk, son)."""
    PL2, PL1, PH2 = piv(L, 2, 2, False), piv(L, 2, 1, False), piv(H, 2, 2, True)
    out = {k: [] for k in TANIM}; son_g = {k: -1 for k in TANIM}
    for j in range(bas, len(C)):
        for ad, (tur, sag) in TANIM.items():
            P = PL1 if ad == 'taze' else (PH2 if tur == 'neg' else PL2); X = H if tur == 'neg' else L
            r = tespit(j, P, X, R, C, geri, sag, tur, ma=ma)
            if r and r[1] != son_g[ad]: out[ad].append((j, r[0], r[1])); son_g[ad] = r[1]
    return out


def son_mum(H, L, C, R, geri, ma):
    """Verinin SON mumunda hangi tanımlar hâlâ geçerli (denetim #2 bulgu 3: 'bugun' son 21 günü topluyordu)."""
    j = len(C) - 1; P = {('L', 2): piv(L, 2, 2, False), ('L', 1): piv(L, 2, 1, False), ('H', 2): piv(H, 2, 2, True)}; out = []
    for ad, (tur, sag) in TANIM.items():
        X = H if tur == 'neg' else L
        if tespit(j, P[('H' if tur == 'neg' else 'L', sag)], X, R, C, geri, sag, tur, ma=ma): out.append(ad)
    return out


def pay(s):
    """Pozitif oran yalnız sonucu ölçülmüş olaylarla (denetim #2 bulgu 2: NaN paydadaydı). (oran, n)"""
    s = pd.Series(s, dtype=float).dropna()
    return (round(float((s > 0).mean()), 3) if len(s) else None), int(len(s))


def esle(Cn, PL, seed):
    """Plasebo eşleştirme (denetim #2 bulgu 1): ikisi de AYNI süzgeçten (havuz) geçmiş olmalı. Adayın her ayındaki sayı kadar plasebo aynı aydan,
    yerine koymadan çekilir; havuz yetmezse eksik sayılır. Dönüş: (plasebo satırları, eksik)."""
    rng = np.random.default_rng(seed); ay_c = Cn.gun.dt.to_period('M').value_counts(); ay_p = PL.gun.dt.to_period('M'); sec = []; eksik = 0
    for m, k in ay_c.items():
        ix = np.flatnonzero((ay_p == m).to_numpy())
        if len(ix) < k: eksik += int(k - len(ix))
        if len(ix): sec += list(rng.choice(ix, size=min(k, len(ix)), replace=False))
    return PL.iloc[sorted(sec)], eksik


def dur_seri(spy):
    c = spy.Close; s200 = c.rolling(200).mean(); s50 = c.rolling(50).mean()
    return pd.Series(np.where(c > s200, 'normal', np.where(c > s50, 'acik', 'kapali')), index=c.index).where(s200.notna())


def hisse(args):
    t, d, spy, DUR, tarama, kontrol, seed = args; out = []; kont = None; plas = []
    try:
        dd = TE.ind(d); n = len(dd); A = F0.diziler(d); H, L, C, V, at, R = A['H'], A['L'], A['C'], A['V'], A['ATR'], A['RSI']
        ma50 = pd.Series(C).rolling(50).mean().to_numpy(); vma = pd.Series(V).rolling(20).mean().shift(1).to_numpy()
        spc = spy.Close.reindex(dd.index).ffill().to_numpy()
        x = pd.concat([d.Close.pct_change(), spy.Close.pct_change()], axis=1).dropna(); x.columns = ['h', 'm']
        if kontrol:                                         # canlı tanım = uygulamadaki fonksiyon mu? 400 rastgele gün
            rng = np.random.default_rng(1); PL2 = piv(L, 2, 2, False); PH2 = piv(H, 2, 2, True); fark = 0; top = 0
            for j in rng.choice(np.arange(400, n), size=min(400, n - 400), replace=False):
                a = j - 299; B = F0.dilim(A, a, j + 1)
                ref = {(r['yon'], a + r['bas'], a + r['gun']) for r in F0.rsi_uyumsuzluk(B)}
                biz = set()
                r1 = tespit(j, PL2, L, R, C, GERI_G, 2, 'poz')
                if r1: biz.add((1, r1[0], r1[1]))
                r2 = tespit(j, PH2, H, R, C, GERI_G, 2, 'neg')
                if r2: biz.add((-1, r2[0], r2[1]))
                top += 1; fark += int(ref != biz)
            kont = dict(t=t, gun=top, farkli=fark)
        hv = lambda j: float(V[j] / vma[j]) if vma[j] and vma[j] > 0 else None
        def ekle(per, ad, j, ilk, son, X_son, at_j, alt_r, ust_r, yas):
            g = dd.index[j]; e = float(C[j])
            f20 = float(C[j + 20] / e - 1) if j + 20 < n else np.nan; f60 = float(C[j + 60] / e - 1) if j + 60 < n else np.nan
            s20 = float(spc[j + 20] / spc[j] - 1) if j + 20 < n else np.nan; s60 = float(spc[j + 60] / spc[j] - 1) if j + 60 < n else np.nan
            o = dict(t=t, gun=g, per=per, tanim=ad, f20=f20, f60=f60, s20=s20, s60=s60, dur=DUR.get(g), yas=int(yas))
            if ad != 'negatif' and j < n - 1:
                stop = float(X_son) - 0.2 * at_j
                k = TA.kayit(t, g, f'{per}:{ad}', per, e, stop, dd.iloc[max(0, j - 299):j + 1], dd, hv(j), None, alt_r, ust_r)
                if k: o.update(R10=k['R10'], R60=k['R60'])
                # portföy kaydı: günlükte olayın görüldüğü ilk tarama günü (≤2 gün sonra; canlı havuz gibi), haftalıkta hafta kapanışı; evren süzgeci canlı havuzla aynı
                js = next((q for q in range(j, min(j + 3, n - 1)) if dd.index[q] in tarama), None) if per == 'gunluk' else j
                if js is not None and TA.evren(dd, x, js):
                    stop = float(X_son) - 0.2 * float(at[js])
                    kp = TA.kayit(t, dd.index[js], f'{per}:{ad}', per, float(C[js]), stop, dd.iloc[max(0, js - 299):js + 1], dd, hv(js), None, alt_r, ust_r)
                    if kp and C[js] > X_son: o.update(p_gun=dd.index[js], entry=kp['entry'], stop=kp['stop'], t1=kp['t1'], t2=kp['t2'], ref=kp['ref'], h2p=kp['h2p'], hk=kp['hacim'], p_dur=DUR.get(dd.index[js]))
            out.append(o)
        # günlük
        E = olaylar(H, L, C, R, GERI_G, 320, ma50)
        for ad, lst in E.items():
            for j, ilk, son in lst: ekle('gunluk', ad, j, ilk, son, H[son] if ad == 'negatif' else L[son], at[j], 1.0, 3.5, j - son)
        # haftalık: hafta kapanışında; giriş haftanın son işlem gününün kapanışı
        wk = d.resample('W-FRI').agg({'Open': 'first', 'High': 'max', 'Low': 'min', 'Close': 'last', 'Volume': 'sum'}).dropna()
        AW = F0.diziler_h(wk); Hw, Lw, Cw, Rw = AW['H'], AW['L'], AW['C'], AW['RSI']; ma50w = pd.Series(Cw).rolling(50).mean().to_numpy()
        EW = olaylar(Hw, Lw, Cw, Rw, GERI_H, 90, ma50w)
        for ad, lst in EW.items():
            for w, ilk, son in lst:
                j = int(dd.index.searchsorted(wk.index[w], side='right')) - 1
                if j < 300: continue
                ekle('haftalik', ad, j, ilk, son, Hw[son] if ad == 'negatif' else Lw[son], at[j], 1.5, 6.0, w - son)
        # plasebo havuzu: tarama günlerinden rastgele, evren süzgecinden geçen (stop son 10 günün dibi − 0,2 ATR)
        rng = np.random.default_rng(seed); J = [j for j in range(320, n - 1) if dd.index[j] in tarama]
        for j in rng.choice(J, size=min(len(J), 150), replace=False) if J else []:
            if not TA.evren(dd, x, j): continue
            g = dd.index[j]; k = TA.kayit(t, g, 'plasebo', 'plasebo', float(C[j]), float(L[j - 9:j + 1].min()) - 0.2 * at[j], dd.iloc[j - 299:j + 1], dd, hv(j))
            if k: plas.append(dict(t=t, gun=g, entry=k['entry'], stop=k['stop'], t1=k['t1'], t2=k['t2'], ref=k['ref'], h2p=k['h2p'], hk=k['hacim'], R10=k['R10'], R60=k['R60'], dur=DUR.get(g)))
        sm = dict(t=t, gunluk=son_mum(H, L, C, R, GERI_G, ma50), haftalik=son_mum(Hw, Lw, Cw, Rw, GERI_H, ma50w))
    except Exception as ex: print('hata', t, type(ex).__name__, ex); sm = None
    return out, kont, plas, sm


def aylik_t(df, col):
    m = df.groupby(df.gun.dt.to_period('M'))[col].mean().dropna()
    return round(float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))), 2) if len(m) > 3 else None


def ozet(df, base):
    """İleri getiri farkları (puan) ve R; base: (t, onyil) -> tüm günlerin 20/60 g ortalaması."""
    df = df.copy(); df['oy'] = (df.gun.dt.year // 10) * 10
    b20 = df.apply(lambda r: base.get((r.t, r.oy), (np.nan, np.nan))[0], axis=1); b60 = df.apply(lambda r: base.get((r.t, r.oy), (np.nan, np.nan))[1], axis=1)
    df['x20'] = 100 * (df.f20 - b20); df['x60'] = 100 * (df.f60 - b60); df['spy20'] = 100 * (df.f20 - df.s20); df['spy60'] = 100 * (df.f60 - df.s60)
    def tek(g):
        o = dict(n=int(len(g)), fark20=round(float(g.x20.mean()), 2), fark60=round(float(g.x60.mean()), 2), t20=aylik_t(g, 'x20'), t60=aylik_t(g, 'x60'),
                 spy_fark20=round(float(g.spy20.mean()), 2))
        o['arti20_payi'], o['n20'] = pay(g.f20); o['arti60_payi'], o['n60'] = pay(g.f60)
        if 'R10' in g and g.R10.notna().any(): o.update(R10=round(float(g.R10.mean()), 3), R60=round(float(g.R60.mean()), 3), nR=int(g.R10.notna().sum()))
        return o
    res = dict(tum=tek(df), on_yil={str(k): tek(g) for k, g in df.groupby('oy') if len(g) >= 20}, spy={str(k): tek(g) for k, g in df.groupby('dur') if len(g) >= 20})
    res['on_yil_arti20'] = sum(1 for v in res['on_yil'].values() if v['fark20'] > 0); res['on_yil_say'] = len(res['on_yil'])
    return res


if __name__ == '__main__':
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = spy.index; DUR = dur_seri(spy).to_dict(); tarama = set(spy.index[::3])
    print('veri', len(D), 'son gün', str(gunler[-1].date()))
    tk = [t for t in D if t != 'SPY']; kontrol_t = set(tk[::40])
    with cf.ProcessPoolExecutor() as ex:
        RES = list(ex.map(hisse, [(t, D[t], spy, DUR, tarama, t in kontrol_t, i) for i, t in enumerate(tk)], chunksize=2))
    OL = pd.DataFrame([o for r in RES for o in r[0]]); KON = [r[1] for r in RES if r[1]]; PL = pd.DataFrame([p for r in RES for p in r[2]]); SM = [r[3] for r in RES if r[3]]
    OL['gun'] = pd.to_datetime(OL.gun); OL.to_csv(os.path.join(HERE, 'rsi_uyum_olay.csv.gz'), index=False)
    print('olay', len(OL), 'sn', round(time.time() - t0)); print(OL.groupby(['per', 'tanim']).size().to_string())
    out = dict(tarih=str(pd.Timestamp.today().date()), veri_son=str(gunler[-1].date()), aciklama=__doc__.split('\n')[0],
               kontrol=dict(hisse=len(KON), gun=sum(k['gun'] for k in KON), farkli=sum(k['farkli'] for k in KON)))
    print('kontrol (canlı tanım = uygulama)', out['kontrol'])
    # A/B: ileri getiri ve R
    base = {}
    for t in tk:
        c = D[t].Close; f20 = c.shift(-20) / c - 1; f60 = c.shift(-60) / c - 1; oy = (c.index.year // 10) * 10
        for k, g in pd.DataFrame(dict(f20=f20, f60=f60, oy=oy)).iloc[320:].groupby('oy'): base[(t, k)] = (g.f20.mean(), g.f60.mean())
    out['olay'] = {f'{p}:{a}': ozet(g, base) for (p, a), g in OL.groupby(['per', 'tanim'])}
    canli_R = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun'])
    X0 = pd.read_csv(os.path.join(HERE, 'islemler_tsaday.csv.gz'), parse_dates=['gun']); X0 = X0[X0.grup == 'canli']
    out['canli_havuz_R'] = dict(R10=round(float(X0.R10.mean()), 3), R60=round(float(X0.R60.mean()), 3), n=int(len(X0)))
    for k, v in out['olay'].items(): print(k, v['tum'], 'on yıl artı', v['on_yil_arti20'], '/', v['on_yil_say'])
    # C: portföy
    X = canli_R[canli_R.t.isin(D.keys())].reset_index(drop=True); X['rid'] = X.index; X['kay'] = 'canli'
    tp = {g: i for i, g in enumerate(gunler)}
    def havuz(Y, kay, bas):
        Y = Y[(Y.h2p >= 0.10) & (Y.gun.dt.year >= 1993)].copy()
        Y = Y.assign(kaynak=kay, score=0, tp=Y.gun.map(tp), hk=Y.hk.fillna(0.0), rid=np.arange(len(Y)) + bas, kay=kay)
        return Y[['t', 'gun', 'kaynak', 'entry', 'stop', 't1', 't2', 'ref', 'h2p', 'hk', 'dur', 'score', 'tp', 'rid', 'kay']]
    EV = {}
    for p_, pk in (('gunluk', 'g_'), ('haftalik', 'h_')):
        for ad in ('canli', 'taze', 'gizli'):
            Y = OL[(OL.per == p_) & (OL.tanim == ad) & OL.p_gun.notna()].copy()
            Y['gun'] = pd.to_datetime(Y.p_gun); Y['dur'] = Y.p_dur
            EV[pk + ad] = havuz(Y, pk + ad, 10 ** 6 * (len(EV) + 1))
    PLh = havuz(PL, 'plasebo', 9 * 10 ** 7) if len(PL) else PL; PLs = {}; out['plasebo'] = dict(havuz=int(len(PLh)), eksik={})
    for i, (k, v) in enumerate(EV.items()):
        for r in range(3):
            Y, eks = esle(v, PLh, 100 * i + r); out['plasebo']['eksik'][f'{k}·{r}'] = dict(aday=int(len(v)), plasebo=int(len(Y)), eksik=eks)
            PLs[f'plasebo·{k}·{r}'] = Y.assign(rid=Y.rid + 10 ** 6 * (100 * i + r + 1), kay=f'plasebo·{k}·{r}')
    print('plasebo', out['plasebo']['havuz'], {k: v['eksik'] for k, v in out['plasebo']['eksik'].items() if v['eksik']})
    # kendi adayım: negatif uyumsuzluk son 10 işlem gününde görüldüyse canlı AL yok
    NG = OL[(OL.per == 'gunluk') & (OL.tanim == 'negatif')][['t', 'gun']]; ngs = {}
    for t, g in NG.groupby('t'): ngs[t] = np.array(sorted(g.gun.map(tp).dropna().astype(int)))
    def neg_var(r):
        a = ngs.get(r.t); i = tp.get(r.gun)
        if a is None or i is None: return False
        k = np.searchsorted(a, i, side='right'); return k > 0 and i - a[k - 1] <= 10
    X['neg10'] = [neg_var(r) for r in X.itertuples()]
    out['negatif_suzgec'] = dict(pay=round(float(X.neg10.mean()), 4), n=int(X.neg10.sum()))
    TUM = pd.concat([X] + list(EV.values()) + list(PLs.values()), ignore_index=True)
    VAR = {'baz': X, **{f'baz + {k}': pd.concat([X, v], ignore_index=True) for k, v in {**EV, **PLs}.items()}, 'baz − negatif uyumsuzluk': X[~X.neg10]}
    cks = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
    gerek = set(TUM.rid); G = {t: g.to_dict('records') for t, g in TUM.groupby('t')}
    with cf.ProcessPoolExecutor() as ex: ol = [r for L_ in ex.map(PM.olay, [(t, D[t], G[t], cks) for t in G], chunksize=2) for r in L_]
    OLY = pd.DataFrame(ol); OK = OLY[OLY.neden.isna()] if 'neden' in OLY else OLY
    hk = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx = hk.shift(1).to_dict(); kapan = {t: D[t].Close.to_dict() for t in G}
    r2h = lambda k: 0.01; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01
    egri = {}; out['portfoy'] = {}
    for ad, Y in VAR.items():
        for L_, sec, key, rf in (('2h', PM.sec_hafta(Y), '10_1.0_1_1', r2h), ('2a', PM.sec_ay(Y), '60_1.5_0_1', r2a)):
            T_ = sec.merge(OK[OK.sec == key].drop(columns=[c for c in ('sec', 'neden') if c in OK]), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            cv, df_, atl = PM.portfoy(T_, rf, kapan, 0.002, True, irx, gunler)
            egri[(L_, ad)] = cv
            o = dict(secilen=int(len(sec)), aday_secilen=int((sec.kay != 'canli').sum()), islem=int(len(df_)), **PM.rap(cv, egri.get((L_, 'baz'))))
            out['portfoy'][f'{L_} · {ad}'] = o; print(L_, ad, o['A_1993_2009'], o['B_2010_2026'], o.get('nw_t_fark'), 'aday', o['aday_secilen'])
    # D: bugün
    son = gunler[-1]; S = OL[OL.gun >= son - pd.Timedelta(days=21)]
    out['bugun_son_mum'] = {f'{p}:{a}': sorted(x['t'] for x in SM if a in x[p]) for p in ('gunluk', 'haftalik') for a in TANIM}   # son mumda geçerli
    out['son21_gun_gorulen'] = {f'{p}:{a}': sorted(g.t.unique().tolist()) for (p, a), g in S.groupby(['per', 'tanim'])}   # geçmiş olay (bugün geçerli olmayabilir)
    out['ORCL'] = OL[OL.t == 'ORCL'].sort_values('gun').tail(8).assign(gun=lambda z: z.gun.dt.date.astype(str))[['gun', 'per', 'tanim', 'yas', 'f20']].to_dict('records')
    print('ORCL', out['ORCL'])
    yaz_json(out, os.path.join(HERE, 'sonuc_rsi_uyum.json'))
    print('süre sn', round(time.time() - t0))
