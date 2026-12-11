"""Check that every paragraph of the email (minus boilerplate) is in the PDF.

Usage: python3 kindle/tools/check_text.py MSG_JSON PDF      (exit 1 if a paragraph is missing)
"""
import json, re, sys, os, pypdfium2 as p
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import is_boiler, LIST_HEAD, LIST_NOISE

msg = json.load(open(sys.argv[1])); d = p.PdfDocument(sys.argv[2])
pages = []
for i in range(len(d)):
    t = d[i].get_textpage().get_text_range().strip()
    t = re.sub(r"\d+ / \d+\s*$", "", t).strip()                      # page number
    if i and t.startswith("PharmD "):                                  # running head
        t = t.split("\n", 1)[1] if "\n" in t else ""
    pages.append(t)
norm = lambda s: re.sub(r"[^a-z0-9]+", "", s.lower().replace("’", "'"))
P = norm(" ".join(pages))
txt = msg["plaintextBody"].split("Unsubscribe")[0]
paras = [l.strip() for l in txt.split("\n") if l.strip()]
skip = lambda q: is_boiler(q) or LIST_HEAD.match(q) or q.lower().startswith(LIST_NOISE) \
    or q.lower().startswith("bold/asterisked levels")
content = [q for q in paras if not skip(q)]
miss = []
for q in content:
    core = re.sub(r"\[ https?://[^\]]+\]", "", q)
    if norm(core) and norm(core) not in P:
        miss.append(q)
links = [m for m in miss if "[ http" in m]            # link-only lines are left out on purpose
real = [m for m in miss if "[ http" not in m]
print(f"content paragraphs: {len(content)}  missing: {len(real)}  link-only lines left out: {len(links)}")
for m in real:
    print("  MISSING:", m[:140])
for m in links:
    print("  link line (check it is only a link):", m[:100])
sys.exit(1 if real else 0)
