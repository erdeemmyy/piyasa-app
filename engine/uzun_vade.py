"""Uzun vadeli (5–40 yıllık) çanak ve fincan–kulp taraması, aylık mumlarda, logaritmik fiyatla.

Neden ayrı modül: engine/formasyon.py + canak.py günlük/haftalık/aylık grafikte en çok birkaç yıllık fincanlara bakar
(aylıkta 5–30 mum). 2000 tepesinden 2020'de geri dönen INTC ya da 2011 tepesine 2025'te dönen gümüş gibi on yıllık
formasyonlar o sınırlara girmez; burada ayrı kurallarla aranır. formasyon.py'ye dokunulmaz.

Kurallar (aylık mum, fiyatlar log ölçekte karşılaştırılır):
- Sol kenar: ±24 ay içindeki en yüksek tepe; öncesindeki 5 yılda en az %80 yükseliş olmalı (önceki trend).
- Sağ kenar: fiyat önce kenarın %25 altına indikten sonra sol kenarın %12 yakınına ilk geri döndüğü ay; en az 60 ay (5 yıl), en çok 480 ay (40 yıl) sonra.
  Aradaki fiyat sol kenarı geçemez (zaten "ilk dönüş" tanımı).
- Derinlik: dip, kenarın %35–%92 altında olmalı (daha derini çöküş + toparlanmadır, fincan değil).
- Şekil: kenarlar arasındaki log kapanışlara ikinci derece eğri; eğri yukarı açık, dip ortada (%15–%85) olmalı,
  r2 >= 0,30 (on yıllık fincanlar dalgalı olur; daha sıkı eşik INTC ve gümüşü eler).
- Kulp: sağ kenardan sonraki geri çekilme. Log ölçekte fincan derinliğinin en çok %80'i kadar olabilir
  (uzun vadede kulplar derin olur: INTC 2020–24 kulbu %74). Daha derinse formasyon bozulmuş sayılır.
  Kulp en çok 36 ay ya da fincan süresinin yarısı kadar sürebilir; kırılım gelmezse formasyonun süresi dolar.
  Sağ kenar doğrudan kırılımla geçildiyse kulp yoktur ("çanak").
- Kırılım: aylık kapanış > kenar seviyesi × 1,02 (kenar = iki kenarın yükseği).
- Başarısız: kırılımdan sonra hedef görülmeden 2 aylık kapanış kenarın altında. Hedef önce görüldüyse 'hedefe ulaştı'.
- Hedef: kenar + fincan yüksekliği (formasyon.py ile aynı ölçülü hareket). Geçersizlik: kulp dibi (çanakta dip).
Bu bir AL sinyali değildir; uygulamada bilgi olarak ("uzun vadeli formasyon") gösterilir."""
import numpy as np, pandas as pd

KP = dict(min_ay=60, max_ay=480, tol=0.12, min_derin=0.35, max_derin=0.92, kulp_ay=36, on_yuk=1.8, w=24, min_r2=0.30, kulp_max=0.80, buf=0.02)


def aylik(df):
    """Günlük OHLC'den aylık mum."""
    df = df.dropna(subset=['Close'])
    m = df.resample('ME').agg(dict(Open='first', High='max', Low='min', Close='last'))
    m = m.dropna(subset=['Close'])
    return m[(m[['High', 'Low', 'Close']] > 0).all(axis=1)]        # eksi fiyat (ör. petrol vadeli 2020) log ölçekte atılır


def _u(y):
    x = np.linspace(0, 1, len(y)); a, b, c = np.polyfit(x, y, 2); f = a * x * x + b * x + c
    ss = ((y - y.mean()) ** 2).sum(); r2 = 1 - ((y - f) ** 2).sum() / ss if ss > 0 else 0.0
    return float(a), float(r2), float(-b / (2 * a)) if a else 0.5


