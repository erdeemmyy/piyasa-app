"""Kaldıraçlı/ters ETF kurulumları da kırılım + SPY 50 kuralına tabi (1 Oca 2027, NVDD 'Geri çekilme' AL çelişkisi)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abd_liste as AL


def _tr(src, tip, why):
    return {'haftalik': {'etf': [dict(t='NVDD', side='LONG', src=src, type=tip, why=why)]}, 'aylik': {}}


def _rej(spy_ustu200=True, spy_ustu50=True):
    return dict(spy200=spy_ustu200, spy50=spy_ustu50)


def test_etf_geri_cekilme_izleme():
    TR = _tr('etf', 'Geri çekilme', 'EMA20 desteği'); AL.kirilim_isaretle(TR, _rej())
    assert TR['haftalik']['etf'][0].get('izleme') is True


def test_etf_hacimli_kirilim_al():
    tip = next(iter(AL.KIRILIM_TIP))
    TR = _tr('etf', tip, '20 g zirve · hacimli kırılım'); AL.kirilim_isaretle(TR, _rej())
    assert not TR['haftalik']['etf'][0].get('izleme')


def test_etf_spy50_kapali():
    tip = next(iter(AL.KIRILIM_TIP))
    TR = _tr('etf', tip, '20 g zirve · hacimli kırılım'); AL.kirilim_isaretle(TR, _rej(False, False))
    assert TR['haftalik']['etf'][0].get('izleme') is True and TR['haftalik']['etf'][0]['izleme_neden'] == AL.SPY50_IZLEME_NOT


def test_kaynak_listesi():
    assert 'etf' in AL.KURAL_SRC and 'izleme' in AL.KURAL_SRC and 'makro' in AL.KURAL_SRC


if __name__ == '__main__':
    for f in (test_etf_geri_cekilme_izleme, test_etf_hacimli_kirilim_al, test_etf_spy50_kapali, test_kaynak_listesi): f(); print('geçti', f.__name__)
