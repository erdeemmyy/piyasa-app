"""Uzun vade test planı · sınamalar. Kullanım: python sinama.py VERI_KLASORU {biz|sp} CIKTI_KLASORU [MC_SAYISI]
İki taban, her varyantta tek şey değişir:
 A = canlı çekirdek kural (longterm.update'in fs2 kısmı): fs2≥70 gir, puan 0,6·fs2+0,4·teknik, fiyat ≥ 0,85×SMA200, teyitli ayı formasyonu yok, SPY<SMA200 iken kademe şartı,
     sektörden ≤3, haftada ≤3 rotasyon (fark ≥10), fs2<40 / stop / en üst hedef çıkışı, 20 hisse. (G1/G4/G2/G5 yerleri yok: onlar madde 6.)
 B = saf fs2: her hafta en yüksek fs2'li 20, sırası 40'ın dışına düşen çıkar; trend, stop, hedef, sektör sınırı yok.
Kıyas: aynı uygun hisselerin eşit ağırlıklı tut-beklesi (EA), SPY, aynı düzende rastgele puan."""
import os, sys, json, multiprocessing as mp, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor as M

Vd, GRUP, CIK = sys.argv[1], sys.argv[2], sys.argv[3]; MC = int(sys.argv[4]) if len(sys.argv) > 4 else 200
v = M.Veri(Vd, GRUP); os.makedirs(CIK, exist_ok=True)
yz = ~v.yaz; spy200 = pd.Series(v.spy).rolling(200).mean().values; ust = (v.spy > spy200)[v.hg]; px = v.C[v.hg]; s200 = v.s200[v.hg]; mom = v.mom[v.hg]
pr = lambda x, m=None, yuk=True: pd.DataFrame(x if m is None else np.where(m, x, np.nan)).rank(axis=1, pct=True, ascending=yuk).values
with np.errstate(all='ignore'): taban85 = px >= 0.85 * s200


def A(fs, uy, taban=None, ek=None, cik=None, puan=None, **k):
    """uy: seçilebilir hisse maskesi; ek: ek giriş şartı; cik: ek çıkış."""
    tb = taban85 if taban is None else taban
    with np.errstate(invalid='ignore'): g = (fs >= 70) & uy & tb & ~v.ayi & v.kad & (v.bolge | ust[:, None]); c = fs < 40
    if ek is not None: g = g & ek
    if cik is not None: c = c | cik; g = g & ~cik
    p = np.where(np.isfinite(fs), 0.6 * fs + 0.4 * v.tsk, np.nan) if puan is None else puan
    return M.kos(v, p, g, c, **k)


def B(fs, uy, ek=None, cik=None, bant=40, N=20, **k):
    g = uy & np.isfinite(fs)
    if ek is not None: g = g & ek
    if cik is not None: g = g & ~cik
    s = np.where(uy, fs, np.nan); sr = pd.DataFrame(s).rank(axis=1, ascending=False).values.copy()
    if ek is not None:      # sıra yalnız süzgeci geçenler arasında sayılır; süzgeçten düşen üye, puanı yettiği sürece kalır (süzgeç giriş şartıdır)
        for i in range(len(s)): q = np.sort(s[i][g[i]]); sr[i] = np.where(np.isfinite(s[i]), len(q) - np.searchsorted(q, s[i], side='right') + 1, np.nan)
    return M.kos(v, s, g, cik, N=N, sek_azami=k.pop('sek_azami', 0), rot_azami=0, tutma_sira=bant, sira=sr, stop=False, hedef=False, **k)


