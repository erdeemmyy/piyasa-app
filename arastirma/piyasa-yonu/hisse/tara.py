import sys, itertools; sys.path.insert(0,"hisse"); from wf import *
P = load(); D = P[P.tarih <= "2018-06-30"].dropna(subset=["y120"]).copy()
D["ok"] = D.y120 > 0; D["ay"] = D.tarih.dt.to_period("M"); D["h"] = np.where(D.tarih < "2010-01-01", 0, 1)
C = {
 "p_firsat": D.p_firsat==1, "p_normal": (D.p_ayi==0)&(D.p_firsat==0), "p_ayi_degil": D.p_ayi==0, "p_ayi": D.p_ayi==1,
 "p_puan>=2": D.p_puan>=2, "p_puan=3": D.p_puan>=3, "p_ma200>0": D.p_ma200>0, "p_ma200<0": D.p_ma200<0, "p_dd252<-10": D.p_dd252<-.10, "p_dd252<-20": D.p_dd252<-.20,
 "p_firsat_gun<=60": D.p_firsat_gun<=60, "p_firsat_gun<=120": D.p_firsat_gun<=120, "p_erken<=60": D.p_erken_gun<=60,
 "vix_oran<.6": D.m_vix_oran<.6, "vix_zirve>=40": D.m_vix_zirve_120g>=40, "vix_zirve>=30": D.m_vix_zirve_120g>=30, "kredi_daralma": D.m_kredi_zirveden_daralma>=.15, "enf<=3": D.m_enflasyon_yillik<=3,
 "tbill_dusuyor": D.m_tbill_degisim_250g<=-.25, "egri>1": D.m_egri_10y3a>1, "kredi_z>1": D.m_kredi_z>1, "issizlik_artmiyor": D.m_issizlik_12ay_dipten_fark<=.2,
 "s_ayi_degil": D.s_ayi==0, "s_ma200>0": D.s_ma200>0,
 "h_ayi_degil": D.h_ayi==0, "ma200>0": D.ma200>0, "ma200<0": D.ma200<0, "ma50_200>0": D.ma50_200>0, "dd252<-20": D.dd252<-.2, "dd252<-40": D.dd252<-.4, "dd252>-5": D.dd252>-.05,
 "vol120<25": D.vol120<.25, "vol120<20": D.vol120<.20, "vol120>40": D.vol120>.40, "beta<0.8": D.beta120<.8, "rsi<35": D.rsi14<35, "rsi_min20<30": D.rsi_min20<30,
 "mom12_1>0": D.mom12_1>0, "mom12_1>20": D.mom12_1>.2, "rel120>0": D.rel120>0, "rel250>0": D.rel250>0, "macd_h>0": D.macd_h>0, "ema5_21>0": D.ema5_21>0, "adx>25&di>0": (D.adx>25)&(D.di_fark>0),
 "hacim>1.3": D.hacim20_120>1.3, "h_firsat_gun<=60": D.h_firsat_gun<=60, "h_erken<=60": D.h_erken_gun<=60, "dd_max>-10": D.dd_max>-.10,
}
C = {k: v.values for k, v in C.items()}
ok = D.ok.values; h = D.h.values; ay = D.ay.values
def stat(m):
    r = []
    for k in (0, 1):
        mm = m & (h == k); n = mm.sum()
        r += [n, len(set(ay[mm])) if n else 0, 100*ok[mm].mean() if n else np.nan]
    return r
rows = []
keys = list(C)
for k in keys: rows.append([k] + stat(C[k]))
for a, b in itertools.combinations(keys, 2): rows.append([a+" & "+b] + stat(C[a] & C[b]))
R = pd.DataFrame(rows, columns=["kural","n0","ay0","hit0","n1","ay1","hit1"]); R["minhit"] = R[["hit0","hit1"]].min(axis=1); R["n"] = R.n0+R.n1
R.to_csv("results/hisse_kural_tarama_dev.csv", index=False)
print("tek kosullar:"); print(R.iloc[:len(keys)].sort_values("minhit", ascending=False).head(15).round(1).to_string())
G = R[(R.ay0 >= 12) & (R.ay1 >= 12)]
print("cift, >=12 ay her yarida, en iyi minhit:"); print(G.sort_values("minhit", ascending=False).head(30).round(1).to_string())
print("minhit>=80 sayisi:", (G.minhit >= 80).sum(), "/", len(G)); print(G[G.minhit >= 78].sort_values("n", ascending=False).head(20).round(1).to_string())
