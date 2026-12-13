# Motor Müdürlüğü

Lider: **Motor-ABD**. Bu dosyayı lider günceller (kısa tut).

| Kol | Dal | Alanı (sahip olduğu dosyalar) |
|---|---|---|
| Motor-ABD | kol/motor-abd | `abd_liste.py`, `trade_engine.py`, `swing_kural.py`, `longterm.py`, `tutma.py`, `takip.py`, `sinama_abd/` |
| Motor-BIST/Kripto | kol/motor-bist-kripto | `piyasa2.py`, `pazar.py`, `bist_kaynak.py`, `bist_*.py`, `longterm_bist.py` |
| Uzun vade | kol/uzun-vade | `uzun_vade.py`, `uzun_tarama.json` |
| Opsiyon | kol/opsiyon | `engine/opsiyon/`, `.github/workflows/opsiyon-veri.yml` |
| Profil | kol/profil | `profil.py`, `profil.json` |

`trade_engine.py` ve `swing_kural.py` ABD ve BIST'te ortak: değiştiren kol önce bu dosyaya yazar.

## Açık işler (öncelik sırasıyla)
1. Motor-ABD: madde 6 – trade listesi filtrelerinin `app_build.py`'den tamamen çıkarılması (Direktör onayıyla tek seferlik dokunuş).
2. Motor-BIST/Kripto: ilk seans günü `Fiyat BIST` iş akışının 09:50 başlangıcını ve 30 sn fiyat yenilemesini kontrol; BIST evreni ~600'de süre ve `BIST_FUND_N` izlemesi; KAP şirket listesi ucu.
3. Motor-BIST/Kripto: swing satırında mod "ayi" + durum "AL" aynı anda çıkıyor (`piyasa2.py`) – Çelişki kolunun bulgusu.
4. Motor-ABD: "Fırsat rejimi … short yok" yazarken short listesi dolu – Çelişki kolunun bulgusu.
5. Uzun vade: BIST ve kripto için uzun vade verisi yok (`piyasa2.py` akışına eklenebilir); analizde yetişmeyen hisselerde "analiz listesinde değil".
6. Opsiyon: bilanço adayının likit evrende yeniden sınanması; veri iş akışına `schedule` (main'e girmeli).
7. Profil: ana listede olmayan hisselerde profil yok (detay dosyası yok).
8. Ar-Ge'den gelen veri işi: bilanço tarihleri (ABD Yahoo takvimi, BIST KAP) – Ar-Ge öneri 3.

## Birleşme bekleyen dallar
- **kol/opsiyon** – 17 commit, yalnız araştırma kodu (`engine/opsiyon/`). Pakete girecek bir şey yok; README satırı eklendi. Dal açık kalır.
- kol/motor-abd, kol/motor-bist-kripto, kol/uzun-vade, kol/profil – main ile güncel.
- Profil: main'e girerken `.github/workflows/profil-tohum.yml` silinmeli (geçici).

## Müdürlükler arası
- → **Ürün:** `fs2` (makul fiyatlı büyüme) alanı hazır; BIST haberlerinde kaynak "KAP / Google Haberler" olmalı (app.js ~558); günlük liste ≈0R, "deneysel" etiketi kararı; `profHTML` satırı `openTrade`'e eklenmeli (profil.md'deki satır); EN için `type_en`/`why_en` alanları motor tarafında yok.
- → **Ar-Ge:** ikili dip/TOBO kırılımları temel orandan iyi çıkmadı; önerilen hipotez: bilanço dönemine denk gelen aylık kurulumların R'si daha düşük mü?
- → **Direktör:** `run_all.sh` `ls -d` düzeltmesi main'de (önbellekler kalıcı). `all_syms.json` ve `bilanco.json` commit listesinde; `fundcache` de.
