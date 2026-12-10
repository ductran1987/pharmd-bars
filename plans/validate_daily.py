"""Check a LIVE daily plan file (plans/plan-YYYY-MM-DD.json, status "draft") before it is pushed.
    python3 plans/validate_daily.py plans/plan-2026-12-11.json

Why: ZoneGate on Duc's PC builds its entry zones from the TEXT of each trade (name / gate / tgt / stop) with the parser
copied below (jev/zones.py on the PC, copied 2026-12-10 with that day's levels.gate fix - keep the two the same). A plan whose text is read
differently from its own levels.gate gives a wrong zone. This script shows, for every trade, the zone ZoneGate will
build and fails when it does not match. It also checks the schema of plans/DAILY_PLAN.md.

ERROR = must be fixed before the push.  warn = read it; fix it unless the letter really says so.
(plans/validate.py is for the old "transcribed" archive format, not for these files.)
"""
import json, re, sys

NUM = r'(\d{4,5}(?:\.\d+)?)'
RANGE = re.compile(r'(\d{2,5}(?:\.\d+)?)\s*[-–]\s*(\d{2,5}(?:\.\d+)?)')
FULL = re.compile(NUM)

def expand(n, base):
    """shorthand -> full price. 2-digit ('25') fills hundreds; 3-digit incl. leading zero ('056','469') fills thousands; nearest candidate to base."""
    v = float(n)
    if v >= 1000: return v
    digits = str(n).split('.')[0]
    unit = 1000 if len(digits) >= 3 else 100
    b = int(base // unit) * unit
    return min((b - unit + v, b + v, b + unit + v), key=lambda c: abs(c - base))

def ranges_in(text, base):
    out = []
    for a, b in RANGE.findall(text):
        lo, hi = expand(a, base), expand(b, base if float(a) >= 1000 else base)
        if float(a) >= 1000: hi = expand(b, lo)
        lo, hi = min(lo, hi), max(lo, hi)
        if 0 < hi - lo <= (160 if base > 10000 else 40): out.append((lo, hi))   # NQ ranges run ~4x ES in points
    return out

def singles_in(text):
    return [float(x) for x in FULL.findall(text)]

def parse_trade(t, inst):
    gate, tgt, stop = t.get('gate',''), t.get('tgt',''), t.get('stop','')
    alltext = ' '.join([t.get('name',''), gate, tgt, stop, t.get('quote','')])
    fulls = singles_in(alltext)
    if not fulls: return None
    base = fulls[0]
    name = (t.get('name','') + ' ' + gate).lower()
    kind = 'hold_high' if ('gap up' in name or 'gap-up' in name) else 'sweep_reclaim'
    # style for ZoneGate: 'fish' = resting bids/offers inside the zone; 'hold' = may hold just past the level without tagging it
    style = 'fish' if 'fish' in name else ('hold' if re.search(r'\bhold|firm support|firm resistance|proves? to be (?:firm )?(?:support|resistance)', name) else '')
    # zone: first range in gate; else first single price in gate
    # which written range is the trade's level: the one the transcribed plan resolved (levels.gate) if it matches one,
    # else the first range in the trade's name (the gate text can list preconditions first), else the first in the gate
    rs = ranges_in(t.get('name', ''), base) + ranges_in(gate, base)
    lg0 = (t.get('levels') or {}).get('gate')
    if isinstance(lg0, list) and len(lg0) == 2 and all(isinstance(v, (int, float)) for v in lg0):
        hit = [r for r in rs if r[0] <= max(lg0) and r[1] >= min(lg0)]
        if hit:
            rs = hit
        elif rs:
            # no written range is the plan's resolved level (11/24 es4 "LBAF of Monday's RTH low 7167", gate text "...then
            # reclaim 7211-7217 and 7223" -> it was 7211-7217): the prices written in the name, else the gate, that lie in
            # levels.gate; none written there -> levels.gate itself
            g0, g1 = min(lg0), max(lg0)
            ins = [x for x in singles_in(t.get('name', '')) if g0 <= x <= g1] or [x for x in singles_in(gate) if g0 <= x <= g1]
            rs = [(min(ins), max(ins))] if ins else [(g0, g1)]
    if rs: lo, hi = rs[0]
    else:
        s = singles_in(gate)
        if not s: return None
        lo = hi = s[0]
    # the transcribed plan's own resolved gate (levels.gate) wins when it is the same area, just a little wider
    # (e.g. "LAAF of the 7457.75 ARH, from 7459-7462 or otherwise" -> 7457.75-7462); a much wider span (a whole
    # single-print area, or two alternative gates) is ignored and the written range stays
    lg = (t.get('levels') or {}).get('gate')
    if isinstance(lg, list) and len(lg) == 2 and all(isinstance(v, (int, float)) for v in lg):
        glo, ghi = min(lg), max(lg)
        small = 30 if base > 10000 else 6
        # A wide levels.gate is normally ignored (a single-print area, or two alternative gates) and the written range
        # stays. But when no range was written at all (lo == hi: the parser fell back to one price) and the trade's text
        # names BOTH ends of levels.gate, that band IS the level he wrote, so take it. 12/01 nq2: "look above and fail
        # of Mon RTH high 27239.5 (supply between it and the July RTH low 27316)" -> 27239.5-27316, not 27239.5 alone.
        pointish = hi <= lo
        wrote = singles_in(alltext)
        both_written = pointish and all(any(abs(x - v) <= 0.26 for x in wrote) for v in (glo, ghi))
        if glo <= hi and ghi >= lo and ((ghi - glo) <= max(3 * (hi - lo), small) or both_written):
            lo, hi = min(lo, glo), max(hi, ghi)
    # targets: ranges/singles in tgt, in order
    tr = []
    for piece in re.split(r'→|->|then', tgt):
        r = ranges_in(piece, base)
        if r: tr.append(r[0])
        else:
            s = [expand(x, base) for x in re.findall(r'(\d{2,5}(?:\.\d+)?)', piece)]
            if s: tr.append((s[0], s[0]))
    d = t.get('dir')
    # nearest edge of target zone for the direction
    def near(z): return z[0] if d == 'long' else z[1]
    t1 = near(tr[0]) if len(tr) > 0 else None
    t2 = near(tr[1]) if len(tr) > 1 else None
    inv = singles_in(stop)
    inv = inv[0] if inv else None
    return dict(dir=d, kind=kind, style=style, zone_lo=lo, zone_hi=hi, t1=t1, t2=t2, invalidation=inv,
                tag=t.get('tag',''), name=t.get('name',''), quote=t.get('quote',''), gate=gate, tgt=tgt, stop=stop)


# ------------------------------------------------------------------------------------------------ the checks
# A zone that ZoneGate would read differently from levels.gate, or not at all, is an ERROR: the writer fixes the trade's
# text until ZoneGate's zone is the plan's own level (Duc said so on 2026-12-10: "fix part 2"; before that it was only
# reported). False = report only (ZONE lines).
ZONE_MISMATCH_IS_ERROR = True
RANGE_OK = {"ES": (4000, 9000), "NQ": (14000, 36000)}
SPAN = {"ES": 400, "NQ": 2500}          # max plausible distance of a level from the plan's median level
KINDS = ("up", "down", "pivot", "ref")
DROP = ("drop", "skip", "no", "remove")


def _nums(x):
    if isinstance(x, bool):
        return []
    if isinstance(x, (int, float)):
        return [float(x)]
    if isinstance(x, list):
        return [v for e in x for v in _nums(e)]
    return []


def _is_level(p):
    return isinstance(p, list) and len(p) in (1, 2) and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in p) \
        and (len(p) == 1 or p[0] <= p[1])


