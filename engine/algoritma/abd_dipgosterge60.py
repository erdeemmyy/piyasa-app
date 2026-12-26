"""Gece 27 Ara 2026 — hipotez: ABD 'Dip göstergeleri' kartı (genişlik DÖNÜŞ TEYİDİ, put/call AŞIRI KORUNMA) olay bazında sayılınca da bilgi taşıyor mu?

  python algoritma/abd_dipgosterge60.py --veri       (evrenin günlük kapanışları → veri/dipgosterge.pkl, ~2 dk)
  python algoritma/abd_dipgosterge60.py --denetim    (sinyal günü sayısı, olay tarihleri, motorla kural eşitliği; GETİRİ yazmaz)
  python algoritma/abd_dipgosterge60.py              (tam çalışma)

ÖN KAYIT (olay bazlı sonuç görülmeden yazıldı)
- Neden: ekranda 'Dönüş teyidi: 1998–2026, 474 gün, sonraki 3 ayda ortalama +%6,2 (herhangi bir gün +%3,1), %83 artıda' ve 'Aşırı korunma: 2003–2019,
  284 gün, +%4,0 (+%2,5), %79 artıda' yazıyor. Bunlar sinyal GÜNÜ sayımı; BIST ve S&P uyarılarında aynı tür sayı olay bazında tutmadı (25-26 Ara).
- Kör olmayan bilgi: ekrandaki / dip.py başlığındaki sayılar; eşikler o sınamada veriye bakılarak seçilmişti; Piyasa Radarı (20 Ara) genişlik ve put/call'da
  katkı bulmadı; S5FI dipte zayıf bilgi (22 Ara). Olay bazlı getiriler görülmedi.
- Sinyal: dip.py'deki kuralların aynısı. Genişlik: evrende (wl_list, bugünkü hisseler) SMA200 üstü oranı; dönüş = son 60 günün en düşüğü < 30 ve bugün > 45;
  dip bölgesi = bugün < 30. Put/call: 10 günlük ortalama, son 252 değerin en yüksek %5'inde (en az 120 değer).
- Ölçü: ^GSPC, getiri t+1 kapanışından t+64 kapanışına (63 işlem günü = ekrandaki 3 ay). OLAY = önceki 60 işlem gününde aynı sinyal yokken gelen ilk gün.
- Dönem ve yarılar ekrandaki gibi: genişlik 1998-2026 (1998-2011 / 2012-2026); put/call 2003-2019 (2003-10 / 2011-19). 63 günlük sonucu dönemi aşan gün düşer.
- ANA sınama 2 uyarı: dönüş teyidi, aşırı korunma. (Dip bölgesi yalnız bilgi: ekran zaten 'tek başına erken çalar' diyor.)
- 'Bilgi taşıyor' için hepsi: (1) olay ortalaması − tüm gün ortalaması üç dönemde de artı; (2) bütün dairesel kaymalarla tek yanlı p, Holm (2) < 0,05;
  (3) gün ortalaması farkı üç dönemde de artı; (4) Nasdaq, Dow, Russell 2000'in üçünde de tüm dönem artı; (5) tek olay çıkınca işaret dönmüyor.
- Karar: geçse bile motora kural bağlanmaz (kart yalnız bilgi). Geçmezse ekran cümlesi için olay sayımlı metin önerilir; onaysız ekrana girmez.
- Bilgi (ölçüt değil): ufuk 21 / 126 / 252; olay arası 20; genişlik eşikleri (25,30,35 × 40,45,50; hayatta kalma yanlılığı oranı yukarı iter, eşik kayması
  bunun kaba ölçüsü); put/call %90 / %97,5; benzer düşüş derinliği kıyası; tek olayın gün sayımındaki payı; Kasım 2025 sonrası yeni put/call kaydı.
- Sonuçtan SONRA eklenen (--ek, ölçüt değil): ekrandaki sayıların hangi seri / başlangıç yılıyla üretilebildiği; dip bölgesinin eşik ve olay arası duyarlılığı.
Motor dosyası değiştirilmez."""
import os, sys
import numpy as np, pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); sys.path[:0] = [BURA, ENG]
import veri, bist_uyari60 as BU, dip as DP
SON = BU.SON; PKL = os.path.join(veri.VERI, "dipgosterge.pkl"); H = 63; T = pd.Timestamp
G_DON = {"tümü": (T("1998-01-01"), None), "1998-2011": (T("1998-01-01"), T("2012-01-01")), "2012-26": (T("2012-01-01"), None)}
P_DON = {"tümü": (T("2003-10-01"), T("2020-01-10")), "2003-10": (T("2003-10-01"), T("2011-01-01")), "2011-19": (T("2011-01-01"), T("2020-01-10"))}
DONEM = {"donus": G_DON, "putcall": P_DON, "dip": G_DON}; ANA = ("donus", "putcall")
AD = {"donus": "genişlik dönüş teyidi", "putcall": "put/call aşırı korunma", "dip": "genişlik dip bölgesi"}


