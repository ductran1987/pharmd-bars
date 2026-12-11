# Kindle Scribe PDF of a PharmD letter (Part B of the daily and weekly tasks)

Duc reads every PharmD letter on his Kindle Scribe (11-inch, black and white). Part B makes that PDF:
the whole letter, his pictures, and black-and-white charts under each section that mark every level the
text names. Duc approved this format on 12/11/2026. Keep the style of the two examples:

- `kindle/examples/daily_2026-12-11.json`  (Friday 12/11 plan, 12 charts)
- `kindle/examples/weekly_2026-12-06.json` (week of 12/6, 10 charts)

Read both examples before you write a spec.

## Rules that never change

1. Part B changes nothing that Part A does. Work only in `/tmp/kindle` with your own clone of the repo
   (`/tmp/kindle/repo`). Never commit, push, or edit a repo file. Never touch Part A's clone.
2. The whole letter goes in. The builder drops only the boilerplate listed in `kindle/tools/common.py`.
   Never summarize, shorten or reword his text.
3. Every number on a chart comes from the letter (or the weekly plan file `plans/weekly-<Sunday>.json`),
   written as he writes it. Numbers that you take from the bars (an RTH high/low, single-print edges,
   a range edge) go in `_derived` with the reason. Never invent a level.
4. A tag says, in plain words, what HE says about the level (at most about 30 characters):
   "spike base: reclaim first", "LAAF watch", "last line of defense". No advice of your own.
5. Black and white only. Use the level kinds below.

## Steps

1. Setup:
   `mkdir -p /tmp/kindle/fig && git clone --depth 1 https://github.com/Ductran1987/pharmd-bars /tmp/kindle/repo`
   `pip install --break-system-packages -q pandas numpy matplotlib weasyprint beautifulsoup4 pypdfium2 pillow`
   Run every command below from `/tmp/kindle/repo`.
2. Letter HTML: `mcp__Gmail__get_message` with the letter's message id and `messageFormat` FULL_CONTENT.
   The result is too large, so the tool saves it to a file and tells you the path. Copy that file to
   `/tmp/kindle/msg.json` (JSON with `htmlBody` and `plaintextBody`). If the result comes back inline
   instead, write it to that file yourself, unchanged. Read the letter's full plain text.
