"""Build the Kindle Scribe PDF of one PharmD letter (daily or weekly).

Usage:
  python3 kindle/tools/build_pdf.py MSG_JSON SPEC_JSON FIG_DIR OUT_PDF

MSG_JSON = the Gmail get_message (FULL_CONTENT) result, saved as JSON (needs htmlBody)
SPEC_JSON = the chart spec; its "_sections" map says which charts go under which heading
FIG_DIR  = the PNGs drawn by charts.py (+ legend.png)
Prints one line with the boilerplate paragraphs that were left out.
"""
import json, re, sys, os, html, urllib.request, urllib.parse, pathlib
from bs4 import BeautifulSoup, NavigableString
from weasyprint import HTML
from PIL import Image, ImageOps

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import PRICE, LIST_NOISE, LIST_HEAD, is_boiler

msg_path, spec_path, figdir, out = sys.argv[1:5]
msg = json.load(open(msg_path))
spec = json.load(open(spec_path))
KIND = spec.get("_kind", "daily")
figdir = os.path.abspath(figdir)
work = pathlib.Path(out).resolve().parent / "build"
work.mkdir(parents=True, exist_ok=True)

soup = BeautifulSoup(msg["htmlBody"], "html.parser")
TITLE = (soup.find("h1") or soup.new_tag("x")).get_text(" ", strip=True) or msg.get("subject", "PharmD letter")
SUB = (soup.find(class_="subtitle") or soup.new_tag("x")).get_text(" ", strip=True)
body = soup.find(class_="body markup")
if body is None:
    raise SystemExit("no 'body markup' element in the letter HTML")

# ------------------------------------------------------------ 1. boilerplate out
removed, star_note = [], None
for el in list(body.find_all(recursive=False)):
    txt = el.get_text(" ", strip=True)
    cls = " ".join(el.get("class") or [])
    if any(k in cls for k in ("subscription-widget", "paywall-jump", "button-wrapper")):
        el.decompose(); continue
    if el.name in ("p", "div", "h2", "h3", "h4") and not txt and not el.find("img"):
        el.decompose(); continue
    if el.name == "p" and txt.lower().startswith("bold/asterisked levels"):
        star_note = txt; el.decompose(); continue
    links = el.find_all("a")
    if el.name == "p" and links and sum(len(a.get_text(strip=True)) for a in links) >= len(txt) - 2 and not PRICE.search(txt):
        removed.append(txt[:60]); el.decompose(); continue          # a paragraph that is only a link
    if is_boiler(txt):
        removed.append(txt[:60]); el.decompose(); continue
for img in body.find_all("img"):
    if int(float(img.get("width") or 999)) <= 40:
        img.decompose()

# ------------------------------------------------------------ 2. his pictures: grey, full contrast
for k, cont in enumerate(body.find_all(class_=re.compile("captioned-image-container"))):
    img = cont.find("img")
    if img is None:
        cont.decompose(); continue
    src = img["src"]
    m = re.search(r"(https%3A%2F%2Fsubstack-post-media[^\s\"'&]+)", src)
    url = urllib.parse.unquote(m.group(1)) if m else src
    path = work / f"pic{k}.jpg"
    try:
        data = urllib.request.urlopen(url, timeout=40).read()
        tmp = work / f"pic{k}.raw"; tmp.write_bytes(data)
        im = ImageOps.grayscale(Image.open(tmp).convert("RGB"))
        im = ImageOps.autocontrast(im, cutoff=1)                    # grey + full contrast (no inversion: his boxes stay readable)
        im.save(path, "JPEG", quality=90)
        fig = soup.new_tag("figure", attrs={"class": "pic"})
        fig.append(soup.new_tag("img", src=str(path)))
        cap = cont.find("figcaption")
        if cap and cap.get_text(strip=True):
            c = soup.new_tag("figcaption"); c.string = cap.get_text(" ", strip=True); fig.append(c)
        cont.replace_with(fig)
    except Exception as e:                                          # keep going; say so in the PDF
        note = soup.new_tag("p", attrs={"class": "small"}); note.string = f"[Picture {k + 1} could not be loaded: {e}]"
        cont.replace_with(note)

# ------------------------------------------------------------ 3. level lists -> one two-column table
kids = list(body.find_all(recursive=False))
lists, cur, first_head = {}, None, None
for el in kids:
    t = el.get_text(" ", strip=True)
    if el.name == "p" and LIST_HEAD.match(t):
        cur = t[:2].upper()
        lists[cur] = {"head": el, "items": []}
        first_head = first_head or el
        continue
    if cur and el.name == "p" and t.lower().startswith(LIST_NOISE):
        el.decompose(); continue
    if cur and el.name == "p" and re.match(r"^\d", t):
        lists[cur]["items"].append((el, t)); continue
    if cur:
        cur = None
