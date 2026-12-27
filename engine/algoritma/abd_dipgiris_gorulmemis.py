"""Gece 28 Ara 2026 — hipotez: genişlik DİP BÖLGESİNE İLK GİRİŞ (SMA200 üstündeki hisse oranı %30 altına iniyor) görülmemiş veride de sonraki 3 ayda
ortalamanın üstünde getiri bırakıyor mu?  27 Ara gecesi ABD 1998-2026'da ön kayıtsız bulundu (12 olay, 10 artı, +6,3 puan); o dönem kanıt SAYILMAZ.

  python algoritma/abd_dipgiris_gorulmemis.py --veri       (dört piyasanın kapanışları → veri/dipgiris.pkl, ~2 dk)
  python algoritma/abd_dipgiris_gorulmemis.py --denetim    (hisse sayısı, olay sayısı ve tarihleri; GETİRİ yazmaz)
  python algoritma/abd_dipgiris_gorulmemis.py              (tam çalışma)

ÖN KAYIT (getiriler görülmeden, yalnız hisse / olay sayılarına bakılarak yazıldı)
- Sinyal: oran < 30 (dip.py'deki eşik, DEĞİŞTİRİLMEDİ). OLAY = önceki 60 işlem gününde oran hiç 30 altında değilken gelen ilk gün.
- Ölçü: t+1 kapanışından t+64 kapanışına (63 işlem günü) endeks getirisi eksi aynı dönemdeki tüm günlerin ortalaması (fark).
- Piyasalar ve dönem: ABD 1973-1997 (yarılar 1973-84 / 1985-97, ^GSPC; Yahoo'da o yıllara uzanan 209 büyük şirketten en az 40'ı; 1973'ten önce yalnız ~30 hisse var);
  Avrupa 2000-26 (142 hisse; DAX, FTSE, CAC günlük getirilerinin ortalaması); Japonya 2001-26 (156 hisse, ^N225); BIST 2007-26 (USD, XU100, kolun evreni). En az 60 hisse.
- Bağımsızlık: Avrupa / Japonya / BIST olaylarının çoğu ABD 1998-2026 olaylarıyla aynı krizlerdir, yeni kanıt değildir. BAĞIMSIZ HAVUZ = ABD 1973-97 olaylarının hepsi +
  öteki piyasalarda ABD 1998-2026 dip bölgesi olaylarına (abd_dipgosterge60_olay.csv) ve havuza daha önce giren olaylara (sıra Avrupa, Japonya, BIST) 90 takvim gününden uzak olanlar.
- 'Görülmemiş veride doğrulandı' için HEPSİ: (1) ABD 1973-97 farkı tüm dönemde ve iki yarıda artı; dairesel kaydırma tek yanlı p, Holm (4 piyasa) < 0,05;
  (2) öteki üç piyasanın en az ikisinde fark artı; (3) bağımsız havuzun ortalama farkı artı, her olay için kendi piyasasından rastgele gün çekerek (20.000) p < 0,05 ve tek olay
  çıkınca işaret dönmüyor; (4) ABD 1973-97'de benzer endeks düşüş derinliğindeki günlere göre de fark artı (yoksa genişlik, 'düşmüşken al'dan fazlasını söylemiyor).
- Güç (önceden bilinen zayıflık): ABD 1973-97'de 10 olay var, 1985-97 yarısında yalnız 2 (Ekim 1987, Ağustos 1990); oran Mart 1973'te başladığı için ilk olayın
  (27 Nisan 1973) sessizlik penceresi eksik. Küçük etkiler görülemez; geçmemek 'işe yaramaz' demek değildir.
- Yanlılık: hisseler bugün yaşayan büyük şirketler; bu, oranı yukarı iter (eşik daha seyrek ve daha derinde geçilir). Endeks getirisini doğrudan şişirmez.
- Karar: geçse bile bu gece motora bağlanmaz (önce al-sat politikası sınaması gerekir); geçmezse konu kapanır, ekrana iddia yazılmaz.
- Bilgi (ölçüt değil): ufuk 21 / 126 / 252; eşik 20 / 25 / 35 / 40; olay arası 20; Nasdaq ve NYSE bileşik (1973-97); ilk sinyalden sonraki en derin kapanış; ABD 1998-2026'nın bu
  uzun ömürlü evrenle tekrarı; ABD 1963-72 (~30 hisse).
Motor dosyası değiştirilmez."""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, bist_uyari60 as BU
SON = BU.SON; PKL = os.path.join(veri.VERI, "dipgiris.pkl"); T = pd.Timestamp; H, ARA, ALT = 63, 60, 30
ABD = """AA ABT ADM AEP AFL AIG ALK AME AMD AMAT AAPL APA APD AVY AXP AZO BA BAC BAX BCE BDX BEN BF-B BK BMY BP C CAG CAH CAT CB CCL CI CINF CL CLF CLX CMA CMI CMS CNA CNP COP
COST CPB CSX CTAS CVS CVX D DD DE DHR DIS DOV DOW DTE DUK EBF ECL ED EFX EIX EMR EQT ES ETN ETR EXC F FDX FE FITB FMC FRT GCO GD GE GIS GLW GPC GT GWW HAL HAS HBAN HD HES HIG
HL HON HP HPQ HRB HRL HSY HUM IBM IFF INTC IP ITT ITW JCI JNJ JPM K KEY KMB KO KR L LEG LLY LMT LNC LOW LPX LUV MAS MAT MCD MCK MDT MKC MMC MMM MO MRK MRO MSFT MSI MTB MU MUR NAV
NC NEE NEM NI NKE NL NOC NSC NTRS NUE NWL OKE OLN OMC ORCL OXY PBI PCAR PCG PEG PEP PFE PG PGR PH PHM PKI PNC PNR PNW PPG PPL PVH R RTX ROK ROL RRC S SCHW SHW SLB SNA SO SON SPGI STT
STZ SWK SWN SYY T TAP TFC TGT THC TJX TMO TR TRV TSN TT TXN TXT UGI UIS UNM UNP USB VFC VMC VZ WBA WDC WEC WFC WHR WMB WMK WMT WY X XEL XOM XRX""".split()
AVR = """ADS.DE ALV.DE BAS.DE BAYN.DE BEI.DE BMW.DE CBK.DE CON.DE DBK.DE DTE.DE EOAN.DE FME.DE FRE.DE HEI.DE HEN3.DE IFX.DE LHA.DE LIN.DE MRK.DE MUV2.DE RWE.DE SAP.DE SIE.DE TKA.DE VOW3.DE
PUM.DE HNR1.DE SDF.DE G1A.DE RHM.DE AC.PA ACA.PA AI.PA AIR.PA BN.PA BNP.PA CA.PA CAP.PA CS.PA DG.PA DSY.PA EN.PA ENGI.PA GLE.PA HO.PA KER.PA LR.PA MC.PA ML.PA OR.PA ORA.PA PUB.PA RI.PA RMS.PA RNO.PA
SAF.PA SAN.PA SGO.PA STMPA.PA SU.PA SW.PA TTE.PA UG.PA VIE.PA VIV.PA AAL.L ABF.L ANTO.L AV.L AZN.L BA.L BARC.L BATS.L BNZL.L BP.L BT-A.L CNA.L CPG.L CRDA.L DGE.L GSK.L HLMA.L HSBA.L IMB.L JMAT.L KGF.L
LAND.L LGEN.L LLOY.L MKS.L NG.L NWG.L NXT.L PRU.L PSON.L REL.L RIO.L RR.L RTO.L SBRY.L SDR.L SGE.L SHEL.L SMIN.L SN.L SSE.L STAN.L SVT.L TSCO.L ULVR.L UU.L VOD.L WPP.L WTB.L ASML.AS HEIA.AS INGA.AS PHIA.AS
AKZA.AS AD.AS KPN.AS RAND.AS WKL.AS AGN.AS NESN.SW NOVN.SW ROG.SW UBSG.SW ZURN.SW ABBN.SW SREN.SW SCMN.SW GIVN.SW SAN.MC BBVA.MC TEF.MC IBE.MC REP.MC ITX.MC ENI.MI ENEL.MI ISP.MI UCG.MI G.MI TIT.MI""".split()
JAP = [x + ".T" for x in """1605 1801 1802 1803 1812 1925 1928 2002 2282 2501 2502 2503 2801 2802 2871 2914 3401 3402 3405 3407 3861 4004 4005 4021 4042 4043 4061 4063 4183 4188 4208 4452 4502 4503 4506 4507 4519
4523 4543 4631 4901 4902 4911 5020 5101 5108 5201 5214 5233 5301 5332 5333 5401 5406 5411 5631 5706 5711 5713 5801 5802 5803 6103 6113 6301 6302 6305 6326 6361 6367 6471 6472 6473 6479 6501 6503 6504 6594
6701 6702 6752 6758 6762 6841 6857 6902 6952 6954 6971 6976 7011 7012 7013 7201 7202 7203 7205 7211 7261 7267 7269 7270 7272 7731 7733 7751 7752 7911 7912 7951 7974 8001 8002 8015 8031 8035 8053 8058
8233 8252 8253 8267 8304 8306 8331 8591 8601 8604 8801 8802 8804 8830 9001 9005 9007 9008 9009 9020 9021 9022 9062 9064 9101 9104 9107 9202 9301 9432 9433 9501 9502 9503 9531 9532 9602 9735 9766 9984""".split()]


