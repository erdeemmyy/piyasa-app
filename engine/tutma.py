"""Trade kurulumlarının elde tutma süresi: tek tanım (işlem günü). Sınamalarla aynı (sinama_abd/kisa_sinama.py, bilanco_sinama.py):
günlük pencere 3, haftalık 10, aylık 40 işlem günü. takip.py (kayıt bitişi), swing_kural.py (bilanço kontrolü) ve arayüz bu değeri kullanır."""
import numpy as np
TUTMA={'gunluk':3,'haftalik':10,'aylik':40}
def bitis(cut,w):
    """cut (YYYY-AA-GG) gününden itibaren TUTMA[w] işlem günü sonrası (hafta sonu atlanır; resmi tatiller sayılmaz)."""
    return str(np.busday_offset(np.datetime64(cut,'D'),TUTMA[w],roll='forward'))
