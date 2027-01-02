"""abd_hisseon20: etiket tanımı ve kesinleşme günü, olc() kıyasları elle."""
import os, sys
import pytest
import numpy as np, pandas as pd
B = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [B, os.path.join(os.path.dirname(B), "piyasa_yonu", "dip_tepe")]
import abd_hisseon20 as S
from onceden import onceden_etiket


def test_etiket_ve_kesinlesme():
    c = np.r_[np.linspace(90, 60, 20), np.linspace(61, 99, 20), np.linspace(100, 60, 50), np.linspace(61, 120, 60)]; s = pd.Series(c, pd.bdate_range("2020-01-01", periods=len(c))); E, piv = onceden_etiket(s, 0.20, 20)
    dip = 89; t = np.arange(len(c)); assert [p[0] for p in piv if p[1] == -1] == [19, dip]
    k = E.bilinme20.notna().values; assert np.array_equal(E.dip20.values[k] == 1, (((dip - t > 0) & (dip - t <= 20)) | ((19 - t > 0) & (19 - t <= 20)))[k])
    b = int(E.bilinme20.values[80])                                                   # o güne kadarki seriyle etiket aynı, bir gün öncesinde bilinmiyor
    assert onceden_etiket(s.iloc[:b + 1], 0.20, 20)[0].dip20.iloc[80] == 1 and np.isnan(onceden_etiket(s.iloc[:b], 0.20, 20)[0].dip20.iloc[80])


def test_olc_kiyaslar(monkeypatch):
    monkeypatch.setattr(S, "MIN", 1); r = np.random.default_rng(0); n, m = 6, 260; g = np.repeat(np.arange(m), n); ta = pd.bdate_range("2001-01-01", periods=m)
    D = pd.DataFrame(dict(gun=g, tarih=ta[g], s=np.tile([True] + [False] * 5, m), vol60=np.tile([2.0, 1.98, 2.02, 5, 6, 7], m), dd60=np.tile([-.1, -.2, -.3, -.5, 0, 0], m), isabet=100. * (r.random(n * m) < .3)))
    D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2"); T, sat = {}, []; S.olc("x", D, D.s, sat, T, ["isabet"]); y = D.isabet.values.reshape(m, n); h = (pd.Series(ta).dt.month <= 6).values & (ta.year == 2001)
    assert np.isclose(T["x", "isabet", "evren", "2001-26"].fark["2001-1"], (y[h, 0] - y[h].mean(1)).mean())
    assert np.isclose(T["x", "isabet", "oynaklık eşi", "2001-26"].fark["2001-1"], (y[h, 0] - y[h, 1:3].mean(1)).mean())
    assert np.isclose(T["x", "isabet", "basit", "2001-26"].fark["2001-1"], (y[h, 0] - y[h, 3]).mean())


def test_olc_basit_verilen_maske(monkeypatch):
    """Basit kıyas sayısı olc'ye verilen s maskesinden sayılmalı (D.s'ten değil). İki yarıyıl, MIN=1: ilk gün herkes %0, sonraki 64 uyarıda %10 ⇒ fark 0."""
    monkeypatch.setattr(S, "MIN", 1); n, m = 4, 200; g = np.repeat(np.arange(m), n); ta = pd.bdate_range("2001-01-01", periods=m)
    D = pd.DataFrame(dict(gun=g, tarih=ta[g], vol60=np.tile([2.0, 3.0, 4.0, 5.0], m)))
    D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2"); yy = sorted(D.yy.unique()); assert len(yy) == 2
    bas = np.array([D.gun[D.yy == y].min() for y in yy])
    D["s"] = D.vol60.eq(2.0)                                                              # her gün hisse 0 sinyalli (D.s)
    D["dd60"] = np.where(D.vol60.eq(2.0), -0.9, np.where(D.vol60.eq(3.0), -0.5, -0.1))    # basit kıyas: her gün en çok düşen = sinyalli hisse
    ilk = (D.s & D.gun.isin(bas)).to_numpy()                                              # yarıyılın ilk günü = "ilk gün" uyarısı
    D["isabet"] = np.where(ilk, 0.0, 10.0); D.loc[~D.s, "isabet"] = 10.0
    assert (D.s & ~ilk).sum() >= 64
    T, sat = {}, []; S.olc("ilk gün", D, ilk, sat, T, ["isabet"])
    f = T["ilk gün", "isabet", "basit", "2001-26"].fark
    assert np.allclose(f.values, 0.0), f


def test_olc_basit_eksik_sinyal_eslesir(monkeypatch):
    """Sinyalin ölçüsü eksik olan günlerde kıyas da dışarıda kalmalı. Her yarıyılda ortak günlerde iki taraf %0; diğer günlerde sinyal eksik, kıyas %10 ⇒ fark 0."""
    monkeypatch.setattr(S, "MIN", 1); n, m = 2, 260; g = np.repeat(np.arange(m), n); ta = pd.bdate_range("2001-01-01", periods=m)
    D = pd.DataFrame(dict(gun=g, tarih=ta[g], vol60=np.tile([2.0, 9.0], m), dd60=np.tile([-0.1, -0.9], m), s=np.tile([True, False], m)))
    D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2"); assert D.yy.nunique() == 2
    tek = (D.gun % 2 == 1).values
    D["isabet"] = np.where(D.s, np.where(tek, np.nan, 0.0), np.where(tek, 10.0, 0.0))
    T, sat = {}, []; S.olc("x", D, D.s.values, sat, T, ["isabet"])
    for kn in ("basit", "basit eşit kapsam"):
        f = T["x", "isabet", kn, "2001-26"]; assert np.allclose(f.fark.values, 0.0), (kn, f)
        assert (f.n == f.kn).all()


