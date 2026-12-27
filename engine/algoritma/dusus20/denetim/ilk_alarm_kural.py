"""İlk alarmda 20 seans risk azaltımı: ön kayıttaki (ONKAYIT_ilk_alarm.md) saf tanımlar. Veri okumaz.
kural_agirlik: günlük karar ağırlıkları. kapsama: blokların olay ilk ihlallerini kapsaması. gecer: kesişimli geçme ölçütü."""
import numpy as np

SURE = 20


def kural_agirlik(bayrak, sure=SURE):
    """bayrak[i]: i. gün kapanışındaki bayrak. Dönüş: w[i] (i. gün kararı), blok başlangıçları listesi."""
    b = np.asarray(bayrak, bool); n = len(b); w = np.ones(n); bas = []; i = 0
    while i < n:
        if b[i]:
            w[i:i + sure] = 0.5; bas.append(i); i += sure
        else:
            i += 1
    return w, bas


def takvim_agirlik(bayrak, sure=SURE):
    b = np.asarray(bayrak, bool); n = len(b); w = np.ones(n); bas = []
    for i in range(0, n, sure):
        if b[i]:
            w[i:i + sure] = 0.5; bas.append(i)
    return w, bas


def kapsama(bas, ihlal, son, sure=SURE):
    """bas: blok karar günleri (t); ihlal: {olay: ilk ihlal günü}; son: son geçerli gün sırası.
    Blok t+2…min(t+(sure+1), son) günlerini kapsar. Dönüş: kapsanan olaylar kümesi, tam blok, ihlalsiz tam blok, eksik blok listeleri."""
    kap, tam, bos, eksik = set(), [], [], []
    for t in bas:
        a, z = t + 2, t + sure + 1
        icinde = {e for e, g in ihlal.items() if a <= g <= min(z, son)}   # eksik blokta son günden sonrası sayılmaz
        kap |= icinde
        if z > son:
            eksik.append(t)
        else:
            tam.append(t)
            if not icinde:
                bos.append(t)
    return kap, tam, bos, eksik


def gecer(son_kural, dd_kural, kiyaslar, esik=15):
    """kiyaslar: [(son, dd), ...] her biri 20 başlangıçlık dizi. Kesişim: hepsini aynı başlangıçta hem sonda hem düşüşte geçmek."""
    ok = np.ones(len(son_kural), bool)
    for s, d in kiyaslar:
        ok &= (np.asarray(son_kural) - np.asarray(s) > 0.005) & (np.asarray(dd_kural) - np.asarray(d) > 1e-6)
    return int(ok.sum()), bool(ok.sum() >= esik)
