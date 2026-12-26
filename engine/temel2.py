"""Temel skor v2 (Motor-ABD, 13 Ara 2026): "makul fiyatlı büyüme" sıralaması.
fs2 = 100 × ortalama( EV/Satış düşüklüğü yüzdeliği , son çeyrek yıllık gelir büyümesi yüzdeliği ); yüzdelikler o günkü ABD hisse evreni içinde.
Sınama (engine/sinama_abd/temel_sinama.py; 520 hisse, 2019-06 – 2026-06 ay sonları, SEC'te o gün dosyalanmış veriyle):
  12 ay SPY'ye göre fazla getiri, sıra korelasyonu: ≤2022 +0,061 (t 4,9) · ≥2023 +0,076 (t 9,6). Eski fscore: +0,019 / −0,011.
  fs2 ≥ 70 olanların medyan fazla getirisi evrenden ≤2022 +1,4 puan, ≥2023 +8,1 puan iyi. Eski fscore ≥ 60 evrenden iyi değildi.
Uyarı: evren bugünün listesi (hayatta kalma yanlılığı); sıralama karşılaştırması mutlak getiriden daha güvenilir.
Veri yoksa (EV/Satış ya da büyüme eksik) fs2 = None; eski fscore (fs) yerinde kalır ve görüntülenmeye devam eder."""
import numpy as np, pandas as pd

def _num(v):
    try: v=float(v)
    except Exception: return np.nan
    return v if np.isfinite(v) else np.nan

def hesapla(R, kaynak=('izleme','tarama')):
    """R: {t: analiz kaydı (fd içinde evs, yoy)}. Her kayda r['fs2'] yazar; {t: fs2} döner."""
    T=[t for t,r in R.items() if r.get('src') in kaynak and isinstance(r.get('fd'),dict)]
    df=pd.DataFrame({'evs':[_num(R[t]['fd'].get('evs')) for t in T],'yoy':[_num(R[t]['fd'].get('yoy')) for t in T]},index=T)
    v=df.evs.rank(pct=True,ascending=False); g=df.yoy.rank(pct=True)
    s=((v+g)/2*100).round(1)
    out={}
    for t,r in R.items():
        x=s.get(t,np.nan) if t in s.index else np.nan
        r['fs2']=None if pd.isna(x) else float(x); out[t]=r['fs2']
    return out
