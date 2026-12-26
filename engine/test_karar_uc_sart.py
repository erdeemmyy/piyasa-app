"""saglam_kapanis.birlesik_karar ve ozet_yeniden.birlesik_karar birim testi (issue #28)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sinama_abd'))
import ozet_yeniden as OY

T = dict(gecti=True); F = dict(gecti=False); N = dict(gecti=None)


def _uc(a, b, c, ucu=None):
    d = dict(s1_maliyet2x=a, s2_45gun=b, s3_kopya=c)
    d['ucu_gecti'] = all(x.get('gecti') for x in (a, b, c)) if ucu is None else ucu
    return d


def _fonk():
    yield OY.birlesik_karar
    try:
        import saglam_kapanis as SK
        yield SK.birlesik_karar
    except Exception:            # sınama zinciri (veri modülleri) bu ortamda yüklenemezse yalnız kopya sınanır
        pass


def test_hepsi_true():
    for f in _fonk(): assert f('geçti', _uc(T, T, T)) == 'geçti'


def test_biri_false():
    for f in _fonk():
        assert f('geçti', _uc(T, F, T)) == 'geçmedi (üç şart)'
        assert f('geçti', _uc(F, T, T)) == 'geçmedi (üç şart)'


def test_none_ve_eksik():
    for f in _fonk():
        assert f('geçti', _uc(T, N, T)) == 'geçmedi (üç şart)'
        assert f('geçti', None) == 'geçmedi (üç şart)'
        assert f('geçti', dict(hata='özsermaye yok')) == 'geçmedi (üç şart)'
        assert f('geçti', dict(s1_maliyet2x=T, s2_45gun=T, ucu_gecti=True)) == 'geçmedi (üç şart)'
        assert f('geçti', dict(s1_maliyet2x=T, s2_45gun=T, s3_kopya=dict(hata='x'), ucu_gecti=True)) == 'geçmedi (üç şart)'


def test_ucu_gecti_yanlis():
    for f in _fonk(): assert f('geçti', _uc(T, T, T, ucu=False)) == 'geçmedi (üç şart)'


def test_temel_gecmedi_aynen():
    for f in _fonk():
        assert f('sınırda', _uc(T, T, T)) == 'sınırda'
        assert f('geçmedi', _uc(T, T, T)) == 'geçmedi'


def _sonuc(karar, uc, kayitli):
    return dict(sonuc=dict(faz0={'2a · X · 2a': dict(karar=karar, uc_sart=uc, karar_uc_sartla=kayitli), '2a · taban': {}}))


def test_ozet_ve_ayrinti_esit():
    d = OY.yeniden(_sonuc('geçti', _uc(T, F, T), 'geçti'))          # eski hatalı ayrıntı alanı
    o = d['sonuc']['faz0']['2a · X · 2a']
    assert o['karar_uc_sartla'] == 'geçmedi (üç şart)' == d['ozet']['2a · X · 2a']['faz0_uc_sartla']
    assert d['ozet']['2a · X · 2a']['faz0'] == 'geçti'


def _u0_dosya(tmp, karar, uc):
    import json
    p = tmp / 'sonuc_formasyon_program_U0_f0.json'
    p.write_text(json.dumps(_sonuc(karar, uc, None)), encoding='utf-8')


def test_u0_gecen_bos_ve_tek(tmp_path):
    try:
        import formasyon_program as FP
    except Exception:
        return
    assert isinstance(FP.SECIM, set)
    _u0_dosya(tmp_path, 'geçti', _uc(T, F, T))
    s = FP.u0_gecen(str(tmp_path)); assert s == set()
    FP.SECIM.clear(); FP.SECIM.update(s); assert FP.aday_tanim() == FP.ADAY     # boş seçim = hepsi (U2 sarmalayıcısı boşta koşmaz)
    _u0_dosya(tmp_path, 'geçti', _uc(T, T, T))
    s = FP.u0_gecen(str(tmp_path)); assert s == {'X · 2a'}
    FP.SECIM.clear(); FP.SECIM.update(s); assert set(FP.aday_tanim()) <= {'X · 2a'}
    FP.SECIM.clear()
