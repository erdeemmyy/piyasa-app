"""engine/dinamik_vix.py araştırmayla aynı sayıyı veriyor mu. python3 -I dinamik_vix_arastirma_kontrol.py yahoo.csv (87303024 sürümü)"""
import os, sys, runpy, contextlib, io
import numpy as np
BU = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(BU, '..', '..', '..')))
import dinamik_vix as DV
veri = sys.argv[1]
sys.argv = [sys.argv[0], veri]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(BU, 'dagilim_kontrol.py'))
P = G['P']
p = DV.olasiliklar(DV.ozellikler(DV.oku(veri)))
o = p.reindex(P.index)
assert o.notna().all(), 'eksik gün'
fark = np.abs(o - P.p_vix).max(); assert fark < 1e-12, fark
bay, esik = DV.sira_bayragi(p)
pv = P.p_vix.to_numpy(); ref = np.array([pv[i] >= np.quantile(pv[i - 252:i], .8) for i in range(252, len(pv))])
assert (bay.reindex(P.index).to_numpy()[252:] == ref).all()
# geleceğe bakmama: son 100 satır bozulunca önceki tahminler ve bayraklar aynı
d = DV.oku(veri); d2 = d.copy(); d2.iloc[-100:, :] *= 1.9
p2 = DV.olasiliklar(DV.ozellikler(d2)); kes = d.index[-100]
assert np.allclose(p[p.index < kes], p2[p2.index < kes], atol=0, rtol=0)
o = DV.hesapla(veri); assert 0 <= o['p'] <= 1 and o['bagli'] is False and len(o['son60']) == 60
print('4 test geçti; en büyük fark', fark, '; son', o['tarih'], 'p', o['p'], 'eşik', o['esik'], 'yüksek', o['yuksek'], 'baz', o['baz'])
