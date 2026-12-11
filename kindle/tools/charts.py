"""Black-and-white chart engine for the PharmD Kindle Scribe letters.

Every figure is drawn at its printed size (142 mm wide = the text width of the
158 x 210 mm Scribe page), so font sizes here are the sizes on the screen.
A figure is described by a spec dict (see kindle/GUIDE.md and kindle/examples/);
draw(spec, out) makes one 8-bit grey PNG.

Usage: python3 kindle/tools/charts.py SPEC.json OUT_DIR [figure names...]
"""
import json, sys, math, pathlib
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.collections import PatchCollection, LineCollection

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from data import load, periods, tpo_counts, single_runs

MM = 1 / 25.4
W_MM = 142.0
ET, PT = "America/New_York", "America/Los_Angeles"

INK, DARK, MID, LIGHT, PALE, AFTER = "#000000", "#262626", "#6a6a6a", "#c4c4c4", "#e9e9e9", "#a8a8a8"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.linewidth": 0.6,
    "xtick.labelsize": 6.8, "ytick.labelsize": 6.8, "xtick.color": DARK, "ytick.color": DARK,
    "xtick.major.width": 0.5, "ytick.major.width": 0.5, "xtick.major.size": 2, "ytick.major.size": 2,
    "hatch.linewidth": 0.6, "hatch.color": INK, "savefig.dpi": 400,
})


def fmt(v):
    return f"{v:,.2f}".rstrip("0").rstrip(".").replace(",", "")


# ---------------------------------------------------------------- bars

def get_bars(sym, tf, start, end):
    """tf: 5m, 30m, 1h, 4h, 1d, 1w (sessions start 18:00 ET; a week = Sunday evening to Friday)."""
    base = load(sym, "5m")
    if tf in ("1d", "1w") and pd.Timestamp(start, tz=ET) < base.index[0]:
        base = load(sym, "1h")
    d = base.loc[pd.Timestamp(start, tz=ET):pd.Timestamp(end, tz=ET)]
    if tf == "5m":
        return d.copy()
    if tf in ("1d", "1w"):
        # trading date: a bar at/after 18:00 ET belongs to the next day's session
        key = (d.index + pd.Timedelta(hours=6)).normalize()
        if tf == "1w":
            key = key - pd.to_timedelta(key.dayofweek, unit="D")         # Monday of that trading week
        g = d.groupby(key)
        out = pd.DataFrame({"Open": g.Open.first(), "High": g.High.max(), "Low": g.Low.min(),
                            "Close": g.Close.last(), "Volume": g.Volume.sum()})
        out.index = pd.DatetimeIndex(out.index).tz_localize(None).tz_localize(ET) if out.index.tz is None else out.index
        return out[out.index.dayofweek < 5]
    rule = {"30m": "30min", "1h": "1h", "4h": "4h"}[tf]
    origin = pd.Timestamp("2026-01-04 18:00", tz=ET)
    r = d.resample(rule, origin=origin, label="left", closed="left")
    out = pd.DataFrame({"Open": r.Open.first(), "High": r.High.max(), "Low": r.Low.min(),
                        "Close": r.Close.last(), "Volume": r.Volume.sum()}).dropna()
    return out


# ---------------------------------------------------------------- volume profile

def vprofile(sym, start, end, row):
    """Volume at price from 5-min bars: each bar's volume spread evenly over its high-low range.
    Returns row bottoms, volumes, POC row, VAL, VAH (70% value area grown from the POC)."""
    base = load(sym, "5m")
    if pd.Timestamp(start, tz=ET) < base.index[0]:
        base = load(sym, "1h")
    d = base.loc[pd.Timestamp(start, tz=ET):pd.Timestamp(end, tz=ET)]
    d = d[d.Volume > 0]
    lo = math.floor(d.Low.min() / row) * row
    n = int(math.floor((d.High.max() - lo) / row)) + 1
    vol = np.zeros(n)
    a = np.floor((d.Low.values - lo) / row).astype(int)
    b = np.floor((d.High.values - lo) / row).astype(int)
    for i, j, v in zip(a, b, d.Volume.values):
        vol[i:j + 1] += v / (j - i + 1)
    prices = lo + np.arange(n) * row
    poc = int(vol.argmax())
    lo_i = hi_i = poc
    tot, acc = vol.sum(), vol[poc]
    while acc < 0.70 * tot and (lo_i > 0 or hi_i < n - 1):
        up = vol[hi_i + 1:hi_i + 3].sum() if hi_i < n - 1 else -1
        dn = vol[max(lo_i - 2, 0):lo_i].sum() if lo_i > 0 else -1
        if up >= dn:
            k = min(2, n - 1 - hi_i); acc += vol[hi_i + 1:hi_i + 1 + k].sum(); hi_i += k
        else:
            k = min(2, lo_i); acc += vol[lo_i - k:lo_i].sum(); lo_i -= k
    return prices, vol, prices[poc], prices[lo_i], prices[hi_i] + row


