"""Dip/tepe al-sat uyarısı: genişletilmiş tarama ve örneklem dışı seçim (tur 2). ABD ve BIST ayrı.

  python algoritma/tara2.py abd
  python algoritma/tara2.py bist

Tur 1'den (tara.py) farkları
 - ABD endeks verisi 1962'den: kurallar 1963-2000 ile seçilir, 2001-2026 tamamen örneklem dışı. Böylece motorun kendi sınamasıyla
   (dt_poz.SINAMA: S&P 500 2001-2026, iki yarı 2001-2013 / 2014-2026) birebir aynı dönem kıyaslanır.
 - Yeni aileler: trend (SMA seviyesi), ortalama kesişimi, zaman serisi momentumu (kurallar.py).
 - Yeni politikalar: anahtar (tepe uyarısında %0 ya da %50'ye in, dip uyarısında %100'e dön).
 - Çapraz (dip kuralı A + tepe kuralı B) adayları yalnızca örneklem dışı başlangıcından ÖNCEKİ veriyle seçilir (sızıntı yok).
 - Örneklem dışı seçim yöntemleri: (1) SABİT: başlangıca kadarki veriyle tek kural seç, sonra hiç değiştirme;
   (2) YÜRÜYEN en iyi Sharpe, (3) YÜRÜYEN ilk 10 ortalaması, (4) YÜRÜYEN en iyi getiri/düşüş oranı (MAR).
   Her yıl başında yalnızca o güne kadarki veriye bakılır.
Pozisyon kuralı motorun dt_poz.politika'sı (hizli.py birebir kopyası), nakit getirisi 0, %0,1 maliyet, işlem t+1."""
import os, sys, time, argparse, json
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, BURA)
import veri, kurallar as K, degerlendir as D, hizli as Hz

SON = os.path.join(BURA, "sonuclar")
AYAR = dict(abd=dict(bas="1963-01-01", oos="2001-01-01", bolme="2014-01-01"),
            bist=dict(bas="2007-01-01", oos="2012-01-01", bolme="2019-01-01"))
POL = dict(D.POLITIKA)
POL.update(anahtar0=dict(alt=0.0), anahtar50=dict(alt=0.5))
# motorun kendi sınaması (dt_poz.SINAMA), aynı dönem, yalnız ABD
MOTOR_ABD = dict(tam=dict(yillik=7.6, mdd=-49, sharpe=0.50), y1=dict(yillik=4.7), y2=dict(yillik=10.3))


def uzun_abd():
    fn = os.path.join(veri.VERI, "abd_uzun.pkl")
    if os.path.exists(fn): return pd.read_pickle(fn)
    d = veri._yf(["^GSPC"], "1961-01-01")["^GSPC"]; pd.to_pickle(d, fn); return d


def agirlik(c, mu, mk, dip, tepe, pol):
    p = POL[pol]
    if "alt" in p: return Hz.anahtar(np.asarray(tepe, np.bool_), np.asarray(dip, np.bool_), float(p["alt"]))
    return Hz.politika(c, tepe, dip, p["a"], p["b"], p["c"], p.get("K", 10), mu=mu, mk=mk)


def getiri(r_gun, w):
    """r_gun: günlük getiri; w: t kapanışında bilinen hedef ağırlık -> t+1'de alınır, t+2 getirisinden itibaren işler."""
    ws = np.r_[1.0, 1.0, w[:-2]]; w1 = np.r_[1.0, w[:-1]]; dw = np.abs(np.diff(np.r_[1.0, w1]))
    return ws * r_gun - dw * D.MALIYET


def metrik(r):
    if len(r) < 60: return dict(yillik=np.nan, mdd=np.nan, sharpe=np.nan)
    eq = np.cumprod(1 + r); yil = len(r) / 252
    return dict(yillik=100 * (eq[-1] ** (1 / yil) - 1), mdd=100 * (eq / np.maximum.accumulate(eq) - 1).min(),
                sharpe=float(r.mean() / r.std() * np.sqrt(252)) if r.std() > 0 else np.nan)


def donem(r, idx, a, b=None):
    m = (idx >= pd.Timestamp(a)) & ((idx < pd.Timestamp(b)) if b else True)
    return metrik(r[m])


def ozet(r, idx, ay):
    o = {}
    for k, (a, b) in dict(tam=(ay["oos"], None), y1=(ay["oos"], ay["bolme"]), y2=(ay["bolme"], None)).items():
        for m, v in donem(r, idx, a, b).items(): o[f"{k}_{m}"] = v
    return o


