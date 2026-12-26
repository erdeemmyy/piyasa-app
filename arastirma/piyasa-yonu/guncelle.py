"""Gunluk guncelleme: veriyi yeniler, surum 4 durumlarini hesaplar, sinyal gunlugune ekler, degisiklikleri raporlar.

   python guncelle.py            # veriyi indir + guncelle
   python guncelle.py --cache    # indirme yapmadan (test)
Ciktilar (canli/ klasoru):
   sinyal_gunlugu.csv   her islem gunu x varlik icin O GUN gorulen durum (sonradan degistirilmez -> gercek ileriye donuk kayit)
   son_durum.csv / son_durum.md   en guncel tablo + son calistirmadan beri degisiklikler
   canli_performans.csv gunluge yazilmis bayrak/gecislerin sonradan gerceklesen 1 ay / 6 ay / 1 yil getirileri
"""
import sys, time, pathlib, warnings, datetime as dt
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from phantom_direction import data, regime4 as R4, context as C
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "canli"; OUT.mkdir(exist_ok=True)
LOG = OUT / "sinyal_gunlugu.csv"
KW = dict(gate=True, quality_exit=True, early_exit=False, min_puan=3)
HZ = {"6ay": 126, "1yil": 252, "5yil": 1260}

if "--cache" not in sys.argv:
    for k in range(3):
        try:
            data.refresh(str(HERE / "data")); break
        except Exception as e:
            print("indirme hatasi, tekrar denenecek:", type(e).__name__, e); time.sleep(30)
    else:
        sys.exit("VERI INDIRILEMEDI - guncelleme yapilmadi")
d = data.load(str(HERE / "data")); y = d["yahoo"]; fred = d["fred"]; op = d["options"]
ctx = C.context(y, fred, d["news_sffed"]); puan = C.firsat_puani(ctx)
rows, outs = [], {}
for t in [data.MARKET, *data.SECTORS]:
    p = y[t].dropna()
    o = R4.run(p, op["^VIX"].reindex(p.index, method="ffill"), fred.BAA10Y, fred.T10Y3M, ctx, puan, op["^VVIX"], op["^VIX9D"], **KW)
    outs[t] = o; l = o.iloc[-1]
    f = lambda c: (o.index[o[c]][-1].date() if o[c].any() else None)
    r = {"tarih": o.index[-1].date(), "varlik": t, "ad": "S&P 500" if t == data.MARKET else data.SECTORS[t], "fiyat": round(float(l.fiyat), 2), "durum": l.durum,
         "durum_baslangici": o.index[o.durum != o.durum.shift(1)][-1].date(), "erken_firsat_bugun": bool(l.erken_firsat_bayrak), "teyitli_firsat_bugun": bool(l.firsat_bayrak),
         "sok_bugun": bool(l.sok_bayrak), "firsat_puani": int(l.puan) if not np.isnan(l.puan) else None, "makro_kapi": bool(l.makro_kapi),
         "son_erken_firsat": f("erken_firsat_bayrak"), "son_teyitli_firsat": f("firsat_bayrak"), "son_sok": f("sok_bayrak"),
         "ma200_farki_%": round(100 * (l.fiyat / p.rolling(200).mean().iloc[-1] - 1), 1)}
    for k, h in HZ.items():
        r[f"getiri_{k}_%"] = round(100 * (p.iloc[-1] / p.iloc[-1 - h] - 1), 1) if len(p) > h else None
        w = p.iloc[-h:] if len(p) > h else p
        r[f"zirveden_{k}_%"] = round(100 * (p.iloc[-1] / w.max() - 1), 1)
    rows.append(r)
T = pd.DataFrame(rows)
asof = T.tarih.max()
# --- gunluk: yalnizca yeni (tarih, varlik) satirlari eklenir, eskiler degistirilmez ---
cols = ["tarih", "varlik", "fiyat", "durum", "erken_firsat_bugun", "teyitli_firsat_bugun", "sok_bugun", "firsat_puani", "makro_kapi"]
new = T[cols].copy(); new["tarih"] = new.tarih.astype(str); new["kayit_zamani_utc"] = dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M")
if LOG.exists():
    old = pd.read_csv(LOG, dtype={"tarih": str})
    # arada kacirilan islem gunlerini de (o gun icin hesaplanan degerlerle) doldur
    last = old.tarih.max(); fill = []
    for t, o in outs.items():
        miss = o[(o.index > last) & (o.index < pd.Timestamp(asof))]
        for i, l in miss.iterrows():
            fill.append({"tarih": str(i.date()), "varlik": t, "fiyat": round(float(l.fiyat), 2), "durum": l.durum, "erken_firsat_bugun": bool(l.erken_firsat_bayrak),
                         "teyitli_firsat_bugun": bool(l.firsat_bayrak), "sok_bugun": bool(l.sok_bayrak), "firsat_puani": int(l.puan) if not np.isnan(l.puan) else None,
                         "makro_kapi": bool(l.makro_kapi), "kayit_zamani_utc": new.kayit_zamani_utc.iloc[0] + " (sonradan dolduruldu)"})
    add = pd.concat([pd.DataFrame(fill), new], ignore_index=True) if fill else new
    key = set(zip(old.tarih, old.varlik)); add = add[[(a, b) not in key for a, b in zip(add.tarih, add.varlik)]]
    log = pd.concat([old, add], ignore_index=True)
else:
    old, add, log = pd.DataFrame(columns=new.columns), new, new
