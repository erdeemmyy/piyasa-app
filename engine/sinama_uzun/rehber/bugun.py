"""Rehber puanı · 4. adım: origin/main'deki Haftalık öneriler ve Ana liste hisselerine bugün uygular. Kullanım: python bugun.py VERI_KLASORU CIKTI_KLASORU"""
import os, sys, importlib.util, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(os.path.dirname(HERE)); V, CIK = sys.argv[1], os.path.abspath(sys.argv[2])


def yukle(ad):
    s = importlib.util.spec_from_file_location('rehber_' + ad, os.path.join(HERE, ad + '.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


if __name__ == '__main__':
    import yfinance as yf
    R, I = yukle('puan'), yukle('indir'); from wl_fund import ADR
    h, a = I.listeler(); T = list(dict.fromkeys(h + a)); C = pd.read_pickle(f'{V}/rehber_sec.pkl')
    p = yf.download(T, period='3mo', auto_adjust=False, actions=True, group_by='ticker', progress=False, threads=True); s2 = yf.download(T, period='8y', interval='1mo', auto_adjust=False, actions=True, group_by='ticker', progress=False, threads=True); L = []
    for t in T:
        q = dict(t=t, haftalik=t in h, ana=t in a, px=float(p[t]['Close'].dropna().iloc[-1]), px_gun=str(p[t]['Close'].dropna().index[-1].date()), finans=bool(t in C and R.finans(C[t]['sic'])))
        if t in C:
            bol = [(str(x.date()), float(k)) for z in (s2, p) for x, k in z[t]['Stock Splits'].dropna().items() if k > 0 and (k >= 1.2 or k <= .84)]; bol = list({(round(k, 3), x[:7]): (x, k) for x, k in bol}.values())
            H = R.hazirla(C[t]['g']); gun = sorted({r[0] for v in H.values() for z in v.values() for r in z}); x = R.ozet(t, H, gun[-1], bol) if gun else None; q['son_dosya'] = gun[-1] if gun else ''
            if x:
                k = 1.0
                for g, z in bol:
                    if g > x['filed']: k *= z
                q |= {i: j for i, j in x.items() if i != 't'}; q['mc'] = x['hs0'] * k * q['px'] / ADR.get(t, 1)
        L.append(q)
    X = pd.DataFrame(L); o, o1 = R.olcut(X, X.mc.values), R.olcut(X, X.mc.values, True)
    for k in ('puan', 'roic', 'fcf_marj', 'borc_favok', 'hisse_artis', 'b_nakit', 'b_borc', 'b_hisse', 'bayrak'): X['r_' + k] = o[k]
    X['r_puan_peg'], X['r_peg'] = o1['puan'], o1['peg']; X['zararda'] = X.ni0 <= 0; X.loc[X.finans, ['r_puan', 'r_puan_peg']] = float('nan'); X.loc[X.finans, 'r_bayrak'] = False
    X.drop(columns=[c for c in X if c[:-1] in ('rev', 'oi', 'ni', 'oz', 'nakit', 'borc', 'fcf', 'hs') or c == 'filed']).to_csv(f'{CIK}/bugun.csv', index=False, float_format='%.2f')
    print('fiyat günü', X.px_gun.unique(), 'puanlanan', X.r_puan.notna().sum())
    for ad, m in (('Haftalık', X.haftalik), ('Ana liste', X.ana)):
        D = X[m]; f = lambda k: list(D.t[k.reindex(D.index).fillna(False).astype(bool)])
        for e in ('r_puan', 'r_puan_peg'): print(ad, len(D), e, '| >=80', len(f(D[e] >= 80)), f(D[e] >= 80), '| 65-80', len(f((D[e] >= 65) & (D[e] < 80))), '| 50-65', len(f((D[e] >= 50) & (D[e] < 65))), '| <50', len(f(D[e] < 50)), f(D[e] < 50))
        for e in ('r_bayrak', 'r_b_nakit', 'r_b_borc', 'r_b_hisse', 'finans'): print('  ', e, len(f(D[e])), f(D[e]))
        print('   puansız', f(D.r_puan.isna() & ~D.finans), '| zararda', len(f(D.zararda)), f(D.zararda))
    print(X[['t', 'son', 'son_dosya', 'mc', 'r_puan', 'r_puan_peg', 'r_roic', 'r_fcf_marj', 'r_borc_favok', 'r_hisse_artis', 'r_peg', 'r_bayrak']].round(1).to_string())
