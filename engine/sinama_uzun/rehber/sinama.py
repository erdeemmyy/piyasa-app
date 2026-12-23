"""Rehber puanı · 3. adım: kollar (ON_KAYIT.md). Kullanım: python sinama.py VERI_KLASORU {biz|sp} CIKTI_KLASORU"""
import os, sys, json, importlib.util, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); PLAN = os.path.join(os.path.dirname(HERE), 'plan')
V, GRUP, CIK = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])


def yukle(ad, yol):
    s = importlib.util.spec_from_file_location(ad, yol); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


R = yukle('rehber_puan', os.path.join(HERE, 'puan.py'))
_c = os.getcwd(); sys.path.insert(0, PLAN); S = yukle('plan_sinama', os.path.join(PLAN, 'sinama.py')); os.chdir(_c); M = S.M; v = S.v
X = pd.read_pickle(f'{V}/rehber_temel.pkl'); X = X[(X.filed <= '2026-12-18') & X.t.isin(v.ix)].copy(); X['fd'] = pd.to_datetime(X.filed); X['sn'] = pd.to_datetime(X.son)
kol = [c for c in X.columns if c not in ('t', 'filed', 'son', 'fin', 'fd', 'sn')]; F = {c: np.full((v.nH, len(v.T)), np.nan) for c in kol}; fin = np.zeros(len(v.T), bool)
C = pd.read_pickle(f'{V}/rehber_sec.pkl')
for k, t in enumerate(v.T): fin[k] = t in C and R.finans(C[t]['sic'])
bk = np.ones((v.nH, len(v.T)))      # dosyalamadan sonraki bölünme çarpanı
for t, x in X.groupby('t'):
    k = v.ix[t]; x = x.sort_values(['fd', 'sn']); j = np.searchsorted(x.fd.values, v.H.values, side='right') - 1; ok = np.flatnonzero(j >= 0); ok = ok[(v.H[ok] - x.sn.values[j[ok]]).days <= 200]; jj = j[ok]
    for c in kol: F[c][ok, k] = x[c].values.astype(float)[jj]
    for a, z in v.bol[t]:
        if z >= 1.2 or z <= .84: m = (x.fd.values[jj] < np.datetime64(a)) & (v.H[ok] >= a); bk[ok[m], k] *= z
mc = F['hs0'] * bk * v.ham[v.hg]
o0, o1 = R.olcut(F, mc), R.olcut(F, mc, True); fs0 = v.fs2(); uy = np.isfinite(fs0) & S.yz & ~fin; bay = o0['bayrak']
rp = lambda p: np.where(uy, p, np.nan); yuz = S.pr(rp(o0['puan']), uy) * 100; mix = .5 * fs0 + .5 * yuz

