"""Motor-ABD sınaması 39, 2. aşama: kaçan fırsatlar, nedenleri, göstergeler ve düzeltme adaylarının bedeli (issue #22; girdi kacan_havuz.py → kacan_ara.pkl).
1) Taban: canlı havuz = havuz[canli & faz0] (canli_havuz.csv.gz ile aynı tanım; sayı karşılaştırması çıktıda). Portföy (portfoy_mtm, açılış girişi, bono, %0,2):
   2h = her taramada hacim sırasıyla ilk 3, 10 g × 1; 2a = 3 günde bir 1., 60 g × 1,5, %2 risk (SPY<200 & >50 g %1). İşleme girilenler defterden.
2) Her olay (2h / 2a) için durum: erken (erken pencerede işleme girildi) / geç-yarıdan-önce / geç-yarıdan-sonra (issue: "Geç AL") / hiç.
   Erken pencerede işleme girilmediyse neden (sırayla ilk tutan): veri (s < 300 mum) · evren süzgeci (pencerede hiç evren günü yok ya da kurulumların hepsi evren dışı) ·
   piyasa süzgeci (canlı kurulum vardı, SPY<200 ve <50 g) · tarama fazı (canlı kurulum yalnız sınamanın taramadığı günlerde; canlı her gün tarar) ·
   sıralama (canlı AL vardı, ilk 3'e / 2 aylık 1.'ye girmedi) · risk/nakit (seçildi, nakit yetmedi) · hacim (kırılım vardı, hacim < 1,3×) ·
   haftalık trend aşağı (TE.setup üst zaman dilimi kapısı) · beklenti/hedef süzgeci (R/R < 2, H2 < H1, beklenti zayıf/orta, H2 < %10) ·
   kırılım yok: boşluk (ertesi açılış ≥ 2 ATR yukarı) / dipten-V (200 g altı ya da 20 g zirvesinin > 2 ATR altı) / diğer.
   Erken yakalananlarda "erken çıkış": işlemin getirisi hareketin üçte birinden az.
3) Göstergeler: taban oranı (evren günlerinin %10 örneği) ile; özellik 1993-2009'da seçilir (P(olay|özellik)/P(olay) ≥ 1,25 ve payı %5-%60), 2010-2026'da sınanır.
   Ayrıca kaçan olay başlangıçları ile bizim AL'larımızın gösterge payları yan yana.
4) Birleştirme ve düzeltme adayları canlı kurallarla birlikte portföyde: kapı açma (hacim şartsız, hacim ≥ 1,0×, beklenti süzgeçsiz, H2 %10 şartsız, haftalık trend şartsız,
   R/R ≥ 1,5, piyasa süzgecinde yarım riskle AL, 2 haftada ilk 5), tutan göstergelerle öne alma / yalnız; her biri için kaçanlardan kaç olay yakalandı, kaç yeni işlem, kaçı zararda.
   Plasebo: öne almada ay eşleşmeli rastgele bayrak; kapı açmada aynı ay ve sayıda rastgele "gevşetme" (canlı olmayan evren kurulumlarından), 3'er tekrar.
   On yıllar, iki yarı, 2020 hariç yıllık getiri, NW t.
DİKKAT: olaylar geriye bakılarak seçildi (kazananı sonradan bilmek). Düzeltmeler yalnız kazananlarda değil, tüm işlemlerde portföyle ölçülür; özellik bir dönemde seçilip öbüründe sınanır.
SÜRÜM 3 (#22 yorum 7911810397): A dönemi taban etiket bitişi hissenin kendi takviminden (kacan_havuz son10/son60), değişen kayıt sayısı çıktıda;
   "200g altı/zirveden uzak" koşulu bağımsız bayrak olarak tüm olay/kaçan/erken paylarıyla ayrıca (artık etiket payından ayrı).
SÜRÜM 2 (ChatGPT denetimi, issue #22 yorum 7906299285): (1) dönem bölmesi sonucun bittiği güne göre (A: sonuç ≤ 2009-12-31, B: başlangıç ≥ 2010; sınırı aşanlar
   ikisinde de yok); gösterge adayı yalnız A'da seçilir, B'de süzülmez, B örneklem dışı raporlanır. (2) oz_olay olay türüyle (t, gün, olay) eşlenir ve tekilleştirilir.
   (3) erken çıkış getirisi defterden (kısmi satış ve maliyet dahil kar/tutar). (4) plaseboda eksik kalan bayrak sayısı raporlanır; taban havuz canli_havuz.csv.gz ile
   anahtar düzeyinde karşılaştırılır (fazla/eksik kurulum, yıl ve kaynak). (5) "kırılım yok: 200g altı/zirveden uzak" = başlangıçta kapanış < SMA200 ya da 20 g zirvesinin
   > 2 ATR altı (V dönüşünü kanıtlamaz). Olay eşiği: getiri ≥ %15/%30 VE SPY'dan ≥ 10/20 puan fazla (düşüş sınırı yok). Kaçanlarda günlük canlı AL (canlı her gün tarar)
   ile 3 günlük sınama taramasındaki AL ve işlem ayrı sayılır.
YENİDEN ÜRETİM: girdi kacan_ara.pkl depoda yok (büyük); kacan_havuz.py aynı koşuda sabit fiyat kopyasından (Actions önbelleği fiyat-kopya-20261219, gunluk_1989.pkl) üretir.
   calistir.txt: kacan_havuz.py sonra kacan_sinama.py.
Çıktı: sonuc_kacan.json (katı JSON), kacan_olay.csv.gz (olay başına durum ve neden), kacan_ornek.csv (son 2 yıl en büyük 40 kaçan)."""
import os, sys, time, concurrent.futures as cf, warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.dirname(HERE); sys.path.insert(0, ENG); sys.path.insert(0, HERE)
import portfoy_mtm as PM
import rsi_uyum_sinama as RU
import rsi_kirilim_sinama as RK
import kacan_havuz as KH
import trade_engine as TEI
from tarihsel_sinama import veri
CKS = {'10_1.0_1_1': (10, 1.0, True, True), '60_1.5_0_1': (60, 1.5, False, True)}
OZ = {'rsi>60': ('rsi', '>', 60), 'rsi<40': ('rsi', '<', 40), 'MACD hist>0': ('hist', '>', 0), 'MACD hist yükseliyor': ('hist_yuk', '>', 0.5),
      'hacim>1,3x': ('hkat', '>', 1.3), 'hacim>2x': ('hkat', '>', 2), '50g üstü': ('c_s50', '>', 0), '200g üstü': ('c_s200', '>', 0),
      '50g yükseliyor': ('s50_egim', '>', 0), '200g yükseliyor': ('s200_egim', '>', 0), 'ATR daralmış (<0,8)': ('atr_dar', '<', 0.8),
      'Bollinger dar (%20 alt)': ('bb_yuzde', '<', 0.2), 'ADX>25': ('adx', '>', 25), 'ADX<20': ('adx', '<', 20), 'SPYa göre 3 ay güçlü': ('rs63', '>', 0),
      'SPYa göre 6 ay +%10': ('rs126', '>', 0.10), 'RS çizgisi 52h zirvede': ('rs_zirve', '>', 0.5), '52h zirveye %5 yakın': ('z52', '>', -0.05),
      '52h zirvenin %30+ altı': ('z52', '<', -0.30), 'son 20g +%10': ('m20', '>', 0.10), 'son 20g −%10': ('m20', '<', -0.10),
      '20g zirvesi kırıldı': ('hi20_atr', '>', 0), 'yukarı boşluk >1 ATR': ('bosluk', '>', 1), 'ATR% > 4': ('atrp', '>', 4)}


