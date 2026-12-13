import numpy as np, pandas as pd
from temel import skorlar


def test_point_in_time_dosyalamadan_once_veri_yok():
    takvim = pd.bdate_range("2020-01-01", "2021-12-31")
    yil = pd.DataFrame({"hisse": ["X", "X"], "dosyalama": pd.to_datetime(["2020-03-02", "2021-03-01"]),
                        "net_kar": [10.0, 20.0]})
    p = skorlar.gunluk_panel(yil, "net_kar", takvim, ["X"])
    assert p.loc[:"2020-03-02", "X"].isna().all()          # dosyalama gunu dahil yok
    assert p.loc["2020-03-03", "X"] == 10.0
    assert p.loc["2021-03-01", "X"] == 10.0 and p.loc["2021-03-02", "X"] == 20.0


def test_eskime_siniri():
    takvim = pd.bdate_range("2020-01-01", "2022-06-30")
    yil = pd.DataFrame({"hisse": ["X"], "dosyalama": pd.to_datetime(["2020-03-02"]), "net_kar": [1.0]})
    p = skorlar.gunluk_panel(yil, "net_kar", takvim, ["X"])
    assert np.isnan(p.loc["2021-12-01", "X"])


def test_bolunme_hisse_bazi():
    sec = pd.DataFrame({"hisse": ["X"], "dosyalama": pd.to_datetime(["2020-03-02"]), "kapak_adet": [100.0]})
    bol = {"X": pd.Series([0.0, 4.0], index=pd.to_datetime(["2020-01-02", "2020-08-31"]))}
    assert skorlar._hisse_bazi(sec, bol).iloc[0] == 400.0
