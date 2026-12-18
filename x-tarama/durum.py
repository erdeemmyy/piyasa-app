"""Gönderilerdeki hisselerin uygulamadaki durumunu çıkarır.

Kullanım: python -I x-tarama/durum.py [HİSSE ...]
Hisse verilmezse x-tarama/yeni.json içindeki etiketler kullanılır.
Kaynak: x-tarama/uygulama/summary.json (Actions'ın canlı siteden aldığı kopya).
Çıktı yalnız bilgi amaçlıdır; para hesabı yapılmaz.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parent
SATIR_ALANLARI = ("cls", "puan", "tscore", "close", "chg1", "chg5", "rsi", "wtrend", "pattern", "swing", "stop", "sector")


def gez(dugum, yol: str, hisse: str, bulunan: list[str]) -> None:
    if isinstance(dugum, dict):
        if dugum.get("t") == hisse and not yol.startswith("rows"):
            ozet = {k: dugum[k] for k in ("side", "w", "durum", "giris", "stop", "tarih", "cls") if k in dugum}
            bulunan.append(f"{yol} {json.dumps(ozet, ensure_ascii=False)}")
        for k, v in dugum.items():
            gez(v, f"{yol}.{k}" if yol else str(k), hisse, bulunan)
    elif isinstance(dugum, list):
        for i, v in enumerate(dugum):
            gez(v, f"{yol}[{i}]", hisse, bulunan)
        if hisse in dugum:
            bulunan.append(f"{yol} (listede)")


def main() -> int:
    try:
        ozet = json.loads((KOK / "uygulama" / "summary.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"uygulama verisi okunamadı: {type(e).__name__}")
        return 1
    hisseler = [h.upper() for h in sys.argv[1:]]
    if not hisseler:
        try:
            yeni = json.loads((KOK / "yeni.json").read_text(encoding="utf-8"))
            hisseler = sorted({e for g in yeni.get("gonderiler", []) for e in g.get("etiketler", [])})
        except (FileNotFoundError, json.JSONDecodeError):
            hisseler = []
    satirlar = {r.get("t"): r for r in ozet.get("rows", []) if isinstance(r, dict)}
    print(f"uygulama verisi: {ozet.get('built', '?')} (kapanış {ozet.get('close_date', '?')})")
    for h in hisseler:
        r = satirlar.get(h)
        print(f"\n## {h}")
        if r:
            print("  liste: " + ", ".join(f"{k}={r[k]}" for k in SATIR_ALANLARI if r.get(k) not in (None, "")))
        else:
            print("  liste: uygulamanın ABD listesinde yok")
        bulunan: list[str] = []
        for k, v in ozet.items():
            if k != "rows":
                gez(v, k, h, bulunan)
        for b in bulunan[:12]:
            print("  " + b)
    return 0


if __name__ == "__main__":
    sys.exit(main())
