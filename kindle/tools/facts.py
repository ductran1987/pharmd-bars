"""Print the bar facts for one RTH session, to check the letter's numbers and to write chart specs.

Usage: python3 kindle/tools/facts.py SESSION_DATE        (SESSION_DATE = the last RTH day the letter talks about,
                                                           e.g. Thursday for Friday's plan, Friday for the weekly)
Shows for ES and NQ: newest bar (freshness), that day's RTH open/high/low/close, opening ranges, IB, the 30-min
periods A-M, single-print runs, overnight and after-hours ranges, each RTH day of that week, and the volume-profile
value area (VAL/POC/VAH) of that week and the week before. Compare the letter's stated prices (RTH low, OR low,
spike base, single prints, week high/low) with these: they should match to the tick on the right contract.
"""
import sys, os
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import load, rth, periods, single_runs
from charts import vprofile


def f(v):
    return f"{float(v):.2f}".rstrip("0").rstrip(".")

ET = "America/New_York"
day = pd.Timestamp(sys.argv[1])
d0 = day.strftime("%Y-%m-%d")
week_start = (day - pd.Timedelta(days=(day.weekday() + 1) % 7)).strftime("%Y-%m-%d")   # Sunday of that week
prev_week = (pd.Timestamp(week_start) - pd.Timedelta(days=7)).strftime("%Y-%m-%d")

for sym in ("ES", "NQ"):
    d = load(sym)
    print(f"===== {sym} =====  newest bar: {d.index[-1]:%a %Y-%m-%d %H:%M} ET")
    r = rth(d, d0)
    if r.empty:
        print(f"  no RTH bars on {d0}"); continue
    print(f"  {d0} RTH  O {r.Open.iloc[0]}  H {r.High.max()}  L {r.Low.min()}  C {r.Close.iloc[-1]}  ({len(r)} of 78 bars)")
    prev = d.loc[:f"{d0} 09:29"].between_time("09:30", "15:59")
    if len(prev):
        pday = prev.index[-1].strftime("%Y-%m-%d"); pr = rth(d, pday)
        print(f"  prior RTH {pday}  H {pr.High.max()}  L {pr.Low.min()}  C {pr.Close.iloc[-1]}")
    on = d.loc[f"{(day - pd.Timedelta(days=3 if day.weekday() == 0 else 1)):%Y-%m-%d} 18:00":f"{d0} 09:29"]
    print(f"  overnight before RTH  H {on.High.max()}  L {on.Low.min()}")
    b5 = r.iloc[0]
    a = r.loc[:f"{d0} 09:59"]; ib = r.loc[:f"{d0} 10:29"]
    print(f"  5-min OR  H {b5.High}  L {b5.Low} | 30-min OR (A)  H {a.High.max()}  L {a.Low.min()} | IB (A+B)  H {ib.High.max()}  L {ib.Low.min()}")
    per = periods(d, d0)
    print("  periods: " + "  ".join(f"{p[0]} {f(p[3])}-{f(p[2])}" for p in per))
    print("  single prints (>=2 ticks): " + ", ".join(f"{f(lo)}-{f(hi)} ({L})" for lo, hi, L in single_runs(per)))
    ah = d.loc[f"{d0} 16:00":f"{d0} 16:59"]
    if len(ah):
        print(f"  after hours 16:00-17:00  H {ah.High.max()}  L {ah.Low.min()}  last {ah.Close.iloc[-1]}")
    post = d.loc[f"{d0} 18:00":]
    if len(post):
        print(f"  next session so far  H {post.High.max()}  L {post.Low.min()}  last {post.Close.iloc[-1]} at {post.index[-1]:%a %H:%M}")
    days = sorted({t.strftime("%Y-%m-%d") for t in d.loc[f"{week_start} 18:00":f"{d0} 17:00"].index if t.weekday() < 5})
    for dd in days:
        x = rth(d, dd)
        if len(x):
            print(f"    {pd.Timestamp(dd):%a %m/%d} RTH  H {x.High.max()}  L {x.Low.min()}  C {x.Close.iloc[-1]}")
    wk = d.loc[f"{week_start} 18:00":f"{d0} 17:00"]
    print(f"  week of {week_start} (ETH)  H {wk.High.max()}  L {wk.Low.min()}")
    row = 2.0 if sym == "ES" else 10.0
    for lab, s0, e0 in (("this week", f"{week_start} 18:00", f"{d0} 17:00"),
                        ("week before", f"{prev_week} 18:00", f"{(pd.Timestamp(week_start) - pd.Timedelta(days=2)):%Y-%m-%d} 17:00")):
        try:
            pr_, vol, poc, val, vah = vprofile(sym, s0, e0, row)
            print(f"  VP {lab} (full session, {row:g}-pt rows, approx.)  VAL {f(val)}  POC {f(poc)}  VAH {f(vah)}")
        except Exception as e:
            print(f"  VP {lab}: {e}")