def vwap_series(sym, start, end):
    """Anchored VWAP from `start` (typical price x volume), on 5-min bars or 1-hour bars for long ranges."""
    base = load(sym, "5m")
    if pd.Timestamp(start, tz=ET) < base.index[0]:
        base = load(sym, "1h")
    d = base.loc[pd.Timestamp(start, tz=ET):pd.Timestamp(end, tz=ET)]
    tp = (d.High + d.Low + d.Close) / 3
    return (tp * d.Volume).cumsum() / d.Volume.cumsum().replace(0, np.nan)


# ---------------------------------------------------------------- label spreading

def spread(targets, gap, lo, hi):
    """Place labels near their targets, at least `gap` apart, inside [lo, hi]."""
    if not targets:
        return []
    order = np.argsort(targets)
    t = [targets[i] for i in order]
    clusters = [[v] for v in t]

    def pos(c):
        c0 = float(np.mean(c)) - gap * (len(c) - 1) / 2
        return [c0 + k * gap for k in range(len(c))]
    changed = True
    while changed:
        changed = False
        out = [clusters[0]]
        for c in clusters[1:]:
            if pos(out[-1])[-1] + gap > pos(c)[0] + 1e-9:
                out[-1] = out[-1] + c
                changed = True
            else:
                out.append(c)
        clusters = out
    p = [v for c in clusters for v in pos(c)]
    p[0] = max(p[0], lo)
    for k in range(1, len(p)):
        p[k] = max(p[k], p[k - 1] + gap)
    p[-1] = min(p[-1], hi)
    for k in range(len(p) - 2, -1, -1):
        p[k] = min(p[k], p[k + 1] - gap)
    res = [0.0] * len(p)
    for k, i in enumerate(order):
        res[i] = p[k]
    return res


# ---------------------------------------------------------------- drawing helpers