def oz_bayrak(Z, ad):
    c, op, v = OZ[ad]; x = Z[c]
    return ((x > v) if op == '>' else (x < v)) & x.notna()


def yil_disi(cv, yil=2020):
    m = PM.aylik(cv); m = m[m.index.year != yil]
    return round(float((np.prod(1 + m.values) ** (12 / len(m)) - 1) * 100), 2) if len(m) > 12 else None


if __name__ == '__main__':
    SINIR, B_BAS = pd.Timestamp('2009-12-31'), pd.Timestamp('2010-01-01')
    t0 = time.time(); D = veri(); spy = D['SPY']; gunler = spy.index
    Z = pd.read_pickle(os.path.join(HERE, 'kacan_ara.pkl')); H, O, OO, OT = Z['havuz'], Z['olay'], Z['oz_olay'], Z['oz_taban']
    H = H.reset_index(drop=True); H['rid'] = H.index; H['gun'] = pd.to_datetime(H.gun)
    for c in ('canli', 'faz0', 'ev', 'hac', 'htf', 'rr', 'bek', 'h2'): H[c] = H[c].astype(bool)
    out = dict(tarih=str(pd.Timestamp.today().date()), aciklama=__doc__.split('\n')[0], havuz=int(len(H)))
    CH = pd.read_csv(os.path.join(HERE, 'canli_havuz.csv.gz'), parse_dates=['gun'])
    B = H[H.canli & H.faz0]
    out['taban_karsilastirma'] = dict(bu_betik=B.kaynak.value_counts().to_dict(), canli_havuz=CH.kaynak.value_counts().to_dict())
    kk = ['t', 'gun', 'kaynak']; M = B[kk].drop_duplicates().merge(CH[kk].drop_duplicates(), on=kk, how='outer', indicator=True)
    out['taban_fark'] = {k: dict(n=int(len(z)), kaynak=z.kaynak.value_counts().to_dict(), yil=z.gun.dt.year.value_counts().sort_index().to_dict(),
                                 hisse_ilk10=z.t.value_counts().head(10).to_dict())
                         for k, z in M.groupby('_merge', observed=True)}
    out['taban_fark']['tekrar_satir'] = dict(bu_betik=int(B.duplicated(kk).sum()), canli_havuz=int(CH.duplicated(kk).sum()))
    print('taban', out['taban_karsilastirma'], {k: v['n'] if 'n' in v else v for k, v in out['taban_fark'].items()})
    hk = pd.read_csv(os.path.join(HERE, 'hedge_veri.csv.gz'), parse_dates=['Date']).set_index('Date')['^IRX'].dropna().reindex(gunler).ffill()
    irx = hk.shift(1).to_dict(); kapan = {t: D[t].Close.to_dict() for t in H.t.unique()}
    r2h = lambda k: 0.01; r2a = lambda k: 0.02 if k['dur'] == 'normal' else 0.01

    F0 = H[H.faz0 & H.ev]                                                     # olay simülasyonu gereken satırlar (bir kez)
    with cf.ProcessPoolExecutor() as ex:
        ol = [r for L_ in ex.map(PM.olay, [(t, D[t], g.to_dict('records'), CKS) for t, g in F0.groupby('t')], chunksize=2) for r in L_]
    OL = pd.DataFrame(ol); OK = OL[OL.neden.isna()] if 'neden' in OL else OL
    print('olay simülasyonu', len(OK), 'sn', round(time.time() - t0))
    egri = {}; out['portfoy'] = {}; DEF = {}

    def kos(ad, Y, bayr=None, carp=1.0, N2=3, ek=None):
        res = {}
        for L_, key, rf in (('2h', '10_1.0_1_1', r2h), ('2a', '60_1.5_0_1', r2a)):
            S = PM.sec_hafta(Y, N=N2) if L_ == '2h' else PM.sec_ay(Y)
            T_ = S.merge(OK[OK.sec == key].drop(columns=[c for c in ('sec', 'neden') if c in OK]), on='rid'); T_['sira'] = T_.groupby('gun').cumcount()
            ff = (lambda k, rf=rf: rf(k) * (carp if k.get(bayr) else 1.0)) if bayr else rf
            try:
                cv, df_, atl = PM.portfoy(T_, ff, kapan, 0.002, True, irx, gunler)
                o = dict(secilen=int(len(S)), islem=int(len(df_)), nakitten_atlanan=int(atl), yil_2020_haric=yil_disi(cv), **(ek or {}), **PM.rap(cv, egri.get((L_, 'baz'))))
            except Exception as ex_:
                out['portfoy'][f'{L_} · {ad}'] = dict(hata=f'{type(ex_).__name__}: {ex_}'); continue
            egri[(L_, ad)] = cv; DEF[(L_, ad)] = (S, df_); out['portfoy'][f'{L_} · {ad}'] = o; res[L_] = o
            print(L_, ad, [round(float(v), 1) for v in o['tum'][:2]], 'A', [round(float(v), 1) for v in o['A_1993_2009'][:2]], 'B', [round(float(v), 1) for v in o['B_2010_2026'][:2]],
                  'oy', [round(float(v), 1) for v in o['on_yil']], 't', o.get('nw_t_fark'), flush=True)
        return res
    kos('baz', B)

    # ---- 2) olay sınıflandırma
    def islem_kume(L_, ad):
        S, df_ = DEF[(L_, ad)]
        return {(p['t'], pd.Timestamp(p['gun'])): p for p in df_}, set(zip(S.t, S.gun))
    sinif = []
    for L_ in ('2h', '2a'):
        tr, secs = islem_kume(L_, 'baz'); sonra = 3 if L_ == '2h' else 10
        Hb = H.groupby('t')
        for o in O[O.olay == L_].itertuples():
            s = pd.Timestamp(o.s); e0 = gunler[max(0, gunler.searchsorted(s) - 4)]; e1 = gunler[min(len(gunler) - 1, gunler.searchsorted(s) + sonra)]
            R = Hb.get_group(o.t) if o.t in Hb.groups else H.iloc[:0]
            W = R[(R.gun >= e0) & (R.gun <= e1)]; Gc = R[(R.gun > e1) & (R.gun <= pd.Timestamp(o.son_gun))]
            erken = [tr[(o.t, g)] for g in W.gun.unique() if (o.t, g) in tr]
            durum, alt = 'hiç', None
            if erken:
                p = erken[0]; kaz = float(p['kar']) / float(p['tutar'])        # defter getirisi: kısmi satış + maliyet dahil
                durum = 'erken'; alt = 'erken çıkış' if kaz < o.r / 3 else 'tuttu'
            else:
                gec = [(g, float(Gc[Gc.gun == g].ref.iloc[0])) for g in sorted(Gc.gun.unique()) if (o.t, g) in tr]
                if gec: durum = 'geç (yarıdan sonra)' if gec[0][1] / o.c_s - 1 >= o.r / 2 else 'geç (yarıdan önce)'
            neden = None
            if durum != 'erken':
                Wc = W[W.canli]; We = W[W.ev]
                if not o.veri: neden = 'veri'
                elif o.ev_pen == 0 or (len(W) and not len(We) and not len(W[W.kaynak == 'canlı:formasyon'])): neden = 'evren süzgeci'
                elif len(Wc):
                    W0 = Wc[Wc.faz0]
                    if len(W0) == 0: neden = 'piyasa süzgeci' if (Wc.dur == 'kapali').all() else 'tarama fazı'
                    elif (W0.dur == 'kapali').all(): neden = 'piyasa süzgeci'
                    elif any((o.t, g) in secs for g in W0.gun): neden = 'risk/nakit'
                    else: neden = 'sıralama'
                elif len(We[~We.hac]): neden = 'hacim'
                elif len(We[~We.htf]): neden = 'haftalık trend aşağı'
                elif len(We[~(We.rr & We.bek & We.h2)]): neden = 'beklenti/hedef süzgeci'
                elif o.bos_ertesi == o.bos_ertesi and o.bos_ertesi >= 2: neden = 'kırılım yok: boşluk'
                elif o.alt200 or (o.uzak20 == o.uzak20 and o.uzak20 > 2): neden = 'kırılım yok: 200g altı/zirveden uzak'
                else: neden = 'kırılım yok: diğer'
            gunluk_al = bool(len(W[W.canli])); faz0_al = bool(len(W[W.canli & W.faz0])); secildi = any((o.t, g) in secs for g in W.gun)
            kosul = bool(o.alt200 or (o.uzak20 == o.uzak20 and o.uzak20 > 2))
            sinif.append(dict(t=o.t, olay=L_, s=s, kosul=kosul, son_gun=pd.Timestamp(o.son_gun), r=o.r, r_spy=o.r_spy, durum=durum, alt=alt, neden=neden,
                              gunluk_al=gunluk_al, faz0_al=faz0_al, secildi=secildi))
    SN = pd.DataFrame(sinif); SN['oy'] = (SN.s.dt.year // 10) * 10; SN['yari'] = np.where(SN.son_gun <= SINIR, '1993-2009', np.where(SN.s >= B_BAS, '2010-2026', 'sınır'))
    SN.to_csv(os.path.join(HERE, 'kacan_olay.csv.gz'), index=False)
    out['olaylar'] = {}
    for L_, z in SN.groupby('olay'):
        o = dict(n=int(len(z)), durum=z.durum.value_counts(normalize=True).round(4).to_dict(), durum_n=z.durum.value_counts().to_dict(),
                 erken_alt=z[z.durum == 'erken'].alt.value_counts().to_dict(),
                 kosul_200alti_uzak=dict(tanim='başlangıçta kapanış < SMA200 ya da 20 g zirvesinin > 2 ATR altı; bağımsız bayrak',
                                         tum_olay=round(float(z.kosul.mean()), 4), kacan=round(float(z[z.durum != 'erken'].kosul.mean()), 4),
                                         erken=round(float(z[z.durum == 'erken'].kosul.mean()), 4),
                                         artik_etiket_payi=round(float((z[z.durum != 'erken'].neden == 'kırılım yok: 200g altı/zirveden uzak').mean()), 4)),
                 kacan_AL=dict(n=int((z.durum != 'erken').sum()), gunluk_canli_AL=int(z[z.durum != 'erken'].gunluk_al.sum()),
                               sinama_taramasinda_AL=int(z[z.durum != 'erken'].faz0_al.sum()), portfoy_secti=int(z[z.durum != 'erken'].secildi.sum())),
                 neden=z[z.durum != 'erken'].neden.value_counts(normalize=True).round(4).to_dict(), neden_n=z[z.durum != 'erken'].neden.value_counts().to_dict(),
                 yari={k: dict(n=int(len(y)), erken=round(float((y.durum == 'erken').mean()), 4), neden=y[y.durum != 'erken'].neden.value_counts(normalize=True).round(3).to_dict()) for k, y in z.groupby('yari')},
                 on_yil={str(k): dict(n=int(len(y)), erken=round(float((y.durum == 'erken').mean()), 4)) for k, y in z.groupby('oy')},
                 son2yil=dict(n=int((z.s >= gunler[-1] - pd.Timedelta(days=730)).sum()),
                              neden=z[(z.s >= gunler[-1] - pd.Timedelta(days=730)) & (z.durum != 'erken')].neden.value_counts().to_dict()))
        out['olaylar'][L_] = o; print(L_, o['durum_n'], o['neden_n'])
    ORN = SN[(SN.s >= gunler[-1] - pd.Timedelta(days=730)) & (SN.durum != 'erken')].sort_values('r', ascending=False).groupby('olay').head(20)
    ORN.assign(s=ORN.s.dt.date, r=ORN.r.round(3), r_spy=ORN.r_spy.round(3)).to_csv(os.path.join(HERE, 'kacan_ornek.csv'), index=False)

    Hf = H[H.faz0 & H.ev].copy(); parca = []
    for t, g in Hf.groupby('t'):
        Gd = KH.gostergeler(TEI.ind(D[t]), spy.Close).reindex(pd.DatetimeIndex(g.gun.unique())); Gd.index.name = 'gun'; parca.append(Gd.reset_index().assign(t=t))
    Hf = Hf.merge(pd.concat(parca), on=['t', 'gun'], how='left')
    # ---- 3) göstergeler: taban oranı, dönem içi seçim, öbür dönemde sınama
    OT['gun'] = pd.to_datetime(OT.gun); ii = gunler.searchsorted(OT.gun); out['etiket_bitis_fark'] = {}
    for L_, h in (('2h', 10), ('2a', 60)):                                     # sürüm 3: sonucun bittiği gün HİSSENİN kendi takviminden (etiket C[j+h] ile aynı)
        spy_son = pd.DatetimeIndex(gunler[np.minimum(ii + h, len(gunler) - 1)]); hs_son = pd.to_datetime(OT[f'son{h}'])
        OT[f'A_{L_}'] = hs_son <= SINIR
        out['etiket_bitis_fark'][L_] = dict(bitis_farkli=int((hs_son.to_numpy() != spy_son.to_numpy()).sum()),
                                            A_uyeligi_degisen=int(((spy_son <= SINIR) != (hs_son <= SINIR)).sum()), toplam=int(len(OT)))
    print('etiket bitiş farkı', out['etiket_bitis_fark'])
    OT['B'] = OT.gun >= B_BAS
    assert len(OO) == len(O); OO['olay'] = O['olay'].to_numpy()                # kacan_havuz oz_olay'ı olay listesiyle aynı sırada yazar
    OO['gun'] = pd.to_datetime(OO.gun); OO = OO.drop_duplicates(['t', 'gun', 'olay'])
    OOk = OO.merge(SN[SN.durum != 'erken'][['t', 's', 'olay']].rename(columns={'s': 'gun'}).drop_duplicates(), on=['t', 'gun', 'olay'])
    out['gosterge_eslesme'] = {L_: dict(kacan=int(((SN.olay == L_) & (SN.durum != 'erken')).sum()), eslesen=int((OOk.olay == L_).sum())) for L_ in ('2h', '2a')}
    OAL = Hf[Hf.canli].drop_duplicates(['t', 'gun'])                       # bizim AL'lar (canlı kurulum günleri)
    out['gosterge'] = {}; tut = {}
    for L_, lab, rr in (('2h', 'k2h', 'r10'), ('2a', 'k2a', 'r60')):
        res = {}
        for ad in OZ:
            o = {}
            for donem, Y in (('A_1993_2009', OT[OT[f'A_{L_}']]), ('B_2010_2026', OT[OT.B])):
                f = oz_bayrak(Y, ad); p0 = float(Y[lab].mean()); p1 = float(Y.loc[f, lab].mean()) if f.any() else np.nan
                o[donem] = dict(pay=round(float(f.mean()), 4), olay_orani=round(p1, 4), taban=round(p0, 4), lift=round(p1 / p0, 3) if p0 > 0 else None,
                                ort_getiri=round(float(Y.loc[f, rr].mean()), 4) if f.any() else None, ort_getiri_hepsi=round(float(Y[rr].mean()), 4),
                                medyan_getiri=round(float(Y.loc[f, rr].median()), 4) if f.any() else None)
            k_ = OOk[OOk.olay == L_]
            o['kacan_baslangic_pay'] = round(float(oz_bayrak(k_, ad).mean()), 4) if len(k_) else None
            o['bizim_AL_pay'] = round(float(oz_bayrak(OAL, ad).mean()), 4) if len(OAL) else None
            a, b = o['A_1993_2009'], o['B_2010_2026']
            o['A_da_secildi'] = bool(a['lift'] and a['lift'] >= 1.25 and 0.05 <= a['pay'] <= 0.60)
            o['B_de_tuttu'] = bool(o['A_da_secildi'] and b['lift'] and b['lift'] >= 1.10 and (b['ort_getiri'] or 0) > b['ort_getiri_hepsi'])   # yalnız rapor; seçimde kullanılmaz
            res[ad] = o
            if o['A_da_secildi']: tut.setdefault(L_, []).append(ad)
        out['gosterge'][L_] = res
    out['gosterge_A_secilen'] = tut; out['gosterge_B_de_tutan_rapor'] = {L_: [a for a in v if out['gosterge'][L_][a]['B_de_tuttu']] for L_, v in tut.items()}
    print('A seçilen', tut, 'B tutan (rapor)', out['gosterge_B_de_tutan_rapor'])

    # ---- 4) birleştirme ve düzeltme adayları
    base_ids = set(Hf[Hf.canli].rid)
    KAP = {'hacim şartsız': lambda z: z.ev & z.htf & z.rr & z.h2 & z.bek,
           'hacim ≥ 1,0×': lambda z: z.ev & z.htf & z.rr & z.h2 & z.bek & (z.hac | (z.hk >= 1.0)),
           'beklenti süzgeçsiz': lambda z: z.ev & z.hac & z.htf & z.rr & z.h2,
           'H2 %10 şartsız': lambda z: z.ev & z.hac & z.htf & z.rr & z.bek,
           'haftalık trend şartsız': lambda z: z.ev & z.hac & z.rr & z.h2 & z.bek,
           'R/R ≥ 1,5': lambda z: z.ev & z.hac & z.htf & z.h2 & z.bek & (z.rr | ((z.rrv >= 1.5) & (z.t2 >= z.t1))),
           'hacim+beklenti+H2 şartsız': lambda z: z.ev & z.htf & z.rr}
    olay_k = SN.copy()

    def yakalanan(L_, ad):
        tr, _ = islem_kume(L_, ad); sonra = 3 if L_ == '2h' else 10; n = 0
        for o in olay_k[(olay_k.olay == L_) & (olay_k.durum != 'erken')].itertuples():
            i = gunler.searchsorted(o.s); e0, e1 = gunler[max(0, i - 4)], gunler[min(len(gunler) - 1, i + sonra)]
            n += any(k[0] == o.t and e0 <= k[1] <= e1 for k in tr)
        return n

    def yeni_islem(L_, ad):
        _, df_ = DEF[(L_, ad)]; tb, _ = islem_kume(L_, 'baz')
        yeni = [p for p in df_ if (p['t'], pd.Timestamp(p['gun'])) not in tb]
        return dict(yeni=len(yeni), yeni_zararda=int(sum(float(p['kar']) < 0 for p in yeni)))
    out['kapi'] = {}
    for ad, fn in KAP.items():
        Y = Hf[fn(Hf)]; kos(ad, Y)
        ek = Y[~Y.rid.isin(base_ids)]
        out['kapi'][ad] = dict(ek_kurulum=int(len(ek)), **{L_: dict(kacan_yakalanan=yakalanan(L_, ad), **yeni_islem(L_, ad)) for L_ in ('2h', '2a') if (L_, ad) in DEF})
        aday = Hf[~Hf.canli & ~Hf.rid.isin(ek.rid)]; ay = ek.gun.dt.to_period('M'); ay_a = aday.gun.dt.to_period('M')
        for r in range(3):
            rng = np.random.default_rng(100 + r); sec = []; eksik = 0
            for m, k in ay.value_counts().items():
                ix = np.flatnonzero((ay_a == m).to_numpy()); eksik += k - min(k, len(ix))
                if len(ix): sec += list(aday.index[rng.choice(ix, size=min(k, len(ix)), replace=False)])
            out.setdefault('plasebo_eksik', {})[f'gevşetme {ad} {r}'] = dict(istenen=int(len(ek)), eksik=int(eksik))
            kos(f'plasebo gevşetme {ad} {r}', pd.concat([Hf[Hf.canli], Hf.loc[sec]]))
        print('kapı', ad, out['kapi'][ad], flush=True)
    Bp = Hf[Hf.canli].assign(dur=lambda z: z.dur.replace('kapali', 'acik')); kos('piyasa süzgecinde yarım riskle AL', Bp)
    out['kapi']['piyasa süzgecinde yarım riskle AL'] = {L_: dict(kacan_yakalanan=yakalanan(L_, 'piyasa süzgecinde yarım riskle AL'), **yeni_islem(L_, 'piyasa süzgecinde yarım riskle AL')) for L_ in ('2h', '2a') if (L_, 'piyasa süzgecinde yarım riskle AL') in DEF}
    kos('2 haftada ilk 5', Hf[Hf.canli], N2=5)
    out['kapi']['2 haftada ilk 5'] = {'2h': dict(kacan_yakalanan=yakalanan('2h', '2 haftada ilk 5'), **yeni_islem('2h', '2 haftada ilk 5'))}
    # tutan göstergelerle öne alma / yalnız
    Bc = Hf[Hf.canli].copy()
    for ad in sorted({a for v in tut.values() for a in v}):            # A'da (iki listeden birinde) seçilen her gösterge, iki listede de
        if True:
            f = f'oz_{ad}'; Bc[f] = oz_bayrak(Bc, ad).to_numpy()
            kos(f'{ad} öne', Bc.assign(hk=Bc.hk + np.where(Bc[f], 1e6, 0)), f)
            kos(f'yalnız {ad}', Bc[Bc[f]], f)
            for r in range(3):
                pf = f'pl_{f}_{r}'; Zp = Bc.assign(**{pf: RK.plasebo_bayrak(Bc, f, 10 * r + 1)})
                out.setdefault('plasebo_eksik', {})[f'{ad} öne {r}'] = dict(istenen=int(Bc[f].sum()), eksik=int(Bc[f].sum() - Zp[pf].sum()))
                kos(f'plasebo {ad} öne {r}', Zp.assign(hk=Zp.hk + np.where(Zp[pf], 1e6, 0)), pf)
    RU.yaz_json(out, os.path.join(HERE, 'sonuc_kacan.json'))
    print('süre sn', round(time.time() - t0))
