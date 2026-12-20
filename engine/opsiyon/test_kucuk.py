"""python -m pytest -q engine/opsiyon/test_kucuk.py  (ya da: python engine/opsiyon/test_kucuk.py)"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from decimal import Decimal
from kucuk import toplam_maliyet,butcede,dilim,gerekli_fiyat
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
    # K=10, maliyet 101,30 → 2×: 10 + (202,60+0,65)/100 = 12,0325 → 12,03
    assert gerekli_fiyat(10,Decimal('101.30'),2)==Decimal('12.03')
if __name__=='__main__':
    for k,f in list(globals().items()):
        if k.startswith('test_'): f(); print('ok',k)
