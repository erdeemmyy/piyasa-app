"""Tahmin motoru: uygulamanin cagiracagi tek giris noktasi.

    from phantom_direction.engine import Engine
    eng = Engine("data")            # veri klasoru (onbellek)
    eng.refresh()                   # ucretsiz kaynaklardan gunceli indir (gunde 1 kez yeter)
    eng.predict("SPY")              # -> dict (JSON'a cevrilebilir)
    eng.predict_all()               # S&P 500 + 11 sektor
    eng.history("XLK", days=250)    # grafik icin gunluk durum gecmisi

Kurallar surum 4'tur (regime4.py) ve motor icinde degistirilmez. "tahmin" blogu, o gunku kosulun gecmiste
(1990-2026) kac kez goruldugunu ve sonrasinda ne oldugunu verir; olasilik = gecmis siklik, garanti degildir.
"""
from __future__ import annotations
import json, pathlib, threading, datetime as dt
import numpy as np
import pandas as pd
from . import data, regime4 as R4, context as C

KW = dict(gate=True, quality_exit=True, early_exit=False, min_puan=3)
FLAG_WINDOW = 20          # bir bayrak kac islem gunu "taze" sayilir
ETIKET = {"ayi": "AYI: riskten kacin", "normal": "NORMAL", "firsat_guclu": "FIRSAT (guclu, puan 2-3)", "firsat_zayif": "FIRSAT (zayif, puan 0-1)",
          "erken_firsat_guclu": "ERKEN FIRSAT (puan 1-3)", "erken_firsat_zayif": "ERKEN FIRSAT (zayif, puan 0)"}
UYARI = "Bu cikti gecmis veriye dayali istatistiksel bir degerlendirmedir; yatirim tavsiyesi degildir."


def _f(x, n=4):
    return None if x is None or (isinstance(x, float) and (np.isnan(x) or np.isinf(x))) else round(float(x), n)


def _d(x):
    return None if x is None or pd.isna(x) else str(pd.Timestamp(x).date())


