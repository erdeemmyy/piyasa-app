"""Dondurulmus hisse kurallari (yalnizca 2001-2018 gelistirme verisiyle secildi)."""
def cekirdek_A(D):   # korku sonrasi piyasa
    return ((D.p_ayi == 0) & (D.p_ma200 < 0)) | ((D.m_vix_zirve_120g >= 40) & (D.m_enflasyon_yillik <= 3))
def kural_A(D):      # 6 ay: korku sonrasi piyasa + hisse 52 hafta zirvesinden >= %20 asagida
    return cekirdek_A(D) & (D.dd252 < -0.20)
def cekirdek_B(D):
    return ((D.m_vix_zirve_120g >= 40) & (D.m_enflasyon_yillik <= 3)) | (D.p_firsat == 1) | (D.p_puan >= 3)
def kural_B(D):      # 1 yil: korku/firsat piyasasi + dusuk betali hisse
    return cekirdek_B(D) & (D.beta120 < 1.0)
def kural_A2(D):     # A + enflasyon filtresi (yillik enflasyon <= %3 her iki kolda da sart); 1950-2000 S&P verisiyle desteklendi
    return kural_A(D) & (D.m_enflasyon_yillik <= 3)
