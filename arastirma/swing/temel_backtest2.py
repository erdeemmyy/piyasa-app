"""Ikinci tur: kazanc surprizi (SUE) + momentum ve rejime gore agirlik / oynaklik olcekleme.
Dayanak: Chan-Jegadeesh-Lakonishok 1996, Novy-Marx 2015 (kazanc momentumu), Daniel-Moskowitz 2016 (momentum
cokusleri: ayi piyasasi sonrasi toparlanma), Barroso-Santa-Clara 2015 (oynaklik olcekleme). Parametreler literaturden;
AYARLANMADI. Kullanim: python temel_backtest2.py --veri DATA --cikti sonuclar"""
import argparse, os
import numpy as np, pandas as pd
from swing import veri, stratejiler as st, backtest as bt
from temel import skorlar
from calistir_backtest import faktor_tablosu
from temel_backtest import DONEMLER, P_AY, sira

SUE_GECERLI_GUN = 95      # takvim gunu: bir sonraki ceyrek verisine kadar
HEDEF_VOL = 0.12          # Barroso-Santa-Clara
P_60 = dict(tut=60, stop_atr=3.0, atr="atr22", hedef_R=None)


def sue_panel(cey, takvim, hisseler):
    cey = cey.dropna(subset=["sue"]).rename(columns={"filed": "dosyalama"})
    p = skorlar.gunluk_panel(cey, "sue", takvim, hisseler)
    # gunluk_panel ESKIME_GUN kullanir; SUE icin daha kisa gecerlilik
    yas = skorlar.gunluk_panel(cey.assign(t=cey["dosyalama"].astype("int64") / 86400e9), "t", takvim, hisseler)
    gun = pd.DataFrame(np.asarray(takvim.astype("int64") / 86400e9)[:, None] - yas.values, index=takvim, columns=hisseler)
    return p.where(gun <= SUE_GECERLI_GUN), gun


