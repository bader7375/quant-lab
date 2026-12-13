"""Clean the 2001-2020 Tadawul price file (Tadawul_stcks.csv, the user's upload of 2026-12-13) into research/tadawul/library/.

Usage: python3 -I clean_library.py <Tadawul_stcks.csv or the .zip holding it> <output folder>

Rules (fixed from data quality alone, before any strategy was run on these years; CLEANING.md explains each one):
  1. a row with no close, or a close of zero or below, is a "no trade" placeholder: dropped
  2. a one-day spike (a close more than 25% away from both the previous and the next close, while those two are within 10% of
     each other) is a bad print: the row is dropped
  3. an open of zero or below, or an open outside the day's low-high range by more than 1%, is set to missing
     (the engine then uses the close as that day's open, the same fallback the live pipeline uses)
  4. nothing else is changed: no price is invented, filled or adjusted here. Known breaks (company events the file did not adjust
     for, holes in the data) are listed in events.csv; the loader (library.py) decides what to do with them.
Outputs: prices.csv.gz (symbol, date, open, high, low, close, volume, value, trades), stocks.csv (names, sectors, first and last
date), events.csv, cleaning.json (every count, the SHA-256 of the input and of the outputs)."""
import sys, os, io, json, zipfile, hashlib, gzip, numpy as np, pandas as pd

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
sha = lambda b: hashlib.sha256(b).hexdigest()
raw = open(SRC, "rb").read(); info = {"input": os.path.basename(SRC), "input_sha256": sha(raw), "input_bytes": len(raw)}
if SRC.endswith(".zip"):
    z = zipfile.ZipFile(io.BytesIO(raw)); name = [n for n in z.namelist() if n.lower().endswith(".csv")][0]; raw = z.read(name)
    info.update(csv=name, csv_sha256=sha(raw), csv_bytes=len(raw))
D = pd.read_csv(io.BytesIO(raw), dtype={"symbol": str})
D.columns = [c.strip() for c in D.columns]
D = D.rename(columns={"sectoer": "sector", "volume_traded": "volume", "value_traded": "value", "no_trades": "trades"})
D["symbol"] = D.symbol.str.strip(); D["date"] = pd.to_datetime(D.date)
n = {"rows_in": int(len(D)), "symbols_in": int(D.symbol.nunique()), "first_date": str(D.date.min().date()), "last_date": str(D.date.max().date())}

dup = D.duplicated(["symbol", "date"], keep="last"); n["dropped_duplicates"] = int(dup.sum()); D = D[~dup]
D = D.sort_values(["symbol", "date"]).reset_index(drop=True)

# 1. no-trade placeholders
bad = ~(D.close > 0); n["dropped_no_close"] = int(bad.sum()); n["dropped_no_close_with_volume"] = int((bad & (D.volume > 0)).sum()); D = D[~bad].reset_index(drop=True)

# 2. one-day spikes
g = D.groupby("symbol").close; prv, nxt = g.shift(1), g.shift(-1); L = np.log
spike = (L(D.close / prv).abs() > L(1.25)) & (L(D.close / nxt).abs() > L(1.25)) & (L(nxt / prv).abs() < L(1.10))
n["dropped_spikes"] = [f"{s} {d.date()} close {c} (previous {p}, next {x})" for s, d, c, p, x in zip(D.symbol[spike], D.date[spike], D.close[spike], prv[spike], nxt[spike])]
D = D[~spike].reset_index(drop=True)

# 3. impossible opens
hl = (D.high > 0) & (D.low > 0) & (D.high >= D.low)
ob = (D.open <= 0) | (hl & ((D.open < D.low * .99) | (D.open > D.high * 1.01)))
n["open_missing_in_file"] = int(D.open.isna().sum()); n["open_set_missing"] = int(ob.sum())
n["open_set_missing_by_year"] = {int(k): int(v) for k, v in D[ob].groupby(D.date[ob].dt.year).size().items()}
D.loc[ob, "open"] = np.nan

# what is left as it is (counted, not changed)
n["high_or_low_missing"] = int((D.high.isna() | D.low.isna()).sum())
n["close_outside_high_low_by_2pct"] = int((hl & ((D.close < D.low * .98) | (D.close > D.high * 1.02))).sum())
n["volume_zero_or_missing"] = int((~(D.volume > 0)).sum())

# events: overnight moves beyond 25% that stay (not spikes) and holes of more than 20 days, for the loader to handle
g = D.groupby("symbol"); prv = g.close.shift(1); pdt = g.date.shift(1); k = g.cumcount()
mv = D.close / prv - 1; gap = (D.date - pdt).dt.days
EV = []
for i in np.where((mv.abs() > .25) & (k > 0))[0]:
    r = D.iloc[i]; og = r.open / prv[i] - 1 if r.open > 0 else np.nan
    kind = "after_hole" if gap[i] > 20 else "unadjusted"
    EV.append(dict(symbol=r.symbol, date=str(r.date.date()), kind=kind, move=round(float(mv[i]), 4), open_move=round(float(og), 4) if np.isfinite(og) else None,
                   prev_date=str(pdt[i].date()), prev_close=float(prv[i]), close=float(r.close)))
for i in np.where(gap > 20)[0]:
    r = D.iloc[i]; EV.append(dict(symbol=r.symbol, date=str(r.date.date()), kind="hole", move=round(float(mv[i]), 4), open_move=None, prev_date=str(pdt[i].date()),
                                  prev_close=float(prv[i]), close=float(r.close)))
NOTE = {("4180", "2005-01-09"): "size matches a 30% capital cut (17.05 x 10/7 = 24.36); not adjusted in the file",
        ("4180", "2005-10-09"): "size matches a 1-for-3 bonus issue (46.10 x 3/4 = 34.58); not adjusted in the file"}
E = pd.DataFrame(EV).sort_values(["symbol", "date", "kind"]).reset_index(drop=True)
E["note"] = [NOTE.get((s, d), "") for s, d in zip(E.symbol, E.date)]
E.to_csv(os.path.join(OUT, "events.csv"), index=False)
n["events"] = E.kind.value_counts().to_dict()

# outputs
M = D.groupby("symbol").agg(name=("name", "last"), trading_name=("trading_name", "last"), sector=("sector", "last"), first=("date", "min"), last=("date", "max"), rows=("date", "size")).reset_index()
M["trading_name"] = M.trading_name.str.strip(); M["first"] = M["first"].dt.date.astype(str); M["last"] = M["last"].dt.date.astype(str)
M.to_csv(os.path.join(OUT, "stocks.csv"), index=False)
P = D[["symbol", "date", "open", "high", "low", "close", "volume", "value", "trades"]].copy(); P["date"] = P.date.dt.strftime("%Y-%m-%d")
for c in ("volume", "trades"): P[c] = P[c].round().astype("Int64")
buf = P.to_csv(index=False).encode()
with open(os.path.join(OUT, "prices.csv.gz"), "wb") as f: f.write(gzip.compress(buf, compresslevel=9, mtime=0))
n.update(rows_out=int(len(P)), symbols_out=int(P.symbol.nunique()))
info["counts"] = n
info["outputs_sha256"] = {f: sha(open(os.path.join(OUT, f), "rb").read()) for f in ("prices.csv.gz", "stocks.csv", "events.csv")}
info["prices_csv_sha256_uncompressed"] = sha(buf)
json.dump(info, open(os.path.join(OUT, "cleaning.json"), "w"), indent=1)
print(json.dumps(info, indent=1))
