"""Dip / tepe sinyallerine göre kademeli pozisyon kuralı (piyasa ve hisse). Oranlar geçmiş sınamayla seçildi (bkz. SINAMA).
w = yatırımda tutulması önerilen pay (0…1).
 - Tepe uyarısı etkin (son K işlem günü içinde sinyal):              w 1 − a'ya indirilir (fiyat hâlâ yükselirken bir miktar azalt, yükselişin çoğunda kal)
 - Uyarı etkinken düşüş teyidi (kapanış < 50 günlük ortalama):       w 1 − a − b'ye indirilir
   (Uyarı sürerken de aşağıdaki iki adım çalışır: dönüş teyidi w'yi 1'e çıkarır, dip sinyali nakdin c kadarını geri alır; yani bu değerler kesin üst sınır değildir.)
 - Uyarı sona erdi ve kapanış 50 günlük ortalamanın üstünde:         w = 1
 - Nakit varken dip sinyali:                                         nakdin c kadarı alınır
 - Dönüş teyidi (kapanış > 20 günlük ortalama ve dipten >= %3 yukarı): w = 1
Ekran bayrakları (ağırlığı değiştirmez; denetim #10, 20 Ara 2026): azalt60 = önceki 60 işlem gününde (bugün hariç) w < 1 oldu mu;
artti = w bugün dünden yüksek mi. etiket = gerçek ağırlıktan üretilmiş ekran etiketi (issue #19/4): ekran kod yerine bunu göstermeli.
Sinyal gün kapanışında bilinir; işlem ertesi gün yapılır varsayımıyla sınandı. Yatırım tavsiyesi değildir."""
import numpy as np, pandas as pd
PAR=dict(piyasa=dict(a=0.30,b=0.50,c=0.50,K=10,tepe='önceden tepe uyarısı (20 gün)',dip='dip bölgesi ya da 20 günlük dip uyarısı'),
         hisse =dict(a=0.20,b=0.00,c=0.75,K=10,tepe='tepe bölgesi uyarısı',dip='dip bölgesi sinyali'))
SINAMA=dict(
    piyasa=dict(donem='2001–2026, S&P 500, görülmemiş sinyallerle',kural=dict(getiri=7.6,dusus=-49,sharpe=0.50),altut=dict(getiri=6.6,dusus=-57,sharpe=0.43),
                yari1=dict(donem='2001–2013',kural=4.7,altut=2.3),yari2=dict(donem='2014–2026',kural=10.3,altut=11.1),
                notu='Kazancın tamamı ilk yarıdan (2008) geliyor; 2014–2026’da al-tut biraz daha iyi. Nakit getirisi sıfır sayıldı. Yalnız tepe uyarısında azaltmak (düşüş teyidi olmadan) getiriyi de düşüşü de belirgin değiştirmedi.'),
    hisse=dict(donem='2001–2026, 365 hisse, hisse başına ortalama',kural=dict(getiri_fark=-0.3,dusus_fark=+0.9,sharpe_fark=0.0),
               notu='Hisselerde tepe uyarısında satmak getiriyi artırmadı: %20 azaltmak yıllık getiriyi ortalama 0,1–0,6 puan düşürdü, en büyük düşüşü yaklaşık 1 puan azalttı, risk başına getiri değişmedi. Düşüş teyidinde ek satış sonucu kötüleştirdiği için eklenmedi (b = 0). '
                    'Dip tarafında sinyalde almak teyidi beklemekten iyi çıktı: 12 hafta sonra ortalama +%5,3 (tamamı sinyalde) karşı +%3,8 (tamamı teyitte); teyit fiyatı ortalama %1,5 daha yüksek. Sinyalden sonra yolda ortalama %11 daha düşüş görüldü.'))

def politika(c, tepe, dip, a, b, cc, K=10, uzun=50, kisa=20, don=0.03):
    """Geçmiş seri üzerinde w dizisi (sınama için)."""
    n=len(c); s=pd.Series(c); mu=s.rolling(uzun,min_periods=uzun//2).mean().values; mk=s.rolling(kisa,min_periods=kisa//2).mean().values
    w=np.ones(n); d=dict(w=1.0,lt=-10**9,ld=-10**9,dmin=None,azalt=False)
    for i in range(n): w[i]=adim(d,i,float(c[i]),mu[i],mk[i],bool(tepe[i]),bool(dip[i]),a,b,cc,K,don)['w']
    return w

def adim(d, i, c, mu, mk, tepe, dip, a, b, cc, K=10, don=0.03):
    """Tek gün ilerletir. d: durum sözlüğü (yerinde güncellenir), i: işlem günü sırası (artan tam sayı). Döner: dict(w, kod, azalt60, artti, etiket)."""
    cur=d.get('w',1.0); onceki=cur; kod='tam' if cur>=1 else 'bekle'
    sa=d.get('son_azalt'); azalt60=bool(sa is not None and 0<i-sa<=60)      # önceki 60 işlem günü, bugün hariç
    if tepe: d['lt']=i
    if dip:
        if i-d.get('ld',-10**9)>K: d['dmin']=c
        d['ld']=i
    ta=(i-d.get('lt',-10**9))<=K; da=(i-d.get('ld',-10**9))<=2*K
    if da: d['dmin']=min(d['dmin'] if d.get('dmin') is not None else c,c)
    if ta:
        dus=bool(mu==mu and c<mu); hed=max(0.0,1-a-(b if dus else 0.0))
        if hed<cur: cur=hed
        d['azalt']=True; kod='tepe_dusus' if (dus and b>0) else 'tepe_azalt'
    elif d.get('azalt') and mu==mu and c>mu: cur=1.0; d['azalt']=False; kod='tam'
    if cur<1 and da:
        if mk==mk and c>mk and c>=d['dmin']*(1+don): cur=1.0; d['azalt']=False; kod='donus'
        elif dip: cur=min(1.0,cur+cc*(1-cur)); kod='dip_al'
    elif cur>=1 and da and not ta:
        kod='donus' if (mk==mk and c>mk and c>=d['dmin']*(1+don)) else ('dip_al' if dip else 'dip_bekle')      # tam yatırımdayken: yeni alım için bilgi
    d['w']=round(float(cur),3)
    if d['w']<1: d['son_azalt']=i
    artti=bool(d['w']>onceki+1e-9)
    return dict(w=d['w'],kod=kod,azalt60=azalt60,artti=artti,etiket=etiket(d['w'],kod,azalt60,artti,ta,bool(ta and mu==mu and c<mu),b))

def etiket(w, kod, azalt60, artti, ta, dus, b):
    """Ekran etiketi, gerçek ağırlıktan (denetim issue #19 madde 4, 20 Ara 2026). Ağırlığı değiştirmez.
    w = 1: dip/dönüş kodu yalnız azalt60 doğruyken, yoksa 'tam'.   w < 1: bugün arttıysa 'dip_al'; değilse tepe uyarısı
    sürüyorsa 'tepe_dusus' / 'tepe_azalt'; uyarı bittiyse 'bekle'. Böylece w < 1 iken asla 'tam', w = 1 iken asla azaltma etiketi çıkmaz."""
    if w>=1: return kod if (kod in ('dip_al','dip_bekle','donus') and azalt60) else 'tam'
    if artti: return 'dip_al'
    if ta: return 'tepe_dusus' if (dus and b>0) else 'tepe_azalt'
    return 'bekle'
