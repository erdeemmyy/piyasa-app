"""Yillik SEC verisinden gunluk, point-in-time deger ve kalite panelleri.

Deger kompoziti (AQR tipi, birden cok olcu): E/P, B/P, S/P, CF/P (isletme nakit akisi / piyasa degeri);
her biri gun bazinda SEKTOR ICINDE yuzdelik sira, mevcutlarin ortalamasi (en az 2 olcu).
Kalite: brut karlilik (brut kar / aktif; Novy-Marx 2013) ve Piotroski F skoru (9 sinyal, 2000).
Veri 10-K dosyalama tarihinden SONRAKI islem gununden itibaren kullanilir; 15 aydan eski veri dusurulur.
Piyasa degeri = kapak sayfasi hisse adedi (bolunmelere gore bugunku baza cevrilmis) x Yahoo kapanisi
(bolunme-duzeltmeli, temettu-duzeltmesiz)."""
import numpy as np, pandas as pd

ESKIME_GUN = 460   # takvim gunu (~15 ay)


def _hisse_bazi(df, bolunme):
    """Kapak hisse adedini dosyalama tarihinden sonraki bolunmelerle bugunku baza cevirir."""
    out = []
    for _, r in df.iterrows():
        adet = next((r.get(c) for c in ["kapak_adet", "hisse_adet", "ort_adet"] if pd.notna(r.get(c))), np.nan)
        b = bolunme.get(r["hisse"])
        k = 1.0
        if b is not None:
            s = b[(b.index > r["dosyalama"]) & (b > 0)]
            k = float(np.prod(s.values)) if len(s) else 1.0
        out.append(adet * k if pd.notna(adet) else np.nan)
    return pd.Series(out, index=df.index)


def yillik_ozellik(sec, bolunme):
    """Her 10-K satiri icin oranlar + F skoru (onceki yila gore degisimler)."""
    d = sec.copy().sort_values(["hisse", "donem_sonu"])
    d["adet"] = _hisse_bazi(d, bolunme)
    bk = d["brut_kar"].where(d["brut_kar"].notna(), d["gelir"] - d["smm"])
    d["gpa"] = bk / d["aktif"]
    d["roa"] = d["net_kar"] / d["aktif"]
    d["cfoa"] = d["isl_nakit"] / d["aktif"]
    d["kaldirac"] = d["uv_borc"].fillna(0) / d["aktif"]
    d["cari"] = d["don_varlik"] / d["kv_borc"]
    d["brut_marj"] = bk / d["gelir"]
    d["devir"] = d["gelir"] / d["aktif"]
    g = d.groupby("hisse")
    onc = {c: g[c].shift(1) for c in ["roa", "kaldirac", "cari", "brut_marj", "devir", "adet", "donem_sonu"]}
    ardisik = (d["donem_sonu"] - onc["donem_sonu"]).dt.days.between(300, 430)
    sinyal = pd.DataFrame({
        "f1": d["roa"] > 0, "f2": d["isl_nakit"] > 0,
        "f3": (d["roa"] > onc["roa"]).where(ardisik),
        "f4": d["cfoa"] > d["roa"],
        "f5": (d["kaldirac"] <= onc["kaldirac"]).where(ardisik),
        "f6": (d["cari"] > onc["cari"]).where(ardisik & d["cari"].notna() & onc["cari"].notna()),
        "f7": (d["adet"] <= onc["adet"] * 1.005).where(ardisik & d["adet"].notna() & onc["adet"].notna()),
        "f8": (d["brut_marj"] > onc["brut_marj"]).where(ardisik & d["brut_marj"].notna() & onc["brut_marj"].notna()),
        "f9": (d["devir"] > onc["devir"]).where(ardisik & d["devir"].notna() & onc["devir"].notna()),
    })
    for c in ["f1", "f2", "f4"]:
        sinyal[c] = sinyal[c].where(d[{"f1": "roa", "f2": "isl_nakit", "f4": "cfoa"}[c]].notna())
    n = sinyal.notna().sum(axis=1)
    d["fskor"] = (sinyal.astype(float).sum(axis=1) * 9 / n).where(n >= 6)
    return d


def gunluk_panel(yil, alan, takvim, hisseler):
    """Bir yillik alani dosyalamadan sonraki islem gunune yerlestirip ileri tasir (eskime sinirli)."""
    out = pd.DataFrame(index=takvim, columns=hisseler, dtype=float)
    for h, g in yil.groupby("hisse"):
        if h not in out.columns:
            continue
        g = g.dropna(subset=["dosyalama"])
        etkin = takvim.searchsorted(g["dosyalama"].values, side="right")   # dosyalamadan SONRAKI gun
        s = pd.Series(np.nan, index=takvim)
        tarih = pd.Series(pd.NaT, index=takvim)
        for i, v, ds in zip(etkin, g[alan].values, g["dosyalama"].values):
            if i < len(takvim):
                s.iloc[i] = v; tarih.iloc[i] = ds
        s = s.ffill(); tarih = tarih.ffill()
        yas = (takvim - pd.DatetimeIndex(tarih)).days
        out[h] = s.where(yas <= ESKIME_GUN)
    return out


def sektor_ici_sira(df, sektor):
    out = pd.DataFrame(index=df.index, columns=df.columns, dtype=float)
    for s, cols in pd.Series(sektor).reindex(df.columns).fillna("?").groupby(lambda c: pd.Series(sektor).get(c, "?")).groups.items():
        cols = list(cols)
        out[cols] = df[cols].rank(axis=1, pct=True)
    return out


def paneller(sec, ham, C, sektor):
    """C: strateji kapanis tablosu (takvim ve hisseler buradan). ham: fiyat_ham ciktisi."""
    takvim, hisseler = C.index, C.columns
    bol = {t: ham["bolunme"][t] for t in ham["bolunme"].columns}
    yil = yillik_ozellik(sec, bol)
    P = {a: gunluk_panel(yil, a, takvim, hisseler) for a in ["adet", "net_kar", "ozkaynak", "gelir", "isl_nakit", "gpa", "fskor"]}
    kap = ham["kapanis"].reindex(index=takvim, columns=hisseler).ffill(limit=5)
    mcap = P["adet"] * kap
    mcap = mcap.where(mcap > 0)
    oran = {"ep": P["net_kar"] / mcap, "bp": P["ozkaynak"].where(P["ozkaynak"] > 0) / mcap,
            "sp": P["gelir"] / mcap, "cfp": P["isl_nakit"] / mcap}
    siralar = [sektor_ici_sira(v, sektor) for v in oran.values()]
    n = sum(s.notna().astype(int) for s in siralar)
    deger = (sum(s.fillna(0) for s in siralar) / n).where(n >= 2)
    return dict(deger=deger, gpa=P["gpa"], gpa_sira=sektor_ici_sira(P["gpa"], sektor), fskor=P["fskor"], mcap=mcap, **oran)
