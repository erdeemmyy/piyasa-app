#!/bin/bash
# GitHub Actions: günlük + 1 saatlik veri -> analiz -> temel veri (SEC) -> işlem pencereleri + uzun vade listesi -> docs/data
set -e; cd "$(dirname "$0")"
export RUN_T0=$(date +%s)   # tüm piyasa taraması kalan süreye göre kendini sınırlar
CUT=$(TZ=Europe/Istanbul date +%F)
# Adım sınıfları (ChatGPT denetimi D08, 19 Ara):
#  durdurur (set -e): wl_data, saglik indirme, run_an, wl_data_intraday, app_build, piyasa2 bist/kripto, saglik son.
#  yok sayılabilir (opt): önbellekle sürer ya da yalnız kendi bölümü boş kalır; hata .adim_hatalari'na ve Actions uyarısına yazılır,
#  saglik.py son docs/data/saglik.json'a koyar.
HATA_DOSYA="$PWD/.adim_hatalari"; : > "$HATA_DOSYA"
opt(){ local ad="$1"; shift; "$@" || { echo "$ad"; echo "$ad" >> "$HATA_DOSYA"; }; }
mkdir -p ../docs/data; opt "opsiyon önerileri yazılamadı" python opsiyon/oneri.py ../docs/data   # Yahoo opsiyon zinciri ağır taramalardan önce (sonra 429 veriyor)
python wl_data.py
python saglik.py indirme   # beklenen/gelen ABD sembol sayısı; %90 altı → dur (D08)
python run_an.py $CUT
python wl_data_intraday.py
opt "temel veri güncellenemedi, önbellek kullanılıyor" python wl_fund.py
opt "haber/analist alınamadı, önbellek kullanılıyor" python news.py
opt "13F verisi alınamadı, önbellek kullanılıyor" python funds.py
opt "analist verisi alınamadı, önbellek kullanılıyor" python analist.py cek   # kol/analist: Yahoo analist dağılımı/hedef (ağır taramalardan önce)
# paketler: engine/requirements.txt (sürümler sabit), piyasa.yml "Paketler" adımında kurulur; kurulamazsa analiz başlamaz (D05)
opt "piyasa yönü hesaplanamadı, önbellek kullanılıyor" python yon.py $CUT
python app_build.py ../docs/data $CUT
opt "çoklu zaman dilimi verisi yazılamadı" python mtf.py ../docs/data
opt "uzun vade (5-40 yıllık formasyon) verisi yazılamadı" python uzun_vade.py ../docs/data
opt "BIST dip/tepe modeli çalışmadı" python bist_dt.py
python piyasa2.py bist ../docs/data $CUT 22   # durdurur: pazar verisi olmadan yayın yapılırsa sitede bu pazar boş kalır (saglik.py son da denetler)
python piyasa2.py kripto ../docs/data $CUT 16   # durdurur: pazar verisi olmadan yayın yapılırsa sitede bu pazar boş kalır (saglik.py son da denetler)
opt "tüm piyasa taraması yapılamadı" python all_stocks.py ../docs/data $CUT
opt "şirket profilleri yazılamadı" python profil.py ../docs/data 3
opt "açığa satış uyarısı yazılamadı" python aciga.py ../docs/data   # erdem 25 Ara: %20 üstü açığa satışta düşüş uyarısı (yalnız bilgi); all_stocks sonrası
opt "analist/fon favorileri yazılamadı" python analist.py yaz ../docs/data   # kol/analist: teknik durum için tüm taramalardan sonra
opt "portföy aracı verisi yazılamadı" python portfoy_araci/veri.py ../docs/data   # kol/portfoy-araci: ABD ve BIST summary sonrası
opt "kâğıt üzerinde işlem defteri yazılamadı" python paper.py ../docs/data $CUT   # 18 Ara: paper trading (takip.json + summary.json sonrası; engine/paper.json kalıcı)
opt "izleme yazılamadı" python izleme.py $CUT   # 19 Ara Algoritma sınama 760c5c0: canlı kuralın gece izleme raporu (engine/izleme.json)
python saglik.py son ../docs/data   # pazar verisi eksikse dur: yayın yok, durum dosyaları kaydedilmez (D08)
if [ -n "$GITHUB_ACTIONS" ]; then   # uzun vade listesi ve temel veri önbelleği kalıcı olsun
  git config user.name "piyasa-bot"; git config user.email "piyasa-bot@users.noreply.github.com"
  git add $(ls -d paper.json aciga.json ileri_sinama.json izleme.json izleme_kurulum.csv.gz opsiyon/takip.json opsiyon/veri/maxpain.csv.gz uzun_tarama.json uzun_aciklama.json uzun_radar.json profil.json bist_abd_durum.json longterm.json wl_fund.pkl ext_mult.json news.json news_tr.json funds.json cik_all.json claude_pf.json claude_pf2.json key_pf.json yon.json dt_durum.json bilanco.json takip.json takip_bist.json takip_kripto.json portfoy_araci/sektor.json bist_syms.json kripto_syms.json bist_evren.json kripto_evren.json longterm_bist.json gyo_isy.json fundcache_bist putcall.json all_syms.json analist_cache.json fundcache 2>/dev/null) && git commit -qm "Uzun vade listesi / temel veri güncellendi" && (git pull -q --rebase --autostash -X ours || true) && git push -q || echo "::warning::motor durum dosyaları kaydedilmedi (değişiklik yok ya da push olmadı)"
fi
