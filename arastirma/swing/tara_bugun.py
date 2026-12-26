"""Bugunun swing adaylari (uc vade). Veriyi Yahoo'dan indirir, her strateji icin en iyi N adayi,
giris referansi, ATR stopu, hedef ve risk tabanli adet ile yazar.

Kullanim:
  python tara_bugun.py --sermaye 100000 --risk 0.01 [--evren evren1|evren2|hepsi] [--json cikti.json]
Sonuclar yatirim tavsiyesi degildir."""
import argparse, json, os
import numpy as np
import pandas as pd
from swing import veri, stratejiler as st, backtest as bt
from calistir_backtest import faktor_tablosu

# Backtest bulgusuna gore onerilen kullanim (bkz. README)
NOT = {
    "gunluk_donus": "Kenarin buyuk kismi kapanista girildiginde var; ertesi acilista girmek getirinin yarisini goturuyor. Maliyete cok duyarli.",
    "gunluk_teknik": "Karsilastirma icin. Backtest'te her donemde zarar etti; kullanilmasi onerilmez.",
    "haftalik_artik_donus": "Donem ve evrene gore tutarsiz; rastgele secimden belirgin iyi degil.",
    "haftalik_teknik": "Karsilastirma icin; rastgele secimle ayni duzeyde.",
    "aylik_momentum": "2001-2018'de en iyi risk/getiri; 2019-2026'da SPY al-tut'un gerisinde. Oynaklik olcekli (hedef %12): azami dusus 4/4 testte azaldi, getiri 1-4 puan dusuk.",
    "aylik_teknik": "Karsilastirma icin; rastgele secimle ayni duzeyde.",
    "gunluk_donus_kurallar": "Rapor kurallariyla (beta araligi, piyango elemesi, sektor siniri). Azami dususu yariya indirdi ama 2019-2026'da getiriyi dusurdu.",
    "haftalik_artik_donus_kurallar": "Rapor kurallariyla. Azami dusus belirgin dustu; getiri/Sharpe karisik.",
    "aylik_momentum_kurallar": "Rapor kurallariyla. 2001-2018'de Sharpe artti, 2019-2026'da beta filtresi yuksek betali kazananlari disarida biraktigi icin geriledi.",
    "short_tepki": "Tek hisse short (yalniz AYI rejiminde). Backtest'te kenari yok, yilda ~20 islem; odunc maliyeti ve acik pozisyon orani mutlaka kontrol edilmeli.",
}