def candles(ax, df, xs, width=0.62, after=None, lw=0.55):
    wicks, wcol, rects, fcs = [], [], [], []
    for x, (t, r) in zip(xs, df.iterrows()):
        col = AFTER if (after is not None and t >= after) else INK
        wicks.append([(x, r.Low), (x, r.High)]); wcol.append(col)
        lo, hi = min(r.Open, r.Close), max(r.Open, r.Close)
        h = max(hi - lo, (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.0015)
        rects.append(Rectangle((x - width / 2, lo), width, h))
        fcs.append(col if r.Close < r.Open else "white")
    ax.add_collection(LineCollection(wicks, colors=wcol, linewidths=lw, zorder=3))
    pc = PatchCollection(rects, facecolors=fcs, edgecolors=wcol, linewidths=lw, zorder=4)
    ax.add_collection(pc)


STYLE = {
    #           fill   edge  edge-ls   edge-lw  hatch
    "daily":   (LIGHT, INK, "solid", 0.5, None),
    "weekly":  (PALE, INK, (0, (3.5, 2)), 0.75, None),
    "singles": ("white", INK, "solid", 0.45, "////"),
    "minor":   (None, INK, (0, (1, 1.6)), 0.9, None),
    "range":   (PALE, MID, "solid", 0.45, None),
    "setup":   (LIGHT, INK, "solid", 1.5, None),
    "line":    (None, INK, "solid", 1.25, None),
    "ref":     (None, INK, (0, (1, 1.2)), 0.9, None),
}


def draw_level(ax, lv, x0, x1):
    kind = lv["kind"]
    fill, ec, ls, lw, hatch = STYLE[kind]
    lo, hi = lv["lo"], lv["hi"]
    if hi - lo < 1e-9 or fill is None:
        if hi - lo < 1e-9 and kind in ("daily", "weekly", "setup", "singles", "range"):
            ls = "solid" if kind in ("daily", "setup") else ls
            lw = 1.25 if kind in ("daily", "setup") else 1.0
        ax.plot([x0, x1], [lo, lo], color=ec, lw=lw, ls=ls, zorder=2, solid_capstyle="butt")
        if hi > lo:
            ax.plot([x0, x1], [hi, hi], color=ec, lw=lw, ls=ls, zorder=2)
        return
    z = 1.2 if kind != "singles" else 1.4
    ax.add_patch(Rectangle((x0, lo), x1 - x0, hi - lo, facecolor=fill, edgecolor="none", hatch=hatch, zorder=z, lw=0))
    for y in (lo, hi):
        ax.plot([x0, x1], [y, y], color=ec, lw=lw, ls=ls, zorder=z + 0.1, solid_capstyle="butt")


def draw_box(ax, b, xmap, ylo, yhi, x_right):
    """Context box: dotted rectangle over a time span, label inside top-left."""
    x0 = xmap(b["from"]); x1 = xmap(b["to"]) if b.get("to") else x_right
    lo, hi = b["lo"], b["hi"]
    style = b.get("style", "dotted")
    ls = {"dotted": (0, (1, 1.4)), "dashed": (0, (4, 2)), "solid": "solid"}[style]
    lw = b.get("lw", 1.0)
    ax.add_patch(Rectangle((x0, lo), x1 - x0, hi - lo, fill=False, edgecolor=INK, lw=lw, ls=ls, zorder=2.5))
    if b.get("label"):
        pos = b.get("label_pos", "top")
        y = hi if pos == "top" else lo
        va = "bottom" if pos == "top" else "top"
        off = (yhi - ylo) * 0.008 * (1 if pos == "top" else -1)
        ax.text(x0 + 0.3, y + off, b["label"], fontsize=6.6, va=va, ha="left", color=INK, zorder=6,
                bbox=dict(boxstyle="square,pad=0.12", fc="white", ec="none", alpha=0.85))


def note(ax, x, y, txt, ha="left", va="center", size=6.6, style="italic"):
    ax.text(x, y, txt, fontsize=size, ha=ha, va=va, style=style, color=INK, zorder=7,
            bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none", alpha=0.9))


# ---------------------------------------------------------------- one panel

def panel(fig, rect_mm, spec, fig_h_mm):
    """rect_mm = (left, bottom, width, height) of the axes in mm from the figure's bottom-left."""
    L, B, Wd, Ht = rect_mm
    ax = fig.add_axes([L / W_MM, B / fig_h_mm, Wd / W_MM, Ht / fig_h_mm])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    sym = spec["sym"]
    kind = spec["chart"]
    levels = [dict(lv) for lv in spec.get("levels", [])]
    for lv in levels:
        lv["lo"], lv["hi"] = float(min(lv["lo"], lv.get("hi", lv["lo"]))), float(max(lv["lo"], lv.get("hi", lv["lo"])))
        lv.setdefault("kind", "daily"); lv.setdefault("tag", "")
        lv.setdefault("txt", fmt(lv["lo"]) if lv["hi"] == lv["lo"] else f"{fmt(lv['lo'])}–{fmt(lv['hi'])}")
    after = pd.Timestamp(spec["after"], tz=ET) if spec.get("after") else None

    # ---- bars and x positions
    if kind == "tpo":
        d5 = load(sym, "5m")
        per = periods(d5, spec["day"])
        df = pd.DataFrame([dict(Open=p[4], High=p[2], Low=p[3], Close=p[5]) for p in per],
                          index=[p[1] for p in per])
        letters = [p[0] for p in per]
    else:
        df = get_bars(sym, spec["tf"], spec["start"], spec["end"])
    n = len(df)
    xs = np.arange(n, dtype=float)
    idx = df.index

    def xmap(ts):
        ts = pd.Timestamp(ts, tz=ET) if not isinstance(ts, pd.Timestamp) or ts.tzinfo is None else ts
        k = int(np.searchsorted(idx, ts))
        return float(min(max(k, 0), n)) - 0.5

    # ---- measure the labels (mm) so the gutter is just wide enough
    rend = fig.canvas.get_renderer()

    def wmm(txt, size, weight="normal"):
        if not txt:
            return 0.0
        t = fig.text(0, 0, txt, fontsize=size, fontweight=weight)
        w = t.get_window_extent(rend).width / fig.dpi * 25.4
        t.remove()
        return w
    shown = [lv for lv in levels if lv.get("label", True)]
    shown += [{"txt": "00000", "tag": vw.get("label", "VWAP")} for vw in spec.get("vwap", [])]
    PS, TS, BS = 7.4, 6.8, 6.8
    price_mm = max([wmm(lv["txt"], PS, "bold") for lv in shown] + [0]) + 2.2
    need = 0.0
    for lv in shown:
        need = max(need, price_mm + (wmm(lv.get("badge", ""), BS, "bold") + 2.4 if lv.get("badge") else 0)
                   + wmm(lv.get("tag", ""), TS))
    gut_mm = min(need + 2.0, Wd * 0.58)
    vps = spec.get("vp", [])
    vp_w = spec.get("vp_w", 12.5)
    prof_mm = 13.0 if kind == "tpo" else (len(vps) * vp_w + 1.0 if vps else 0.0)
    bars_mm = Wd - gut_mm - prof_mm - 1.0
    x_end = n - 0.5 + 0.4                     # right edge of bars
    per_mm = (x_end + 0.9) / bars_mm
    x_prof0 = x_end + 0.5 * per_mm
    prof_w = (prof_mm - 2.0) * per_mm if prof_mm else 0.0
    x_gut = x_end + (prof_mm + 1.0) * per_mm
    total = x_gut + gut_mm * per_mm
    ax.set_xlim(-0.9, total)

    # ---- y range
    ylo = min(df.Low.min(), *(lv["lo"] for lv in levels if lv.get("fit", True))) if levels else df.Low.min()
    yhi = max(df.High.max(), *(lv["hi"] for lv in levels if lv.get("fit", True))) if levels else df.High.max()
    for b in spec.get("boxes", []):
        if b.get("fit", True):
            ylo, yhi = min(ylo, b["lo"]), max(yhi, b["hi"])
    if spec.get("ylim"):
        ylo, yhi = spec["ylim"]
    pad = (yhi - ylo) * 0.045
    ylo, yhi = ylo - pad, yhi + pad * 1.2
    ax.set_ylim(ylo, yhi)

    # ---- session marks / shading
    if kind != "tpo" and spec["tf"] in ("5m", "30m", "1h"):
        for k, t in enumerate(idx):
            tl = t.tz_convert(ET)
            if tl.hour == 9 and tl.minute == 30:
                ax.axvline(k - 0.5, color=MID, lw=0.5, ls=(0, (2, 2)), zorder=0.5)
            if tl.hour == 18 and tl.minute == 0:
                ax.axvline(k - 0.5, color=INK, lw=0.6, zorder=0.5)
        # shade overnight lightly so the cash session stands out
        for k, t in enumerate(idx):
            tl = t.tz_convert(ET)
            mins = tl.hour * 60 + tl.minute
            if not (570 <= mins < 960):
                ax.add_patch(Rectangle((k - 0.5, ylo), 1, yhi - ylo, fc="#efefef", ec="none", zorder=0.2))
    if after is not None and kind != "tpo" and after <= idx[-1] and spec["tf"] not in ("1d", "1w"):
        xa = xmap(after)
        ax.axvline(xa, color=INK, lw=0.7, ls=(0, (4, 1.5, 1, 1.5)), zorder=5)
        note(ax, xa - 0.3 * per_mm, yhi - (yhi - ylo) * 0.015, "letter out", ha="right", va="top", size=6.2)

    # ---- boxes, levels
    for b in spec.get("boxes", []):
        draw_box(ax, b, xmap, ylo, yhi, x_end)
    lab = []
    for lv in levels:
        x0 = xmap(lv["from"]) if lv.get("from") else -0.9
        if kind == "tpo" and lv.get("period"):
            x0 = letters.index(lv["period"]) - 0.45
        inside = lv["hi"] >= ylo and lv["lo"] <= yhi
        if inside:
            draw_level(ax, lv, x0, x_gut - 0.15)
        lab.append(lv)

    # ---- candles
    candles(ax, df, xs, width=0.56 if kind == "tpo" else 0.62, after=after if kind != "tpo" else None,
            lw=0.7 if kind == "tpo" else 0.5)

    # ---- anchored VWAP curves
    for vw in spec.get("vwap", []):
        ser = vwap_series(sym, vw["start"], spec["end"]).dropna()
        if ser.empty:
            continue
        ends = list(idx[1:]) + [pd.Timestamp(spec["end"], tz=ET)]
        vals = [ser.asof(t) if t >= ser.index[0] else np.nan for t in ends]
        ax.plot(xs, vals, color=INK, lw=1.3, ls=(0, (5, 2)), zorder=4.5)
        last = float(ser.iloc[-1])
        lab.append({"lo": last, "hi": last, "txt": f"{last:.0f}", "tag": vw.get("label", "VWAP"), "kind": "vwapline"})

    # ---- volume profiles (bar charts)
    if vps:
        w_each = vp_w * per_mm
        row = spec.get("vp_row", 1.0)
        for i, vp in enumerate(vps):
            x0 = x_prof0 + i * w_each
            pr, vol, poc, val, vah = vprofile(sym, vp["start"], vp["end"], row)
            scale = (w_each - 1.6 * per_mm) / vol.max()
            rects, fcs = [], []
            for pv, v in zip(pr, vol):
                if v <= 0 or pv + row < ylo or pv > yhi:
                    continue
                rects.append(Rectangle((x0, pv), v * scale, row))
                fcs.append(LIGHT if val <= pv < vah else PALE)
            ax.add_collection(PatchCollection(rects, facecolors=fcs, edgecolors="none", zorder=3))
            ax.plot([x0, x0 + w_each - 1.0 * per_mm], [poc + row / 2] * 2, color=INK, lw=1.1, zorder=4)
            for yv in (val, vah):
                ax.plot([x0, x0 + w_each - 1.0 * per_mm], [yv, yv], color=INK, lw=0.5, ls=(0, (2, 1.2)), zorder=4)
            ax.plot([x0, x0], [ylo, yhi], color=MID, lw=0.4, zorder=2)
            ax.text(x0 + 0.4 * per_mm, yhi - (yhi - ylo) * 0.006, vp["label"], fontsize=5.9, va="top", ha="left",
                    color=INK, zorder=6, linespacing=1.0,
                    bbox=dict(boxstyle="square,pad=0.1", fc="white", ec="none", alpha=0.9))

    # ---- tpo extras: letters, profile, singles hatch
    if kind == "tpo":
        ax.set_xticks(xs)
        ax.set_xticklabels([f"{L}\n{t.tz_convert(PT).strftime('%-I:%M')}" if i % 2 == 0 else L
                            for i, (L, t) in enumerate(zip(letters, idx))])
        for tl in ax.get_xticklabels():
            tl.set_fontsize(6.8)
            tl.set_fontweight("bold")
        prices, cnt, who = tpo_counts(per, 0.25)
        row = spec.get("row", 1.0)
        k = max(1, int(round(row / 0.25)))
        m = len(prices) // k * k
        pr = prices[:m].reshape(-1, k).mean(1)
        ct = cnt[:m].reshape(-1, k).max(1)
        cmin = cnt[:m].reshape(-1, k).min(1)
        scale = prof_w / max(ct.max(), 1)
        for p, c, cm in zip(pr, ct, cmin):
            col = INK if c == 1 else LIGHT
            ax.add_patch(Rectangle((x_prof0, p - row / 2), c * scale, row, fc=col, ec="none", zorder=3))
        ax.text(x_prof0, yhi - (yhi - ylo) * 0.005, "TPO\nprofile", fontsize=5.8, va="top", ha="left", color=MID)
        ax.plot([x_prof0, x_prof0], [ylo, yhi], color=MID, lw=0.4, zorder=2)
    else:
        tf = spec["tf"]
        ticks, labels = [], []
        last_day = None
        for k, t in enumerate(idx):
            tp = t.tz_convert(PT)
            te = t.tz_convert(ET)
            if tf == "5m":
                if te.hour == 9 and te.minute == 30:
                    ticks.append(k - 0.5); labels.append(tp.strftime("%-I:%M") + "\nopen")
                elif te.hour == 16 and te.minute == 0:
                    ticks.append(k - 0.5); labels.append("")
                elif te.hour == 18 and te.minute == 0:
                    ticks.append(k - 0.5); labels.append((te + pd.Timedelta(hours=6)).strftime("%a") + "\nsession")
                elif te.minute == 0 and tp.hour % 2 == 0:
                    near = any(abs((t2.tz_convert(ET).hour * 60 + t2.tz_convert(ET).minute) - (te.hour * 60)) <= 50
                               and t2.tz_convert(ET).date() == te.date()
                               for t2 in idx[max(0, k - 12):k + 12]
                               if (t2.tz_convert(ET).hour, t2.tz_convert(ET).minute) in ((9, 30), (16, 0), (18, 0)))
                    if not near:
                        ticks.append(k - 0.5); labels.append(tp.strftime("%-I %p").replace(" AM", "a").replace(" PM", "p"))
            elif tf in ("30m", "1h"):
                if te.hour == 18 and te.minute == 0:
                    ticks.append(k - 0.5); labels.append((te + pd.Timedelta(hours=6)).strftime("%a\n%-m/%-d"))
            elif tf == "4h":
                day = (te + pd.Timedelta(hours=6)).normalize()
                if day != last_day:
                    last_day = day
                    if day.dayofweek == 0 or spec.get("every_day"):
                        ticks.append(k - 0.5); labels.append(day.strftime("%a\n%-m/%-d") if day.dayofweek == 0 else day.strftime("%a"))
                        ax.axvline(k - 0.5, color=MID if day.dayofweek else INK, lw=0.35 if day.dayofweek else 0.6,
                                   ls=(0, (1, 2)) if day.dayofweek else "solid", zorder=0.5)
            elif tf == "1w":
                fri = t + pd.Timedelta(days=4)                           # label a week by its Friday's month
                if (k == 0 or fri.month != (idx[k - 1] + pd.Timedelta(days=4)).month) and not (ticks and k - ticks[-1] < 3):
                    ticks.append(k); labels.append(fri.strftime("%b"))
                    ax.axvline(k - 0.5, color=MID, lw=0.35, ls=(0, (1, 2)), zorder=0.5)
            elif tf == "1d":
                if n > 75:
                    if (k == 0 or t.month != idx[k - 1].month) and not (ticks and k - ticks[-1] < 8):
                        ticks.append(k); labels.append(t.strftime("%b"))
                        ax.axvline(k - 0.5, color=MID, lw=0.35, ls=(0, (1, 2)), zorder=0.5)
                elif t.dayofweek == 0:
                    ticks.append(k); labels.append(t.strftime("%-m/%-d"))
                    ax.axvline(k - 0.5, color=MID, lw=0.35, ls=(0, (1, 2)), zorder=0.5)
        ax.set_xticks(ticks)
        ax.set_xticklabels(labels, fontsize=6.3, linespacing=1.0)

    # ---- y ticks on the left
    span = yhi - ylo
    step = next(s for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 2500, 5000) if span / s <= 9)
    ax.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(step))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: f"{v:.0f}"))
    ax.tick_params(axis="y", colors=MID)
    ax.tick_params(axis="x", colors=DARK, pad=1.5)

    # ---- labels in the gutter
    ax_h_mm = Ht
    gap = 3.05 / ax_h_mm * (yhi - ylo)
    inside = [lv for lv in lab if lv["hi"] >= ylo and lv["lo"] <= yhi and lv.get("label", True)]
    above = [lv for lv in lab if lv["lo"] > yhi and lv.get("label", True)]
    below = [lv for lv in lab if lv["hi"] < ylo and lv.get("label", True)]
    targets = [(lv["lo"] + lv["hi"]) / 2 for lv in inside]
    top_room = (len(above) * gap) + gap * 0.6
    bot_room = (len(below) * gap) + gap * 0.6
    ys = spread(targets, gap, ylo + bot_room if below else ylo + gap * 0.5, yhi - top_room if above else yhi - gap * 0.5)
    def wtxt(x, y, s, **kw):
        return ax.text(x, y, s, va="center", ha="left", zorder=8, **kw)
    wmax = (price_mm - 1.2) * per_mm
    xl = x_gut + 0.8 * per_mm
    for lv, y in zip(inside, ys):
        yt = (lv["lo"] + lv["hi"]) / 2
        if abs(y - yt) > gap * 0.08:
            ax.plot([x_gut - 0.15, xl - 0.3 * per_mm], [yt, y], color=MID, lw=0.45, zorder=7)
        wtxt(xl, y, lv["txt"], fontsize=PS, fontweight="bold", color=INK)
        xt = xl + wmax
        if lv.get("badge"):
            wtxt(xt + 0.4 * per_mm, y, lv["badge"], fontsize=BS, fontweight="bold", color="white",
                 bbox=dict(boxstyle="round,pad=0.22,rounding_size=0.3", fc=INK, ec=INK))
            xt += (wmm(lv["badge"], BS, "bold") + 2.4) * per_mm
        if lv.get("tag"):
            wtxt(xt, y, lv["tag"], fontsize=TS, color=DARK)
    for group, top in ((above, True), (below, False)):
        for i, lv in enumerate(sorted(group, key=lambda v: v["lo"], reverse=not top)):
            y = (yhi - gap * (0.7 + i)) if top else (ylo + gap * (0.7 + i))
            arrow = "▲" if top else "▼"
            wtxt(xl - 2.6 * per_mm, y, f"{arrow} {lv['txt']}", fontsize=PS, fontweight="bold", color=INK)
            if lv.get("tag"):
                wtxt(xl + wmax, y, lv["tag"], fontsize=TS, color=DARK)

    for nt in spec.get("notes", []):
        x = xmap(nt["at"]) if nt.get("at") else nt.get("x", 0)
        note(ax, x, nt["y"], nt["text"], ha=nt.get("ha", "left"), size=nt.get("size", 6.4))
    if spec.get("last"):
        lastc = df.Close.iloc[-1]
        ax.annotate("", xy=(x_end - 0.1, lastc), xytext=(x_end + 0.9, lastc),
                    arrowprops=dict(arrowstyle="-|>", lw=0.8, color=INK), zorder=9)
    return ax