def indir():
    kap = lambda D: pd.DataFrame({k: v.Close for k, v in D.items()})
    A = kap(veri._yf(ABD, "1961-01-01")); V = kap(veri._yf(AVR, "1998-01-01")); J = kap(veri._yf(JAP, "1998-01-01"))
    E = kap(veri._yf(["^GSPC", "^IXIC", "^NYA", "^GDAXI", "^FTSE", "^FCHI", "^N225"], "1961-01-01")); B = veri.bist()
    BH = pd.DataFrame({k: v.Close for k, v in B["hisse"].items()}); pd.to_pickle(dict(A=A, V=V, J=J, E=E, B=BH, X=B["endeks"].Close), PKL)
    for ad, d in (("ABD", A), ("Avrupa", V), ("Japonya", J), ("BIST", BH)): print(ad, d.shape)



DON = {"ABD": {"tümü": (T("1973-01-01"), T("1998-01-01")), "1973-84": (T("1973-01-01"), T("1985-01-01")), "1985-97": (T("1985-01-01"), T("1998-01-01"))},
       "Avrupa": {"tümü": (T("2000-01-01"), None), "2000-12": (T("2000-01-01"), T("2013-01-01")), "2013-26": (T("2013-01-01"), None)},
       "Japonya": {"tümü": (T("2001-01-01"), None), "2001-13": (T("2001-01-01"), T("2014-01-01")), "2014-26": (T("2014-01-01"), None)},
       "BIST": {"tümü": (T("2007-01-01"), None), "2007-16": (T("2007-01-01"), T("2017-01-01")), "2017-26": (T("2017-01-01"), None)}}