if lists:
    h = soup.new_tag("h2", attrs={"class": "flow"}); h.string = "Levels"
    first_head.insert_before(h)
    note = soup.new_tag("p", attrs={"class": "small"})
    note.string = ("Daily levels to add, keep or change tonight. " if KIND == "daily" else "Weekly levels and ranges. ") + \
                  (star_note or "Starred (*) = stronger.")
    first_head.insert_before(note)
    tbl = soup.new_tag("table", attrs={"class": "lv"})
    tr = soup.new_tag("tr")
    for sym in ("ES", "NQ"):
        th = soup.new_tag("th"); th.string = sym; tr.append(th)
    tbl.append(tr)
    for i in range(max(len(v["items"]) for v in lists.values())):
        tr = soup.new_tag("tr")
        for sym in ("ES", "NQ"):
            td = soup.new_tag("td"); items = lists.get(sym, {"items": []})["items"]
            if i < len(items):
                td.string = items[i][1]
            tr.append(td)
        tbl.append(tr)
    first_head.insert_before(tbl)
    for v in lists.values():
        v["head"].decompose()
        for el, _ in v["items"]:
            el.decompose()

# ------------------------------------------------------------ 4. headings
# a short paragraph that is all bold and ends with ":" ("Trading Higher:") is a sub-heading in the weekly letter
for p in body.find_all("p"):
    t = p.get_text(" ", strip=True)
    b = "".join(x.get_text(strip=True) for x in p.find_all(["strong", "b"]))
    if t and len(t) <= 40 and t.endswith(":") and b.replace(" ", "") == t.replace(" ", ""):
        p.name = "h3"
MAJOR = {"COMMENTARY", "PRICE", "TRADES", "LEVELS"}
sym, prev = None, None
for h in body.find_all(["h2", "h3"]):
    t = h.get_text(" ", strip=True).rstrip(":").strip()
    cls = h.get("class") or []
    if t.upper() in MAJOR:
        h.name = "h2"
        sym = None
    if t in ("ES", "NQ"):
        sym = t
        if not (t == "ES" and prev == "PRICE"):
            cls = ["np"]
    elif h.name == "h3" and sym and t in ("Trading Lower", "Trading Higher"):
        t = f"{sym} · {t}"
    h.attrs = {"class": cls} if cls and "flow" in cls or cls == ["np"] else {}
    h.string = t
    prev = t.upper()

for p in body.find_all("p"):
    t = p.get_text(" ", strip=True)
    if re.match(r"^\d{4,5}(\.\d+)?([-–]\d{4,5}(\.\d+)?)?\*?(\s|$)", t) and len(t) < 45:
        p["class"] = "lvline"

# ------------------------------------------------------------ 5. charts under their sections
def chart_figs(names):
    out = []
    for nm in names:
        f = os.path.join(figdir, f"{nm}.png")
        if os.path.exists(f):
            fg = soup.new_tag("figure", attrs={"class": "chart"})
            fg.append(soup.new_tag("img", src=f))
            out.append(fg)
        else:
            print(f"WARNING: chart {nm} has no PNG; skipped")
    return out


SECTIONS = {k.lower(): v for k, v in spec.get("_sections", {}).items()}
els = list(body.find_all(recursive=False))
sections, cur = [], None
for el in els:
    if el.name in ("h2", "h3"):
        cur = {"head": el, "els": []}; sections.append(cur)
    elif cur is not None:
        cur["els"].append(el)
placed = set()
for sec in sections:
    name = sec["head"].get_text(" ", strip=True).lower()
    if name not in SECTIONS or name in placed:
        continue
    placed.add(name)
    figs = chart_figs(SECTIONS[name])
    if name == "levels":
        anchor = body.find("table", class_="lv") or sec["head"]
        for fg in figs:
            anchor.insert_after(fg); anchor = fg
        continue
    target = None
    for el in sec["els"]:
        if el.name in ("p", "ul", "table") and PRICE.search(el.get_text(" ", strip=True)):
            target = el; break
    if name == "trades":
        nxt = sec["head"].find_next_sibling(lambda t: t.name == "h3" and "Specific Setups" in t.get_text())
        target = nxt or target
    for fg in figs:
        (target.insert_before(fg) if target is not None else sec["head"].insert_after(fg))
missing = set(SECTIONS) - placed
if missing:
    print("WARNING: no heading found for sections:", sorted(missing))

# ------------------------------------------------------------ 6. bold every ES/NQ price in running text
for node in list(body.find_all(string=True)):
    if not isinstance(node, NavigableString) or node.parent.name in ("b", "strong", "h2", "h3", "th", "style"):
        continue
    if node.find_parent(["b", "strong", "figure"]):
        continue
    s = str(node)
    if not PRICE.search(s):
        continue
    parts, last = [], 0
    for m in PRICE.finditer(s):
        parts.append(html.escape(s[last:m.start()])); parts.append(f"<b>{html.escape(m.group(1))}</b>"); last = m.end()
    parts.append(html.escape(s[last:]))
    node.replace_with(BeautifulSoup("".join(parts), "html.parser"))

for t in body.find_all(True):
    if t.name == "img":
        t.attrs = {"src": t["src"]}
    elif t.name in ("figure", "p", "table", "h2", "h3") and t.get("class"):
        t.attrs = {"class": t["class"]}
    else:
        t.attrs = {}

