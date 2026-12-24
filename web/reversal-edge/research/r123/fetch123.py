"""Round 123: funds that hold closed-end funds, from Yahoo's public chart feed.  -> <base>/r114/fof/*.csv"""
import os, sys, time, datetime as dt, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../edge26")); import yf
OUT = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r114", "fof"); os.makedirs(OUT, exist_ok=True)
for s in ("PCEF", "XMPT", "YYY", "CEFS", "FCEF", "MCEF"):
    try:
        r = yf.chart(s, "period1=946684800&period2=1798200000&interval=1d&events=div%2Csplit")["chart"]["result"][0]; q = r["indicators"]["quote"][0]; d = pd.DataFrame(dict(open=q["open"], high=q["high"], low=q["low"], close=q["close"], volume=q["volume"], adjclose=r["indicators"]["adjclose"][0]["adjclose"]), index=[dt.datetime.fromtimestamp(x, dt.timezone(dt.timedelta(hours=-5))).date() for x in r["timestamp"]]).dropna(subset=["close"]); d.index.name = "date"; d.to_csv(os.path.join(OUT, s + ".csv")); print(s, r["meta"].get("longName"), d.index[0], d.index[-1], len(d), "median $ a day", int((d.close * d.volume).tail(60).median()))
    except Exception as e: print(s, "no data:", type(e).__name__, str(e)[:80])
    time.sleep(.4)