if __name__ == '__main__':
    spy = pd.Series(v.spy, index=v.gun).pct_change()[v.gun >= M.BAS]; ea = M.esit(v, uy); pv = lambda p: uy & np.isfinite(p); ea_p = M.esit(v, pv(o0['puan']))
    K = {'T · fs2 (taban)': S.B(fs0, uy), '1a · rehber, PEG yok': S.B(rp(o0['puan']), pv(o0['puan'])), '1b · rehber, PEG var': S.B(rp(o1['puan']), pv(o1['puan'])), '2 · fs2 + rehber': S.B(mix, pv(mix)),
         '3 · fs2, kırmızı bayrak elendi': S.B(np.where(bay, np.nan, fs0), uy & ~bay), 'TA · canlı çekirdek (taban)': S.A(fs0, uy), '3A · canlı çekirdek, kırmızı bayrak elendi': S.A(fs0, uy & ~bay, cik=bay)}
    L = [M.satir('SPY', spy, {'ea': ea}), M.satir('Eşit tut (finans hariç)', ea, {'spy': spy}), M.satir('Eşit tut (rehber puanı olanlar)', ea_p, {'spy': spy, 'ea': ea})]
    for ad, (r, o) in K.items():
        k = {'ea': ea, 'spy': spy}; tb = 'TA · canlı çekirdek (taban)' if 'A ·' in ad[:4] else 'T · fs2 (taban)'
        if ad != tb: k['tb'] = K[tb][0]
        L.append(M.satir(ad, r, k, o))
    D = pd.DataFrame(L); D.to_csv(f'{CIK}/sonuc_{GRUP}.csv', index=False, float_format='%.4f')
    pd.set_option('display.width', 250); print(D[[c for c in D if c in ('ad', 'devir', 'hisse') or any(c.endswith(z) for z in ('_yil', '_dus', 'ea_fark', 'ea_t', 'spy_fark', 'spy_t', 'tb_fark', 'tb_t', 'tb_p'))]].round(2).T.to_string())
    # uyarı olarak: çeyrek sonlarında bayraklı / bayraksız ve puan dilimleri, sonraki 252 işlem günü
    G = v.gun; q = [i for i in range(v.nH) if v.H[i] >= M.BAS and (i + 1 == v.nH or v.H[i + 1].quarter != v.H[i].quarter) and v.hg[i] + 252 < len(G)]; sat = []
    grup = {'bayraklı': bay, 'bayraksız': ~bay, 'nakit bayrağı': o0['b_nakit'], 'borç bayrağı': o0['b_borc'], 'hisse artışı bayrağı': o0['b_hisse'], 'rehber ≥80': o0['puan'] >= 80, 'rehber <50': o0['puan'] < 50}
    for i in q:
        d = v.hg[i]; y = v.C[d + 1:d + 253]; e = v.C[d]; son = pd.DataFrame(y).ffill().values[-1] / e - 1; m = uy[i] & np.isfinite(son); z = dict(tarih=v.H[i])
        for g, b in grup.items(): w = m & b[i]; z |= {f'{g}|n': int(w.sum()), f'{g}|dus40': np.mean(son[w] < -.4) * 100 if w.sum() >= 5 else np.nan, f'{g}|get': son[w].mean() * 100 if w.sum() >= 5 else np.nan, f'{g}|ortanca': np.median(son[w]) * 100 if w.sum() >= 5 else np.nan}
        z['evren|get'] = son[m].mean() * 100; sat.append(z)
    Q = pd.DataFrame(sat); Q.to_csv(f'{CIK}/uyari_{GRUP}.csv', index=False, float_format='%.3f'); U = []
    for g in grup:
        ref = 'bayraksız' if g != 'bayraksız' else 'bayraklı'; dk = (Q[f'{g}|dus40'] - Q[f'{ref}|dus40']).dropna(); dg = (Q[f'{g}|get'] - Q['evren|get']).dropna()
        U.append(dict(grup=g, n_ort=Q[f'{g}|n'].mean(), ceyrek=len(dk), dus40=Q[f'{g}|dus40'].mean(), kat=Q[f'{g}|dus40'].mean() / Q[f'{ref}|dus40'].mean(), dus40_t=M.nw(dk, 4), getiri=Q[f'{g}|get'].mean(), ortanca=Q[f'{g}|ortanca'].mean(), evrene_fark=dg.mean(), fark_t=M.nw(dg, 4)))
    U = pd.DataFrame(U); U.to_csv(f'{CIK}/uyari_ozet_{GRUP}.csv', index=False, float_format='%.3f'); print(U.round(2).to_string())
    ka = lambda b: float(np.nanmean((b & uy)[30:].sum(1) / uy[30:].sum(1)) * 100); k_ = dict(evren_ort=float(uy[30:].sum(1).mean()), finans=int(fin.sum()), puan_var=ka(np.isfinite(o0['puan'])), bayrakli=ka(bay), nakit=ka(o0['b_nakit']), borc=ka(o0['b_borc']), hisse=ka(o0['b_hisse']), seksen_ustu=ka(o0['puan'] >= 80), elli_alti=ka(o0['puan'] < 50))
    json.dump(k_, open(f'{CIK}/kapsam_{GRUP}.json', 'w'), indent=1); print(k_)
