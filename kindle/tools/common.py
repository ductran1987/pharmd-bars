"""Shared rules for the PharmD Kindle builder: boilerplate to drop and the price pattern."""
import re

# Paragraphs that repeat in every letter (lower-case starts). They are left out of the PDF.
BOILER_STARTS = (
    "view this post on the web", "if you are looking to join the discord", "be sure you have read the starter kit",
    "the weekly post for", "paid content below", "join the discord", "levels - note not all weekly levels",
    "grab the pharmd_ks indicator", "mark each day", "see the following post",
    "if you aren't in the discord", "if you aren’t in the discord", "if you are in the discord please see",
    "add it to your favorites", "subscribe now for", "give a gift subscription",
    "pharmd capital trading with pharmd_ks is a reader-supported",
)
# Lines inside the level lists that are not levels
LIST_NOISE = ("will add higher if needed", "will add lower if needed")
# Headers that start a level list ("ES levels to add/keep/change ...", "ES Levels/Ranges:")
LIST_HEAD = re.compile(r"^(ES|NQ)\s+levels", re.I)

# ES (5000-8999) and NQ (2xxxx) prices, with an optional range and star. Years (2026) never match.
PRICE = re.compile(r"(?<![\d/.,$])((?:[5-8]\d{3}|2\d{4})(?:\.\d{1,2})?\*?"
                   r"(?:\s?[-–]\s?(?:[5-8]\d{3}|2\d{4})(?:\.\d{1,2})?\*?)?)(?![\d/])")


def is_boiler(text):
    t = text.strip().lower()
    return any(t.startswith(k) for k in BOILER_STARTS) or t in ("—", "-", "–")
