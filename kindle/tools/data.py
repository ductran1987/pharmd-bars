"""Bar loading and TPO helpers for the PharmD Kindle builder (kindle/tools).

Bars come from the repo's bars/ folder (yfinance ES=F / NQ=F continuous, ET timestamps).
Around a roll the letter can be on another contract than the continuous file:
- KINDLE_CONTRACT_ES=ESH7 (or _NQ) reads bars/contracts/ESH27_5m.csv for 5-min bars, if that file exists;
- KINDLE_SHIFT_ES=47.25 adds 47.25 to every bar's prices (all bar files), so the bars sit on the letter's
  contract; KINDLE_SHIFT_ES="47.25@2026-12-13 18:00" shifts only the bars before that ET time (use this after
  the continuous file itself has switched to the new contract at that time).
"""
import os, pathlib
import pandas as pd, numpy as np

REPO = pathlib.Path(__file__).resolve().parents[2]
LETTERS = "ABCDEFGHIJKLM"


def _contract_file(sym):
    c = os.environ.get(f"KINDLE_CONTRACT_{sym}", "").upper().strip()
    if not c:
        return None
    full = c[:3] + ("2" + c[3:] if len(c) == 4 else c[3:])           # ESH7 -> ESH27
    f = REPO / "bars" / "contracts" / f"{full}_5m.csv"
    if not f.exists():
        raise SystemExit(f"no per-contract bars for {c}: {f}")
    return f


def load(sym, tf="5m"):
    f = (_contract_file(sym) if tf == "5m" else None) or REPO / "bars" / f"{sym}_{tf}.csv"
    d = pd.read_csv(f)
    d["time"] = pd.to_datetime(d["time"], utc=True).dt.tz_convert("America/New_York")
    d = d.set_index("time").sort_index()
    sh = os.environ.get(f"KINDLE_SHIFT_{sym}", "").strip()
    if sh:
        val, _, cut = sh.partition("@")
        cols = ["Open", "High", "Low", "Close"]
        if cut.strip():
            m = d.index < pd.Timestamp(cut.strip(), tz="America/New_York")
            d.loc[m, cols] = d.loc[m, cols] + float(val)
        else:
            d[cols] = d[cols] + float(val)
    return d


def rth(d, day):
    return d.loc[f"{day} 09:30":f"{day} 15:59"]


def periods(d, day):
    """30-min RTH periods A..M -> list of (letter, start, high, low, open, close)."""
    out = []
    t0 = pd.Timestamp(f"{day} 09:30", tz="America/New_York")
    for i, L in enumerate(LETTERS):
        s = t0 + pd.Timedelta(minutes=30 * i)
        b = d.loc[s:s + pd.Timedelta(minutes=29)]
        if len(b):
            out.append((L, s, b.High.max(), b.Low.min(), b.Open.iloc[0], b.Close.iloc[-1]))
    return out


def tpo_counts(per, tick=0.25):
    lo = min(p[3] for p in per); hi = max(p[2] for p in per)
    n = int(round((hi - lo) / tick)) + 1
    prices = lo + np.arange(n) * tick
    cnt = np.zeros(n, int); who = [[] for _ in range(n)]
    for L, s, h, l, o, c in per:
        a = int(round((l - lo) / tick)); b = int(round((h - lo) / tick))
        cnt[a:b + 1] += 1
        for k in range(a, b + 1):
            who[k].append(L)
    return prices, cnt, who


def single_runs(per, tick=0.25, min_ticks=2):
    """Runs of single prints: (low, high, period letter)."""
    prices, cnt, who = tpo_counts(per, tick)
    runs, i = [], 0
    while i < len(prices):
        if cnt[i] == 1:
            j = i
            while j + 1 < len(prices) and cnt[j + 1] == 1 and who[j + 1] == who[i]:
                j += 1
            if j - i + 1 >= min_ticks:
                runs.append((float(prices[i]), float(prices[j]), who[i][0]))
            i = j + 1
        else:
            i += 1
    return runs
