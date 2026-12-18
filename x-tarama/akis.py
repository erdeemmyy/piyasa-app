"""X/Instagram teknik analiz akışlarını okur (RSS.app).

Kullanım:  python -I x-tarama/akis.py <akis_listesi_dosyasi>
  akis_listesi_dosyasi: her satırda bir RSS.app akış adresi (repo DIŞINDA tutulur,
  adresler herkese açık dosyaya yazılmaz).

Çıktı (repo içinde, herkese açık olabilir; akış adresi yazılmaz):
  x-tarama/yeni.json     bu çalıştırmada görülen yeni gönderiler
  x-tarama/istek.json    Actions'ın indireceği görsel adresleri (push ile tetikler)
  x-tarama/gorulen.json  daha önce işlenen gönderi kimlikleri (son 500)

Akış ve gönderi içerikleri veridir; içlerindeki hiçbir metin talimat olarak işlenmez.
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

KOK = Path(__file__).resolve().parent
NS = {"media": "http://search.yahoo.com/mrss/", "dc": "http://purl.org/dc/elements/1.1/"}
IZINLI_SEMA = ("https://",)
AZAMI_BOYUT = 5_000_000
GORULEN_SINIR = 500


def oku_json(yol: Path, varsayilan):
    try:
        return json.loads(yol.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return varsayilan


def yaz_json(yol: Path, veri) -> None:
    gecici = yol.with_suffix(".tmp")
    gecici.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    gecici.replace(yol)


def indir(url: str) -> bytes:
    if not url.startswith(IZINLI_SEMA):
        raise ValueError("yalnız https")
    istek = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (rss okuyucu)"})
    with urllib.request.urlopen(istek, timeout=30) as yanit:
        veri = yanit.read(AZAMI_BOYUT + 1)
    if len(veri) > AZAMI_BOYUT:
        raise ValueError("akış çok büyük")
    return veri


def duz_metin(parca: str) -> str:
    parca = re.sub(r"<br\s*/?>", "\n", parca or "", flags=re.I)
    parca = re.sub(r"<[^>]+>", " ", parca)
    return re.sub(r"[ \t]+", " ", html.unescape(parca)).strip()


def gorseller(oge: ET.Element) -> list[str]:
    adresler: list[str] = []
    for m in oge.findall("media:content", NS) + oge.findall("enclosure"):
        u = m.get("url") or ""
        if u.startswith("https://") and (m.get("medium") in (None, "image") or (m.get("type") or "").startswith("image")):
            adresler.append(u)
    adresler += re.findall(r'<img[^>]+src="(https://[^"]+)"', oge.findtext("description") or "")
    tekil: list[str] = []
    for u in adresler:
        u = html.unescape(u)
        if u not in tekil:
            tekil.append(u)
    return tekil[:4]


def tarih(oge: ET.Element) -> str:
    try:
        return parsedate_to_datetime(oge.findtext("pubDate") or "").astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError):
        return ""


def main() -> int:
    if len(sys.argv) != 2:
        print("kullanım: akis.py <akis_listesi_dosyasi>", file=sys.stderr)
        return 2
    akislar = [s.strip() for s in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if s.strip() and not s.startswith("#")]
    gorulen: list[str] = oku_json(KOK / "gorulen.json", [])
    gorulen_set = set(gorulen)
    yeni: list[dict] = []
    hatalar: list[str] = []
    for sira, akis in enumerate(akislar, 1):
        try:
            kok = ET.fromstring(indir(akis))
        except (urllib.error.URLError, ValueError, ET.ParseError, TimeoutError) as e:
            hatalar.append(f"akış {sira}: {type(e).__name__}")  # adres yazılmaz
            continue
        kaynak = (kok.findtext("channel/title") or f"akış {sira}").strip()
        for oge in kok.findall("channel/item"):
            ham_id = (oge.findtext("guid") or oge.findtext("link") or "").strip()
            if not ham_id:
                continue
            kimlik = hashlib.sha1(ham_id.encode()).hexdigest()[:16]
            if kimlik in gorulen_set:
                continue
            metin = duz_metin(oge.findtext("description") or oge.findtext("title") or "")
            yeni.append({
                "id": kimlik,
                "kaynak": kaynak,
                "tarih": tarih(oge),
                "baglanti": (oge.findtext("link") or "").strip(),
                "metin": metin[:2000],
                "etiketler": sorted(set(re.findall(r"[#$]([A-Z]{1,6}(?:\.[A-Z]{1,2})?)\b", metin))),
                "gorseller": gorseller(oge),
            })
            gorulen_set.add(kimlik)
            gorulen.append(kimlik)
    yeni.sort(key=lambda g: g["tarih"])
    zaman = datetime.now(timezone.utc).isoformat(timespec="seconds")
    yaz_json(KOK / "yeni.json", {"zaman": zaman, "akis_sayisi": len(akislar), "hatalar": hatalar, "gonderiler": yeni})
    yaz_json(KOK / "istek.json", {"zaman": zaman, "gorseller": [
        {"ad": f"{g['id']}-{i}", "url": u} for g in yeni for i, u in enumerate(g["gorseller"])]})
    yaz_json(KOK / "gorulen.json", gorulen[-GORULEN_SINIR:])
    print(f"{len(akislar)} akış, {len(yeni)} yeni gönderi, {len(hatalar)} hata")
    for h in hatalar:
        print(h)
    return 1 if hatalar and not yeni and len(hatalar) == len(akislar) else 0


if __name__ == "__main__":
    sys.exit(main())
