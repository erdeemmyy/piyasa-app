"""Piyasa degeri icin bolunme-duzeltmeli ama temettu-duzeltmesiz kapanis ve bolunme gecmisi (Yahoo).
Yahoo 'Close' (auto_adjust=False) bolunmelere gore bugunku hisse bazina duzeltilmistir."""
import os, sys, time, argparse, pandas as pd, yfinance as yf
PY_DIR = os.environ.get("PF_PIYASA_DIR", "/mnt/project-files/piyasa-yonu")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cikti", default="data/ham_kapanis.pkl"); a = ap.parse_args()
    sys.path.insert(0, os.path.join(PY_DIR, "hisse"))
    from evren import TICKERS; from evren2 import SEKTOR2
    tick = list(dict.fromkeys(list(TICKERS) + list(SEKTOR2)))
    kap, bol = {}, {}
    for i in range(0, len(tick), 40):
        ch = tick[i:i + 40]
        for _ in range(4):
            df = yf.download(ch, start="2008-01-01", progress=False, auto_adjust=False, actions=True, threads=True, group_by="ticker")
            if len(df): break
            time.sleep(10)
        for t in ch:
            try:
                kap[t] = df[t]["Close"]; bol[t] = df[t]["Stock Splits"]
            except Exception:
                pass
    out = {"kapanis": pd.DataFrame(kap), "bolunme": pd.DataFrame(bol)}
    for k in out:
        out[k].index = pd.to_datetime(out[k].index).tz_localize(None)
    pd.to_pickle(out, a.cikti); print("tamam", out["kapanis"].shape)


if __name__ == "__main__":
    main()
