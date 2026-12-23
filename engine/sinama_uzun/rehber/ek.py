"""Rehber puanı · ek ölçüm (sonuçlar görüldükten SONRA eklendi, ön kayıtta yok): iki puanı tek sayıda karıştırmak yerine paranın yarısı fs2 listesi, yarısı rehber listesi.
Kullanım: python ek.py VERI_KLASORU {biz|sp} CIKTI_KLASORU"""
import os, importlib.util, numpy as np, pandas as pd
_s = importlib.util.spec_from_file_location('rehber_sinama', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sinama.py')); m = importlib.util.module_from_spec(_s); _s.loader.exec_module(m); M, S, v = m.M, m.S, m.v

if __name__ == '__main__':
    uy = m.uy; g = lambda p: uy & np.isfinite(p); spy = pd.Series(v.spy, index=v.gun).pct_change()[v.gun >= M.BAS]; ea = M.esit(v, uy)
    T = S.B(m.fs0, uy)[0]; p1 = m.rp(m.o0['puan']); H = S.B(p1, g(p1))[0]; ay = T.index.to_period('M'); yar = []
    for _, i in pd.Series(range(len(T))).groupby(np.asarray(ay)):      # ay başında yarı yarıya eşitlenir (iki kol arası aktarım maliyeti yok sayıldı)
        a, b = (1 + T.iloc[i]).cumprod(), (1 + H.iloc[i]).cumprod(); w = (a + b) / 2; yar.append(w / w.shift(1).fillna(1) - 1)
    r = pd.concat(yar); X = pd.DataFrame([M.satir('fs2 listesi + rehber listesi, yarı para', r, {'ea': ea, 'spy': spy, 'tb': T})]); X.to_csv(f'{m.CIK}/ek_{m.GRUP}.csv', index=False, float_format='%.4f')
    print(m.GRUP, X[[c for c in X if c.endswith(('_yil', '_dus', 'ea_fark', 'ea_t', 'spy_t', 'tb_fark', 'tb_t'))]].round(2).to_dict('records')[0], 'aylık fark korelasyonu', round(float((M.aylik(T) - M.aylik(ea)).corr(M.aylik(H) - M.aylik(ea))), 2))
