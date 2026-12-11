"""Every number drawn on a chart must come from the letter, the weekly plan file, or the spec's _derived list.

Usage: python3 kindle/tools/check_levels.py SPEC_JSON MSG_JSON [WEEKLY_PLAN_JSON]   (exit 1 if a number is untraced)
_derived: [{"value": 7273.75, "why": "Thu RTH high (bars)"}, ...] for numbers taken from the bars (RTH high/low,
computed single-print edges, etc.).
"""
import json, re, sys

spec = json.load(open(sys.argv[1])); msg = json.load(open(sys.argv[2]))
text = (msg.get("plaintextBody") or "").replace("–", "-")
weekly = open(sys.argv[3]).read() if len(sys.argv) > 3 else ""
known = set(re.findall(r"\d{4,5}(?:\.\d+)?", text)) | set(re.findall(r"\d{4,5}(?:\.\d+)?", weekly))
derived = {float(d["value"]) for d in spec.get("_derived", [])}


def ok(v):
    v = float(v)
    short = f"{v:.2f}".rstrip("0").rstrip(".")
    forms = {short, f"{v:.2f}", f"{v:.1f}", f"{v:.0f}" if v == int(v) else short}
    return bool(forms & known) or v in derived


bad = []
for name, fs in spec.items():
    if name.startswith("_"):
        continue
    for pn in fs["panels"]:
        for lv in pn.get("levels", []):
            for v in {lv["lo"], lv.get("hi", lv["lo"])}:
                if not ok(v):
                    bad.append((name, v, lv.get("tag", "")))
        for b in pn.get("boxes", []):
            for v in (b["lo"], b["hi"]):
                if not ok(v):
                    bad.append((name, v, b.get("label", "box")))
for b in bad:
    print(f"UNTRACED {b[0]}: {float(b[1]):.2f} ({b[2]})")
print(f"untraced numbers: {len(bad)}")
sys.exit(1 if bad else 0)