# ------------------------------------------------------------ 7. page
def esc(s):
    return html.escape(s)


date_str = msg.get("date", "")
m = re.search(r"(\w+ \d{1,2}, \d{4})", TITLE) or re.search(r"Week of (\d{1,2}/\d{1,2}/\d{4})", TITLE)
import datetime as dt
pdate = None
if m:
    for fmt_ in ("%B %d, %Y", "%m/%d/%Y"):
        try:
            pdate = dt.datetime.strptime(m.group(1), fmt_); break
        except ValueError:
            pass
if KIND == "weekly":
    doc_title = f"PharmD Weekly {pdate:%Y-%m-%d}" if pdate else "PharmD Weekly"
    runhead = f"PharmD weekly · week of {pdate:%-m/%-d}" if pdate else "PharmD weekly"
else:
    doc_title = f"PharmD Daily {pdate:%Y-%m-%d %a}" if pdate else "PharmD Daily"
    runhead = f"PharmD daily · {pdate:%a %-m/%-d}" if pdate else "PharmD daily"

CSS = """
@page { size: 158mm 210mm; margin: 10mm 8mm 11mm 8mm;
  @top-right { content: string(runhead); font: 7pt 'DejaVu Sans'; color: #666; }
  @bottom-center { content: counter(page) " / " counter(pages); font: 8pt 'DejaVu Sans'; color: #555; } }
@page :first { @top-right { content: none; } }
body { font-family: 'DejaVu Serif', serif; font-size: 11.5pt; line-height: 1.45; color: #000; }
.runhead { string-set: runhead content(); display: none; }
h1 { font-family: 'DejaVu Sans'; font-size: 17pt; line-height: 1.2; margin: 0 0 2mm; }
.sub { font-style: italic; font-size: 12pt; margin: 0 0 1.5mm; }
.meta { font-family: 'DejaVu Sans'; font-size: 8.5pt; color: #333; margin: 0 0 4mm; }
h2 { font-family: 'DejaVu Sans'; font-size: 13.5pt; text-transform: uppercase; letter-spacing: 0.05em;
     border-bottom: 1.6pt solid #000; padding-bottom: 1mm; margin: 0 0 3mm; break-before: page; break-after: avoid; }
h2.flow { break-before: auto; margin-top: 4mm; }
h3 { font-family: 'DejaVu Sans'; font-size: 12pt; margin: 4mm 0 2mm; break-after: avoid; }
h3.np { break-before: page; margin-top: 0; }
p { margin: 0 0 2.6mm; orphans: 2; widows: 2; }
p.small { font-family: 'DejaVu Sans'; font-size: 8.5pt; color: #333; }
p.lvline { margin: 0 0 0.6mm 4mm; }
ul, ol { padding-left: 6mm; margin: 0 0 3mm; } li { margin-bottom: 1.6mm; }
figure { margin: 1mm 0 4mm; break-inside: avoid; }
figure.chart img { width: 142mm; display: block; }
figure.pic { text-align: center; } figure.pic img { max-width: 100%; max-height: 85mm; }
figure.key img { width: 142mm; }
figcaption { font-size: 8.5pt; font-style: italic; }
table.lv { border-collapse: collapse; width: 100%; margin: 1mm 0 4mm; break-inside: avoid; font-family: 'DejaVu Sans'; font-size: 10.5pt; }
table.lv th { text-align: left; border-bottom: 1.2pt solid #000; padding: 1mm 2mm; font-size: 11pt; }
table.lv td { padding: 0.8mm 2mm; border-bottom: 0.4pt solid #bbb; vertical-align: top; width: 50%; font-weight: bold; }
.foot { font-family: 'DejaVu Sans'; font-size: 7.5pt; color: #444; margin-top: 4mm; border-top: 0.5pt solid #999; padding-top: 1.5mm; }
"""
lvh = body.find("h2", string="Levels")
key = BeautifulSoup(f"<figure class='key'><img src='{figdir}/legend.png'/></figure>", "html.parser")
if lvh is not None:
    lvh.insert_before(key)
else:
    body.insert(0, key)
foot = (f"<p class='small'>Email of {date_str[:10]} ({date_str[11:16]} UTC). Left out (same in every letter): Discord, "
        f"Starter Kit, indicator and subscribe notes, link-only lines, share buttons. Charts are Claude's markup from the "
        f"letter's own numbers; bars from the pharmd-bars feed; times are Pacific.</p>")
doc = (f"<html><head><meta charset='utf-8'><title>{esc(doc_title)}</title><meta name='author' content='PharmD_KS'>"
       f"<style>{CSS}</style></head><body><div class='runhead'>{esc(runhead)}</div>"
       f"<h1>{esc(TITLE)}</h1><p class='sub'>{esc(SUB)}</p>"
       f"<p class='meta'>PharmD_KS · Kindle Scribe edition · full letter, charts added under each section</p>{foot}"
       f"{body.decode_contents()}</body></html>")
open(work / "letter.html", "w").write(doc)
HTML(string=doc, base_url=str(work)).write_pdf(out)
print("ok", out, "| left out:", removed)
