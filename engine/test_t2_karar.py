"""Sınama 57 regresyon testi (ChatGPT issue #28 yorum 8150009604 örneği): 2. hedefe dokunulan gün devam kararı o günün kapanışına bakıyor.
Gün: açılış 100, yüksek 111, düşük 98; stop 95, hedefler 105 / 110; EMA20 100, ATR 1; ertesi gün açılış 103.
Eski kod: kapanış 99 (EMA20 altı) → 110'dan gün içinde satış (o anda bilinmeyen kapanışa dayanıyordu); kapanış 101 → tutulur, stop 1. hedefe (105)
çekilir, ertesi açılış 103'te satış. Düzeltme (28 Ara, B1): kapanış 99 → satış kapanıştan 99; 101 aynı. Canlı takip._h2_cikis aynı kural."""
import os, sys
import pandas as pd
import pytest
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'sinama_abd'))
import portfoy_mtm as PM
import t2_karar as T2K


def _veri(kapanis):
    ix = pd.bdate_range('2024-01-01', periods=4)
    return pd.DataFrame({'Open': [100.0, 100.0, 103.0, 103.0], 'High': [100.5, 111.0, 104.0, 104.0], 'Low': [99.5, 98.0, 102.0, 102.0],
                         'Close': [100.0, kapanis, 103.5, 103.5], 'EMA20': [100.0] * 4, 'ATR': [1.0] * 4}, index=ix)


K = dict(ref=100.0, stop=95.0, t1=105.0, t2=110.0, gun=pd.bdate_range('2024-01-01', periods=1)[0])


def _cikis(sec, kapanis):
    r = T2K.yol_v(sec)(K, _veri(kapanis), 10, 1.0, False)
    return r[5], r[6], r[4]


@pytest.mark.parametrize('kapanis,beklenen', [(99.0, (99.0, 'kapanis')), (101.0, (103.0, 'acilis'))])
def test_portfoy_mtm_duzeltilmis_B1(kapanis, beklenen):
    r = PM.yol(K, _veri(kapanis), 10, 1.0, False)
    assert (r[5], r[6]) == beklenen


@pytest.mark.parametrize('kapanis,beklenen', [(99.0, (110.0, 'gun')), (101.0, (103.0, 'acilis'))])
def test_eski_taban_dondurulmus(kapanis, beklenen):
    # Sınama 57'deki "mevcut" = düzeltme öncesi kod: kapanış 99 → 110'dan gün içi (o anda bilinmeyen kapanışa dayanıyordu)
    assert _cikis('mevcut', kapanis)[:2] == beklenen
    assert T2K.yol_v('mevcut') is not PM.yol


@pytest.mark.parametrize('kapanis', [99.0, 101.0])
def test_A1_her_zaman_T2(kapanis):
    assert _cikis('A1', kapanis)[:2] == (110.0, 'gun')


def test_A2_onceki_kapanis():
    # dokunulan günden önceki kapanış 100 = EMA20 100 → üstünde değil → T2'de sat (kapanış ne olursa olsun)
    assert _cikis('A2', 101.0)[:2] == (110.0, 'gun')
    assert _cikis('A2', 99.0)[:2] == (110.0, 'gun')


def test_B1_kapanista_sat():
    assert _cikis('B1', 99.0)[:2] == (99.0, 'kapanis')
    assert _cikis('B1', 101.0)[:2] == (103.0, 'acilis')


def test_B2_ertesi_acilis():
    c, an, t = _cikis('B2', 99.0)
    assert (c, an) == (103.0, 'acilis') and t == pd.bdate_range('2024-01-01', periods=4)[2]
    assert _cikis('B2', 101.0)[:2] == (103.0, 'acilis')


def test_eski_davranis_yalniz_A1_ile_ayni_degil():
    # düzeltilmiş mevcut ile B1 aynı yolu izler
    for c in (99.0, 101.0):
        assert PM.yol(K, _veri(c), 10, 1.0, False)[4:7] == T2K.yol_v('B1')(K, _veri(c), 10, 1.0, False)[4:7]


import takip as TK


def _takip_df(kapanis):
    ix = pd.bdate_range('2026-11-02', periods=45)
    o = [100.0] * 45; h = [100.5] * 45; l = [99.5] * 45; c = [100.0] * 45
    o[41], h[41], l[41], c[41] = 100.0, 111.0, 98.0, kapanis      # T2 günü
    o[42], h[42], l[42], c[42] = 103.0, 104.0, 102.0, 103.5
    return pd.DataFrame({'Open': o, 'High': h, 'Low': l, 'Close': c, 'Volume': [1e6] * 45}, index=ix), ix


