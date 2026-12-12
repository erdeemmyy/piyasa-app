import sys, itertools; sys.path.insert(0,"hisse"); from wf import *
P = load()
for H, end in ((120, "2018-06-30"), (250, "2017-12-15")):
    D = P[P.tarih <= end].dropna(subset=[f"y{H}"]).copy(); ok = (D[f"y{H}"] > 0).values; ay = D.tarih.dt.to_period("M").values; h = (D.tarih >= "2010-01-01").values.astype(int)
    core = {"panik: vix_zirve>=40 & enf<=3": (D.m_vix_zirve_120g>=40)&(D.m_enflasyon_yillik<=3), "ayi_degil & p_ma200<0": (D.p_ayi==0)&(D.p_ma200<0), "p_puan=3": D.p_puan>=3, "p_firsat": D.p_firsat==1,
            "panik|firsat|puan3": ((D.m_vix_zirve_120g>=40)&(D.m_enflasyon_yillik<=3))|(D.p_firsat==1)|(D.p_puan>=3),
            "ayi_degil": D.p_ayi==0, "ayi_degil & puan>=2": (D.p_ayi==0)&(D.p_puan>=2), "hepsi": D.p_ayi>=0}
    filt = {"-": D.p_ayi>=0, "h_ayi_degil": D.h_ayi==0, "vol120<25": D.vol120<.25, "vol120<30": D.vol120<.30, "beta<1": D.beta120<1, "s_ayi_degil": D.s_ayi==0, "mom12_1>0": D.mom12_1>0, "ma200>0": D.ma200>0,
            "dd252<-20": D.dd252<-.2, "rel250>0": D.rel250>0, "h_ayi_degil&vol<30": (D.h_ayi==0)&(D.vol120<.30), "h_ayi_degil&s_ayi_degil": (D.h_ayi==0)&(D.s_ayi==0), "dd_max>-30": D.dd_max>-.30,
            "h_ayi_degil&dd_max>-30": (D.h_ayi==0)&(D.dd_max>-.30), "ma200>0&vol<30": (D.ma200>0)&(D.vol120<.30), "vol<25&mom>0": (D.vol120<.25)&(D.mom12_1>0)}
    rows = []
    for (a, ma), (b, mb) in itertools.product(core.items(), filt.items()):
        m = (ma & mb).values; r = [a, b]
        for k in (0, 1):
            mm = m & (h == k); r += [mm.sum(), len(set(ay[mm])), 100*ok[mm].mean() if mm.sum() else np.nan]
        rows.append(r)
    R = pd.DataFrame(rows, columns=["cekirdek","filtre","n0","ay0","hit0","n1","ay1","hit1"]); R["minhit"] = R[["hit0","hit1"]].min(axis=1)
    R.to_csv(f"results/hisse_kural_tarama2_dev_H{H}.csv", index=False)
    print(f"=== H={H} baz {100*ok.mean():.1f}"); print(R[(R.ay0>=10)&(R.ay1>=10)].sort_values("minhit", ascending=False).head(25).round(1).to_string(index=False))