def calistir(piy, ek=None, ekle_teknik=True, on="t2"):
    """ek: [(aile, params, fonksiyon, mk)] ek kural adayları (tur 4 makro)."""
    ay = AYAR[piy]; X = veri.yukle(piy); vx = X.get("vix")
    E = uzun_abd() if piy == "abd" else X["endeks"]
    E = E[E.index >= pd.Timestamp(ay["bas"]) - pd.Timedelta(days=420)].copy()
    if piy == "abd": E.loc[E.Volume <= 0, "Volume"] = np.nan
    c = E.Close.values; idx = E.index; rg = np.r_[0.0, c[1:] / c[:-1] - 1]; mu, mk = Hz.ortalamalar(c)
    bas = idx >= pd.Timestamp(ay["bas"]); idxb = idx[bas]; oos0 = pd.Timestamp(ay["oos"])
    isim, aile_, pol_, sut = [], [], [], []; sinyal = {}

    def ekle(ad, aile, dip, tepe, pol):
        w = agirlik(c, mu, mk, dip, tepe, pol); r = getiri(rg, w)[bas]
        isim.append(ad); aile_.append(aile); pol_.append(pol); sut.append(r.astype(np.float32))

    t0 = time.time()
    gen = [(a, p, K.AILE[a], None) for a, p in K.kombinasyonlar(vix_var=vx is not None)] if ekle_teknik else []
    if ek: gen += ek(E)
    for aile, p, fn, mkk in gen:
        try: dip, tepe = fn(E, vx=vx, mk=mkk, **p)
        except Exception as e: print("hata", aile, p, e); continue
        dip = np.nan_to_num(np.asarray(dip, float)).astype(bool); tepe = np.nan_to_num(np.asarray(tepe, float)).astype(bool)
        ad = K.ad(aile, p); sinyal[ad] = (dip, tepe)
        for pol in POL: ekle(ad, aile, dip, tepe, pol)
    print(f"  {piy}: tekil {len(sinyal)} kural × {len(POL)} politika, {time.time()-t0:.0f} sn")
    # çapraz adayları yalnız örneklem dışı öncesi veriyle
    M = np.vstack(sut).T; egit = idxb < oos0
    def sh(cols): x = M[egit][:, cols]; return x.mean(0) / x.std(0)
    i_dip = [i for i, p in enumerate(pol_) if p == "yalniz_dip"]
    dips = [isim[i] for i in np.array(i_dip)[np.argsort(-sh(i_dip))[:25]]]
    tepe_only = {}
    for ad, (dp, tp) in sinyal.items():
        w = agirlik(c, mu, mk, np.zeros_like(tp), tp, "motor_piyasa"); r = getiri(rg, w)[bas][egit]; tepe_only[ad] = r.mean() / r.std()
    tepes = sorted(tepe_only, key=lambda k: -tepe_only[k])[:25]
    for a in dips:
        for b in tepes:
            if a == b: continue
            for pol in ("motor_piyasa", "sert", "anahtar0", "anahtar50"):
                ekle(f"DIP {a} + TEPE {b}", "capraz", sinyal[a][0], sinyal[b][1], pol)
    print(f"  {piy}: çapraz dahil {len(isim)} aday, {time.time()-t0:.0f} sn")
    M = np.vstack(sut).T.astype(np.float64); del sut
    altut = rg[bas]; isim = np.array(isim, object); pol_ = np.array(pol_, object)
    taban = {}
    if piy == "bist":
        import tara
        bd, bt = tara.bist_taban(idx)
        for pol in ("motor_piyasa", "sert", "anahtar0"):
            taban[f"TABAN bist_kod modeli [{pol}]"] = getiri(rg, agirlik(c, mu, mk, bd, bt, pol))[bas]
    return dict(M=M, isim=isim, pol=pol_, aile=np.array(aile_, object), idx=idxb, altut=altut, taban=taban, ay=ay, E=E, sinyal=sinyal)


def secim(S, yontem, k=10, pencere=None):
    M, idx, ay = S["M"], S["idx"], S["ay"]; yil = idx.year; out = np.zeros(len(idx)); kayit = []
    for y in range(pd.Timestamp(ay["oos"]).year, yil.max() + 1):
        tr = (yil < y) & ((yil >= y - pencere) if pencere else True); te = yil == y
        X = M[tr]
        if yontem == "mar":
            eq = np.cumprod(1 + X, axis=0); mdd = (eq / np.maximum.accumulate(eq, axis=0) - 1).min(0)
            cagr = eq[-1] ** (252 / len(X)) - 1; skor = cagr / np.abs(mdd)
        else:
            skor = X.mean(0) / X.std(0)
        skor = np.nan_to_num(skor, nan=-9)
        sec = np.argsort(-skor)[: (k if yontem == "ilk" else 1)]
        out[te] = M[te][:, sec].mean(1)
        kayit.append(dict(yil=y, secilen=" | ".join(f"{S['isim'][i]} [{S['pol'][i]}]" for i in sec[:3]), skor=float(skor[sec[0]])))
    return out, pd.DataFrame(kayit)


