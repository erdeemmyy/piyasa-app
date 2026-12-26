"""takip.cikis_R ve veri kesilince kapanış sınırı (issue #1, yorum 8088519205)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import takip as T


def _k(**a):
    k = dict(w='aylik', t='X', side='LONG', entry=100.0, stop=90.0, t1=110.0, t2=130.0, giris=100.0, son=95.0,
             son_t='2026-12-17', h1=True, durum='h1', sinyal='2026-12-16')
    k.update(a); return k


def test_yari_satis_kapali_h1sat_false():
    assert T.cikis_R(_k(h1sat=False), 95.0) == -0.5          # odaklı kural: H1'e ulaşılsa da yarı kâr sayılmaz


def test_yari_satis_acik():
    assert T.cikis_R(_k(), 95.0) == 0.25                    # 0,5×1R + 0,5×(−0,5R)
    assert T.cikis_R(_k(h1sat=True), 95.0) == 0.25


def test_h1_yoksa_tam():
    assert T.cikis_R(_k(h1=False), 95.0) == -0.5
    assert T.cikis_R(_k(h1=False, h1sat=False), 105.0) == 0.5


def test_short():
    k = _k(side='SHORT', entry=100.0, stop=110.0, t1=90.0, giris=100.0)
    assert T.cikis_R(k, 105.0) == 0.25 and T.cikis_R(dict(k, h1sat=False), 105.0) == -0.5


def test_veri_yok_kapanis_odakli():
    k = _k(h1sat=False); T._veri_yok_kapat(k, '2026-12-26')
    assert k['durum'] == 'bozuldu' and k['R'] == -0.5 and k['veri_yok'] and k['durum'] in T.BITTI


def test_gun_siniri_4_5_6():
    k = _k(son_t='2026-12-20')
    assert not T._veri_kesik(k, '2026-12-24')               # 4 gün
    assert not T._veri_kesik(k, '2026-12-25')               # 5 gün: "5 günden uzun" değil
    assert T._veri_kesik(k, '2026-12-26')                   # 6 gün


def test_bekleyen_girissiz():
    k = _k(giris=None, h1=False, durum='bekliyor'); T._veri_yok_kapat(k, '2026-12-26')
    assert k['R'] is None and k['cikis'] is None and k['durum'] == 'bozuldu'
