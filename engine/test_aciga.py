import datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import aciga

G = '2026-12-15'
def r(k, a, g=G): return dict(settlementDate=g, symbolCode=k, currentShortPositionQuantity=a)
def yok(T): return {t: [] for t in T}


def test_sinir_ve_veri_hatasi():
    pay = dict(A=100.0, B=100.0, C=100.0, D=100.0)
    assert aciga.hesapla([r('A', 20), r('B', 21), r('C', 101), r('D', 0)], pay, yok) == (G, {'B': 21.0})


def test_yalniz_son_rapor_ve_noktali_kod():
    assert aciga.hesapla([r('BRKB', 30), r('A', 50, '2026-11-30')], {'BRK-B': 100.0, 'A': 100.0}, yok) == (G, {'BRK-B': 30.0})


def test_bolunme():
    pay = dict(T=10.0, E=100.0, X=100.0)   # T: 10'a 1 birleştirme rapordan sonra; E: bölünme rapordan önce; X: bilgi yok
    b = lambda T: dict(T=[('2026-12-20', .1)], E=[('2026-12-01', 2.0)])
    assert aciga.hesapla([r('T', 30), r('E', 25), r('X', 40)], pay, b) == (G, {'T': 30.0, 'E': 25.0})


def test_bos(): assert aciga.hesapla([], {}, yok) == (None, {})


def test_paylar():
    F = dict(A=dict(src='SEC', shares=5, shares_t='2026-10-30'), Y=dict(src='Yahoo', shares=5, shares_t='2026-10-30'), E=dict(src='SEC', shares=5, shares_t='2026-04-30'),
             N=dict(src='SEC', shares=float('nan'), shares_t='2026-10-30'), Z=dict(src='SEC', shares=None, shares_t='2026-10-30'), B=None)
    assert aciga.paylar(F, dt.date(2026, 12, 25)) == {'A': 5.0}


def test_ag_yoksa_onbellek_ve_eski_rapor(tmp_path, monkeypatch):
    (tmp_path / 't').mkdir(); f = tmp_path / 't' / 'A.json'; f.write_text('{"t":"A"}'); c = tmp_path / 'aciga.json'
    monkeypatch.setattr(aciga, 'FN', str(c)); c.write_text(json.dumps(dict(tarih=G, oran=dict(A=25.5, YOK=30))))
    def kop(*a): raise OSError
    monkeypatch.setattr(aciga, 'finra', kop)
    assert aciga.main(str(tmp_path), dt.date(2027, 3, 1)) == 0 and 'aciga' not in json.loads(f.read_text())
    assert aciga.main(str(tmp_path), dt.date(2026, 12, 25)) == 1 and json.loads(f.read_text())['aciga'] == dict(oran=25.5, tarih=G)