def _kayit(ix, acildi):
    return dict(w='haftalik', t='XYZ', side='LONG', entry=100.0, stop=95.0, t1=105.0, t2=110.0, ref=100.0, sinyal=str(ix[39].date()),
                bitis=str(ix[44].date()), acildi=acildi, tip='Kırılım', kv=True, n=10)


@pytest.mark.parametrize('acildi,kapanis,beklenen,gun', [('2026-12-20', 99.0, 99.0, 41), ('2026-12-01', 99.0, 110.0, 41),
                                                          ('2026-12-20', 101.0, 103.0, 42), ('2026-12-01', 101.0, 110.0, 41)])
def test_takip_h2_cikis(acildi, kapanis, beklenen, gun):
    # 101: kapanış EMA20 üstü → devam, stop 1. hedefe (105) → ertesi açılış 103 stopun altında → açılıştan çıkış (eski kayıt: devam yok, T2)
    df, ix = _takip_df(kapanis)
    k = _kayit(ix, acildi)
    TK.degerlendir(k, df, '2026-12-31')
    assert 'devam_hata' not in k
    assert k['durum'] == 'h2' and k['cikis'] == beklenen and k['cikis_t'] == str(ix[gun].date())


def test_takip_devam_hatasi_kaydi_kapatmaz(monkeypatch, capsys):
    import trade_engine as TE

    def bozuk(df): raise ValueError('deneme')
    monkeypatch.setattr(TE, 'ind', bozuk)
    df, ix = _takip_df(99.0)
    k = _kayit(ix, '2026-12-20')
    TK.degerlendir(k, df, '2026-12-31')
    assert k['durum'] not in TK.BITTI and k['cikis'] is None and k['R'] is None
    assert k['devam_hata'].startswith(str(ix[41].date()))
    assert 'UYARI' in capsys.readouterr().out
    monkeypatch.undo()
    TK.degerlendir(k, df, '2026-12-31')               # sonraki gece hesap yapılabiliyorsa normal kapanır, işaret silinir
    assert k['durum'] == 'h2' and k['cikis'] == 99.0 and 'devam_hata' not in k


def test_h2_cikis_yardimci():
    assert TK._h2_cikis(True, 99.0, 110.0) == 99.0 and TK._h2_cikis(False, 99.0, 110.0) == 110.0


def _uzatma_df():
    ix = pd.bdate_range('2026-11-02', periods=45)
    o = [100.0] * 45; h = [100.5] * 45; l = [99.5] * 45; c = [100.0] * 45
    for j in range(31, 45): o[j], h[j], l[j], c[j] = 101.0, 101.5, 100.5, 101.0     # süre sonunda kârda, 1. hedef görülmedi
    o[38], h[38], l[38], c[38] = 101.0, 111.0, 100.5, 101.0                          # uzatmada 2. hedef
    return pd.DataFrame({'Open': o, 'High': h, 'Low': l, 'Close': c, 'Volume': [1e6] * 45}, index=ix), ix


@pytest.mark.parametrize('yol', ['normal', 'uzatma'])
def test_devam_hatasi_son_t_ve_veri_kesik_siniri(monkeypatch, yol):
    import datetime as dt
    import trade_engine as TE

    def bozuk(df): raise ValueError('deneme')
    monkeypatch.setattr(TE, 'ind', bozuk)
    if yol == 'normal':
        df, ix = _takip_df(99.0); k = _kayit(ix, '2026-12-20'); j = 41
    else:
        df, ix = _uzatma_df(); k = dict(_kayit(ix, '2026-12-20'), sinyal=str(ix[30].date()), bitis=str(ix[35].date())); j = 38
    TK.degerlendir(k, df, '2026-12-31')
    assert k.get('uzatildi', False) == (yol == 'uzatma')
    assert k['durum'] not in TK.BITTI and k['devam_hata'].startswith(str(ix[j].date()))
    assert k['son_t'] == str(ix[j].date()) and k['son'] == float(df.Close.iloc[j])
    g0 = ix[j].date()
    assert not TK._veri_kesik(k, str(g0 + dt.timedelta(days=5)))
    assert TK._veri_kesik(k, str(g0 + dt.timedelta(days=6)))