# --- temel tanımlar
F0 = v.F; fs0 = v.fs2(); uy0 = np.isfinite(fs0) & yz; D0 = v.deger(F0, bolunme=False)
with np.errstate(all='ignore'):
    mc, ev = D0['mc'], D0['ev']; yat = F0['equity_t'] + np.nan_to_num(F0['debt_t']) - np.nan_to_num(F0['cash_t']); roic = np.where(yat > 0, 0.79 * F0['oi_ttm'] / yat * 100, np.where(F0['oi_ttm'] > 0, 999, -999.)); roic[~np.isfinite(F0['oi_ttm']) | ~np.isfinite(F0['equity_t'])] = np.nan
    fcfy = F0['fcf2_ttm'] / mc * 100; nb = np.nan_to_num(F0['debt_t']) - np.nan_to_num(F0['cash_t']); ebd = F0['oi_ttm'] + F0['da_ttm']; bE = np.where(nb <= 0, 0, np.where(ebd > 0, nb / ebd, np.where(np.isfinite(ebd), 999, np.nan)))
    fk = np.where(np.nan_to_num(F0['debt_t']) <= 0, 999, F0['oi_ttm'] / F0['faiz_ttm']); boz = F0['debt_t'] / F0['equity_t']; b3 = ((F0['rev_ttm'] / F0['rev_ttm_3y']) ** (1 / 3) - 1) * 100
    bos = lambda x: ~np.isfinite(x)      # verisi eksik olan elenmez: süzgeç yalnız kötü olduğu BİLİNENİ eler ('sıkı' varyantta eksik de elenir)
    s_roic, s_fcf, s_borc, s_faiz = roic >= 12, fcfy > 0, bE < 3, fk > 4
    q_roic, q_fcf, q_borc, q_faiz = s_roic | bos(roic), s_fcf | bos(fcfy), s_borc | bos(bE), s_faiz | bos(fk)
    q_rehber = q_roic & q_fcf & ((F0['fcf2_ttm'] > F0['fcf2_1y']) | bos(F0['fcf2_ttm'] - F0['fcf2_1y'])) & (np.nan_to_num(boz) < 1) & (F0['equity_t'] > 0) & ((b3 > 10) | bos(b3)) & (mc > 2e9)
    # tez bozulması (rehber 5.2)
    t_sat = F0['rev_ttm'] <= F0['rev_ttm_1y']; t_borc = (F0['debt_t'] > 1.5 * F0['debt_1y']) & (F0['debt_t'] > 0.1 * F0['rev_ttm']); t_fcf = (F0['fcf2_ttm'] < 0) & (F0['fcf2_1y'] > 0)
    dvm = pd.DataFrame(v.dv); akis = (dvm.rolling(63).mean() / dvm.shift(63).rolling(189).mean()).values[v.hg] >= 1.3
    u200, m0, m50 = px > s200, mom > 0, pr(mom, uy0) > .5
kucuk = pr(mc, uy0) <= .5; fs_kal = 25 * (pr(D0['evs'], uy0, False) + pr(F0['yoy'], uy0) + pr(roic, uy0) + pr(fcfy, uy0)); fs_mom = 50 * (pr(fs0, uy0) + pr(mom, uy0)); fs_mf = 100 / 3 * (pr(fs0, uy0) + pr(mom, uy0) + pr(fcfy, uy0))
uyd = lambda f: (np.isfinite(f) & yz)
fsc = v.fs2(bolunme=True, taze=True)

def alt_fs(kind):
    if kind == 'g1': return v.fs2(v.oku(gecikme=1))
    if kind == 'g5': return v.fs2(v.oku(gecikme=5))
    if kind == 'don': return v.fs2(v.oku(donem_sonu=True))
    if kind == 'rev': return v.fs2(v.oku('temel_revize.pkl'))
    if kind == 'bol': return v.fs2(bolunme=True)
    if kind == 'taze': return v.fs2(taze=True)
    if kind == 'temiz': return fsc
    if kind == 'tek': return v.fs2({**F0, 'yoy': F0['yoy_canli'], 'rev_ttm': F0['rev_ttm_canli']})

W = {}      # ad: (taban, madde, fonksiyon, kıyaslanan varyant)
def ekle(ad, t, m, f, kars='TABAN'): W[f'{t} · {ad}'] = (t, m, f, f'{t} · {kars}')
ekle('TABAN', 'A', 0, lambda: A(fs0, uy0)); ekle('TABAN', 'B', 0, lambda: B(fs0, uy0))
for ad, k in (('dosyalama + 1 gün', 'g1'), ('dosyalama + 5 gün', 'g5'), ('İLERİ BAKMALI: çeyrek bitince biliniyor', 'don'), ('İLERİ BAKMALI: sonradan düzeltilmiş değerler', 'rev'), ('bölünme düzeltmesi', 'bol'), ('eski bilanço kalemi taşınmaz', 'taze'), ('ikisi birden (temiz veri)', 'temiz'), ('gelir tek etiket (canlı okuma)', 'tek')):
    for t, f in (('A', A), ('B', B)): ekle(ad, t, 2, lambda f=f, k=k: (lambda x: f(x, uyd(x)))(alt_fs(k)))