def olcekle(r, hedef=HEDEF_VOL, pencere=126, tavan=1.0):
    vol = r.rolling(pencere, min_periods=60).std().shift(1) * np.sqrt(252)
    w = (hedef / vol).clip(upper=tavan).fillna(tavan)
    return r * w, w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--veri", default="data"); ap.add_argument("--cikti", default="sonuclar"); ap.add_argument("--tohum", type=int, default=5)
    a = ap.parse_args(); os.makedirs(a.cikti, exist_ok=True)
    smap = veri.sektor_haritasi(); sek = veri.sektor_kapanis(); durum = veri.piyasa_durumu()
    sec = pd.read_parquet(os.path.join(a.veri, "sec_yillik.parquet"))
    cey = pd.read_parquet(os.path.join(a.veri, "sec_ceyrek.parquet"))
    ham = pd.read_pickle(os.path.join(a.veri, "ham_kapanis.pkl"))
    p1 = veri.panel_yukle(os.path.join(a.veri, "evren1.pkl")); spy = p1["Close"]["SPY"]
    evrenler = {"evren1": p1, "evren2": veri.panel_yukle(os.path.join(a.veri, "evren2.pkl"))}
    # panik/toparlanma rejimi (Daniel-Moskowitz): SPY 24 aylik getirisi < 0 veya son 126 gunde FIRSAT
    d = durum.shift(1).reindex(spy.index).ffill()
    panik = (spy / spy.shift(504) - 1 < 0) | (d == "FIRSAT").astype(float).rolling(126, min_periods=1).max().astype(bool)
    panik = panik.shift(1).fillna(False)
    satir = []
    for ev, px in evrenler.items():
        px = {k: v.drop(columns=[c for c in ["SPY", "QQQ", "IWM", "DIA", "^VIX"] if c in v.columns]).loc["2007":] for k, v in px.items()}
        B = st.hazirla(px, faktor_tablosu(px["Close"], smap, sek), spy, durum=durum, sektor=smap)
        T = skorlar.paneller(sec, ham, B["C"], smap)
        sue, sue_yas = sue_panel(cey, B["C"].index, B["C"].columns)
        taban = B["likit"] & B["spy_ok"]
        mom_skor, _ = st.aylik_momentum(B)
        mom_ham = 0.5 * sira(B["mom"], taban) + 0.5 * sira(B["z52"], taban)
        sue_r = sira(sue, taban)
        taze = sue_yas <= 60     # bilanco sonrasi ilk 60 gun
        S = {
            "aylik_momentum (mevcut)": (mom_skor, P_AY),
            "momentum + SUE>0 filtresi": (mom_skor.where(sue > 0), P_AY),
            "SUE + momentum birlesik sira (mom>0, SUE>0)": ((0.5 * sue_r + 0.5 * mom_ham).where(taban & (B["mom"] > 0) & (sue > 0)), P_AY),
            "yalniz SUE (kazanc momentumu)": (sue_r.where(taban & (sue > 0)), P_AY),
            "SUE taze (bilanco sonrasi <=60g) + mom>0, 60g tut": ((0.5 * sue_r + 0.5 * mom_ham).where(taban & taze & (B["mom"] > 0) & (sue > 0)), P_60),
            "deger (yalniz temel)": (sira(T["deger"], taban), P_AY),
        }
        getiri = {}
        for ad, (sk, p) in S.items():
            sk = sk.where(taban)
            for dn, (b, e) in DONEMLER.items():
                r, isl, mz = bt.calistir(B, sk, p, bas=b, bit=e)
                getiri[(ad, dn)] = r
                satir.append(dict(evren=ev, strateji=ad, donem=dn, varyant="strateji", **bt.ozet(r, isl, mz)))
                if ad != "deger (yalniz temel)":
                    oz = [bt.ozet(*bt.calistir(B, sk, p, rastgele=s, bas=b, bit=e)) for s in range(a.tohum)]
                    satir.append(dict(evren=ev, strateji=ad, donem=dn, varyant="rastgele_ayni_filtre", **pd.DataFrame(oz).mean(numeric_only=True).to_dict()))
            print(ev, ad, "tamam", flush=True)
        for dn, (b, e) in DONEMLER.items():
            rm, rd = getiri[("aylik_momentum (mevcut)", dn)], getiri[("deger (yalniz temel)", dn)]
            pk = panik.reindex(rm.index).fillna(False)
            wm = pd.Series(np.where(pk, 0.25, 0.5), index=rm.index)
            ek = {
                "karisim 50/50 momentum+deger": 0.5 * rm + 0.5 * rd,
                "karisim rejimli (panikte %25 momentum)": wm * rm + (1 - wm) * rd,
                "momentum oynaklik olcekli (hedef %12, kaldiracsiz)": olcekle(rm)[0],
                "karisim 50/50 oynaklik olcekli momentum": 0.5 * olcekle(rm)[0] + 0.5 * rd,
                "karisim rejimli + oynaklik olcekli momentum": wm * olcekle(rm)[0] + (1 - wm) * rd,
            }
            for ad, r in ek.items():
                satir.append(dict(evren=ev, strateji=ad, donem=dn, varyant="strateji", **bt.ozet(r)))
            satir.append(dict(evren=ev, strateji="panik gun orani", donem=dn, varyant="bilgi", sharpe=pk.mean()))
            satir.append(dict(evren=ev, strateji="ort. momentum agirligi (olcekli)", donem=dn, varyant="bilgi", sharpe=olcekle(rm)[1].mean()))
    for dn, (b, e) in DONEMLER.items():
        satir.append(dict(evren="-", strateji="SPY_al_tut", donem=dn, varyant="kiyas", **bt.ozet(spy.pct_change().loc[b:e])))
    sonuc = pd.DataFrame(satir); sonuc.to_csv(os.path.join(a.cikti, "temel_birlesik_ozet2.csv"), index=False)
    s = sonuc[sonuc.varyant.isin(["strateji", "kiyas", "bilgi"])]
    with pd.option_context("display.width", 300, "display.max_columns", 40, "display.float_format", "{:.3f}".format):
        for v in ["yillik_getiri", "sharpe", "azami_dusus"]:
            print(v); print(s.pivot_table(index="strateji", columns=["donem", "evren"], values=v))
        print(sonuc[sonuc.varyant == "rastgele_ayni_filtre"].pivot_table(index="strateji", columns=["donem", "evren"], values="sharpe"))


if __name__ == "__main__":
    main()
