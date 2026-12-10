"""Formasyon tutarlılığı: grafikte çizilen formasyon ile kararın dayandığı formasyon aynı olsun; bağlamı tutmayan bayraklar elensin.
 - Boğa bayrağı bir yükseliş trendinin devam formasyonudur: fiyat 50 günlük ortalamanın ALTINDAYSA geçersiz sayılır.
 - Ayı bayrağı için tersi: fiyat 50 günlük ortalamanın ÜSTÜNDEYSE geçersiz.
 - Grafikte önce kararın dayandığı formasyon (r['pattern']) çizilir."""
def gecerli(p,r):
    s50=r.get('s50'); px=r.get('price')
    if not s50 or not px or s50!=s50: return True
    if p.get('type')=='bflag' and px<s50: return False
    if p.get('type')=='sflag' and px>s50: return False
    return True
def duzelt(r):
    """Geçersiz bayrakları listeden çıkarır; kararın formasyonu elenmişse sıradaki en yüksek puanlıya geçer."""
    P=[p for p in (r.get('pats') or []) if gecerli(p,r)]
    if len(P)!=len(r.get('pats') or []):
        r['pats']=P; r['pattern']=P[0] if P else None
    return r
def secim(r,eski):
    q=r.get('pattern')
    if q:
        m=[p for p in (r.get('pats') or []) if p is q or p.get('name')==q.get('name')]
        if m: return m[:1]
    return [p for p in eski(r) if p['type'] in ('cup','saucer','bflag','sflag') and gecerli(p,r)][:1]
