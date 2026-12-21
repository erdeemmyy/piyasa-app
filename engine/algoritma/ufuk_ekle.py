"""Denetim #12 (21 Ara 2026): wl_sinif kayıtlarına sonucun bittiği GERÇEK seans tarihlerini ekler (endeks işlem takvimi; tatiller dahil).

  python algoritma/ufuk_ekle.py

wl_sinif.py getiriyi endeks takviminde x.shift(-h) ile ölçtüğü için h. seans = endeks takviminde kayıt tarihinden h satır sonrası.
Ekler: bit20, bit60 (takvim yetmiyorsa boş). Kayıt tarihi endeks takviminde yoksa hata verir (sessiz kayma olmasın)."""
import os, sys
import pandas as pd
BURA = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [BURA, os.path.dirname(BURA)]
from rs_puan import evren
SON = os.path.join(BURA, "sonuclar")


def main():
    import yfinance as yf
    for p in ("bist", "abd"):
        _, _, _, end, ilk = evren(p)
        x = yf.download(end, start=ilk, auto_adjust=True, progress=False)["Close"].squeeze().dropna(); ix = x.index
        fn = os.path.join(SON, f"wl_sinif_{p}_kayit.csv.gz"); W = pd.read_csv(fn, parse_dates=["tarih"])
        pos = ix.get_indexer(W.tarih)
        if (pos < 0).any(): raise SystemExit(f"{p}: {(pos < 0).sum()} kayıt tarihi endeks takviminde yok: {sorted(set(W.tarih[pos < 0]))[:5]}")
        for h in (20, 60):
            W[f"bit{h}"] = [ix[i + h] if i + h < len(ix) else pd.NaT for i in pos]
        W.to_csv(fn, index=False, date_format="%Y-%m-%d")
        print(f"{p} ({end}): {len(W)} kayıt; örnek {W.tarih.iloc[0].date()} → 20. seans {W.bit20.iloc[0].date()}, 60. seans {W.bit60.iloc[0].date()}")
        if p == "bist":
            m = W.tarih == "2013-12-03"
            if m.any(): print("  denetim örneği 2013-12-03 → 20. seans", W.bit20[m].iloc[0].date(), "| BDay(20):", (pd.Timestamp("2013-12-03") + pd.offsets.BDay(20)).date())


if __name__ == "__main__":
    main()