# ---------------------------------------------------------------- figure

def draw(fig_spec, out):
    panels = fig_spec["panels"]
    title_h = 8.5
    heights = [p.get("height", 88) for p in panels]
    gaps = [title_h + (3.5 if p.get("subtitle") else 0) + 7.5 for p in panels]   # title + x labels
    H = sum(heights) + sum(gaps) + 1
    fig = plt.figure(figsize=(W_MM * MM, H * MM))
    y = H
    for p, h, g in zip(panels, heights, gaps):
        y -= title_h
        fig.text(1.0 / W_MM, (y + 3.2) / H, p["title"], fontsize=8.8, fontweight="bold", ha="left", va="center")
        if p.get("subtitle"):
            y -= 3.5
            fig.text(1.0 / W_MM, (y + 3.6) / H, p["subtitle"], fontsize=6.6, ha="left", va="center", color=DARK)
        y -= h
        panel(fig, (11.5, y, W_MM - 12.0, h), p, H)
        y -= 7.5
    fig.savefig(out, dpi=400, facecolor="white")
    plt.close(fig)
    # store as 8-bit grey: smaller file, no colour on an e-ink screen anyway
    from PIL import Image
    Image.open(out).convert("L").save(out)
    return out


if __name__ == "__main__":
    specs = json.load(open(sys.argv[1]))
    outdir = pathlib.Path(sys.argv[2]); outdir.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[3:])
    for name, fs in specs.items():
        if name.startswith("_") or (only and name not in only):
            continue
        draw(fs, str(outdir / f"{name}.png"))
        print("drew", name)