ESKI = {"tümü": (T("1998-01-01"), None)}; ILK = {"tümü": (T("1963-01-01"), T("1973-01-01"))}


def oran(C, enaz):
    m = C.rolling(200).mean(); ok = C.notna() & m.notna(); n = ok.sum(axis=1); return (((C > m) & ok).sum(axis=1) / n * 100)[n >= enaz]


def yukle():
    X = pd.read_pickle(PKL); E = X["E"]; av = E[["^GDAXI", "^FTSE", "^FCHI"]]; av = av[av.index >= "1998-01-01"].dropna(how="all").ffill()
    ser = {"ABD": (X["A"], E["^GSPC"].dropna(), 40), "Avrupa": (X["V"], 100 * (1 + av.pct_change(fill_method=None).mean(axis=1).fillna(0)).cumprod(), 60),
           "Japonya": (X["J"], E["^N225"].dropna().loc["1999":], 60), "BIST": (X["B"], X["X"].dropna(), 60)}
    out = {}
    for ad, (C, e, k) in ser.items():
        C = C.reindex(e.index).ffill(limit=5); out[ad] = dict(C=C, idx=e.index, c=e.values, b=oran(C, k))       # tatil farkı: en çok 5 gün taşınır
    return out, E


def sinyal(b, idx, don, alt=ALT):
    a, z = don["tümü"]; s = (b < alt).reindex(idx).fillna(False).astype(bool).values
    # sessizlik penceresi dönem başından önceki günleri de görsün: yalnız dönem sonu kesilir
    return s & np.asarray((idx < z) if z is not None else np.ones(len(idx), bool))


def olay_sira(s, idx, don, ara=ARA):
    ev = BU.olaylar(s, ara); return ev[idx[ev] >= don["tümü"][0]]


def havuz(D):
    """Bağımsız olaylar: [(piyasa, sıra, tarih)]."""
    e = pd.read_csv(os.path.join(SON, "abd_dipgosterge60_olay.csv"), parse_dates=["tarih"]); yasak = list(e[e.uyari == "dip"].tarih); out = []
    for ad, d in D.items():
        for i in olay_sira(sinyal(d["b"], d["idx"], DON[ad]), d["idx"], DON[ad]):
            t = d["idx"][i]
            if ad == "ABD" or all(abs((t - y).days) > 90 for y in yasak): out.append((ad, i, t)); yasak.append(t)
    return out