for ad, q in (('ROIC ≥ %12', q_roic), ('serbest nakit > 0', q_fcf), ('serbest nakit getirisi ≥ %4', (fcfy >= 4) | bos(fcfy)), ('net borç/FAVÖK < 3', q_borc), ('faiz karşılama > 4', q_faiz), ('ROIC + nakit + borç birlikte', q_roic & q_fcf & q_borc), ('aynısı, verisi eksik olan da elenir', s_roic & s_fcf & s_borc), ('rehberin süzgeci (ROIC, artan nakit, B/Ö<1, 3y büyüme>%10, >2 mlr $)', q_rehber),
              ('küçük yarı (erdem ölçütü)', kucuk), ('piyasa değeri < 10 mlr $', mc < 1e10), ('büyük yarı', ~kucuk), ('para akışı ≥ 1,3 kat', akis)):
    for t, f in (('A', A), ('B', B)): ekle(ad, t, 3, lambda f=f, q=q: f(fs0, uy0, ek=q))
ekle('puana ROIC + nakit getirisi eklendi', 'B', 3, lambda: B(fs_kal, uy0))
ekle('yazılım dahil', 'A', 3, lambda: A(fs0, np.isfinite(fs0))); ekle('yazılım dahil', 'B', 3, lambda: B(fs0, np.isfinite(fs0)))
hep = np.ones_like(uy0)
for ad, q in (('trend şartı yok', hep), ('SMA200 üstü', u200), ('12-1 momentum > 0', m0), ('momentum üst yarı', m50), ('SMA200 üstü + momentum > 0', u200 & m0)): ekle(ad, 'A', 4, lambda q=q: A(fs0, uy0, taban=q))
for ad, q in (('0,85×SMA200 tabanı', taban85), ('SMA200 üstü', u200), ('12-1 momentum > 0', m0), ('momentum üst yarı', m50)): ekle(ad, 'B', 4, lambda q=q: B(fs0, uy0, ek=q))
ekle('SMA200 altına inince de çık', 'B', 4, lambda: B(fs0, uy0, cik=~u200)); ekle('SMA200 altına inince de çık', 'A', 4, lambda: A(fs0, uy0, cik=~u200))
for x in (5, 15, 20, 30): ekle(f'rotasyon eşiği {x}', 'A', 5, lambda x=x: A(fs0, uy0, rot_fark=x))
ekle('rotasyon yok', 'A', 5, lambda: A(fs0, uy0, rot_azami=0))
for h in (13, 26, 52): ekle(f'en az {h} hafta tut (rotasyon için)', 'A', 5, lambda h=h: A(fs0, uy0, min_tut=5 * h))
for x in (20, 30, 60, 80, 120): ekle(f'tampon: sıra {x} dışına düşünce çık', 'B', 5, lambda x=x: B(fs0, uy0, bant=x))
for h in (26, 52): ekle(f'en az {h} hafta tut', 'B', 5, lambda h=h: B(fs0, uy0, min_tut=5 * h))
for t, f in (('A', A), ('B', B)):
    for ad, k in (('serbest ağırlık, tavan yok', {}), ('hisse %20 + sektör %20, 3 ayda bir', dict(tavan=.2, stavan=.2)), ('hisse %15 + sektör %15, 3 ayda bir', dict(tavan=.15, stavan=.15)), ('hisse %20 + sektör %20, 6 ayda bir', dict(tavan=.2, stavan=.2, tavan_ay=6)), ('yalnız hisse %15, 3 ayda bir', dict(tavan=.15)), ('yalnız hisse %10, 3 ayda bir', dict(tavan=.10))):
        ekle(ad, t, 7, lambda f=f, k=k: f(fs0, uy0, agirlik=1, **k), 'serbest ağırlık, tavan yok' if k else 'TABAN')
    for ad, q in (('tez: satış büyümesi durdu → çık', t_sat), ('tez: borç hızla arttı → çık', t_borc), ('tez: nakit akışı eksiye döndü → çık', t_fcf), ('tez: üçünden biri → çık', t_sat | t_borc | t_fcf)):
        ekle(ad, t, 7, lambda f=f, q=q: f(fs0, uy0, cik=q))
