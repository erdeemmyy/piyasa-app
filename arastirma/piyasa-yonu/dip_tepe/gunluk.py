"""Gunluk dip/tepe guncellemesi: veriyi indirir, piyasa ve 365 hisse icin skorlari hesaplar, ileriye donuk gunluge ekler.
canli/dip_tepe_gunlugu.csv: her gun piyasa satiri + sinyal veren hisseler (eski satirlar degistirilmez)."""
import sys, pathlib, subprocess, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parent.parent
subprocess.run([sys.executable, str(ROOT / "dip_tepe" / "indir.py")], check=True, capture_output=True, timeout=900)
sys.path.insert(0, str(ROOT / "dip_tepe")); from tahmin import DipTepe
d = DipTepe(); m = d.piyasa(); T = d.tara(); T = T[T.tarih == m["veri_tarihi"]]; (ROOT / "results").mkdir(exist_ok=True); T.to_csv(ROOT / "results" / "dt_bugun.csv", index=False)
rows = [dict(tarih=m["veri_tarihi"], varlik="^GSPC", tur="piyasa", fiyat=m["fiyat"], p_dip=m["dip"]["olasilik_skoru"], dip_sinyal=m["dip"]["sinyal"], p_tepe=m["tepe"]["olasilik_skoru"], tepe_sinyal=m["tepe"]["sinyal"])]
S = T[T.dip_sinyal | T.tepe_sinyal]
rows += [dict(tarih=r.tarih, varlik=r.ticker, tur="hisse", fiyat=r.fiyat, p_dip=r.p_dip, dip_sinyal=r.dip_sinyal, p_tepe=r.p_tepe, tepe_sinyal=r.tepe_sinyal) for r in S.itertuples()]
OUT = ROOT / "canli" / "dip_tepe_gunlugu.csv"; OUT.parent.mkdir(exist_ok=True); new = pd.DataFrame(rows)
if OUT.exists() and m["veri_tarihi"] in set(pd.read_csv(OUT, dtype=str).tarih): new = new.iloc[0:0]
if len(new): new.to_csv(OUT, mode="a", header=not OUT.exists(), index=False)
print(f"DIP/TEPE {m['veri_tarihi']}: piyasa dip skoru {m['dip']['olasilik_skoru']:.3f} (esik {m['dip']['esik']:.3f}, sinyal {'VAR' if m['dip']['sinyal'] else 'yok'}), tepe skoru {m['tepe']['olasilik_skoru']:.3f} "
      f"(esik {m['tepe']['esik']:.3f}, sinyal {'VAR' if m['tepe']['sinyal'] else 'yok'}); hisse dip sinyali {int(T.dip_sinyal.sum())}/{len(T)}, tepe sinyali {int(T.tepe_sinyal.sum())}/{len(T)}; gunluge eklenen {len(new)}")

# --- ONCEDEN tahmin (20/60 gun icinde tepe/dip donumu) : canli/onceden_gunlugu.csv
try:
    from onceden_tahmin import Onceden, HEDEF
    o = Onceden(); om = o.onceden_piyasa(); OT = o.onceden_tara(); OT = OT[OT.tarih == om["veri_tarihi"]]; OT.to_csv(ROOT / "results" / "on_bugun.csv", index=False)
    r2 = [dict(tarih=om["veri_tarihi"], varlik="^GSPC", tur="piyasa", fiyat=m["fiyat"], **{f"{h}_skor": om[h]["skor"] for h in HEDEF}, **{f"{h}_sinyal": om[h]["sinyal"] for h in HEDEF})]
    sc = [f"{h}_sinyal" for h in HEDEF]; S2 = OT[OT[sc].any(axis=1)]
    r2 += [dict(tarih=r.tarih, varlik=r.ticker, tur="hisse", fiyat=r.fiyat, **{f"{h}_skor": getattr(r, f"{h}_skor") for h in HEDEF}, **{f"{h}_sinyal": getattr(r, f"{h}_sinyal") for h in HEDEF}) for r in S2.itertuples()]
    O2 = ROOT / "canli" / "onceden_gunlugu.csv"; n2 = pd.DataFrame(r2)
    if O2.exists() and om["veri_tarihi"] in set(pd.read_csv(O2, dtype=str).tarih): n2 = n2.iloc[0:0]
    if len(n2): n2.to_csv(O2, mode="a", header=not O2.exists(), index=False)
    print(f"ONCEDEN {om['veri_tarihi']}: piyasa " + ", ".join(f"{h} {om[h]['skor']:.2f}{' SINYAL' if om[h]['sinyal'] else ''}" for h in HEDEF) + "; hisse sinyal sayilari " + ", ".join(f"{h} {int(OT[f'{h}_sinyal'].sum())}" for h in HEDEF) + f"; gunluge eklenen {len(n2)}")
except Exception as e:
    print("ONCEDEN HATASI:", str(e)[:200])