def tara(m, p=KP):
    """m: aylık mum. Bulunan tüm uzun vadeli çanak / fincan–kulp kayıtları (eskiden yeniye)."""
    H, L, C = (np.log(m[c].values.astype(float)) for c in ('High', 'Low', 'Close')); n = len(m); out = []; son = -1
    if n < p['min_ay'] + 6: return out
    for i in range(p['w'], n - p['min_ay']):
        if i <= son: continue                                   # bir formasyonun içinde yeni sol kenar aranmaz
        if H[i] < H[max(0, i - p['w']):i + p['w'] + 1].max(): continue
        if H[i] - L[max(0, i - 60):i + 1].min() < np.log(p['on_yuk']): continue
        lim = H[i] + np.log(1 - p['tol'])
        d0 = next((k for k in range(i + 1, n) if H[k] < H[i] + np.log(0.75)), None)   # önce fiyat kenarın %25 altına inmeli
        if d0 is None: continue
        j = next((k for k in range(d0, min(n, i + p['max_ay'] + 1)) if H[k] >= lim), None)
        if j is None or j - i < p['min_ay']: continue             # 5 yıl dolmadan dönmüş: kısa formasyon, burada aranmaz
        b = i + int(L[i:j + 1].argmin()); derin = 1 - np.exp(L[b] - H[i])
        if not p['min_derin'] <= derin <= p['max_derin']: continue   # %92'den derin çöküş fincan sayılmaz
        a, r2, vx = _u(C[i:j + 1])
        if a <= 0 or r2 < p['min_r2'] or not 0.15 <= vx <= 0.85: continue
        # sağ kenar tepesi: dönüşten sonra fiyat %15 geri çekilene kadarki en yüksek ay
        # (kenarın üstünde aylık kapanış gelirse orada durulur: doğrudan kırılım)
        r = j; k = j; brk = None
        while k < n and H[k] >= H[r] + np.log(0.85):
            if C[k] > max(H[i], H[r]) + np.log(1 + p['buf']): brk = k; break
            if H[k] > H[r]: r = k
            k += 1
        kenar = max(H[i], H[r]); lvl = kenar + np.log(1 + p['buf'])
        if brk is None: brk = next((q for q in range(k, n) if C[q] > lvl), None)
        seg = L[r + 1:(brk if brk is not None else n)]
        kulp_dip = float(seg.min()) if seg.size else None; kulp_i = r + 1 + int(seg.argmin()) if seg.size else None
        if brk is not None and brk <= r + 1: kulp_dip = None; kulp_i = None   # doğrudan kırılım: kulp yok
        if kulp_dip is not None and (H[r] - kulp_dip) / (H[r] - L[b]) > p['kulp_max']: continue
        if brk is None and n - 1 - r > max(p['kulp_ay'], (r - i) // 2): continue   # kulp çok uzadı, kırılım gelmedi: süresi doldu
        if brk is not None and brk - r > max(p['kulp_ay'], (r - i) // 2): continue
        E = np.exp; ken = float(E(kenar)); dp = float(E(L[b])); hed = ken + (ken - dp)
        st = 'oluşuyor'; bas = None; hk = None; ilk = brk; ilk_bas = None
        if brk is not None:
            st = 'teyitli'; ic = 0
            for k in range(brk + 1, n):                           # başarısızlıktan sonra yeniden kırılım olursa formasyon yeniden geçerli
                if st == 'teyitli':
                    ic = ic + 1 if C[k] < kenar else 0
                    if ic >= 2: st = 'başarısız'; bas = k; ilk_bas = ilk_bas or k
                elif C[k] > lvl: st = 'teyitli'; brk = k; bas = None; ic = 0
            hk = next((k for k in range(brk, n) if H[k] >= np.log(hed)), None)
            if hk is not None and (bas is None or hk < bas): st = 'hedefe ulaştı'
        out.append(dict(tip='Fincan–kulp' if kulp_dip is not None else 'Çanak', sol=i, sag=r, donus=j, dip=b, kulp_dip_idx=kulp_i,
                        kirilim=brk, ilk_kirilim=ilk, ilk_basarisiz=ilk_bas if ilk != brk else None, basarisiz=bas, hedef_idx=hk, durum=st, kenar=ken, sol_fiyat=float(E(H[i])), sag_fiyat=float(E(H[r])),
                        dip_fiyat=dp, kulp_dip=None if kulp_dip is None else float(E(kulp_dip)), hedef=hed, derinlik=derin, r2=r2,
                        yil=round((r - i) / 12, 1), gecersiz=float(E(kulp_dip)) if kulp_dip is not None else dp))
        son = r
    return out


def ozet(m, kayitlar, son_ay=36):
    """Uygulama kaydı: güncel olanlar (kırılım son 3 yılda ya da hâlâ oluşuyor) ve geçmiştekiler."""
    d = lambda i: None if i is None else m.index[int(i)].strftime('%Y-%m')
    n = len(m); c = float(m.Close.iloc[-1]); R = []
    for p in kayitlar:
        ref = p['kirilim'] if p['kirilim'] is not None else n - 1
        guncel = p['durum'] == 'oluşuyor' or (n - 1 - ref <= son_ay and p['durum'] == 'teyitli')
        if p['durum'] == 'oluşuyor':
            msg = f"{int(p['yil'] + 0.5)} yıllık {p['tip'].lower()} oluşuyor: kenar {p['kenar']:.2f}, fiyat kenarın %{(1 - c / p['kenar']) * 100:.0f} altında. Aylık kapanışla {p['kenar'] * 1.02:.2f} üstü kırılım sayılır."
        elif p['durum'] == 'teyitli':
            msg = f"{int(p['yil'] + 0.5)} yıllık {p['tip'].lower()} {d(p['kirilim'])} ayında yukarı kırıldı (kenar {p['kenar']:.2f}). Ölçülü hedef {p['hedef']:.2f}" + (f", {d(p['hedef_idx'])} ayında ulaşıldı." if p['hedef_idx'] is not None else '.')
        elif p['durum'] == 'hedefe ulaştı':
            msg = f"{int(p['yil'] + 0.5)} yıllık {p['tip'].lower()} {d(p['kirilim'])} ayında yukarı kırıldı (kenar {p['kenar']:.2f}), ölçülü hedef {p['hedef']:.2f} {d(p['hedef_idx'])} ayında görüldü." + (f" Sonra fiyat kenarın altına döndü ({d(p['basarisiz'])})." if p['basarisiz'] else '')
        else:
            msg = f"{int(p['yil'] + 0.5)} yıllık {p['tip'].lower()} {d(p['kirilim'])} ayında kırıldı, {d(p['basarisiz'])} ayında kenarın ({p['kenar']:.2f}) altına döndü: kırılım başarısız."
        if p['ilk_kirilim'] is not None and p['ilk_kirilim'] != p['kirilim']:
            msg += f" (İlk kırılım {d(p['ilk_kirilim'])} ayındaydı ve geri döndü; {d(p['kirilim'])} ayında yeniden kırıldı.)"
        R.append(dict(tip=p['tip'], durum=p['durum'], guncel=bool(guncel), yil=p['yil'], bas=d(p['sol']), dip=d(p['dip']), sag=d(p['sag']), kulp=d(p['kulp_dip_idx']),
                      kirilim=d(p['kirilim']), basarisiz=d(p['basarisiz']), hedef_ay=d(p['hedef_idx']), kenar=round(p['kenar'], 4), dip_fiyat=round(p['dip_fiyat'], 4),
                      sol_fiyat=round(p['sol_fiyat'], 4), sag_fiyat=round(p['sag_fiyat'], 4), kulp_dip=None if p['kulp_dip'] is None else round(p['kulp_dip'], 4),
                      hedef=round(p['hedef'], 4), gecersiz=round(p['gecersiz'], 4), derinlik=round(float(p['derinlik']), 3), ilk_kirilim=d(p['ilk_kirilim']), msg=msg))
    return R


def analiz(df_gunluk):
    """Günlük tam geçmiş -> (aylık kapanış serisi, formasyon kayıtları)."""
    m = aylik(df_gunluk)
    if len(m) < KP['min_ay'] + 6: return None
    K = ozet(m, tara(m))
    seri = [[i.strftime('%Y-%m'), round(float(x), 4)] for i, x in m.Close.items()]
    return dict(seri=seri, ilk=seri[0][0], formasyon=K)


def indir(T, n=60):
    """Haftalık mumlar, en eski tarihten (Yahoo: ABD hisselerinde 1980'lere, gümüş vadelide 2000'e kadar). Bölünmeye göre düzeltilmiş, temettüsüz."""
    import yfinance as yf
    R = {}
    for i in range(0, len(T), n):
        try: x = yf.download(T[i:i + n], period='max', interval='1wk', auto_adjust=False, group_by='ticker', progress=False, threads=True)
        except Exception as e: print('  uzun vade indirme hatası', type(e).__name__); continue
        for t in T[i:i + n]:
            try:
                d = x[t][['Open', 'High', 'Low', 'Close']].dropna(subset=['Close'])
                if len(d) > 300: R[t] = d
            except Exception: pass
    return R


if __name__ == '__main__':
    # python uzun_vade.py ../docs/data  ->  docs/data/uzun/<T>.json (aylık kapanış + formasyonlar) ve uzun/_liste.json (güncel olanlar)
    import os, sys, json
    OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else '../docs/data', 'uzun'); os.makedirs(OUT, exist_ok=True)
    D = pd.read_pickle('wl_daily.pkl'); T = sorted(D)
    W = indir(T); L = []; k = 0
    for t, d in W.items():
        try:
            r = analiz(d)
            if not r: continue
            json.dump(r, open(os.path.join(OUT, t + '.json'), 'w'), ensure_ascii=False, separators=(',', ':')); k += 1
            for p in r['formasyon']:
                if p['guncel']: L.append(dict(t=t, **{a: p[a] for a in ('tip', 'durum', 'yil', 'bas', 'kirilim', 'kenar', 'hedef', 'gecersiz', 'msg')}, fiyat=r['seri'][-1][1]))
        except Exception as e: print('  uzun vade hatası', t, type(e).__name__)
    L.sort(key=lambda x: (x['durum'] != 'oluşuyor', -x['yil']))
    json.dump(dict(liste=L, n=k), open(os.path.join(OUT, '_liste.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print('uzun vade:', k, 'sembol,', len(L), 'güncel formasyon')
