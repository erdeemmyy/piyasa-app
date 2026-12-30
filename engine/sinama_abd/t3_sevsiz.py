"""Sınama 55 ek koşu (30 Ara, ChatGPT denetimi #33 sorusu): U0 'T3 %3 teyit (3 gün) · 2a', seviyesi ölçülemeyen (sev_yok) asıl satırlar
dışarıda bırakılarak yeniden. formasyon_program.py L179'da bu satırlar teyit aranmadan T3'e geçiyordu.

Aynı koşuda iki aday: asıl T3 (kayıtlı sonucu yeniden üretir, denetim için) ve 'T3 · seviyesiz hariç'. Ayrıca asıl T3'te sev_yok
satırlarından kaçının gerçekten işleme döndüğü sayılır (anahtar: hisse, sinyal günü, kaynak).
Kullanım: t3_sevsiz_f0/f1/f2.py   Çıktı: sonuc_t3_sevsiz_U0_f<faz>.json (+ _sayim). Karar kuralı değişmez; bilgi koşusu."""
import os, sys, json
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import formasyon_program as FP
SK, EA, YD, PM = FP.SK, FP.EA, FP.YD, FP.YD.PM

ASIL = 'T3 %3 teyit (3 gün) · 2a'
YENI = 'T3 %3 teyit (3 gün) seviyesiz hariç · 2a'
FP.ADAY[YENI] = ('2a', 'suzgec_tut', 'f_T3s'); FP.KTUR[YENI] = 'T3'
FP.SECIM.update({ASIL, YENI})

_hazirla = FP.hazirla
def hazirla(u, faz, *a):
    g, ev = _hazirla(u, faz, *a)
    Ht = g['H_tum']; sy = Ht.sev.isna() & ~Ht.kopya.astype(bool)
    Ht['f_T3s'] = Ht['f_T3'].astype(bool) & ~sy
    g['H'] = Ht[~Ht.kopya.astype(bool)].reset_index(drop=True)
    g['sevsiz_anahtar'] = set(zip(Ht.t[sy], Ht.gun[sy], Ht.kaynak[sy]))
    ev['t3_sevsiz'] = dict(sev_yok_asil=int(sy.sum()), f_T3_asil=int((Ht.f_T3.astype(bool) & ~Ht.kopya.astype(bool)).sum()),
                           f_T3s_asil=int((Ht.f_T3s & ~Ht.kopya.astype(bool)).sum()))
    print(u, 'faz', faz, 't3_sevsiz', json.dumps(ev['t3_sevsiz']), flush=True)
    return g, ev

SON = {}
def calis(g, L_, S, ok, rf):
    T_ = S.merge(g['OK'][g['OK'].sec == ok].drop(columns=['sec']), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
    try:
        cv, df_, atl = PM.portfoy(T_, rf, g['kapan'], SK.G['maliyet'], True, YD.G0['irx'], YD.G0['gunler'])
    except Exception as ex:
        return dict(hata=f'{type(ex).__name__}: {ex}')
    if SON.get('kayit'): SON['anahtar'] = [(p['t'], pd.Timestamp(p['gun']), p['kaynak'], str(pd.Timestamp(p['giris_t']).date())) for p in df_]
    return dict(cv=cv, islem=[(p['t'], pd.Timestamp(p['giris_t'])) for p in df_], atl=int(atl))

_ykos = SK._kos                      # yakin_donem.kos; SK.kos onu ana koşu, taban ve 2x maliyet için çağırır
def ykos(a):
    SON['kayit'] = bool(a[1] == ASIL and a[2] < 0 and SK.G['maliyet'] == 0.002)   # yalnız asıl T3'ün %0,2 maliyetli ana koşusu sayılır
    try: return _ykos(a)
    finally: SON['kayit'] = False
SK._kos = ykos

_kos = FP.kos
FAZ = [None]
def kos(a):
    u, ad, rep = a
    SON.clear(); r = _kos(a)
    if rep < 0 and ad == ASIL and SON.get('anahtar') is not None:
        sv = YD.U[u]['sevsiz_anahtar']; tum = SON['anahtar']
        ana = [x for x in tum if '2010-01-01' <= x[3] <= '2026-12-31']
        say = dict(islem_tum=len(tum), sev_yok_islem_tum=sum((t, gn, k) in sv for t, gn, k, _ in tum),
                   islem_2010_2026=len(ana), sev_yok_islem_2010_2026=sum((t, gn, k) in sv for t, gn, k, _ in ana),
                   ornek=sorted({f'{t} {str(gn.date())} {k}' for t, gn, k, _ in tum if (t, gn, k) in sv})[:40])
        print('SAYIM', u, 'faz', FAZ[0], json.dumps(say, ensure_ascii=False), flush=True)
        SK._yaz(say, os.path.join(HERE, f'sonuc_t3_sevsiz_sayim_{u}_f{FAZ[0]}.json'))
    return r

def yaz_json(out, yol):
    return SK._yaz(dict(out, aciklama=__doc__.split('\n')[0], u2_secim=sorted(FP.SECIM)),
                   yol.replace('sonuc_esle_aday_', 'sonuc_t3_sevsiz_'))

EA.hazirla = hazirla; YD.calis = calis; YD.kos = kos; FP.RU.yaz_json = yaz_json; EA.RU.yaz_json = yaz_json

def calistir(fz):
    FAZ[0] = fz
    assert FP.SECIM <= set(FP.ADAY), FP.SECIM - set(FP.ADAY)
    print('T3 seviyesiz hariç koşusu U0 faz', fz, sorted(FP.SECIM), flush=True)
    EA.main('U0', (fz,))


if __name__ == '__main__':
    calistir(int(sys.argv[1]) if len(sys.argv) > 1 else 0)