def indir():
    import wl_list as w
    U = sorted(set(w.WL) | set(sum([v if isinstance(v, list) else v.split() for v in w._SECT.values()], [])))
    E = veri._yf(["^GSPC", "^IXIC", "^DJI", "^RUT"], "1996-01-01"); X = veri._yf(U, "1996-01-01")
    C = pd.DataFrame({t: d.Close for t, d in X.items() if len(d) >= 210}); C = C[C.index.isin(E["^GSPC"].index)]
    pd.to_pickle(dict(C=C, E=pd.DataFrame({k: v.Close for k, v in E.items()})), PKL); print("hisse", C.shape, "istenen", len(U))


def oran(C, n=200):
    """dip.genislik ile aynı hesap, bütün tarihler için."""
    m = C.rolling(n).mean(); ok = C.notna() & m.notna(); return (((C > m) & ok).sum(axis=1) / ok.sum(axis=1) * 100)[ok.sum(axis=1) >= 100]


def genislik_sinyal(b, idx, alt=30, ust=45):
    mn = b.rolling(60).min(); f = lambda s: s.reindex(idx).fillna(False).astype(bool).values
    return f((mn < alt) & (b > ust)), f(b < alt)


def pc_yuzdelik(s):
    a = s.dropna().rolling(10).mean().dropna(); v = a.values
    return pd.Series([np.mean(v[max(0, i - 251):i + 1] <= v[i]) if i >= 119 else np.nan for i in range(len(v))], a.index)


def yukle():
    X = pd.read_pickle(PKL); E = X["E"]; E = E[E["^GSPC"].notna()].ffill(); idx = E.index; b = oran(X["C"])
    eski = pd.read_csv(os.path.join(ENG, "piyasa_yonu", "data", "putcall_cboe.csv"), index_col=0, parse_dates=True).pc_total
    import json
    J = json.load(open(os.path.join(ENG, "putcall.json"))); yeni = pd.Series({T(k): v["t"] for k, v in J.items() if v}).sort_index()
    return X["C"], E, idx, b, pc_yuzdelik(eski), pc_yuzdelik(yeni)


def bas(S, idx, P): return {h: np.asarray(s & (idx >= DONEM[h]["tümü"][0]) & ((idx < DONEM[h]["tümü"][1]) if DONEM[h]["tümü"][1] is not None else True)) for h, s in S.items()}


def sinyaller(idx, b, p, alt=30, ust=45, q=.95):
    d, z = genislik_sinyal(b, idx, alt, ust); return bas(dict(donus=d, putcall=(p >= q).reindex(idx).fillna(False).astype(bool).values, dip=z), idx, p)


def ek_bak():
    """Sonuçtan sonra bakılanlar (bilgi)."""
    C, E, idx, b, p, _ = yukle(); S = sinyaller(idx, b, p); g = E["^GSPC"].values; spy = veri.abd()["spy"].Close.reindex(idx).values; a0 = G_DON["tümü"][0]
    for ad, v in (("^GSPC", g), ("SPY temettülü", spy)):
        for h in (63, 126):
            y = BU.ileri(v, h)
            for bas_ in ("1998", "2003", "2009", "2012"):
                m = ~np.isnan(y) & (idx >= bas_); k = m & S["donus"]; print(f"dönüş {ad} {h}g {bas_}+: tüm {y[m].mean():.2f} sinyal günü {y[k].mean():.2f} artı %{100*(y[k]>0).mean():.0f} ({k.sum()} gün)")
    y = BU.ileri(spy, 63); m = ~np.isnan(y) & (idx >= P_DON["tümü"][0]) & (idx < P_DON["tümü"][1]); k = m & S["putcall"]; print(f"put/call SPY 63g: tüm {y[m].mean():.2f} sinyal günü {y[k].mean():.2f} artı %{100*(y[k]>0).mean():.0f} ({k.sum()} gün)")
    BU.DONEM = G_DON
    for et, z, ara in [(f"eşik {a}", sinyaller(idx, b, p, alt=a)["dip"], 60) for a in (20, 25, 30, 35, 40)] + [(f"olay arası {w}", S["dip"], w) for w in (20, 40, 90, 120)]:
        r = BU.olc(idx, g, z, h=H, ara=ara); q, _ = BU.kaydirma(idx, g, z, 1, h=H, ara=ara, a=a0); print("dip bölgesi", et, {d: (round(float(x["fark"]), 1), x["olay_n"]) for d, x in r.items()}, "p", round(q, 4))
    print("dip bölgesi ilk sinyalden sonraki 63 günde en derin kapanış %", [round(float(100 * (g[i:i + 64].min() / g[i] - 1)), 1) for i in BU.olaylar(S["dip"])])


