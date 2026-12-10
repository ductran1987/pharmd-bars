# Writing the LIVE daily plan file: plans/plan-YYYY-MM-DD.json

Written 2026-12-10 for the scheduled task "PharmD daily letter → plan file". Before that date Duc said "Update" in his
"Trade plan approval" chat and that chat wrote this file. The format below is the one that chat used since November 2026.
The newest `plans/plan-*.json` files are the worked examples: read the last three before you write one.

(`plans/TRANSCRIBE.md` + `plans/validate.py` are the OLD archive format, status "transcribed". Do not use them for a new
day. Its rules on full prices and on which trades count still hold and are repeated here.)

## Who reads the file (so you know what matters)

| Reader | What it reads |
|---|---|
| live.py / ZoneGate on Duc's PC | every trade → an entry zone. It reads the TEXT of `name`, `gate`, `tgt`, `stop` (see "How ZoneGate reads a trade"). ZoneGate lets Duc enter only at these zones, with real money. |
| planwatch (PC) | `trades`, `levels`, `brief.levels`, `atr5`: levels for the daily / weekly switch and the charts |
| TradeDesk web app (PC, `webapp/planpull.py`) | `bias`, `notes`, `wildcard`, `brief` (happened / pivot / higher / lower / levels), `trades` (name, dir, tag, gate, tgt, stop, quote) |

Nothing else is written by this job: no review page, no charts, no weekly files.

## The letter and the date

