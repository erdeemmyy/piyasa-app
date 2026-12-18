"""Hesap görüşü + uygulama görüşü kayıt defteri ve sonradan ölçüm.

  python -I x-tarama/kayit.py ekle '<json>'   tek kayıt ekler (aynı id+hisse tekrar eklenmez)
      json alanları: id, hisse, tarih (YYYY-MM-DD), zaman_dilimi, hesap_formasyon,
                     hesap_yon (yukari/asagi/notr), uygulama_sinif, uygulama_formasyon,
                     uyum (ayni/farkli/uygulama_gormuyor)
  python -I x-tarama/kayit.py olc             10 ve 20 işlem günü sonraki getiriyi Yahoo'dan ölçer,
                                              yön isabetini hesap/uygulama ayrı özetler.
Getiriler Decimal ile, yüzde olarak 2 basamağa ROUND_HALF_EVEN (banker) yuvarlanır.
Yalnız bilgi/sınama içindir; işlem önerisi üretmez.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation
from pathlib import Path

KOK = Path(__file__).resolve().parent
DEFTER = KOK / "kayit.jsonl"
GEREKLI = ("id", "hisse", "tarih", "hesap_yon")
YONLER = {"yukari", "asagi", "notr"}
UFUKLAR = (10, 20)


def oku() -> list[dict]:
    if not DEFTER.exists():
        return []
    kayitlar = []
    for satir in DEFTER.read_text(encoding="utf-8").splitlines():
        try:
            kayitlar.append(json.loads(satir))
        except json.JSONDecodeError:
            continue
    return kayitlar


def yaz(kayitlar: list[dict]) -> None:
    gecici = DEFTER.with_suffix(".tmp")
    gecici.write_text("".join(json.dumps(k, ensure_ascii=False) + "\n" for k in kayitlar), encoding="utf-8")
    gecici.replace(DEFTER)


def ekle(ham: str) -> int:
    try:
        k = json.loads(ham)
    except json.JSONDecodeError:
        print("geçersiz json"); return 2
    if not isinstance(k, dict) or any(not k.get(a) for a in GEREKLI):
        print("eksik alan: " + ", ".join(GEREKLI)); return 2
    if k["hesap_yon"] not in YONLER:
        print("hesap_yon yukari/asagi/notr olmalı"); return 2
    try:
        datetime.strptime(k["tarih"], "%Y-%m-%d")
    except ValueError:
        print("tarih YYYY-MM-DD olmalı"); return 2
    k["hisse"] = str(k["hisse"]).upper()[:12]
    kayitlar = oku()
    if any(x.get("id") == k["id"] and x.get("hisse") == k["hisse"] for x in kayitlar):
        print("zaten var"); return 0
    kayitlar.append(k); yaz(kayitlar); print("eklendi"); return 0


def kapanislar(hisse: str, bas: str) -> list[tuple[str, Decimal]]:
    t0 = int(datetime.strptime(bas, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()) - 5 * 86400
    t1 = int(datetime.now(timezone.utc).timestamp())
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{hisse}?period1={t0}&period2={t1}&interval=1d"
    istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(istek, timeout=30) as y:
        veri = json.loads(y.read(5_000_000))
    sonuc = veri["chart"]["result"][0]
    zamanlar = sonuc.get("timestamp") or []
    fiyatlar = sonuc["indicators"]["quote"][0].get("close") or []
    cikti = []
    for z, f in zip(zamanlar, fiyatlar):
        if f is None:
            continue
        try:
            cikti.append((datetime.fromtimestamp(z, timezone.utc).strftime("%Y-%m-%d"), Decimal(str(f))))
        except InvalidOperation:
            continue
    return cikti


def olc() -> int:
    kayitlar = oku()
    for k in kayitlar:
        eksik = [u for u in UFUKLAR if f"getiri_{u}" not in k]
        if not eksik:
            continue
        try:
            seri = kapanislar(k["hisse"], k["tarih"])
        except (urllib.error.URLError, KeyError, IndexError, TypeError, ValueError, TimeoutError) as e:
            print(f"{k['hisse']}: fiyat alınamadı ({type(e).__name__})"); continue
        sonra = [(g, f) for g, f in seri if g > k["tarih"]]
        once = [(g, f) for g, f in seri if g <= k["tarih"]]
        if not once or once[-1][1] == 0:
            continue
        taban = once[-1][1]
        for u in eksik:
            if len(sonra) >= u:
                k[f"getiri_{u}"] = str(((sonra[u - 1][1] - taban) / taban * 100).quantize(Decimal("0.01"), ROUND_HALF_EVEN))
    yaz(kayitlar)
    for u in UFUKLAR:
        olculen = [k for k in kayitlar if f"getiri_{u}" in k and k["hesap_yon"] != "notr"]
        if not olculen:
            print(f"{u} gün: henüz ölçülen kayıt yok"); continue
        isabet = sum(1 for k in olculen if (Decimal(k[f"getiri_{u}"]) > 0) == (k["hesap_yon"] == "yukari"))
        print(f"{u} gün: hesap yön isabeti {isabet}/{len(olculen)}")
        for uyum in ("ayni", "farkli", "uygulama_gormuyor"):
            alt = [k for k in olculen if k.get("uyum") == uyum]
            if alt:
                i = sum(1 for k in alt if (Decimal(k[f"getiri_{u}"]) > 0) == (k["hesap_yon"] == "yukari"))
                print(f"  uyum={uyum}: {i}/{len(alt)}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "olc":
        sys.exit(olc())
    if len(sys.argv) == 3 and sys.argv[1] == "ekle":
        sys.exit(ekle(sys.argv[2]))
    print(__doc__); sys.exit(2)
