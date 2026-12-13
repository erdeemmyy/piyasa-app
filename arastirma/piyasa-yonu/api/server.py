"""HTTP servisi (FastAPI).  Calistirma:  uvicorn api.server:app --host 0.0.0.0 --port 8000
Ortam degiskenleri:
  PF_DATA_DIR         veri onbellek klasoru (varsayilan: ./data)
  PF_AUTO_REFRESH_H   veri bu kadar saatten eskiyse ilk istekte arka planda yenile (varsayilan 12; 0 = kapali)
  PF_API_KEY          verilirse /guncelle icin 'X-API-Key' basligi zorunlu olur
"""
import os, threading, datetime as dt
from fastapi import FastAPI, HTTPException, Header, Query
from fastapi.middleware.cors import CORSMiddleware
from phantom_direction.engine import Engine

DATA_DIR = os.environ.get("PF_DATA_DIR", "data")
AUTO_H = float(os.environ.get("PF_AUTO_REFRESH_H", "12"))
API_KEY = os.environ.get("PF_API_KEY")
app = FastAPI(title="Phantom Finance - piyasa durumu servisi", version="4.0",
              description="S&P 500, sektor ETF'leri ve istenen ABD sembolleri icin NORMAL / AYI / FIRSAT durumu. Yatirim tavsiyesi degildir.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST"], allow_headers=["*"])
eng = Engine(DATA_DIR)
_state = {"refreshing": False, "last_refresh": None, "last_error": None}


def _refresh():
    if _state["refreshing"]:
        return
    _state["refreshing"] = True
    try:
        eng.refresh(); _state["last_refresh"] = dt.datetime.utcnow().isoformat(timespec="seconds") + "Z"; _state["last_error"] = None
    except Exception as e:                       # eski veriyle calismaya devam et
        _state["last_error"] = f"{type(e).__name__}: {e}"
    finally:
        _state["refreshing"] = False


def _ensure():
    if not eng.loaded:
        try:
            eng.load()
        except FileNotFoundError:
            _refresh()
            if not eng.loaded:
                raise HTTPException(503, "Veri henuz indirilemedi: " + str(_state["last_error"]))
    if AUTO_H > 0 and not _state["refreshing"]:
        ref = _state["last_refresh"]
        age_h = (dt.datetime.utcnow() - (dt.datetime.fromisoformat(ref[:-1]) if ref else eng.loaded_at - dt.timedelta(hours=AUTO_H + 1))).total_seconds() / 3600
        if age_h > AUTO_H:
            threading.Thread(target=_refresh, daemon=True).start()


@app.get("/saglik", summary="Servis ve veri durumu")
def saglik():
    return {"calisiyor": True, "veri_yuklu": eng.loaded, "veri_tarihi": eng.data_date if eng.loaded else None, **_state}


@app.get("/durum", summary="S&P 500 + 11 sektor icin guncel durum ve tahmin")
def durum():
    _ensure(); return eng.predict_all()


@app.get("/durum/{sembol}", summary="Tek sembol (SPY, XLK, ... veya herhangi bir ABD sembolu)")
def durum_tek(sembol: str):
    _ensure()
    try:
        return eng.predict(sembol)
    except KeyError as e:
        raise HTTPException(404, str(e.args[0]))
    except Exception as e:
        raise HTTPException(502, f"Sembol verisi alinamadi: {type(e).__name__}")


@app.get("/gecmis/{sembol}", summary="Grafik icin gunluk durum ve bayrak gecmisi")
def gecmis(sembol: str, gun: int = Query(250, ge=1, le=10000)):
    _ensure()
    try:
        return eng.history(sembol, gun)
    except KeyError as e:
        raise HTTPException(404, str(e.args[0]))


@app.post("/guncelle", summary="Veriyi simdi yenile (arka planda)")
def guncelle(x_api_key: str | None = Header(default=None)):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(401, "Gecersiz API anahtari")
    if _state["refreshing"]:
        return {"baslatildi": False, "mesaj": "Guncelleme zaten suruyor"}
    threading.Thread(target=_refresh, daemon=True).start()
    return {"baslatildi": True}
