import sys; sys.path.insert(0,"hisse"); from wf import *; from kurallar import *
# --- 1) Enflasyon filtresi: bagimsiz ornek, S&P 500 fiyat endeksi 1950-2000 (bu donem hicbir secimde kullanilmadi)
g = pd.read_csv("data/gspc_1950.csv", index_col=0, parse_dates=True).iloc[:,0]; f = pd.read_csv("data/fred.csv", index_col=0, parse_dates=True)
cpi = f.CPIAUCSL.dropna(); yoy = (cpi/cpi.shift(12)-1)*100; yoy.index = yoy.index + pd.Timedelta(days=45)     # yayin gecikmesi
G = pd.DataFrame({"p": g}); G["enf"] = yoy.reindex(G.index, method="ffill"); G["enf6"] = G.enf - (yoy.shift(6)).reindex(G.index, method="ffill")
G["alt200"] = G.p < G.p.rolling(200).mean(); G["y120"] = G.p.shift(-121)/G.p.shift(-1)-1; G["y250"] = G.p.shift(-251)/G.p.shift(-1)-1
for nm, per in (("1950-2000", G[:"2000-12-31"]), ("2001-2018", G["2001":"2018-06-30"]), ("2019-2026", G["2019":])):
    print(nm, "tum gunler 6ay arti %.0f" % (100*(per.y120.dropna() > 0).mean()))
    for lab, m in (("alt200 & enf<=3", per.alt200 & (per.enf <= 3)), ("alt200 & enf>3", per.alt200 & (per.enf > 3)), ("alt200 & enf>3 & dusuyor", per.alt200 & (per.enf > 3) & (per.enf6 < 0)), ("alt200 & enf>3 & artiyor", per.alt200 & (per.enf > 3) & (per.enf6 >= 0)),
                   ("alt200 & enf>4", per.alt200 & (per.enf > 4)), ("alt200 & enf<=4", per.alt200 & (per.enf <= 4))):
        s = per[m].dropna(subset=["y120"]); print(f"   {lab:28s} gun={len(s):5d} ay={s.index.to_period('M').nunique():4d} 6ay arti {100*(s.y120>0).mean():5.1f} 1yil arti {100*(s.y250.dropna()>0).mean():5.1f} ort6 {100*s.y120.mean():5.1f}")
# --- 2) Gelistirme verisinde (evren 1, <=2018-06) aday eklemeler
P = load(); D = P[P.tarih <= "2018-06-30"].dropna(subset=["y120"]).copy(); A = D[kural_A(D)]; h = A.tarih >= "2010-01-01"
def line(nm, m):
    r = f"{nm:34s}"
    for k in (False, True):
        s = A[m & (h == k)]; r += f" | n={len(s):5d} ay={s.tarih.dt.to_period('M').nunique():3d} 6ay {100*(s.y120>0).mean():5.1f} 1y {100*(s.y250.dropna()>0).mean():5.1f}"
    s = A[m]; r += f" | kapsama {100*len(s)/len(A):4.0f}% yil-en-kotu {100*s.groupby(s.tarih.dt.year).y120.apply(lambda x: (x>0).mean() if len(x)>=30 else np.nan).min():.0f}"
    print(r)
print("\nGELISTIRME (kural A icinde ek filtreler)  [2001-2009 | 2010-2018]")
C = {"kural A (ek yok)": A.p_ayi >= 0, "enf<=3": A.m_enflasyon_yillik <= 3, "enf<=3 | enf dusuyor": (A.m_enflasyon_yillik <= 3) | (A.m_enflasyon_degisim_6ay < 0), "enf<=4": A.m_enflasyon_yillik <= 4,
     "genislik60>0": A.p_genislik60 > 0, "kredi 20g genislemiyor": A.m_kredi_degisim_20g <= 0, "kredi zirveden daralmis": A.m_kredi_zirveden_daralma >= .15, "tbill 250g dusuyor": A.m_tbill_degisim_250g <= -.25, "tbill artmiyor": A.m_tbill_degisim_250g <= .5,
     "vix_oran<.75": A.m_vix_oran < .75, "p_r20>0": A.p_r20 > 0, "issizlik artmiyor": A.m_issizlik_12ay_dipten_fark <= .3,
     "sektor AYI degil": A.s_ayi == 0, "sektor rel120>0": A.s_rel120 > 0, "hisse vol120<50": A.vol120 < .5, "hisse vol120<40": A.vol120 < .4, "hisse AYI degil": A.h_ayi == 0, "hisse ma20>0": A.ma20 > 0, "hisse rsi>40": A.rsi14 > 40,
     "hisse dd252<-30": A.dd252 < -.3, "hisse dd_max>-60": A.dd_max > -.6, "hisse r250>-50": A.r250 > -.5, "hisse beta<1.5": A.beta120 < 1.5, "hisse rel20>0": A.rel20 > 0, "hacim20_120>1": A.hacim20_120 > 1}
for k, v in C.items(): line(k, v)
print(A.groupby(A.tarih.dt.year).y120.agg(n="size", hit=lambda x: round(100*(x>0).mean())).T.to_string())
