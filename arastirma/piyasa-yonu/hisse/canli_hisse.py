"""Ileriye donuk hisse sinyal gunlugu: kural A aktif hisseleri her gun canli/hisse_sinyal_gunlugu.csv'ye ekler (eski satirlar degistirilmez).
Amac: kural A'yi ve enflasyon uyarisini, secimde hic kullanilmamis gelecekteki veriyle degerlendirmek."""
import sys, pathlib, numpy as np, pandas as pd, yfinance as yf
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "hisse"))
from evren import SEKTOR; from evren2 import SEKTOR2
from phantom_direction.engine import Engine
from phantom_direction import data
e = Engine(str(ROOT / "data")); e.load()
spy = e._run(data.MARKET); sp = spy.fiyat; m = e.ctx.reindex(sp.index, method="ffill").iloc[-1]; asof = sp.index[-1]
k1 = bool(spy.durum.iloc[-1] != "AYI" and sp.iloc[-1] < sp.rolling(200).mean().iloc[-1]); k2 = bool(m.vix_zirve_120g >= 40 and m.enflasyon_yillik <= 3)
OUT = ROOT / "canli" / "hisse_sinyal_gunlugu.csv"; rows = []
if k1 or k2:
    T = {**{t: ("1", s) for t, s in SEKTOR.items()}, **{t: ("2", s) for t, s in SEKTOR2.items()}}
    df = yf.download(list(T), period="2y", progress=False, auto_adjust=True, threads=True)["Close"]; df.index = pd.to_datetime(df.index).tz_localize(None); df = df[df.index <= asof]
    for t in df.columns:
        c = df[t].dropna()
        if len(c) < 252 or c.index[-1] != asof: continue
        dd = c.iloc[-1] / c.iloc[-252:].max() - 1
        if dd < -0.20:
            rows.append(dict(tarih=asof.date().isoformat(), ticker=t, evren=T[t][0], sektor=T[t][1], fiyat=round(float(c.iloc[-1]), 2), zirveden=round(float(dd), 3), kol_200g_alti=k1, kol_panik=k2,
                             enflasyon=round(float(m.enflasyon_yillik), 2), enflasyon_uyarisi=bool(m.enflasyon_yillik > 3)))
OUT.parent.mkdir(exist_ok=True); new = pd.DataFrame(rows)
if OUT.exists():
    old = pd.read_csv(OUT, dtype=str)
    if len(new) and asof.date().isoformat() in set(old.tarih): new = new.iloc[0:0]
if len(new): new.to_csv(OUT, mode="a", header=not OUT.exists(), index=False)
print(f"HISSE KURAL A: {asof.date()} piyasa kosulu {'ACIK' if (k1 or k2) else 'KAPALI'}, aktif hisse {len(rows)}, gunluge eklenen {len(new)}, enflasyon uyarisi {bool(m.enflasyon_yillik > 3)}")