3. Bars: `python3 kindle/tools/facts.py SESSION_DATE` (daily: the RTH day before the plan date, for example
   Thursday for Friday's plan; weekly: the Friday before the week). If the newest bar is older than
   SESSION_DATE 17:00 ET, refresh once:
   `gh api -X POST repos/Ductran1987/pharmd-bars/actions/workflows/Bars.yml/dispatches -f ref=main`,
   wait 150 seconds, `git pull`, and run facts.py again.
4. Contract check: compare 2 to 4 prices that the letter gives as facts (that day's RTH low or high, the
   opening-range low, the spike base, single prints, the week's high or low, Friday's low) with facts.py.
   They must match within 0.25.
   Around a quarterly roll (for example the week of 12/13/2026, ESZ6 -> ESH7) the letter and the bars can
   be on different contracts. Then every fact is off by about the same roll-sized amount (ES about 40-80,
   NQ about 200-400 points; the differences agree within about 1 ES point or 4 NQ points). Fix it so:
   - If `bars/contracts/<contract>_5m.csv` exists and has the session, set `KINDLE_CONTRACT_ES=ESH7`
     (or `_NQ`) for every command.
   - Otherwise shift the bars onto the letter's contract: `KINDLE_SHIFT_ES=<offset>` (and/or `_NQ`), the
     offset = letter price minus bar price. If the bar file has already switched to the new contract at a
     time T (a jump at a Sunday open; see `contracts.py` YF_SEGMENTS), use `KINDLE_SHIFT_ES="<offset>@<T ET>"`
     so only the older bars move. Set it for every command (facts, charts, builder).
   Run facts.py again: the facts must now match within about 1 ES point or 4 NQ points. Add to every chart
   subtitle "Bars shifted +<offset> to <contract> (approx.)" and say it in the report.
   If the facts do not agree, or the bars are still old after the refresh: build the PDF with no charts
   (`"_sections": {}`) and say why in the report.
5. Write the spec `/tmp/kindle/spec.json` (see below). Use facts.py output for times, single prints and
   ranges.
6. Draw: `python3 kindle/tools/legend.py /tmp/kindle/fig/legend.png` and
   `python3 kindle/tools/charts.py /tmp/kindle/spec.json /tmp/kindle/fig`.
7. Numbers: `python3 kindle/tools/check_levels.py /tmp/kindle/spec.json /tmp/kindle/msg.json plans/weekly-<Sunday>.json`
   must end with "untraced numbers: 0". Fix the spec (or add a true bar fact to `_derived`).
8. Build: `python3 kindle/tools/build_pdf.py /tmp/kindle/msg.json /tmp/kindle/spec.json /tmp/kindle/fig "/tmp/kindle/NAME"`.
   A "WARNING: no heading found" line means a `_sections` key does not match a heading: fix and build again.
9. Text: `python3 kindle/tools/check_text.py /tmp/kindle/msg.json "/tmp/kindle/NAME"` must say "missing: 0".
   Check that each "link line" it lists is only a link.
10. Look: render each page that has a chart (pypdfium2, scale 1.6, one PNG per page) and look at every one.
    Fix labels that overlap or are cut off, empty charts, a level at the wrong place, a chart in the wrong
    section. Draw and build again after a fix.
11. Upload to the Drive folder "PharmD Charts (Kindle)" (id `1BIK2hVboIAiaJclVv-V7aqfZzEvHLLQT`):
    `mcp__Google_Drive__create_file` with title NAME, parentId that id, contentMimeType application/pdf,
    disableConversionToGoogleType true, and base64Content set to the file reference
    `sha256:<sha256sum of the file>:/tmp/kindle/NAME` (the app fills in the bytes; never paste base64).

NAME:
- Daily: `<Weekday> ES and NQ Trading Plan - <Mon D YYYY> - charts (Scribe).pdf` for the PLAN date,
  for example `Friday ES and NQ Trading Plan - Dec 11 2026 - charts (Scribe).pdf`.
- Weekly: `Weekly Plan - Week of <Mon D YYYY> - charts (Scribe).pdf` for the Sunday that starts the week,
  for example `Weekly Plan - Week of Dec 6 2026 - charts (Scribe).pdf`.

If a step fails after the letter is saved, still try to build and upload a PDF with no charts, so Duc can
read the letter, and say what failed.

## The spec

A JSON object. Keys that start with `_` are settings. Every other key is one figure (one PNG; the key is
its name).

- `_kind`: `"daily"` or `"weekly"`.
- `_sections`: `{heading: [figure names]}`. Headings as the builder writes them: `Levels`, `Commentary`
  (or `COMMENTARY`), `ES`, `NQ`, `ES · Trading Lower`, `ES · Trading Higher`, `NQ · Trading Lower`,
  `NQ · Trading Higher`, `TRADES` (case does not matter). A figure goes just before the first paragraph of
  its section that names a price. `Levels`: after the levels table. `TRADES`: before the first
  "Specific Setups" heading.
- `_derived`: `[{"value": 7273.75, "why": "Thu RTH high (bars)"}]`.
- A figure: `{"panels": [ONE panel]}`.

Panel keys:
- `title` (at most about 70 characters), `subtitle` (at most about 110 characters; say what the reader sees:
  "Hatched = single prints", "Bars above 7,250 are cut off").
- `chart`: `"tpo"` (one RTH session in 30-minute periods A-M, with a TPO profile) or `"bars"`.
- `sym`: `"ES"` or `"NQ"`. `tf` (bars only): `5m`, `30m`, `1h`, `4h`, `1d`, `1w`.
- `start`, `end`: ET, `"YYYY-MM-DD HH:MM"`. `day` (tpo only): the RTH date.
- `height`: plot height in mm (58 to 118). `ylim`: `[low, high]` (optional). `after`: the letter's send
  time in ET (a "letter out" line on intraday charts).
- `vp`: volume profiles in a column right of the bars:
  `[{"label": "this\nweek", "start": ..., "end": ...}]`. `vp_row`: row size (ES 1-2, NQ 5-10; a whole
  year: ES 5, NQ 20). `vp_w`: mm per profile (11-16).
- `vwap`: `[{"start": "2026-01-01 18:00", "label": "YTD VWAP (approx.)"}]` (an anchored VWAP curve).
- `row` (tpo only): TPO profile row size (ES 1.0, NQ 4.0).
- `levels`, `boxes` (below).

A level: `{"lo", "hi" (optional), "kind", "txt" (optional label text; add "*" for his starred levels),
"tag", "from" (ET time where the level was made: the band starts there), "period" (tpo: the period letter
that made it), "badge" (a setup grade such as "A-"), "label": false (draw it but no label),
"fit": false (keep it out of the y-range: it shows as an arrow label)}`.

| kind | looks like | use for |
|---|---|---|
| `daily` | grey band | levels in tonight's daily list |
| `weekly` | dashed band | levels in the weekly list |
| `singles` | hatched band | single prints (use `period`) |
| `line` | thick line | one key price: spike base, OR low, a LAAF price |
| `ref` | dotted line | reference prices: RTH high/low, prior lows/highs, opens |
| `minor` | dotted pair | minor supply or demand |
| `setup` | thick box + black badge | a graded trade setup (`badge` = his grade, tag "was X" if he changed it) |
| `range` | light band | a range or zone he names: this week's range, a rectangle |

A box: `{"from", "to" (optional), "lo", "hi", "label", "style": "dotted" | "dashed" | "solid",
"label_pos": "top" | "bottom"}` for a structure over a time span (mother bar, balance, rectangle).

## Which charts

Start from the examples and fit them to what tonight's letter talks about. Skip a figure if its section
is missing; add one if a section talks about something no figure shows.

Daily letter (12 figures):
- Levels: `levels-ES`, `levels-NQ`: 1h bars of the week so far, the new daily levels, and that day's
  RTH high and low as `ref`.
- Commentary: `commentary-ES`, `commentary-NQ`: daily bars of about 6 weeks with the ranges and balances
  he names, and weekly volume profiles (since the balance began, last week, this week) when he talks
  about value or volume.
- ES / NQ under PRICE: `es_price`, `nq_price`: the tpo chart of the session he describes, with the single
  prints from facts.py (hatched, with `period`), OR low, spike base, RTH high/low, and every level in
  that section.
- Trading Lower: `es_lower`, `nq_lower`: 4h bars back to the oldest structure he names, a volume profile
  over the same span, and every level below.
- Trading Higher: `es_higher`, `nq_higher`: 5m bars from that session's open to now, every level above.
- TRADES: `trades-ES`, `trades-NQ`: 30m bars of the last two sessions; each setup as `setup` with its
  badge; the low/high and spike base that the framework uses.

Weekly letter (10 figures):
- Levels: `levels-ES`, `levels-NQ`: 4h bars since the start of the current structure (2-3 weeks) with
  EVERY list level (`weekly`) and volume profiles (the whole span, last week).
- Commentary: `commentary-ES`, `commentary-NQ`: weekly bars (`1w`) of the year with the year's volume
  profile, the YTD VWAP (and any other VWAP he names), and the big boxes he names.
- ES / NQ: `es_week`, `nq_week`: 1h bars of last week with last week's volume profile.
- Trading Higher / Lower: 4h bars since the structure start with that section's levels; a volume
  profile on the lower ones.