def check(path):
    err, warn, info, zone = [], [], [], []
    try:
        p = json.load(open(path, encoding="utf-8"))
    except Exception as ex:
        return [f"not valid JSON: {ex}"], [], [], []
    for k in ("source", "date", "status", "notes", "bias", "wildcard", "brief", "trades"):
        if k not in p:
            err.append(f"missing key {k}")
    if p.get("source") != "pharmdks":
        err.append("source must be 'pharmdks'")
    if p.get("status") != "draft":
        err.append("status must be 'draft'")
    if not re.match(r"\d{4}-\d{2}-\d{2}$", str(p.get("date", ""))):
        err.append("bad date")
    elif not path.replace("\\", "/").endswith(f"plan-{p['date']}.json"):
        err.append("file name does not match date")
    for k in ("notes", "bias", "wildcard"):
        if k in p and not isinstance(p[k], str):
            err.append(f"{k} must be text")
    if "final" in p:
        err.append("no 'final' key in a draft plan")
    # ---- brief
    brief = p.get("brief") if isinstance(p.get("brief"), list) else []
    if [b.get("instrument") for b in brief if isinstance(b, dict)] != ["ES", "NQ"]:
        err.append("brief must be two entries: ES first, then NQ")
    allv = {"ES": [], "NQ": []}
    for b in brief:
        if not isinstance(b, dict):
            continue
        s = b.get("instrument")
        for k in ("happened", "pivot", "higher", "lower"):
            if not isinstance(b.get(k), str) or not b.get(k).strip():
                err.append(f"brief {s}: '{k}' must be text (not empty)")
        lv = b.get("levels")
        if not isinstance(lv, list) or not lv:
            err.append(f"brief {s}: levels missing")
            continue
        tops = []
        for i, l in enumerate(lv):
            if not isinstance(l, dict) or not _is_level(l.get("p")):
                err.append(f"brief {s} level {i + 1}: 'p' must be [price] or [lo, hi] with lo <= hi")
                continue
            if not isinstance(l.get("label"), str) or not l["label"].strip():
                err.append(f"brief {s} level {i + 1}: label missing")
            if l.get("kind") not in KINDS:
                err.append(f"brief {s} level {i + 1}: kind must be one of {KINDS}")
            if "strong" in l and not isinstance(l["strong"], bool):
                err.append(f"brief {s} level {i + 1}: strong must be true / false")
            tops.append(max(l["p"]))
            if s in allv:
                allv[s] += [float(v) for v in l["p"]]
        if tops != sorted(tops, reverse=True):
            warn.append(f"brief {s}: levels are not in order from the highest price to the lowest")
    # ---- trades
    trades = p.get("trades") if isinstance(p.get("trades"), list) else []
    ids, order = set(), []
    for t in trades:
        if not isinstance(t, dict):
            err.append("a trade is not an object")
            continue
        tid = str(t.get("id", "?"))
        for k in ("id", "instrument", "name", "dir", "tag", "gate", "tgt", "stop", "quote", "unsure", "decision", "levels"):
            if k not in t:
                err.append(f"{tid}: missing {k}")
        s = t.get("instrument")
        if s not in ("ES", "NQ"):
            err.append(f"{tid}: instrument must be ES or NQ")
            continue
        order.append(s)
        if tid in ids:
            err.append(f"duplicate id {tid}")
        ids.add(tid)
        if not re.match(rf"^{s.lower()}\d+$", tid):
            err.append(f"{tid}: id must be {s.lower()}<number>")
        if t.get("dir") not in ("long", "short"):
            err.append(f"{tid}: dir must be long or short")
        for k in ("name", "tag", "gate", "tgt", "stop", "quote"):
            if not isinstance(t.get(k), str):
                err.append(f"{tid}: {k} must be text")
        for k in ("name", "gate", "quote"):
            if isinstance(t.get(k), str) and not t[k].strip():
                err.append(f"{tid}: {k} is empty")
        if not isinstance(t.get("unsure"), bool):
            err.append(f"{tid}: unsure must be true / false")
        if t.get("decision") is not None:
            err.append(f"{tid}: decision must be null (Duc decides, not the transcriber)")
        lv = t.get("levels") if isinstance(t.get("levels"), dict) else {}
        g = lv.get("gate")
        if not _is_level(g):
            err.append(f"{tid}: levels.gate must be [price] or [lo, hi] with lo <= hi")
            g = None
        tg = lv.get("tgt")
        if not isinstance(tg, list) or not tg:
            err.append(f"{tid}: levels.tgt must be a list with at least one target")
            tg = []
        for e in tg:
            if not (isinstance(e, (int, float)) and not isinstance(e, bool)) and not (_is_level(e) and len(e) == 2):
                err.append(f"{tid}: each levels.tgt entry must be a price or [lo, hi]")
        inv = lv.get("invalid")
        if not (isinstance(inv, list) and len(inv) == 1 and _nums(inv)):
            err.append(f"{tid}: levels.invalid must be [one price]")
            inv = None
        allv[s] += _nums(g) + _nums(tg) + _nums(inv)
        lng = t.get("dir") == "long"
        if g and tg:
            near = [(min(_nums(e)) if lng else max(_nums(e))) for e in tg if _nums(e)]
            far_edge = max(g) if lng else min(g)
            wrong = [v for v in near if (v <= far_edge if lng else v >= far_edge)]
            if wrong:
                warn.append(f"{tid}: levels.tgt {wrong} not {'above' if lng else 'below'} the gate {g}")
            if near != sorted(near, reverse=not lng):
                warn.append(f"{tid}: levels.tgt is not in order, nearest first")
        if g and inv:
            v = float(inv[0])
            if (v > max(g)) if lng else (v < min(g)):
                warn.append(f"{tid}: levels.invalid {v:g} is on the target side of the gate {g}")
        # ---- the zone ZoneGate will build from the text
        if not all(isinstance(t.get(k), str) for k in ("name", "gate", "tgt", "stop", "quote")):
            continue
        try:
            z = parse_trade(t, s)
        except Exception as ex:
            err.append(f"{tid}: the zone parser failed on this trade's text ({ex})")
            continue
        if z is None:
            zone.append(f"{tid}: ZoneGate would have NO zone for this trade (no full price in its name / gate text)")
            continue
        lo, hi = float(z["zone_lo"]), float(z["zone_hi"])
        tags = ([z["kind"]] if z["kind"] != "sweep_reclaim" else []) + ([z["style"]] if z["style"] else [])
        info.append(f"{tid:5} {t.get('dir', ''):5} zone {lo:g}-{hi:g}  T1 {z['t1']}  T2 {z['t2']}  invalid {z['invalidation']}"
                    + (f"  [{', '.join(tags)}]" if tags else ""))
        if g and not (min(g) <= hi and max(g) >= lo):
            zone.append(f"{tid}: ZoneGate's zone {lo:g}-{hi:g} does not touch levels.gate {g} - the text and the numbers disagree")
        if z["t1"] is not None and ((z["t1"] <= hi) if lng else (z["t1"] >= lo)):
            warn.append(f"{tid}: T1 {z['t1']:g} read from the tgt text is not {'above' if lng else 'below'} the zone {lo:g}-{hi:g}")
        if z["t1"] is None:
            warn.append(f"{tid}: no target could be read from the tgt text")
        if z["kind"] == "hold_high":
            warn.append(f"{tid}: the words 'gap up' make ZoneGate skip this trade - right only for a gap-up-that-holds trade")
        if z["style"] == "hold":
            warn.append(f"{tid}: 'hold' / 'firm support' / 'firm resistance' in the name or gate text = ZoneGate HOLD style "
                        f"(it can open without a sweep) - right only if the letter says the trade is a hold of the zone")
        if z["style"] == "fish":
            warn.append(f"{tid}: 'fish' in the name or gate text = resting-order style - right only if the letter says so")
    if order != sorted(order, key=lambda x: 0 if x == "ES" else 1):
        err.append("trades: ES trades first, then NQ trades")
    for s in ("ES", "NQ"):
        nums_s = [n for n in (int(i[2:]) for i in ids if i.startswith(s.lower()) and i[2:].isdigit())]
        if sorted(nums_s) != list(range(1, len(nums_s) + 1)):
            err.append(f"{s} trade ids must run {s.lower()}1, {s.lower()}2, ... with no gap")
        v = allv[s]
        if v:
            lo, hi = RANGE_OK[s]
            bad = [x for x in v if not lo <= x <= hi]
            if bad:
                err.append(f"{s} prices out of range: {bad[:5]}")
            med = sorted(v)[len(v) // 2]
            far = sorted({x for x in v if abs(x - med) > SPAN[s]})
            if far:
                warn.append(f"{s} levels far from the plan's median {med:g}: {far[:5]} (shorthand resolved to the wrong hundred?)")
    if ZONE_MISMATCH_IS_ERROR:
        err, zone = err + zone, []
    return err, warn, info, zone


if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]:
        e, w, i, z = check(f)
        print(f"{f}: {'OK' if not e else 'ERRORS'}" + (f" ({len(w)} warnings)" if w else "") + (f" ({len(z)} ZONE reports)" if z else ""))
        for x in i:
            print("   zone ", x)
        for x in e:
            print("   ERROR", x)
        for x in z:
            print("   ZONE ", x)
        for x in w:
            print("   warn ", x)
        bad += bool(e)
    sys.exit(1 if bad else 0)
