"""Trade kurulumlarının elde tutma süresi: tek tanım (işlem günü). Sınamalarla aynı (sinama_abd/kisa_sinama.py, bilanco_sinama.py):
günlük pencere 10 (14 Ara'ya dek 3), haftalık 10, aylık 40 işlem günü. takip.py (kayıt bitişi), swing_kural.py (bilanço kontrolü) ve arayüz bu değeri kullanır."""
import numpy as np
TUTMA={'gunluk':10,'haftalik':10,'aylik':40}   # günlük 3 → 10 (14 Ara 2026, kullanıcı kararı; sinama_abd/gunluk_sinama.py)
def bitis(cut,w):
    """cut (YYYY-AA-GG) gününden itibaren TUTMA[w] işlem günü sonrası (hafta sonu atlanır; resmi tatiller sayılmaz)."""
    return str(np.busday_offset(np.datetime64(cut,'D'),TUTMA[w],roll='forward'))

def bitis_n(cut,n):
    """cut gününden n işlem günü sonrası (kayda özel süre: ABD 2 aylık odaklı kural 60 gün)."""
    return str(np.busday_offset(np.datetime64(cut,'D'),int(n),roll='forward'))
