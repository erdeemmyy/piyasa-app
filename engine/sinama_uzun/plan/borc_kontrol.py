"""Borç okuması kontrolü. sinama.py'nin süzgeçleri borcu yalnız son bilanço tarihinden okur (debt_t); şirket borcu listemizde olmayan bir SEC etiketiyle
yazıyorsa (CVS, RTX, KO...) borç 0 sayılıyordu. Burada etkilenen varyantlar iki ayrı okumayla yeniden koşulur:
 doldur = güncel kalem yoksa canlı kodun taşıdığı eski değer; canli = her zaman canlı kodun değeri.
Kullanım: python borc_kontrol.py VERI_KLASORU {biz|sp} CIKTI_KLASORU {doldur|canli}"""
import os, sys, multiprocessing as mp, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motor as M

if len(sys.argv) != 5 or sys.argv[4] not in ('doldur', 'canli'): sys.exit(__doc__)
VERI, GRUP, CIK, MOD = sys.argv[1:5]; _ilk = M.Veri.__init__


def _init(s, *a, **k):
    _ilk(s, *a, **k)
    for c in ('debt', 'cash'):
        t = s.F[f'{c}_t']; s.F[f'{c}_t'] = np.where(np.isfinite(t), t, s.F[c]) if MOD == 'doldur' else s.F[c].copy()


M.Veri.__init__ = _init; sys.argv = [sys.argv[0], VERI, GRUP, CIK]
import sinama as S

ARA = ('TABAN', 'eski bilanço kalemi', 'ikisi birden', 'ROIC', 'net borç', 'faiz', 'aynısı', 'rehber', 'borç hızla', 'üçünden biri', 'temiz veri', 'stop da hedef de yok')
if __name__ == '__main__':
    L = [a for a in S.W if any(x in a for x in ARA)]; S.A(S.fs0, S.uy0, faz=[0])
    with mp.get_context('fork').Pool(int(os.environ.get('CPU', '4'))) as p: R = {a: r for a, r, _ in p.imap_unordered(S.is_, L)}
    esk = pd.read_csv(f'{CIK}/sonuc_{GRUP}.csv').set_index('ad'); a0, b0 = M.DONEM[list(M.DONEM)[0]]; out = []
    for a in L:
        r, tb = R[a][a0:b0], R[S.W[a][3]][a0:b0]
        q = dict(ad=a, okuma=MOD, yil=M.cagr(r), dusus=M.dusus(r), eski_fark=esk.loc[a, '11_tb_fark'])
        if S.W[a][1]: k = M.kiyas(r, tb); q |= dict(fark=k['fark'], t=k['t'])
        out.append(q)
    X = pd.DataFrame(out); X.to_csv(f'{CIK}/borc_{GRUP}_{MOD}.csv', index=False, float_format='%.4f'); print(X.round(2).to_string())
