"""Sınama 38 (hacim profili) testleri. Çalıştır: python3 engine/sinama_abd/test_hacim_profil.py"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import hacim_profil_sinama as HP
import ts_formasyon as F0
from test_rsi_uyum import veri


def t1_hacim_korunur():
    """Dilimlere dağıtılan hacim toplamı mum hacimleri toplamına eşit (tek fiyatlı mum dahil)."""
    r = np.random.default_rng(0); n = 80
    L = 50 + r.normal(0, 3, n); H = L + abs(r.normal(0, 1, n)); H[5] = L[5]; V = r.uniform(1e5, 1e6, n)
    e, vol = HP.profil(H, L, V, 0, n)
    assert abs(vol.sum() - V.sum()) / V.sum() < 1e-9 and len(vol) == HP.NB and np.all(vol >= 0)


def t2_deger_alani():
    """PoC değer alanının içinde, değer alanı toplam hacmin ≥ %70'i; bilinen dağılımda PoC doğru yerde."""
    e = np.linspace(0, 10, 11); vol = np.array([1, 1, 2, 5, 20, 8, 3, 1, 1, 1], float)
    poc, val, vah = HP.deger_alani(e, vol)
    assert poc == 4.5 and val <= poc <= vah
    k = (e[:-1] >= val - 1e-12) & (e[1:] <= vah + 1e-12)
    assert vol[k].sum() >= 0.7 * vol.sum() and vol[k].sum() - min(vol[k][0], vol[k][-1]) < 0.7 * vol.sum()   # en küçük alan


def t3_ileri_bakis_yok():
    """j günü özellikleri: j'den SONRAKİ veriler ve j mumunun kendi hacmi düzeyleri (PoC/VAL/VAH) değiştirmez."""
    d = veri(3); A = F0.diziler(d); H, L, C, at = A['H'], A['L'], A['C'], A['ATR']; V = d.Volume.to_numpy(float) * np.linspace(1, 3, len(d))
    for j in range(500, 1400, 37):
        a = HP.ozellik(H, L, C, V, at, j)
        H2, L2, V2 = H.copy(), L.copy(), V.copy(); H2[j + 1:] *= 1.5; L2[j + 1:] *= 0.5; V2[j:] *= 7
        b = HP.ozellik(H2, L2, C, V2, at, j)
        assert all(a[k] == b[k] for k in ('poc', 'val', 'vah', 'konum', 'vah_kir', 'bosluk', 'direnc')), (j, a, b)


def t4_konum_tutarli():
    d = veri(5); A = F0.diziler(d); H, L, C, at = A['H'], A['L'], A['C'], A['ATR']; V = d.Volume.to_numpy(float)
    for j in range(500, 1400, 11):
        f = HP.ozellik(H, L, C, V, at, j); c = C[j]
        assert f['val'] <= f['poc'] <= f['vah']
        assert f['konum'] == ('alt' if c < f['val'] else 'deger_alt' if c < f['poc'] else 'deger_ust' if c <= f['vah'] else 'ust')
        assert f['vah_kir'] <= (f['konum'] == 'ust') and f['poc_ust'] == (c > f['poc'])


if __name__ == '__main__':
    for f in (t1_hacim_korunur, t2_deger_alani, t3_ileri_bakis_yok, t4_konum_tutarli):
        f(); print('geçti', f.__name__)