def main():
    if "--veri" in sys.argv: return indir()
    if "--ek" in sys.argv: return ek_bak()
    C, E, idx, b, p, py = yukle(); c = E["^GSPC"].values; S = sinyaller(idx, b, p); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
    if "--denetim" in sys.argv:
        print("oran", b.index[0].date(), b.index[-1].date(), "| hisse sayısı 1998/2008/2026", [int(C.loc[:y].iloc[-1].notna().sum()) for y in ("1998-01-05", "2008-01-04", "2026-12-24")])
        for g in ("2009-06-01", "2016-04-01", "2020-06-15", "2023-01-20", "2026-12-24"):      # motor fonksiyonuyla eşitlik
            i = idx.get_loc(T(g)); m = DP.genislik({t: C[t].iloc[max(0, i - 400):i + 1].dropna().to_frame("Close") for t in C}); k = float(b[T(g)])
            print(g, "motor", m["b200"], m["min60"], m["donus"], m["dip"], "| burada", round(k, 1), round(float(b.loc[:g].iloc[-60:].min()), 1), S["donus"][i], S["dip"][i])
        for h, s in S.items(): ev = BU.olaylar(s); print(AD[h], "| gün", int(s.sum()), "olay", len(ev), [str(idx[i].date()) for i in ev])
        print("yeni put/call: yüzdelik başlangıcı", py.first_valid_index().date(), "aşırı günler", [str(d.date()) for d in py.index[py >= .95]]); return
    ser = {"S&P 500": c, "Nasdaq": E["^IXIC"].values, "Dow": E["^DJI"].values, "Russell 2000": E["^RUT"].values}; sat = []; P = {}; olay = []
    def ek(uy, seri, durum, v, s, **kw):
        BU.DONEM = DONEM[uy]
        for d, r in BU.olc(idx, v, s, **{**dict(h=H), **kw}).items(): sat.append(dict(uyari=uy, seri=seri, durum=durum, donem=d, **r))
    for h, s in S.items():
        for e, v in ser.items(): ek(h, e, "ana" if e == "S&P 500" else "başka endeks", v, s)
        for u in (21, 126, 252): ek(h, "S&P 500", f"ufuk {u}", c, s, h=u)
        ek(h, "S&P 500", "olay arası 20", c, s, ara=20)
    for a in (25, 30, 35):
        for u in (40, 45, 50):
            if (a, u) != (30, 45): ek("donus", "S&P 500", f"eşik {a}/{u}", c, sinyaller(idx, b, p, a, u)["donus"])
    for q in (.90, .975): ek("putcall", "S&P 500", f"eşik %{100*q:g}", c, sinyaller(idx, b, p, q=q)["putcall"])
    O = pd.DataFrame(sat).round(2); O.to_csv(os.path.join(SON, "abd_dipgosterge60_ozet.csv"), index=False); print(O.to_string(index=False))
    for h, s in S.items():
        BU.DONEM = DONEM[h]; a, z = DONEM[h]["tümü"]; P[h], sd = BU.kaydirma(idx, c, s, 1, h=H, a=a, b=z); y = BU.ileri(c, H); m = BU.gecerli(idx, y, H, a, z); t = y[m].mean()
        ev = BU.olaylar(s); e = ev[m[ev]]; v = y[e]; cik = [np.delete(v, i).mean() - t for i in range(len(v))]; g = np.flatnonzero(s & m)
        q = np.searchsorted(ev, g, side="right") - 1; k = pd.DataFrame(dict(o=[str(idx[ev[i]].date()) for i in q], y=y[g])).groupby("o").y.agg(["size", "mean", "sum"]); u = k["sum"].idxmax()
        print(f"{h} p {P[h]:.4f} sapma {sd:.2f} | olay artı {int((v>0).sum())}/{len(v)} | tek olay çıkınca fark {min(cik):.2f} … {max(cik):.2f} | derinlik kıyası", {d: (round(x, 2), n) for d, (x, n) in BU.derinlik(idx, c, s, h=H).items()})
        print(f"   gün ort. {y[g].mean():.2f}; en etkili olay {u} ({k['size'][u]} gün, ort. {k['mean'][u]:.1f}); onsuz {(y[g].sum() - k['sum'][u]) / (len(g) - k['size'][u]):.2f}")
        olay += [dict(uyari=h, tarih=str(idx[i].date()), getiri63=round(y[i], 1), sinyal_gun=int(k["size"].get(str(idx[i].date()), 0))) for i in ev]
    o = sorted(ANA, key=P.get); h1 = min(1, 2 * P[o[0]]); print("Holm (2):", {o[0]: round(h1, 4), o[1]: round(max(h1, P[o[1]]), 4)})
    O = pd.DataFrame(olay); O.to_csv(os.path.join(SON, "abd_dipgosterge60_olay.csv"), index=False); print(O.to_string(index=False))


if __name__ == "__main__":
    main()
