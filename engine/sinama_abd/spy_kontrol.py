"""SPY 200 günlük ortalama kontrolü (15 Ara 2026): swing_kural.rejim ile aynı hesap + bağımsız ölçüler. Çıktı: sonuc_spy.json"""
import os, json, pandas as pd, yfinance as yf
HERE=os.path.dirname(os.path.abspath(__file__)); S={}
for adj in (True,False):
    d=yf.download('SPY',period='2y',interval='1d',auto_adjust=adj,progress=False)
    c=d['Close'].squeeze().dropna()
    S['auto_adjust' if adj else 'ham']=dict(son_tarih=str(c.index[-1].date()),son=round(float(c.iloc[-1]),2),sma200=round(float(c.iloc[-200:].mean()),2),
        ilk200=str(c.index[-200].date()),fark_yuzde=round(float(c.iloc[-1]/c.iloc[-200:].mean()*100-100),2),n=int(len(c)),
        son10={str(i.date()):round(float(v),2) for i,v in c.iloc[-10:].items()},sma200_rolling_son5=[round(float(x),2) for x in c.rolling(200).mean().iloc[-5:]],
        eksik_gun=int(len(pd.bdate_range(c.index[-260],c.index[-1]))-len(c.iloc[-260:])))
try:
    h=yf.Ticker('SPY').history(period='2y',auto_adjust=True); c=h['Close'].dropna()
    S['history']=dict(son=round(float(c.iloc[-1]),2),sma200=round(float(c.iloc[-200:].mean()),2),son_tarih=str(c.index[-1].date()))
except Exception as e: S['history']=str(e)
try:
    s=pd.read_csv('https://stooq.com/q/d/l/?s=spy.us&i=d'); c=s.Close.dropna()
    S['stooq']=dict(son_tarih=s.Date.iloc[-1],son=round(float(c.iloc[-1]),2),sma200=round(float(c.iloc[-200:].mean()),2))
except Exception as e: S['stooq']=str(e)
json.dump(S,open(os.path.join(HERE,'sonuc_spy.json'),'w'),ensure_ascii=False,indent=1); print(json.dumps(S,ensure_ascii=False,indent=1))
