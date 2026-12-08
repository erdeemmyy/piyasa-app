#!/bin/bash
# GitHub Actions: veri -> analiz -> temel veri (SEC) -> uygulama verisi (docs/data)
set -e; cd "$(dirname "$0")"
CUT=$(TZ=Europe/Istanbul date +%F)
python wl_data.py
python run_an.py $CUT
python wl_fund.py || echo "temel veri güncellenemedi, önbellek kullanılıyor"
python app_build.py ../docs/data $CUT