class Engine:
    def __init__(self, data_dir="data"):
        self.data_dir = pathlib.Path(data_dir)
        self._lock = threading.Lock()
        self._cache: dict[str, pd.DataFrame] = {}
        self._extra: dict[str, pd.Series] = {}
        self.stats = json.loads((pathlib.Path(__file__).parent / "istatistik.json").read_text(encoding="utf-8"))["gruplar"]
        self.loaded = False

    # ---- veri ---------------------------------------------------------------------------------
    def refresh(self):
        """Tum kaynaklari yeniden indirir (30-60 sn). Hata olursa eski onbellek korunur."""
        data.refresh(str(self.data_dir))
        self.load()

    def load(self):
        with self._lock:
            d = data.load(str(self.data_dir))
            self.y, self.fred, self.op = d["yahoo"], d["fred"], d["options"]
            self.ctx = C.context(self.y, self.fred, d["news_sffed"]); self.puan = C.firsat_puani(self.ctx)
            self._cache.clear(); self._extra.clear(); self.loaded = True
            self.loaded_at = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)

    @property
    def data_date(self):
        return _d(self.y[data.MARKET].dropna().index[-1])

    def _price(self, sym: str) -> pd.Series:
        if sym in self.y.columns:
            return self.y[sym].dropna()
        if sym not in self._extra:
            import yfinance as yf
            df = yf.download(sym, start="1999-01-01", progress=False, auto_adjust=True, threads=False)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            s = df["Close"].dropna() if len(df) else pd.Series(dtype=float)
            if len(s) < 300:
                raise KeyError(f"'{sym}' icin yeterli fiyat gecmisi yok (en az 300 islem gunu gerekir)")
            s.index = pd.to_datetime(s.index).tz_localize(None)
            self._extra[sym] = s[s.index <= self.y.index[-1]]
        return self._extra[sym]

    def _run(self, sym: str) -> pd.DataFrame:
        if not self.loaded:
            self.load()
        if sym not in self._cache:
            p = self._price(sym)
            self._cache[sym] = R4.run(p, self.op["^VIX"].reindex(p.index, method="ffill"), self.fred.BAA10Y, self.fred.T10Y3M, self.ctx, self.puan,
                                      self.op["^VVIX"], self.op["^VIX9D"], **KW)
        return self._cache[sym]

    # ---- cikti --------------------------------------------------------------------------------
    def _signal(self, o: pd.DataFrame) -> tuple[str, dict]:
        """Bugunku 'aktif kosul' kodu + son bayraklar."""
        n = len(o); flags = {}
        for col, key in (("erken_firsat_bayrak", "erken_firsat"), ("firsat_bayrak", "teyitli_firsat"), ("sok_bayrak", "sok")):
            ix = np.flatnonzero(o[col].values)
            if len(ix):
                i = ix[-1]; pu = o.puan.iloc[i]
                flags[key] = {"son_tarih": _d(o.index[i]), "islem_gunu_once": int(n - 1 - i), "taze": bool(n - 1 - i <= FLAG_WINDOW),
                              "kalite_puani": None if np.isnan(pu) else int(pu), "o_gunku_fiyat": _f(o.fiyat.iloc[i], 2)}
            else:
                flags[key] = None
        durum = o.durum.iloc[-1]; code = "ayi" if durum == "AYI" else "normal"
        cand = []
        t, e = flags["teyitli_firsat"], flags["erken_firsat"]
        if t and t["taze"]:
            cand.append((t["islem_gunu_once"], "firsat_guclu" if (t["kalite_puani"] or 0) >= 2 else "firsat_zayif"))
        if e and e["taze"]:
            cand.append((e["islem_gunu_once"], "erken_firsat_guclu" if (e["kalite_puani"] or 0) >= 1 else "erken_firsat_zayif"))
        if cand:
            c = min(cand)[1]
            if not (durum == "AYI" and c.endswith("zayif")):      # AYI icinde zayif bayrak durumu degistirmez
                code = c
        return code, flags

    def predict(self, symbol: str) -> dict:
        sym = symbol.upper().strip()
        o = self._run(sym); p = o.fiyat; l = o.iloc[-1]
        code, flags = self._signal(o)
        known = sym == data.MARKET or sym in data.SECTORS
        grp = "endeks" if sym == data.MARKET else "sektor"
        st = self.stats[grp].get(code) or self.stats["sektor"].get(code) or self.stats["diger_endeks"].get(code, {})
        base = self.stats[grp]["tum_gunler"]
        m = self.ctx.reindex(p.index, method="ffill").iloc[-1]
        opx = self.op.reindex(p.index, method="ffill").iloc[-1]
        ma200 = p.rolling(200).mean().iloc[-1]; ma50 = p.rolling(50).mean().iloc[-1]
        start = o.index[o.durum != o.durum.shift(1)][-1]
        why_rows = o.neden[o.neden != ""]
        def ret(h):
            return _f(p.iloc[-1] / p.iloc[-1 - h] - 1) if len(p) > h else None
        def dd(h):
            w = p.iloc[-h:] if len(p) > h else p
            return _f(p.iloc[-1] / w.max() - 1)
        kos = [{"ad": "enflasyon_yillik_yuzde", "deger": _f(m.enflasyon_yillik, 2), "esik": "<= 3.0", "saglandi": bool(m.enflasyon_yillik <= C.Q["enflasyon_max"])},
               {"ad": "vix_120g_zirve", "deger": _f(m.vix_zirve_120g, 1), "esik": ">= 40", "saglandi": bool(m.vix_zirve_120g >= C.Q["vix_zirve_min"])},
               {"ad": "kredi_farki_zirveden_degisim", "deger": _f(m.kredi_zirveden_daralma, 2), "esik": "<= -0.15", "saglandi": bool(m.kredi_zirveden_daralma <= C.Q["kredi_daralma"])}]
        return {
            "sembol": sym, "ad": "S&P 500" if sym == data.MARKET else data.SECTORS.get(sym, sym), "veri_tarihi": _d(o.index[-1]), "fiyat": _f(l.fiyat, 2),
            "durum": l.durum, "durum_baslangici": _d(start), "durum_nedeni": why_rows.iloc[-1] if len(why_rows) else "",
            "sinyal": {"kod": code, "etiket": ETIKET[code]},
            "bayraklar": flags,
            "firsat_kalite_puani": {"puan": None if np.isnan(l.puan) else int(l.puan), "en_fazla": 3, "kosullar": kos},
            "makro": {"makro_kapi_acik": bool(l.makro_kapi), "tbill_3ay_1yillik_degisim": _f(m.tbill_degisim_250g, 2), "enflasyon_yillik_yuzde": _f(m.enflasyon_yillik, 2),
                      "kredi_farki_baa_10y": _f(m.kredi_farki, 2), "getiri_egrisi_10y_3ay": _f(m.egri_10y3a, 2), "haber_bozucu": _f(m.haber_bozucu, 2)},
            "opsiyon": {"vix": _f(opx.get("^VIX"), 2), "vix3m": _f(opx.get("^VIX3M"), 2), "vix9d": _f(opx.get("^VIX9D"), 2), "vvix": _f(opx.get("^VVIX"), 1), "skew": _f(opx.get("^SKEW"), 1)},
            "teknik": {"ma200_farki": _f(l.fiyat / ma200 - 1), "ma50_farki": _f(l.fiyat / ma50 - 1), "getiri_6ay": ret(126), "getiri_1yil": ret(252), "getiri_5yil": ret(1260),
                       "zirveden_1yil": dd(252), "zirveden_5yil": dd(1260)},
            "tahmin": {"dayanak_kosul": code, "istatistik_grubu": grp, "ufuklar": st, "karsilastirma_tum_gunler": base,
                       "not": "Olasiliklar, bu kosulun 1990-2026 arasinda goruldugu gunlerden sonraki gerceklesmelerin sikligidir."},
            "hisse_firsat": None if known else self._hisse_firsat(p),
            "dip_tepe": self._dip_tepe(sym),
            "dogrulanmis_varlik": known,
            "uyari": UYARI if known else UYARI + " Kurallar yalnizca endeks ve sektor ETF'lerinde sinandi; tekil hisselerde dogrulanmadi.",
        }

    def _dip_tepe(self, sym: str):
        """Ogrenen dip/tepe modeli (dip_tepe/tahmin.py). Model dosyalari yoksa None. SPY ve sektor ETF'leri icin piyasa modeli, hisseler icin hisse modeli."""
        try:
            if not hasattr(self, "_dt"):
                import sys as _s; _s.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "dip_tepe")); from tahmin import DipTepe; self._dt = DipTepe()
            r = self._dt.piyasa() if sym == data.MARKET else self._dt.hisse(sym)
            try:
                if not hasattr(self, "_on"):
                    from onceden_tahmin import Onceden; self._on = Onceden()
                r["onceden"] = self._on.onceden_piyasa() if sym == data.MARKET else self._on.onceden_hisse(sym)
                r["onceden"]["not"] = ("20/60 islem gunu icinde tepe/dip donumu olusma skoru. Ornek-disi: piyasada 'dip20' sinyalinin %38'i dogru (baz %7), 'tepe20' %19 (baz %7); "
                                       "hissede 'dip20' %41, 'tepe20' %28 (baz %7). Tepe sinyali yon degil, buyuk hareket riski gosterir.")
            except Exception as e:
                r["onceden"] = {"hata": str(e)[:200]}
            r["not"] = ("Skor kalibre olasilik degildir; sinyal = skor esigin ustunde. 1999-2026 ornek-disi: piyasa dip sinyalinde gunlerin %34'u gercek dip bolgesindeydi (22 dipten 16'si yakalandi), "
                        "hisse dip sinyalinde %30 (diplerin %54'u). Tepe sinyali satis sinyali olarak dogrulanmadi.")
            return r
        except Exception as e:
            return {"hata": str(e)[:200]}

    def _hisse_firsat(self, p: pd.Series) -> dict:
        """Hisse FIRSAT kurali A (2001-2018'de secildi, 2019-2026 gorulmemis veride sinandi):
        korku sonrasi piyasa VE hisse 52 hafta zirvesinden en az %20 asagida."""
        spy = self._run(data.MARKET); sp = spy.fiyat; m = self.ctx.reindex(sp.index, method="ffill").iloc[-1]
        ayi = spy.durum.iloc[-1] == "AYI"; alt200 = bool(sp.iloc[-1] < sp.rolling(200).mean().iloc[-1])
        k1 = (not ayi) and alt200; k2 = bool(m.vix_zirve_120g >= 40 and m.enflasyon_yillik <= 3)
        dd = float(p.iloc[-1] / p.iloc[-252:].max() - 1)
        uy = bool(m.enflasyon_yillik > 3)
        return {"aktif": bool((k1 or k2) and dd < -0.20),
                "kosullar": {"piyasa_ayi_degil_ve_200g_alti": k1, "vix_zirve>=40_ve_enflasyon<=3": k2, "hisse_52h_zirveden": _f(dd), "esik": "< -0.20"},
                "enflasyon_uyarisi": uy,
                "isabet_6ay_arti_orani": {"ilk_evren_2019_2026_gorulmemis": 0.81, "yeni_hisseler_2001_2018": 0.79, "yeni_hisseler_2019_2026": 0.79, "yeni_hisseler_1994_2000": 0.65,
                                          "tum_gunler_baz": 0.65, "enflasyon>3_iken_2019_2026": 0.37, "enflasyon>3_iken_2001_2018": 0.86},
                "not": "Kural 1994-2000'de baz oranini gecemedi. Enflasyon %3 ustundeyken 2022'de isabet %23-37'ye dustu, 2001-2018'de dusmedi; uyari bayragi kesin filtre degildir. Sagkalim yanliligi var."}

    def predict_all(self) -> dict:
        items = [self.predict(s) for s in [data.MARKET, *data.SECTORS]]
        return {"veri_tarihi": self.data_date, "algoritma_surumu": "4", "varliklar": items, "uyari": UYARI}

    def history(self, symbol: str, days: int = 250) -> dict:
        sym = symbol.upper().strip(); o = self._run(sym).tail(int(days))
        rows = [{"tarih": _d(i), "fiyat": _f(r.fiyat, 2), "durum": r.durum, "erken_firsat": bool(r.erken_firsat_bayrak), "teyitli_firsat": bool(r.firsat_bayrak),
                 "sok": bool(r.sok_bayrak), "puan": None if np.isnan(r.puan) else int(r.puan)} for i, r in o.iterrows()]
        return {"sembol": sym, "gun_sayisi": len(rows), "gunler": rows}