def main():
    D, E = yukle(); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    if "--denetim" in sys.argv:
        for ad, d in D.items():
            b, idx = d["b"], d["idx"]; ev = olay_sira(sinyal(b, idx, DON[ad]), idx, DON[ad])
            print(ad, "oran", b.index[0].date(), b.index[-1].date(), "| boş gün", int(b.reindex(idx[idx >= DON[ad]["tümü"][0]]).isna().sum()), "| olay", len(ev), [str(idx[i].date()) for i in ev])
        print("bağımsız havuz", [(a, str(t.date())) for a, _, t in havuz(D)]); return
    sat, P, olay = [], {}, []
    def ek(ad, durum, don, idx, v, s, h=H, ara=ARA):
        BU.DONEM = don; sat.extend(dict(piyasa=ad, durum=durum, donem=k, **r) for k, r in BU.olc(idx, v, s, h=h, ara=ara).items())
    for ad, d in D.items():
        idx, c, b, don = d["idx"], d["c"], d["b"], DON[ad]; s = sinyal(b, idx, don); a, z = don["tümü"]; ek(ad, "ana", don, idx, c, s)
        for u in (21, 126, 252): ek(ad, f"ufuk {u}", don, idx, c, s, h=u)
        ek(ad, "olay arası 20", don, idx, c, s, ara=20)
        for q in (20, 25, 35, 40): ek(ad, f"eşik {q}", don, idx, c, sinyal(b, idx, don, q))
        y = BU.ileri(c, H); m = BU.gecerli(idx, y, H, a, z); t = y[m].mean(); ev = olay_sira(s, idx, don); ev = ev[m[ev]]; v = y[ev]
        P[ad], sd = BU.kaydirma(idx, c, s, 1, h=H, ara=ARA, a=a, b=z); BU.DONEM = don; dr = BU.derinlik(idx, c, s, h=H, ara=ARA)
        cik = [np.delete(v, i).mean() - t for i in range(len(v))]
        print(f"{ad}: olay {len(v)} artı {(v > 0).sum()} ort {v.mean():.2f} tüm {t:.2f} fark {v.mean() - t:+.2f} | p {P[ad]:.4f} sapma {sd:.2f} | tek olay çıkınca {min(cik):.2f} … {max(cik):.2f} | derinlik kıyası",
              {k: (round(float(x), 2), n) for k, (x, n) in dr.items()})
        olay += [dict(piyasa=ad, tarih=str(idx[i].date()), oran=round(float(b[idx[i]]), 1), getiri63=round(float(y[i]), 1), fark=round(float(y[i] - t), 1), en_derin=round(float(100 * (c[i:i + 64].min() / c[i] - 1)), 1)) for i in ev]
    o = sorted(P, key=P.get); hp, son = {}, 0.0
    for k, ad in enumerate(o): son = max(son, min(1.0, (len(o) - k) * P[ad])); hp[ad] = round(son, 4)
    print("Holm (4):", hp)
    rg = np.random.default_rng(20261228); f, cek = [], []
    for ad, i, t in havuz(D):
        d = D[ad]; a, z = DON[ad]["tümü"]; y = BU.ileri(d["c"], H); m = BU.gecerli(d["idx"], y, H, a, z)
        if m[i]: g = y[m] - y[m].mean(); f.append((ad, t, y[i] - y[m].mean())); cek.append(rg.choice(g, 20000))
    x = np.array([q[2] for q in f]); r = np.mean(cek, axis=0); cik = [np.delete(x, i).mean() for i in range(len(x))]
    print(f"BAĞIMSIZ HAVUZ olay {len(x)} artı fark {(x > 0).sum()} ort fark {x.mean():+.2f} p {(1 + (r >= x.mean()).sum()) / 20001:.4f} sapma {r.std():.2f} | tek olay çıkınca {min(cik):.2f} … {max(cik):.2f}")
    print("   yalnız ABD dışı:", [(a, str(t.date()), round(float(v), 1)) for a, t, v in f if a != "ABD"])
    d = D["ABD"]; idx = d["idx"]; s = sinyal(d["b"], idx, DON["ABD"])
    for k in ("^IXIC", "^NYA"): ek("ABD", k, DON["ABD"], idx, E[k].reindex(idx).ffill().values, s)
    ek("ABD", "1998-2026, uzun ömürlü evren", ESKI, idx, d["c"], sinyal(d["b"], idx, ESKI)); ek("ABD", "1963-72, ~30 hisse", ILK, idx, d["c"], sinyal(oran(d["C"], 25), idx, ILK))
    O = pd.DataFrame(sat).round(2); O.to_csv(os.path.join(SON, "abd_dipgiris_gorulmemis_ozet.csv"), index=False); print(O.to_string(index=False))
    O = pd.DataFrame(olay); O.to_csv(os.path.join(SON, "abd_dipgiris_gorulmemis_olay.csv"), index=False); print(O.to_string(index=False))


if __name__ == "__main__":
    indir() if "--veri" in sys.argv else main()
