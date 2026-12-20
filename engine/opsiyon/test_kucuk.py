"""python -m pytest -q engine/opsiyon/test_kucuk.py  (ya da: python engine/opsiyon/test_kucuk.py)"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from decimal import Decimal
import pandas as pd, datetime as dt
from kucuk import toplam_maliyet,butcede,dilim,gerekli_fiyat,gerekli_fiyat_tam,son_islem
def test_sinir():
    assert butcede(Decimal('500.00')) and not butcede(Decimal('500.01'))
    assert butcede(Decimal('100.00'),100) and not butcede(Decimal('100.01'),100)
def test_ucretle_asim():
    assert toplam_maliyet('4.98')==Decimal('499.30') and butcede(toplam_maliyet('4.98'))
    assert toplam_maliyet('4.99')==Decimal('500.30') and not butcede(toplam_maliyet('4.99'))   # prim 499 $ ama ücretle aşıyor
def test_adet():
    assert toplam_maliyet('2.40',1)==Decimal('241.30')
    assert toplam_maliyet('2.40',2)==Decimal('482.60')
def test_yuvarlama():
    assert toplam_maliyet('0.125')==Decimal('14.30')        # 0,125 → 0,13 (ROUND_HALF_UP)
    assert toplam_maliyet(0.1+0.2)==Decimal('31.30')        # float hatası taşınmaz
def test_dilim():
    assert dilim(Decimal('25.00'))==0 and dilim(Decimal('25.01'))==1 and dilim(Decimal('500.00'))==5 and dilim(Decimal('500.01')) is None
def test_gerekli_fiyat():
    m=toplam_maliyet('1.00')                                   # 100 + 0,65 + 0,65 = 101,30
    assert m==Decimal('101.30')
    assert gerekli_fiyat_tam(10,m,1)==Decimal('11.013')         # başabaş: çıkış ücreti bir kez
    assert gerekli_fiyat(10,m,1)==Decimal('11.02')              # gösterilen asgari fiyat, yukarı yuvarlama
    assert gerekli_fiyat_tam(10,m,2)==Decimal('12.0195')        # 2 × 100,65 + 0,65 = 201,95
    assert gerekli_fiyat(10,m,2)==Decimal('12.02')
    assert gerekli_fiyat(10,m,3)==Decimal('13.03')              # 3 × 100,65 + 0,65 = 302,60 → 13,026 → 13,03
def test_son_islem():
    b=dt.date(2026,12,18)
    assert son_islem(None,b) is None and son_islem(pd.NaT,b) is None and son_islem('bozuk',b) is None
    assert son_islem(pd.Timestamp('2026-12-21 15:00',tz='UTC'),b) is None      # ileri tarih elenir
    assert son_islem(pd.Timestamp('2026-12-17 20:59',tz='UTC'),b)==pd.Timestamp('2026-12-17 20:59')
    assert son_islem(pd.Timestamp('2026-12-18 14:00'),b) is not None
if __name__=='__main__':
    for k,f in list(globals().items()):
        if k.startswith('test_'): f(); print('ok',k)