# kendi adaylarım
ekle('hedefte satma yok', 'A', 8, lambda: A(fs0, uy0, hedef=False)); ekle('stop yok', 'A', 8, lambda: A(fs0, uy0, stop=False)); ekle('stop da hedef de yok', 'A', 8, lambda: A(fs0, uy0, stop=False, hedef=False))
ekle('teknik puan yok (yalnız fs2)', 'A', 8, lambda: A(fs0, uy0, puan=fs0)); ekle('sektör sınırı yok', 'A', 8, lambda: A(fs0, uy0, sek_azami=0)); ekle('sektörden en çok 3', 'B', 8, lambda: B(fs0, uy0, sek_azami=3))
ekle('stop/hedef yok + rotasyon yok', 'A', 8, lambda: A(fs0, uy0, stop=False, hedef=False, rot_azami=0)); ekle('stop/hedef yok + temiz veri', 'A', 8, lambda: A(fsc, uyd(fsc), stop=False, hedef=False))
ekle('fs2 + momentum', 'B', 8, lambda: B(fs_mom, uy0)); ekle('fs2 + momentum + nakit getirisi', 'B', 8, lambda: B(fs_mf, uy0)); ekle('yalnız momentum', 'B', 8, lambda: B(100 * pr(mom, uy0), uy0 & np.isfinite(mom)))
for n in (30, 40): ekle(f'{n} hisse', 'B', 8, lambda n=n: B(fs0, uy0, N=n, bant=2 * n)); ekle(f'{n} hisse', 'A', 8, lambda n=n: A(fs0, uy0, N=n, sek_azami=round(3 * n / 20)))


def ar(x):
    """yüzdeliklerin haftadan haftaya korelasyonu (rastgele puan aynı kalıcılıkta üretilsin diye)"""
    a, b = x[:-1].ravel(), x[1:].ravel(); m = np.isfinite(a) & np.isfinite(b); return np.corrcoef(a[m], b[m])[0, 1]
R1, R2, R3 = ar(pr(D0['evs'], uy0)), ar(pr(F0['yoy'], uy0)), ar(v.tsk)


def gizil(g, r):
    e = g.standard_normal(uy0.shape).astype(np.float32); z = e.copy(); c = np.sqrt(1 - r * r)
    for i in range(1, len(z)): z[i] = r * z[i - 1] + c * e[i]
    return z


def rastgele(i):
    """aynı kural düzeni, bilgisiz puan: fs2'nin iki parçası ve teknik puan aynı kalıcılıkta rastgele seriyle değişir."""
    g = np.random.default_rng(1000 + i); fin = np.isfinite(fs0); f = 50 * (pr(gizil(g, R1), fin) + pr(gizil(g, R2), fin)); q = pr(gizil(g, R3), fin); ts = np.nanquantile(v.tsk, np.clip(np.nan_to_num(q, nan=.5), 0, 1))
    o = {}
    p = np.where(fin, .6 * f + .4 * ts, np.nan)
    for t, (r, _) in (('A', A(f, uy0, puan=p)), ('B', B(f, uy0)), ('A2', A(f, uy0, puan=p, stop=False, hedef=False))): o[t] = [M.cagr(r[a:b]) for a, b in M.DONEM.values()] + [M.dusus(r)]
    return o


def is_(ad): r, o = W[ad][2](); return ad, r, o


