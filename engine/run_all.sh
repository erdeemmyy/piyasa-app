#!/bin/bash
# GitHub Actions: günlük + 1 saatlik veri -> analiz -> temel veri (SEC) -> işlem pencereleri + uzun vade listesi -> docs/data
set -e; cd "$(dirname "$0")"
export RUN_T0=$(date +%s)   # tüm piyasa taraması kalan süreye göre kendini sınırlar
CUT=$(TZ=Europe/Istanbul date +%F)
mkdir -p ../docs/data; python opsiyon/oneri.py ../docs/data || echo "opsiyon önerileri yazılamadı"   # Yahoo opsiyon zinciri ağır taramalardan önce (sonra 429 veriyor)
python wl_data.py
python run_an.py $CUT
python wl_data_intraday.py
python wl_fund.py || echo "temel veri güncellenemedi, önbellek kullanılıyor"
python news.py || echo "haber/analist alınamadı, önbellek kullanılıyor"
python funds.py || echo "13F verisi alınamadı, önbellek kullanılıyor"
python analist.py cek || echo "analist verisi alınamadı, önbellek kullanılıyor"   # kol/analist: Yahoo analist dağılımı/hedef (ağır taramalardan önce)
pip install -q openpyxl scipy joblib 'scikit-learn==1.9.1' 2>/dev/null || pip install -q openpyxl scipy joblib scikit-learn 2>/dev/null || true   # dip/tepe modelleri scikit-learn 1.9.1 ile kaydedildi
python yon.py $CUT || echo "piyasa yönü hesaplanamadı, önbellek kullanılıyor"
python app_build.py ../docs/data $CUT
python mtf.py ../docs/data || echo "çoklu zaman dilimi verisi yazılamadı"
python uzun_vade.py ../docs/data || echo "uzun vade (5-40 yıllık formasyon) verisi yazılamadı"
python bist_dt.py || echo "BIST dip/tepe modeli çalışmadı"
python piyasa2.py bist ../docs/data $CUT 22 || echo "BIST paketi yazılamadı"
python piyasa2.py kripto ../docs/data $CUT 16 || echo "kripto paketi yazılamadı"
python all_stocks.py ../docs/data $CUT || echo "tüm piyasa taraması yapılamadı"
python profil.py ../docs/data 3 || echo "şirket profilleri yazılamadı"
python analist.py yaz ../docs/data || echo "analist/fon favorileri yazılamadı"   # kol/analist: teknik durum için tüm taramalardan sonra
python portfoy_araci/veri.py ../docs/data || echo "portföy aracı verisi yazılamadı"   # kol/portfoy-araci: ABD ve BIST summary sonrası
python paper.py ../docs/data $CUT || echo "kâğıt üzerinde işlem defteri yazılamadı"   # 18 Ara: paper trading (takip.json + summary.json sonrası; engine/paper.json kalıcı)
python izleme.py $CUT || echo "izleme yazılamadı"   # 19 Ara Algoritma sınama 760c5c0: canlı kuralın gece izleme raporu (engine/izleme.json)
if [ -n "$GITHUB_ACTIONS" ]; then   # uzun vade listesi ve temel veri önbelleği kalıcı olsun
  git config user.name "piyasa-bot"; git config user.email "piyasa-bot@users.noreply.github.com"
  git add $(ls -d paper.json izleme.json izleme_kurulum.csv.gz opsiyon/takip.json opsiyon/veri/maxpain.csv.gz uzun_tarama.json uzun_aciklama.json profil.json bist_abd_durum.json longterm.json wl_fund.pkl ext_mult.json news.json news_tr.json funds.json cik_all.json claude_pf.json claude_pf2.json key_pf.json yon.json dt_durum.json bilanco.json takip.json takip_bist.json takip_kripto.json portfoy_araci/sektor.json bist_syms.json kripto_syms.json bist_evren.json kripto_evren.json longterm_bist.json gyo_isy.json fundcache_bist putcall.json all_syms.json analist_cache.json fundcache 2>/dev/null) && git commit -qm "Uzun vade listesi / temel veri güncellendi" && (git pull -q --rebase --autostash -X ours || true) && git push -q || true
fi
