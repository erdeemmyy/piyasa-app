"""fiyat.py sınamaları (28 Ara, ChatGPT issue #19): küçük kripto fiyatı 0'a yuvarlanmaz, 0/bozuk fiyat turun kalanını kesmez,
seans dışı fiyat oranı sıfıra bölmeden Decimal ile karşılaştırılır. Ağ kullanılmaz (Yahoo ucu sahte nesneyle taklit edilir)."""
import sys, os, types, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fiyat


class _Yanit:
    def __init__(self, sonuc, kod=200): self.status_code=kod; self._s=sonuc
    def json(self): return {'quoteResponse': {'result': self._s}}


import pytest


@pytest.fixture
def sahte_yf(monkeypatch):
    """yfinance.data.YfData yerine geçen sahte modül (test bitince monkeypatch eski hâline döndürür); get() verilen sonucu döndürür."""
    def kur(sonuc, kod=200):
        m=types.ModuleType('yfinance.data')
        class YfData:
            def get(self, url, params=None): return _Yanit(sonuc, kod)
        m.YfData=YfData
        monkeypatch.setitem(sys.modules, 'yfinance.data', m)
    return kur


def test_fy_kucuk_fiyat_sifir_olmaz():
    assert fiyat.fy(0.0000213456789)==2.1345679e-05
    assert fiyat.fy(0.00002)>0
    assert fiyat.fy(412.3456789)==412.34568
    assert fiyat.fy(98765.4321)==98765.432


def test_fy_gecersiz_none():
    for v in (0, 0.0, -1, float('nan'), float('inf'), None, 'abc', True and 'x'):
        assert fiyat.fy(v) is None, v


def test_oran_sifira_bolmez():
    assert fiyat.oran_icinde(1.5, 1) is True
    assert fiyat.oran_icinde(3, 1) is False
    assert fiyat.oran_icinde(1, 0) is False          # eski kodda ZeroDivisionError
    assert fiyat.oran_icinde(1, None) is False
    assert fiyat.oran_icinde(0.00003, 0.00002) is True


def test_gece_kucuk_fiyat_ve_eski_sifir_kayit_turu_kesmez(sahte_yf):
    fiyat.TAZE.clear()
    t0=1_766_900_000
    sahte_yf([
        dict(symbol='PEPE-USD', regularMarketPrice=0.0000213, regularMarketTime=t0, regularMarketPreviousClose=0.0000201),
        dict(symbol='ESKI-USD', regularMarketPrice=0.5, regularMarketTime=t0, postMarketPrice=0.6, postMarketTime=t0+60),
        dict(symbol='BTC-USD', regularMarketPrice=94000.123456, regularMarketTime=t0, regularMarketPreviousClose=93000.5),
    ])
    Q={'ESKI-USD': [0, None, t0-600]}                # eski turdan kalan 0 fiyat (bölme hatasına yol açıyordu)
    tani=fiyat.gece(['PEPE-USD', 'ESKI-USD', 'BTC-USD'], Q)
    assert tani['hata']=='' and tani['sembol_hata']==0, tani
    assert Q['PEPE-USD'][0]==2.13e-05 and Q['PEPE-USD'][1]==2.01e-05
    assert Q['ESKI-USD'][0]==0.5 and Q['ESKI-USD'][3]==0.6     # 0 kayıt yeniden yazıldı, seans dışı fiyat eklendi
    assert Q['BTC-USD'][0]==94000.123
    assert all(v[0]>0 for v in Q.values())


def test_gece_bozuk_sembol_digerlerini_engellemez(sahte_yf):
    fiyat.TAZE.clear()
    t0=1_766_900_000
    sahte_yf([
        dict(symbol='BOZUK', regularMarketPrice=10.0, regularMarketTime=t0, postMarketPrice='x', postMarketTime={}),
        dict(symbol='SIFIR', regularMarketPrice=0.0, regularMarketTime=t0),
        dict(symbol='IYI', regularMarketPrice=12.5, regularMarketTime=t0),
    ])
    Q={'SIFIR': [0, None, t0-600]}
    tani=fiyat.gece(['BOZUK', 'SIFIR', 'IYI'], Q)
    assert tani['hata']=='', tani
    assert 'SIFIR' not in Q                          # geçerli fiyatı yoksa 0 kayıt silinir, yazılmaz
    assert Q['IYI'][0]==12.5 and Q['BOZUK'][0]==10.0


def test_gece_http_hatasi_tanida(sahte_yf):
    fiyat.TAZE.clear()
    sahte_yf([], kod=429)
    Q={}
    tani=fiyat.gece(['BTC-USD'], Q)
    assert tani['hata']=='http 429' and Q=={}


def test_json_yuvarlama_ekranda():
    # saklanan sayı JSON'da tam basamakla kalır (ekran fmt 4 anlamlı haneye yuvarlar)
    import json
    v=fiyat.fy(0.0000213456789)
    assert json.loads(json.dumps(v))==v and not math.isclose(v, 0.0)
