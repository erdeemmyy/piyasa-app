"""Aylik momentum + deger/kalite birlesik stratejilerin backtest'i (teknik + temel birlesimi raporu).
Parametreler literaturden (AQR, Novy-Marx 2013, Piotroski 2000/So 2012); backtest'e bakilarak AYARLANMADI.
Kullanim: python temel_backtest.py --veri DATA --cikti sonuclar
DATA: evren1.pkl, evren2.pkl (indir_veri.py), sec_yillik.parquet (temel/sec_indir.py), ham_kapanis.pkl (temel/fiyat_ham.py)"""
import argparse, os
import numpy as np, pandas as pd
from swing import veri, stratejiler as st, backtest as bt
from temel import skorlar
from calistir_backtest import faktor_tablosu

DONEMLER = {"2011-2018": ("2011-01-01", "2018-12-31"), "2019-2026": ("2019-01-01", "2026-12-31")}
P_AY = dict(tut=21, stop_atr=3.0, atr="atr22", hedef_R=None)


def sira(df, maske):
    return df.where(maske).rank(axis=1, pct=True)


def stratejiler(B, T):
    lik, spy_ok = B["likit"], B["spy_ok"]
    taban = lik & spy_ok
    mom_skor, _ = st.aylik_momentum(B)                  # mevcut strateji (filtreli)
    mom_ham = 0.5 * sira(B["mom"], taban) + 0.5 * sira(B["z52"], taban)
    deger = sira(T["deger"], taban)
    kalite = sira(T["gpa_sira"], taban)
    mom_filtre = lik & spy_ok & (B["mom"] > 0) & (B["z52"] >= 0.90)
    kalite_ok = ~(T["gpa_sira"] < 0.30) & ~(T["fskor"] <= 3)      # veri yoksa elenmez
    S = {
        "aylik_momentum (mevcut)": mom_skor,
        "deger (yalniz temel)": deger,
        "deger+kalite (yalniz temel)": (0.5 * deger + 0.5 * kalite),
        "momentum+kalite_eleme": mom_skor.where(kalite_ok),
        "momentum_filtre+deger_sirasi": (0.5 * mom_skor.rank(axis=1, pct=True) + 0.5 * deger).where(mom_filtre),
        "butunlesik_mom+deger": 0.5 * mom_ham + 0.5 * deger,
        "butunlesik_mom+deger+kalite": (mom_ham + deger + kalite) / 3,
    }
    return {k: v.where(taban) for k, v in S.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--veri", default="data"); ap.add_argument("--cikti", default="sonuclar"); ap.add_argument("--tohum", type=int, default=5)
    a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True)
    smap = veri.sektor_haritasi(); sek = veri.sektor_kapanis(); durum = veri.piyasa_durumu()
    sec = pd.read_parquet(os.path.join(a.veri, "sec_yillik.parquet"))
    ham = pd.read_pickle(os.path.join(a.veri, "ham_kapanis.pkl"))
    p1 = veri.panel_yukle(os.path.join(a.veri, "evren1.pkl")); spy = p1["Close"]["SPY"]
    evrenler = {"evren1": p1, "evren2": veri.panel_yukle(os.path.join(a.veri, "evren2.pkl"))}
    satir, kapsam = [], []
    for ev, px in evrenler.items():
        px = {k: v.drop(columns=[c for c in ["SPY", "QQQ", "IWM", "DIA", "^VIX"] if c in v.columns]).loc["2007":] for k, v in px.items()}
        B = st.hazirla(px, faktor_tablosu(px["Close"], smap, sek), spy, durum=durum, sektor=smap)
        T = skorlar.paneller(sec, ham, B["C"], smap)
        for dn, (b, e) in DONEMLER.items():
            m = B["likit"].loc[b:e]
            kapsam.append(dict(evren=ev, donem=dn, likit_ort=m.sum(axis=1).mean(),
                               deger_kapsam=(T["deger"].loc[b:e].notna() & m).sum().sum() / m.sum().sum(),
                               kalite_kapsam=(T["gpa"].loc[b:e].notna() & m).sum().sum() / m.sum().sum(),
                               fskor_kapsam=(T["fskor"].loc[b:e].notna() & m).sum().sum() / m.sum().sum()))
        S = stratejiler(B, T)
        getiriler = {}
        for ad, sk in S.items():
            for dn, (b, e) in DONEMLER.items():
                r, isl, mz = bt.calistir(B, sk, P_AY, bas=b, bit=e)
                getiriler[(ad, dn)] = r
                satir.append(dict(evren=ev, strateji=ad, donem=dn, varyant="strateji", **bt.ozet(r, isl, mz)))
                oz = [bt.ozet(*bt.calistir(B, sk, P_AY, rastgele=s, bas=b, bit=e)) for s in range(a.tohum)]
                satir.append(dict(evren=ev, strateji=ad, donem=dn, varyant="rastgele_ayni_filtre", **pd.DataFrame(oz).mean(numeric_only=True).to_dict()))
            print(ev, ad, "tamam", flush=True)
        for dn in DONEMLER:   # %50 / %50 sermaye karisimi (ayri portfoyler)
            for ad, ikinci in [("karisim_50/50 momentum+deger", "deger (yalniz temel)"),
                               ("karisim_50/50 momentum+deger_kalite", "deger+kalite (yalniz temel)")]:
                r = 0.5 * getiriler[("aylik_momentum (mevcut)", dn)] + 0.5 * getiriler[(ikinci, dn)]
                satir.append(dict(evren=ev, strateji=ad, donem=dn, varyant="strateji", **bt.ozet(r)))
            k = pd.concat({ad: getiriler[(ad, dn)] for ad in ["aylik_momentum (mevcut)", "deger (yalniz temel)"]}, axis=1)
            satir.append(dict(evren=ev, strateji="korelasyon momentum-deger (gunluk)", donem=dn, varyant="bilgi",
                              sharpe=k.corr().iloc[0, 1]))
    for dn, (b, e) in DONEMLER.items():
        satir.append(dict(evren="-", strateji="SPY_al_tut", donem=dn, varyant="kiyas", **bt.ozet(spy.pct_change().loc[b:e])))
    sonuc = pd.DataFrame(satir)
    sonuc.to_csv(os.path.join(a.cikti, "temel_birlesik_ozet.csv"), index=False)
    pd.DataFrame(kapsam).to_csv(os.path.join(a.cikti, "temel_kapsam.csv"), index=False)
    with pd.option_context("display.width", 250, "display.max_rows", 500, "display.float_format", "{:.3f}".format):
        print(pd.DataFrame(kapsam))
        print(sonuc[sonuc.varyant != "rastgele_ayni_filtre"][["evren", "strateji", "donem", "yillik_getiri", "sharpe", "azami_dusus", "islem", "ort_islem"]])
        print(sonuc[sonuc.varyant == "rastgele_ayni_filtre"][["evren", "strateji", "donem", "yillik_getiri", "sharpe"]])


if __name__ == "__main__":
    main()