if __name__ == '__main__':
    spy = pd.Series(v.spy, index=v.gun).pct_change()[v.gun >= M.BAS]; ea = M.esit(v, uy0); A(fs0, uy0, faz=[0])      # numba önbelleği
    gec = {'veri_var_roic': float((np.isfinite(roic) & uy0)[30:].sum() / uy0[30:].sum()), 'veri_var_fcf': float((np.isfinite(fcfy) & uy0)[30:].sum() / uy0[30:].sum()), 'veri_var_faiz': float((np.isfinite(fk) & uy0)[30:].sum() / uy0[30:].sum())} | {k: float(np.nanmean((q & uy0)[30:].sum(1) / uy0[30:].sum(1))) for k, q in dict(roic=q_roic, fcf=q_fcf, borc=q_borc, faiz=q_faiz, rehber=q_rehber, tez_sat=t_sat, tez_borc=t_borc, tez_fcf=t_fcf).items()}
    with mp.get_context('fork').Pool(int(os.environ.get('CPU', '4'))) as pool:
        S = {ad: (r, o) for ad, r, o in pool.imap_unordered(is_, list(W))}
        print('varyantlar bitti', len(S), flush=True); mcr = pool.map(rastgele, range(MC), chunksize=4)
    satirlar = [M.satir('SPY', spy, {'ea': ea}), M.satir('Eşit ağırlıklı evren (EA)', ea, {'spy': spy})]
    for ad in W:
        r, o = S[ad]; t, m, _, kr = W[ad]; k = {'ea': ea, 'spy': spy}
        if m: k['tb'] = S[kr][0]
        satirlar.append({**M.satir(ad, r, k, o), 'madde': m, 'taban': t})
    # çoklu deneme düzeltmesi: tüm varyantların tabanına göre aylık farkında en büyük |t| (White gerçeklik denetimi türü)
    for dn, (a, b) in M.DONEM.items():
        ad_ = [x for x in W if W[x][1] not in (0,) and 'İLERİ' not in x]; dm = np.array([(np.log1p(M.aylik(S[x][0][a:b])) - np.log1p(M.aylik(S[W[x][3]][0][a:b]))).values for x in ad_]); s = dm.std(1); ok = s > 1e-9; dm, s = dm[ok], s[ok]; n = dm.shape[1]
        I = M.blok(n); mk = np.zeros(len(I)); c = dm - dm.mean(1, keepdims=True)
        for i in range(len(dm)): mk = np.maximum(mk, np.abs(c[i][I].mean(1)) / s[i])
        for x, z in zip([x for x, y in zip(ad_, ok) if y], np.abs(dm.mean(1)) / s): next(q for q in satirlar if q['ad'] == x)[f'{dn[2:4]}_p_coklu'] = float((mk >= z).mean())
    X = pd.DataFrame(satirlar); X.to_csv(f'{CIK}/sonuc_{GRUP}.csv', index=False, float_format='%.4f'); pd.concat({k: r for k, (r, _) in S.items()} | {'SPY': spy, 'EA': ea}, axis=1).astype('float32').to_pickle(f'{Vd}/gunluk_{GRUP}.pkl')
    mal = {}
    for c in (.002, .005, .01):
        e_ = M.esit(v, uy0, c); mal[f'%{c * 100:.1f}'] = {'EA': M.cagr(e_)} | {n: M.cagr(f(c)[0]) for n, f in {'A taban': lambda c: A(fs0, uy0, maliyet=c), 'A rotasyon eşiği 20': lambda c: A(fs0, uy0, rot_fark=20, maliyet=c), 'A rotasyon yok': lambda c: A(fs0, uy0, rot_azami=0, maliyet=c), 'A en az 26 hafta': lambda c: A(fs0, uy0, min_tut=130, maliyet=c),
            'B taban (40)': lambda c: B(fs0, uy0, maliyet=c), 'B tampon 60': lambda c: B(fs0, uy0, bant=60, maliyet=c), 'B tampon 80': lambda c: B(fs0, uy0, bant=80, maliyet=c), 'B en az 52 hafta': lambda c: B(fs0, uy0, min_tut=260, maliyet=c)}.items()}
    lk = v.likit; v.likit = np.ones_like(lk); fl = v.fs2(); ul = np.isfinite(fl); r_, e_ = B(fl, ul)[0], M.esit(v, ul); v.likit = lk      # eski sınamaya köprü: likidite sınırı yok, yazılım dahil
    kopru = dict(B=M.cagr(r_), EA=M.cagr(e_), t=M.kiyas(r_, e_)['t'])
    o = dict(maliyet=mal, kopru_likiditesiz=kopru, mc={}, ar=[R1, R2, R3], gecen_pay=gec, evren={str(v.H[i].date()): int(uy0[i].sum()) for i in range(30, v.nH, 52)})
    for t, tn in (('A', 'A · TABAN'), ('B', 'B · TABAN'), ('A2', 'A · stop da hedef de yok')):
        q = np.array([x[t] for x in mcr]); r = S[tn][0]
        o['mc'][t] = {dn: dict(kural=M.cagr(r[a:b]), ort=q[:, j].mean(), alt=np.percentile(q[:, j], 2.5), ust=np.percentile(q[:, j], 97.5), p=float((1 + (q[:, j] >= M.cagr(r[a:b])).sum()) / (1 + len(q)))) for j, (dn, (a, b)) in enumerate(M.DONEM.items())} | dict(dusus_ort=q[:, 2].mean(), n=len(q))
        if t == 'A2': continue
        kt = S[f'{t} · TABAN'][1]['katki']; ii = np.argsort(-kt)[:3]; fs = fs0.copy(); fs[:, ii] = np.nan; r2, _ = (A if t == 'A' else B)(fs, uy0 & np.isfinite(fs)); o[f'en_iyi3_cikinca_{t}'] = dict(hisse=[v.T[i] for i in ii], yil=M.cagr(r2), fark_ea=M.cagr(r2) - M.cagr(ea))
        o[f'donem_{t}'] = {f'{a}-{b}': M.cagr(r[str(a):str(b)]) - M.cagr(ea[str(a):str(b)]) for a, b in ((2011, 2014), (2015, 2018), (2019, 2022), (2023, 2026))}
    json.dump(o, open(f'{CIK}/ozet_{GRUP}.json', 'w'), ensure_ascii=False, indent=1, default=float); print(json.dumps(o, ensure_ascii=False, indent=1, default=float))