def olay_kontrol(t, tut_gun, short=False):
    """Bilanco tarihi ve (short icin) acik pozisyon orani; Yahoo'dan, basarisizsa None."""
    import yfinance as yf
    out = {"bilanco": None, "bilanco_yakin": None}
    try:
        tk = yf.Ticker(t)
        cal = tk.calendar or {}
        ed = cal.get("Earnings Date") if isinstance(cal, dict) else None
        if ed:
            d = pd.Timestamp(ed[0])
            out["bilanco"] = str(d.date())
            out["bilanco_yakin"] = bool(0 <= (d - pd.Timestamp.today().normalize()).days <= tut_gun * 7 / 5 + 1)
        if short:
            info = tk.info or {}
            out["acik_pozisyon_orani"] = info.get("shortPercentOfFloat")
            out["gun_kapama"] = info.get("shortRatio")
    except Exception:
        pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sermaye", type=float, default=100000); ap.add_argument("--risk", type=float, default=0.01)
    ap.add_argument("--n", type=int, default=5); ap.add_argument("--evren", default="hepsi")
    ap.add_argument("--veri", default=None, help="Indirmek yerine hazir pickle klasoru (evren1.pkl, evren2.pkl)")
    ap.add_argument("--json", default=None)
    ap.add_argument("--olaysiz", action="store_true", help="Bilanco / acik pozisyon kontrolunu atla (hizli)")
    a = ap.parse_args()
    smap = veri.sektor_haritasi()
    tick = [t for t in smap if a.evren == "hepsi" or (a.evren == "evren1") == (t in __import__("evren").SEKTOR)]
    if a.veri:
        pans = [veri.panel_yukle(os.path.join(a.veri, f)) for f in ["evren1.pkl", "evren2.pkl"]]
        px = {k: pd.concat([p[k] for p in pans], axis=1) for k in pans[0]}
        px = {k: v.loc[:, ~v.columns.duplicated()] for k, v in px.items()}
    else:
        pan = veri.indir(sorted(set(tick + ["SPY"] + veri.SEKTOR_ETF)), start="2023-01-01")
        px = {k: pan.xs(k, axis=1, level=1) for k in ["Open", "High", "Low", "Close", "Volume"]}
    sek = px["Close"][[c for c in ["SPY"] + veri.SEKTOR_ETF if c in px["Close"].columns]]
    spy = px["Close"]["SPY"]
    px = {k: v[[t for t in tick if t in v.columns]] for k, v in px.items()}
    durum = veri.piyasa_durumu()
    if durum is not None:     # canli tarama: son bilinen durum bugune tasinir (hazirla bir gun geciktirir)
        durum = durum.reindex(durum.index.union(px["Close"].index)).ffill()
        durum = pd.concat([durum, pd.Series([durum.iloc[-1]], index=[durum.index[-1] + pd.Timedelta(days=1)])])
    B = st.hazirla(px, faktor_tablosu(px["Close"], smap, sek), spy, durum=durum, sektor=smap)
    gun = B["C"].index[-1]
    pd_durum = None if durum is None else str(durum.iloc[-1])
    rejim = str(B["rejim"].iloc[-1])
    cikti = dict(tarih=str(gun.date()), piyasa_spy_200g_ustunde=bool(B["spy_ok"].iloc[-1, 0]),
                 piyasa_yonu_durumu=pd_durum, rejim=rejim,
                 long_beta_araligi=list(st.LONG_BETA[rejim]), short_izinli=bool(rejim == "AYI"),
                 uyari="Yatirim tavsiyesi degildir. Gecmis performans gelecegi garanti etmez.", stratejiler={})
    for ad, fn in st.STRATEJILER.items():
        skor, p = fn(B)
        yon = p.get("yon", 1); kurallar = "sektor_siniri" in p
        olcek_bilgi = None
        carpan = 1.0
        if p.get("oynaklik_hedef"):
            # oynaklik olcekleme: stratejinin olceksiz "golge" portfoyunun son 126 gunluk oynakligi
            golge = {k: v for k, v in p.items() if k != "oynaklik_hedef"}
            r0, _, _ = bt.calistir(B, skor, golge)
            son = r0.iloc[-126:]
            vol = float(son.std() * np.sqrt(252)) if (son != 0).sum() >= 60 else float("nan")
            carpan = min(1.0, p["oynaklik_hedef"] / vol) if np.isfinite(vol) and vol > 0 else 1.0
            olcek_bilgi = dict(hedef_oynaklik=p["oynaklik_hedef"], golge_portfoy_oynakligi=None if not np.isfinite(vol) else round(vol, 3),
                               pozisyon_carpani=round(carpan, 3),
                               aciklama="Adetler bu carpanla kucultuldu (kaldiracsiz). Amac yalniz dususu sinirlamak; getiriyi dusurur.")
        s = skor.iloc[-1].dropna().sort_values(ascending=False)
        adaylar, sek_say = [], {}
        for t, v in s.items():
            if len(adaylar) >= a.n:
                break
            if kurallar and sek_say.get(smap.get(t), 0) >= p["sektor_siniri"]:
                continue
            olay = olay_kontrol(t, p["tut"], short=yon < 0) if (kurallar and not a.olaysiz) else {}
            if olay.get("bilanco_yakin"):
                continue            # rapor: bilanco tarihi elde tutma suresine denk gelen hisse elenir
            if yon < 0 and (olay.get("acik_pozisyon_orani") or 0) > 0.20:
                continue            # rapor: acik pozisyon orani cok yuksekse (squeeze riski) short acma
            sek_say[smap.get(t)] = sek_say.get(smap.get(t), 0) + 1
            c = float(B["C"].at[gun, t]); atr = float(B[p["atr"]].at[gun, t])
            risk = p["stop_atr"] * atr
            adet = int(np.floor(a.sermaye * a.risk * p.get("risk_carpani", 1.0) / risk)) if risk > 0 else 0
            adet = min(adet, int(a.sermaye * 0.2 / c))          # tek pozisyon en fazla sermayenin %20'si
            adet = int(np.floor(adet * carpan))                  # oynaklik olcekleme (yoksa 1.0)
            b = B["beta252"].at[gun, t]
            adaylar.append(dict(hisse=t, yon="short" if yon < 0 else "long", sektor=smap.get(t), skor=round(float(v), 3),
                                kapanis=round(c, 2), stop=round(c - yon * risk, 2),
                                hedef=None if not p["hedef_R"] else round(c + yon * p["hedef_R"] * risk, 2),
                                tutma_gun=p["tut"], atr=round(atr, 2), adet=adet,
                                beta=None if pd.isna(b) else round(float(b), 2),
                                max21=round(float(B["max21"].at[gun, t]), 3), ozgul_oynaklik=round(float(B["ioz"].at[gun, t]), 3),
                                piyango=bool(B["piyango"].at[gun, t]),
                                rsi14=round(float(B["rsi14"].at[gun, t]), 1), rsi2=round(float(B["rsi2"].at[gun, t]), 1), **olay))
        cikti["stratejiler"][ad] = dict(vade=st.VADE[ad], parametreler=p, not_=NOT[ad], adaylar=adaylar, oynaklik_olcekleme=olcek_bilgi)
    # beta-notr hedge onerisi: rapor kurallarina uyan long adaylarin toplam beta maruziyeti kadar SPY short'u
    spy_px = float(spy.iloc[-1])
    hedge = {}
    for ad, d in cikti["stratejiler"].items():
        if ad.endswith("_kurallar") and d["adaylar"]:
            bm = sum(x["adet"] * x["kapanis"] * (x["beta"] or 1.0) for x in d["adaylar"])
            hedge[ad] = dict(long_tutar=round(sum(x["adet"] * x["kapanis"] for x in d["adaylar"]), 0),
                             beta_maruziyeti=round(bm, 0), spy_short_adet=int(round(bm / spy_px)))
    cikti["beta_notr_hedge"] = dict(aciklama="Long adaylarin tamami alinirsa, piyasa riskini sifirlamak icin satilacak SPY adedi "
                                    "(short tutari = long tutari x long betasi). Backtest'te hedge getiriyi sifira yakin indirdi; "
                                    "secim becerisi olmadan hedge yalniz riski azaltir.", **hedge)
    if a.json:
        with open(a.json, "w") as f:
            json.dump(cikti, f, ensure_ascii=False, indent=2)
    print(f"Tarih {cikti['tarih']} | SPY 200g ustunde: {cikti['piyasa_spy_200g_ustunde']} | piyasa yonu: {pd_durum} | rejim: {rejim} | long beta: {st.LONG_BETA[rejim]} | short izinli: {rejim == 'AYI'}")
    for ad, d in cikti["stratejiler"].items():
        print(f"\n[{d['vade']}] {ad}  - {d['not_']}")
        if d["adaylar"]:
            if d.get("oynaklik_olcekleme"):
                print("  oynaklik olcekleme:", {k: v for k, v in d["oynaklik_olcekleme"].items() if k != "aciklama"})
            print(pd.DataFrame(d["adaylar"]).drop(columns=["sektor", "max21", "ozgul_oynaklik", "rsi14"], errors="ignore").to_string(index=False))
        else:
            print("  aday yok")
    print("\nBeta-notr hedge:", {k: v for k, v in cikti["beta_notr_hedge"].items() if k != "aciklama"})


if __name__ == "__main__":
    import sys; sys.path.insert(0, os.path.join(veri.PY_DIR, "hisse"))
    main()