- Gmail: `from:pharmdks@substack.com newer_than:3d`, plain text. The daily letter's title is now
  "<Weekday>'s ES & NQ Trading Plan | <Month D, YYYY>" (seen 12/9 and 12/10; before that "Market Analysis and Trades
  for M/D"). The wording changes: the daily letter is the one that gives the graded ES and NQ trades for ONE trading
  day. The weekly letter ("Market Analysis for the Week …"), essays (for example "Just Because It Reclaimed …") and
  "New thread from PharmD_KS" mails are NOT this job.
- Plan date = the date in the title (the letter is sent the afternoon or evening before; Monday's letter comes on the
  weekend). If that M/D is a weekend day, a holiday or a clear typo, use the next trading day and say so in `notes`.
  A two-day title → the first trading day it covers; say so in `notes`.
- One file per day. If `plans/plan-<date>.json` exists already, do not write it again.

## The file

```
{
 "source": "pharmdks",
 "date": "YYYY-MM-DD",
 "status": "draft",
 "notes":    "<events and oddities of the day in one short paragraph: FOMC / CPI / holiday / contract roll / 'his charts are not in the email text'. '' if none>",
 "bias":     "<his overall read, 2-5 sentences, his own key phrases in single quotes>",
 "wildcard": "<the thing that changes the day: the big if/then, with the levels>",
 "brief": [ {ES block}, {NQ block} ],
 "trades": [ ... ES trades, then NQ trades ... ]
}
```
`atr5`, `stop_floor`, every trade's `risk` block and `levels.stop` / `levels.be` are added by `risk.py` (see "Steps"). Do
not write them by hand.

### brief block (one for ES, then one for NQ)
```
{ "instrument": "ES",
  "happened": "<what the last session did, from the letter's own recap: ranges, highs / lows with their prices, what held and what failed>",
  "pivot":    "<the area the day turns on, in his words>",
  "higher":   "<his 'trading higher' path as steps: A → B → C, with every level as full prices>",
  "lower":    "<his 'trading lower' path the same way>",
  "levels": [ {"p": [lo, hi] or [price], "label": "<short label>", "kind": "up" | "down" | "pivot" | "ref", "strong": true}, ... ] }
```
- `levels`: every level he names for that instrument, from the HIGHEST price down to the lowest.
- `kind`: `up` = a level above the pivot area on the way up; `down` = one below on the way down; `pivot` = the area(s)
  the day turns on; `ref` = a reference price (a day's high / low, an overnight high, a single print) that is not one
  of his listed zones.
- `label`: where it comes from first ("weekly", "daily", "weekly*" when he stars it), then " · " and a few words
  ("weekly · splits the week's range", "Fri low = last wk RTH low", "BOX TOP · Mon 7277 · LAAF short A/A-").
- `"strong": true` only on the levels he calls key / major / line in the sand; leave the key out otherwise.
- Use only what the letter says. Do not look up prices he does not give.

### trade
```
{ "id": "es1", "instrument": "ES",
  "name": "LAAF of Monday's high 7277",
  "dir": "short",
  "tag": "B- · needs a fresh loss of 7264-7269 AND 7240-7247 to continue",
  "gate": "look above and fail of Mon high 7277 and/or a failed reclaim of last week's low 7278.25",
  "tgt":  "7264-7269 → 7240-7247",
  "stop": "firm reclaim of Mon high and last week's low → 7308-7322",
  "quote": "<his sentence(s) for this trade, VERBATIM, grade included>",
  "unsure": false,
  "decision": null,
  "levels": { "gate": [7277, 7278.25], "tgt": [[7264, 7269], [7240, 7247]], "invalid": [7308] } }
```
- **Which trades.** Every trade in his TRADES section (ES and NQ only; skip gold, SPY, QQQ, YM), in the letter's order:
  ES trades first (`es1`, `es2`, …), then NQ (`nq1`, …). Include a conditional trade that names a level. If he only
  says trades are "implied" by the commentary and names the standard ones (box top / box bottom, breakout / breakdown),
  write those with `"unsure": true` on the ones he does not grade. If there are none at all: `"trades": []`.
- **Full prices everywhere.** He abbreviates ("49-52" where prices are 77xx = 7749-7752; "639-669" in NQ = 30639-30669).
  Resolve from the nearest full price in the same letter and write the FULL price in every text field and number.
- `name`: the trade in a few words WITH its level as full prices: "LBAF of Monday's low 7209.5", "LAAF of 7308-7322",
  "Hold / LBAF of 26504-26569", "Fail / LAAF of 7240-7247", "Persistent weakness below 7388-7396",
  "Upside break of the box with continuation".
- `dir`: long for a long / LBAF / hold / reclaim trade; short for a short / LAAF / fail / weakness trade.
- `tag`: his grade exactly as written ("B/B+", "A/A-", "C+/B-"), then " · " and his main condition or remark in a few
  words. No grade given: "no grade · <his words>".
- `gate`: what must happen, in plain words, with full prices: "look below and fail of Mon low 7209.5 (poor low)".
- `tgt`: the targets nearest first, joined by " → ", full prices: "7214-7223 → 7240-7247". If he gives no target for
  the trade, take the first level in the trade's direction from his trading higher / lower commentary.
- `stop`: what makes the trade wrong, in his words, and where price goes then: "break of the low with continuation →
  7177-7182". This is his invalidation, not an order.
- `quote`: verbatim. Never change his words.
- `unsure`: true when the trade is implied, ungraded-and-hedged, or you had to read between the lines; else false.
- `decision`: always null. Duc decides; the writer never drops or keeps a trade.
- `levels.gate`: the zone the trade fires from as numbers, `[lo, hi]` (or `[price]` for one price). LBAF / LAAF of a
  day's low / high: from that low / high to the far edge of the zone it sits in or just beyond it, when he names one
  (see the examples); else `[price]`.
- `levels.tgt`: the same targets as `tgt`, as numbers: `[lo, hi]` or a price.
- `levels.invalid`: `[one price]`: the price that proves the trade wrong (from `stop`): for a long it is below the gate,
  for a short above it.
- Do not invent trades, levels or grades. When something is ambiguous take the most literal reading, set
  `"unsure": true` and say what was unclear in `notes`.

## How ZoneGate reads a trade (jev/zones.py on the PC; copied into plans/validate_daily.py)

It does NOT read `levels.gate` first. It reads the text:
- The **zone** = the first price range written in `name`, else in `gate`, that overlaps `levels.gate`. If no written
  range overlaps it (fix of 2026-12-10): the prices written in `name` (else in `gate`) that lie inside `levels.gate`; if
  none: `levels.gate` itself. If no range is written at all: the first full price in `gate`, widened to `levels.gate`
  when the text names both of its ends. So the zone is the plan's own level when the level's prices are in the name.
- **T1 / T2** = the first price or range of the first / second piece of `tgt` (pieces are split at "→").
- **Invalidation** = the first full price in `stop`.
- The word **"hold"** (also "firm support", "firm resistance", "proves to be support / resistance") in `name` or `gate`
  makes it a HOLD trade: ZoneGate can open it without a sweep. Use these words only when the letter says the trade is a
  hold of the zone. **"fish"** = resting orders inside the zone; **"gap up"** = ZoneGate skips the trade. Same rule.

`python3 plans/validate_daily.py plans/plan-<date>.json` prints, for every trade, the zone ZoneGate will build:
```
   zone  es2   long  zone 7209.5-7223  T1 7240.0  T2 7264.0  invalid 7177.0
   ERROR …   -> fix it, run again
   warn  …   -> read it; fix it unless the letter really says so
```
- Fix every **ERROR**.
- Read every **warn**. A "HOLD style" warn is right when the letter says hold; when it does not, change the wording.
- **"ZoneGate's zone … does not touch levels.gate" and "ZoneGate would have NO zone" are ERRORs** (since 2026-12-10,
  Duc: "fix part 2"). Fix the TEXT, not the numbers: put the trade's own level first in `name` as full prices
  ("LBAF of Monday's RTH low 7167 (7149-7167)"), and keep other levels out of the start of `gate`. Never change
  `levels.gate` to fit a wrong zone, never make the zone wider than the level in the letter, and never change `quote`.
  The zone must be the level the LETTER gives for that trade.
- A **gap-up-that-holds** trade (a true gap higher that holds / fails): write the words "gap up" in `name`, with its
  level as full prices. ZoneGate has no rule for this kind of trade and skips it; that is intended.

## Steps

1. Read this file, the last three `plans/plan-*.json`, and the letter (twice).
2. Write `plans/plan-<date>.json` (indent 1, `ensure_ascii=False`).
3. `python3 plans/validate_daily.py plans/plan-<date>.json` until there is no ERROR. Then read the letter once more
   against the "zone" lines: every trade there, right side, right level, right targets, no trade missing.
4. `python3 risk.py plans/plan-<date>.json` adds `atr5`, `stop_floor`, `levels.stop`, `levels.be` and each `risk`
   block from the 5-minute bars in `bars/` (it needs pandas, numpy, matplotlib: `pip install` them if missing). If it
   fails, push the file without these keys and say so: the PC has fallbacks for them.
5. Run the validator once more, commit ONLY `plans/plan-<date>.json`, push to main.