def test_olc_basit_eksik_kiyas_eslesir(monkeypatch):
    """Ters yön: kıyasın ölçüsü eksik olan günlerde sinyal de dışarıda kalmalı. Ortak günlerde herkes %0; diğer günlerde sinyal %10, kıyas eksik ⇒ fark 0."""
    monkeypatch.setattr(S, "MIN", 1); n, m = 2, 260; g = np.repeat(np.arange(m), n); ta = pd.bdate_range("2001-01-01", periods=m)
    D = pd.DataFrame(dict(gun=g, tarih=ta[g], vol60=np.tile([2.0, 9.0], m), dd60=np.tile([-0.1, -0.9], m), s=np.tile([True, False], m)))
    D["yy"] = D.tarih.dt.year.astype(str) + "-" + np.where(D.tarih.dt.month <= 6, "1", "2"); assert D.yy.nunique() == 2
    tek = (D.gun % 2 == 1).values
    D["isabet"] = np.where(D.s, np.where(tek, 10.0, 0.0), np.where(tek, np.nan, 0.0))
    T, sat = {}, []; S.olc("x", D, D.s.values, sat, T, ["isabet"])
    for kn in ("basit", "basit eşit kapsam"):
        f = T["x", "isabet", kn, "2001-26"]; assert np.allclose(f.fark.values, 0.0), (kn, f)
        assert (f.n == f.kn).all() and (f.n == 65).all()


def test_yon_dosyalari_karismaz(tmp_path, monkeypatch):
    """Ters sıra: dip eğitimi → tepe eğitimi → dip raporu. Dip raporu kendi dosyasını okumalı; yönü yanlış dosya durdurmalı."""
    monkeypatch.setattr(S, "HD", str(tmp_path))
    dip, tepe = pd.DataFrame(dict(isabet=[1.0, 0.0])), pd.DataFrame(dict(isabet=[0.0, 0.0]))
    monkeypatch.setattr(S, "YON", "dip"); S.yaz(dip, "oos_on"); np.savez(S.yol("on_s", "npz"), yon=np.array("dip"), y=np.r_[1.0])
    monkeypatch.setattr(S, "YON", "tepe"); S.yaz(tepe, "oos_on"); np.savez(S.yol("on_s", "npz"), yon=np.array("tepe"), y=np.r_[0.0])
    monkeypatch.setattr(S, "YON", "dip"); D = S.oku("oos_on"); assert D.isabet.tolist() == [1.0, 0.0] and D.attrs["yon"] == "dip"; assert S.s_oku()["y"][0] == 1.0
    monkeypatch.setattr(S, "YON", "tepe"); assert S.oku("oos_on").isabet.tolist() == [0.0, 0.0] and S.s_oku()["y"][0] == 0.0
    tepe.assign(x=1).to_pickle(f"{tmp_path}/oos_on_dip.pkl")     # eski biçim ya da yanlış kopya: yön alanı yok
    monkeypatch.setattr(S, "YON", "dip")
    with pytest.raises(SystemExit): S.oku("oos_on")
    D = tepe.copy(); D.attrs["yon"] = "tepe"; D.to_pickle(f"{tmp_path}/oos_on_dip.pkl")
    with pytest.raises(SystemExit): S.oku("oos_on")
    np.savez(f"{tmp_path}/on_s_dip.npz", yon=np.array("tepe"), y=np.r_[0.0])
    with pytest.raises(SystemExit): S.s_oku()


def test_oos_sirali_ve_esik_nedensel(tmp_path, monkeypatch):
    """Yıllar ters sırada gelse de dosya tarih artan yazılır; sırasız dosya durdurulur; bir günün eşiği sonraki günlerin skorundan etkilenmez."""
    monkeypatch.setattr(S, "HD", str(tmp_path)); monkeypatch.setattr(S, "YON", "dip")
    g = pd.bdate_range("2020-01-01", "2021-12-31"); n = 3; ta = np.repeat(g, n)
    Q = pd.DataFrame(dict(tarih=ta, ticker=np.tile(["A", "B", "C"], len(g)), evren=1)); p = np.random.default_rng(0).random(len(Q)) * 0.3
    R = [(np.flatnonzero(Q.tarih.dt.year.values == y), p[Q.tarih.dt.year.values == y]) for y in (2021, 2020)]   # egit: reverse=True
    S.oos_yaz(Q, R); H, _ = S.yukle(); assert H.tarih.is_monotonic_increasing
    e20 = H.loc[H.tarih.dt.year == 2020, "esik"].to_numpy()
    assert np.isnan(H.esik.iloc[0]) and not H.s.iloc[0]                       # geçmiş yokken eşik boş → sinyal yok
    p2 = p.copy(); p2[Q.tarih.dt.year.values == 2021] = 0.99                      # yalnız 2021 skoru değişir
    S.oos_yaz(Q, [(a, p2[a]) for a, _ in R]); H2, _ = S.yukle()
    np.testing.assert_array_equal(H2.loc[H2.tarih.dt.year == 2020, "esik"].to_numpy(), e20)
    O = S.oku("oos_on").iloc[::-1].reset_index(drop=True); S.yaz(O, "oos_on")  # eski hatalı yol: yeniden eskiye
    with pytest.raises(SystemExit): S.yukle()
