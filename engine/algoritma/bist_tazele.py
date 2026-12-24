"""sonuclar/bist_oos_tam.csv'yi tazeler: bist_kod'u /tmp/bk'ye kopyalar, Yahoo verisini indirir, bist_yeniden.py ile yürüyen skoru üretir ve YALNIZ yeni
tarihleri ekler (eski satırlar değişmez; Yahoo geçmişi geriye dönük oynattığından eski skorlar üzerine yazılmaz). Motor dosyasına dokunmaz.
  python algoritma/bist_tazele.py      (yaklaşık 3 dakika; scikit-learn gerekir)"""
import os, shutil, subprocess, sys
import pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(BURA); BK = "/tmp/bk"; CSV = os.path.join(BURA, "sonuclar", "bist_oos_tam.csv")
YENI = {k: f"/tmp/oos_yeni_{k}.csv" for k in ("odip20", "tepe")}


def main():
    shutil.rmtree(BK, ignore_errors=True); os.makedirs(BK)
    for f in YENI.values():
        if os.path.exists(f): os.remove(f)
    for f in ("bist_dt.py", "yon.json"): shutil.copy(os.path.join(ENG, f), BK)
    for d in ("bist_kod", "piyasa_yonu"): shutil.copytree(os.path.join(ENG, d), os.path.join(BK, d))
    ortam = dict(os.environ, PF_PIYASA_DIR=f"{BK}/piyasa_yonu", BIST_DATA=f"{BK}/bist_kod/data", PYTHONPATH=f"{BK}/bist_kod")
    subprocess.run([sys.executable, "-c", "from bist import veri; veri.indir_hepsi()"], cwd=f"{BK}/bist_kod", env=ortam, check=True)
    subprocess.run([sys.executable, os.path.join(BURA, "bist_yeniden.py")], env=ortam, check=True)
    a = None
    for k, f in YENI.items():
        d = pd.read_csv(f, parse_dates=["tarih"]).rename(columns={"p": k}); a = d if a is None else a.merge(d, on="tarih")
    o = pd.read_csv(CSV, parse_dates=["tarih"]); j = o.merge(a, on="tarih", suffixes=("", "_y"))
    for k in YENI:
        r = j[k].corr(j[k + "_y"]); print(k, "eski-yeni skor korelasyonu", round(r, 4))
        if not r > 0.98: raise SystemExit(f"{k}: yeniden üretilen skor eskisiyle uyuşmuyor, dosya değiştirilmedi")
    n = a[a.tarih > o.tarih.max()]
    if n[list(YENI)].isna().any().any(): raise SystemExit("yeni skorlarda boşluk var, dosya değiştirilmedi")
    if len(n): pd.concat([o, n]).to_csv(CSV, index=False, date_format="%Y-%m-%d")
    print("eklenen gün", len(n), "| son tarih", max(o.tarih.max(), a.tarih.max()).date())


if __name__ == "__main__":
    main()
