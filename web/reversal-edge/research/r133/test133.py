"""Round 133: the clock and the report sessions, checked by hand on a made-up calendar.   python3 test133.py"""
import numpy as np, pandas as pd, facts133 as W
d = pd.DatetimeIndex(["2016-07-01", "2016-07-05", "2016-07-06", "2016-11-04", "2016-11-07", "2016-11-08"]); t = lambda s: np.datetime64(s)
want = {"2016-07-05T19:59:00": 1, "2016-07-05T20:01:00": 2, "2016-07-05T12:00:00": 1, "2016-07-03T15:00:00": 1, "2016-11-07T20:30:00": 4, "2016-11-07T21:01:00": 5, "2016-11-05T10:00:00": 4, "2016-11-08T22:00:00": 6}      # summer: the close is 20:00 UTC, winter: 21:00 UTC
got = {k: int(W.sessions(d, np.array([t(k)]))[0]) for k in want}; assert got == want, got; assert list(W.flags(6, np.array([1, 4]))) == [False, True, True, False, True, True] and list(W.flags(6, np.array([5]))) == [False] * 5 + [True]; print("the clock is right, summer and winter; a report marks its session and the next")