log.to_csv(LOG, index=False)
# --- degisiklikler: gunlukteki onceki gune gore ---
chg = []
prev_dates = sorted(set(old.tarih)) if len(old) else []
if prev_dates and str(asof) > prev_dates[-1]:
    pv = old[old.tarih == prev_dates[-1]].set_index("varlik")
    for _, r in T.iterrows():
        if r.varlik in pv.index and pv.durum[r.varlik] != r.durum:
            chg.append(f"{r.ad} ({r.varlik}): {pv.durum[r.varlik]} -> {r.durum}")
recent = log[log.tarih > (prev_dates[-1] if prev_dates else "0")] if len(add) else log.iloc[0:0]
names = dict(zip(T.varlik, T.ad))
for _, r in recent.iterrows():
    for c, nm in (("erken_firsat_bugun", "ERKEN FIRSAT bayragi"), ("teyitli_firsat_bugun", "Teyitli FIRSAT bayragi"), ("sok_bugun", "SOK bayragi")):
        if str(r[c]) == "True":
            chg.append(f"{names[r.varlik]} ({r.varlik}): {nm} {r.tarih} (kalite puani {r.firsat_puani})")
# --- canli performans: gunlukteki olaylarin gerceklesen getirileri ---
ev = []
lg = log.sort_values(["varlik", "tarih"]).copy(); lg["onceki"] = lg.groupby("varlik").durum.shift(1)
for _, r in lg.iterrows():
    kinds = [k for c, k in (("erken_firsat_bugun", "ERKEN FIRSAT"), ("teyitli_firsat_bugun", "Teyitli FIRSAT"), ("sok_bugun", "SOK")) if str(r[c]) == "True"]
    if isinstance(r.onceki, str) and r.onceki != r.durum: kinds.append(f"{r.onceki}->{r.durum}")
    for k in kinds:
        p = y[r.varlik].dropna(); i = p.index.searchsorted(pd.Timestamp(r.tarih))
        e = {"tarih": r.tarih, "varlik": r.varlik, "olay": k, "puan": r.firsat_puani, "o_gunku_fiyat": r.fiyat, "bugune_kadar_%": round(100 * (p.iloc[-1] / p.iloc[i] - 1), 1) if i < len(p) else None}
        for nm, h in (("1ay", 21), ("6ay", 126), ("1yil", 252)):
            e[f"getiri_{nm}_%"] = round(100 * (p.iloc[i + 1 + h] / p.iloc[i + 1] - 1), 1) if i + 1 + h < len(p) else None
        ev.append(e)
pd.DataFrame(ev).to_csv(OUT / "canli_performans.csv", index=False)
T.to_csv(OUT / "son_durum.csv", index=False)
m = ctx.dropna(subset=["enflasyon_yillik"]).iloc[-1]
makro = (f"Enflasyon %{m.enflasyon_yillik:.1f} | 3 aylik faiz 1 yillik degisim {m.tbill_degisim_250g:+.2f} puan | VIX {op['^VIX'].dropna().iloc[-1]:.1f} (120g zirve {m.vix_zirve_120g:.1f}) | "
         f"VVIX {op['^VVIX'].dropna().iloc[-1]:.0f} | kredi farki {m.kredi_farki:.2f} (zirveden {m.kredi_zirveden_daralma:+.2f}) | FIRSAT kalite puani {int(puan.dropna().iloc[-1])}/3 | "
         f"makro kapi {'ACIK' if T.makro_kapi.iloc[0] else 'KAPALI'}")
show = T[["ad", "varlik", "durum", "durum_baslangici", "son_erken_firsat", "son_teyitli_firsat", "ma200_farki_%", "getiri_6ay_%", "getiri_1yil_%", "getiri_5yil_%", "zirveden_1yil_%", "zirveden_5yil_%"]]
md = [f"# Son durum: {asof} kapanisi", "", makro, "", "## Degisiklikler", ""] + ([f"- {c}" for c in chg] if chg else ["- Degisiklik yok"]) + ["", "## Tablo", "", "| " + " | ".join(show.columns) + " |", "|" + "---|" * len(show.columns)]
md += ["| " + " | ".join("" if v is None or (isinstance(v, float) and np.isnan(v)) else str(v) for v in r) + " |" for r in show.values]
md += ["", "Yatirim tavsiyesi degildir."]
(OUT / "son_durum.md").write_text("\n".join(md), encoding="utf-8")
print(f"VERI TARIHI: {asof} | gunluge eklenen satir: {len(add)}"); print(makro)
print("DEGISIKLIKLER:"); print("\n".join("  " + c for c in chg) if chg else "  yok")
print(show.to_string(index=False))
# Hisse kurali A icin ileriye donuk gunluk (hata olursa ana guncellemeyi etkilemez)
try:
    import subprocess, sys as _sys
    print(subprocess.run([_sys.executable, str(pathlib.Path(__file__).resolve().parent / "hisse" / "canli_hisse.py")], capture_output=True, text=True, timeout=600).stdout.strip().splitlines()[-1])
except Exception as _e:
    print("HISSE GUNLUGU HATASI:", _e)
# Dip/tepe modeli icin gunluk skorlar ve ileriye donuk gunluk (hata olursa ana guncellemeyi etkilemez)
try:
    _r = subprocess.run([_sys.executable, str(pathlib.Path(__file__).resolve().parent / "dip_tepe" / "gunluk.py")], capture_output=True, text=True, timeout=1500)
    print("\n".join(_r.stdout.strip().splitlines()[-2:]) if _r.stdout.strip() else "DIP/TEPE HATASI: " + _r.stderr.strip()[-300:])
except Exception as _e:
    print("DIP/TEPE HATASI:", _e)
