"""Kripto kurallarının güncel veriyle izlenmesi (haftalık, GitHub Actions "Kripto izleme").

Her çalışmada: veri yenilenir (veri.py), motorun kurulumları geçmişte yeniden üretilir (kurulum_test.py), son 12 ve 6 ay ölçülür:
  - Rejim kapısından geçen kurulumlar (BTC > SMA50): işlem başı getiri, rastgele girişle fark, kapıdan geçmeyenlerle fark.
  - BTC+ETH 50 gün trend kuralı: getiri ve en büyük düşüş, BTC+ETH al-tut ile kıyas.
Kötüleşme ölçütü (biri yeterli):
  K1 son 12 ayda kapıdan geçen kurulum ≥ 30 ve ortalaması hem negatif hem rastgelenin altında
  K2 son 12 ayda kapı ters çalışıyor: kapıdan geçenler, kapıda kalanlardan 2 puandan fazla kötü (her iki grupta ≥ 15 işlem)
  K3 son 12 ayda trend kuralı al-tuttan hem getiride 10 puandan fazla geride hem düşüşü daha derin
Sonuç: sonuclar/izle.json, sonuclar/izle.md, sonuclar/izle_gecmis.csv. Kötüleşmede çıkış kodu 1 (iş akışı kırmızı olur, GitHub e-posta gönderir)."""
import os, sys, json, subprocess, datetime as dt
import numpy as np, pandas as pd
K = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(K, 'sonuclar')


def kurulum(T, bas):
    X = T[T.t >= bas]; g = X[X.btc50]; k = X[~X.btc50]
    f = lambda Y: dict(n=int(len(Y)), getiri=round(100 * Y.ret.mean(), 2) if len(Y) else None, rastgele=round(100 * Y.rast.mean(), 2) if len(Y) else None,
                       kazanan=round(100 * (Y.ret > 0).mean(), 1) if len(Y) else None)
    return dict(kapidan_gecen=f(g), kapida_kalan=f(k), hepsi=f(X))


def trend(D, bas):
    o = {}
    for ad, W in (('trend', True), ('al_tut', False)):
        rs = []
        for c in ('BTC', 'ETH'):
            cl = D[c].Close; r = cl.pct_change().fillna(0)
            pos = (cl > cl.rolling(50).mean()).astype(float) if W else pd.Series(1.0, index=cl.index)
            rs.append(pos.shift(1).fillna(0) * r - pos.diff().abs().fillna(0) * 0.0015)
        p = (0.5 * rs[0]).add(0.5 * rs[1], fill_value=0); p = p[p.index >= bas]; eq = (1 + p).cumprod()
        o[ad] = dict(getiri=round(100 * (eq.iloc[-1] - 1), 1), dusus=round(100 * (eq / eq.cummax() - 1).min(), 1))
    return o


if __name__ == '__main__':
    if '--veri-yok' not in sys.argv:
        subprocess.run([sys.executable, os.path.join(K, 'veri.py')], check=True)
        subprocess.run([sys.executable, os.path.join(K, 'kurulum_test.py')], check=True)
    T = pd.read_csv(os.path.join(S, 'islemler.csv'), parse_dates=['t']); D = pd.read_pickle(os.path.join(K, 'veri', 'gunluk.pkl'))
    son = max(T.t.max(), D['BTC'].index[-1]); b12 = son - pd.Timedelta(days=365); b6 = son - pd.Timedelta(days=182)
    R = dict(tarih=str(son.date()), calisma=dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
             kurulum_12ay=kurulum(T, b12), kurulum_6ay=kurulum(T, b6), trend_12ay=trend(D, b12), trend_6ay=trend(D, b6))
    g, k = R['kurulum_12ay']['kapidan_gecen'], R['kurulum_12ay']['kapida_kalan']; tr = R['trend_12ay']
    uy = []
    if g['n'] >= 30 and g['getiri'] < 0 and g['getiri'] < g['rastgele']: uy.append(f"K1: kapıdan geçen kurulumlar son 12 ayda işlem başı %{g['getiri']} (rastgele %{g['rastgele']})")
    if g['n'] >= 15 and k['n'] >= 15 and g['getiri'] < k['getiri'] - 2: uy.append(f"K2: rejim kapısı ters çalışıyor (geçen %{g['getiri']}, kalan %{k['getiri']})")
    if tr['trend']['getiri'] < tr['al_tut']['getiri'] - 10 and tr['trend']['dusus'] < tr['al_tut']['dusus']: uy.append(f"K3: trend kuralı al-tutun gerisinde (%{tr['trend']['getiri']} / %{tr['al_tut']['getiri']}, düşüş %{tr['trend']['dusus']} / %{tr['al_tut']['dusus']})")
    R['durum'] = 'KÖTÜLEŞTİ' if uy else 'İYİ'; R['uyari'] = uy
    json.dump(R, open(os.path.join(S, 'izle.json'), 'w'), ensure_ascii=False, indent=1)
    satir = dict(tarih=R['tarih'], durum=R['durum'], kur_n=g['n'], kur_getiri=g['getiri'], kur_rast=g['rastgele'], kalan_getiri=k['getiri'],
                 trend=tr['trend']['getiri'], al_tut=tr['al_tut']['getiri'], trend_dusus=tr['trend']['dusus'], al_tut_dusus=tr['al_tut']['dusus'])
    fn = os.path.join(S, 'izle_gecmis.csv'); H = pd.read_csv(fn) if os.path.exists(fn) else pd.DataFrame()
    H = pd.concat([H[H.tarih != R['tarih']] if len(H) else H, pd.DataFrame([satir])]); H.to_csv(fn, index=False)
    md = [f"# Kripto kuralları izleme · {R['tarih']}", '', f"**Durum: {R['durum']}**", ''] + [f'- {u}' for u in uy] + ['',
          '| Son 12 ay | İşlem | İşlem başı % | Rastgele % | Kazanan % |', '|---|---|---|---|---|']
    for ad, x in (('Kapıdan geçen kurulumlar (BTC > SMA50)', g), ('Kapıda kalanlar (BTC < SMA50)', k)):
        md.append(f"| {ad} | {x['n']} | {x['getiri']} | {x['rastgele']} | {x['kazanan']} |")
    md += ['', '| Son 12 ay | Getiri % | En büyük düşüş % |', '|---|---|---|', f"| BTC+ETH 50 gün trend | {tr['trend']['getiri']} | {tr['trend']['dusus']} |",
           f"| BTC+ETH al-tut | {tr['al_tut']['getiri']} | {tr['al_tut']['dusus']} |", '', 'Ölçütler ve ayrıntı: izle.py başlığı, RAPOR.md.']
    open(os.path.join(S, 'izle.md'), 'w').write('\n'.join(md) + '\n')
    print('\n'.join(md))
    if uy and os.environ.get('IZLE_HATA', '1') == '1': sys.exit(1)