def sabit(S):
    """Örneklem dışı başlangıcına kadarki veriyle tek kural (en iyi Sharpe), sonra değişmez."""
    M, idx, ay = S["M"], S["idx"], S["ay"]; tr = idx < pd.Timestamp(ay["oos"])
    X = M[tr]; skor = np.nan_to_num(X.mean(0) / X.std(0), nan=-9); i = int(np.argmax(skor))
    return M[:, i], f"{S['isim'][i]} [{S['pol'][i]}]", i


def main(piy=None, ek=None, on="t2"):
    if piy is None:
        ap = argparse.ArgumentParser(); ap.add_argument("piyasa", choices=["abd", "bist"]); a = ap.parse_args(); piy = a.piyasa
    os.makedirs(SON, exist_ok=True); S = calistir(piy, ek=ek); ay = S["ay"]; idx = S["idx"]; M = S["M"]
    satir = [dict(yontem="al-tut", **ozet(S["altut"], idx, ay))]
    for k, r in S["taban"].items(): satir.append(dict(yontem=k, **ozet(r, idx, ay)))
    r, ad, i_sabit = sabit(S); satir.append(dict(yontem="SABİT (öncesiyle seçilen tek kural)", secilen=ad, **ozet(r, idx, ay)))
    secimler = {}
    for yon, kk, pen, et in (("sharpe", 1, None, "YÜRÜYEN en iyi Sharpe"), ("ilk", 10, None, "YÜRÜYEN ilk 10 ortalaması"),
                             ("mar", 1, None, "YÜRÜYEN en iyi getiri/düşüş"), ("ilk", 10, 15, "YÜRÜYEN ilk 10, son 15 yıl")):
        r, kay = secim(S, yon, kk, pen); secimler[et] = kay; satir.append(dict(yontem=et, **ozet(r, idx, ay)))
    Y = pd.DataFrame(satir); Y.to_csv(os.path.join(SON, f"{piy}_{on}_ozet.csv"), index=False, float_format="%.3f")
    pd.concat({k: v for k, v in secimler.items()}).to_csv(os.path.join(SON, f"{piy}_{on}_secimler.csv"), float_format="%.3f")
    # tüm adayların örneklem öncesi ve sonrası Sharpe'ı (aşırı uydurma ölçüsü)
    tr = idx < pd.Timestamp(ay["oos"]); te = ~tr
    T = pd.DataFrame(dict(kural=S["isim"], aile=S["aile"], politika=S["pol"],
                          once_sharpe=M[tr].mean(0) / M[tr].std(0) * np.sqrt(252), sonra_sharpe=M[te].mean(0) / M[te].std(0) * np.sqrt(252),
                          ort_w_yok=np.nan))
    for k, (a_, b_) in dict(y1=(ay["oos"], ay["bolme"]), y2=(ay["bolme"], None)).items():
        m = (idx >= pd.Timestamp(a_)) & ((idx < pd.Timestamp(b_)) if b_ else True); X = M[m]
        eq = np.cumprod(1 + X, axis=0)
        T[f"{k}_yillik"] = 100 * (eq[-1] ** (252 / len(X)) - 1); T[f"{k}_mdd"] = 100 * (eq / np.maximum.accumulate(eq, axis=0) - 1).min(0)
        T[f"{k}_sharpe"] = X.mean(0) / X.std(0) * np.sqrt(252)
    T.drop(columns="ort_w_yok").sort_values("once_sharpe", ascending=False).to_csv(os.path.join(SON, f"{piy}_{on}_adaylar.csv"), index=False, float_format="%.3f")
    print(f"  korelasyon(örneklem öncesi Sharpe, sonrası Sharpe) = {np.corrcoef(np.nan_to_num(T.once_sharpe), np.nan_to_num(T.sonra_sharpe))[0,1]:.2f}")
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 80)
    print(Y.drop(columns=[c for c in Y if c == "secilen"]).to_string(float_format="%.2f"))
    print("SABİT seçilen:", ad)
    if piy == "abd": print("MOTOR (dt_poz.SINAMA) 2001-2026: %7,6 / -%49 / Sharpe 0,50; 2001-2013 %4,7; 2014-2026 %10,3")


if __name__ == "__main__":
    main()
