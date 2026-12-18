#!/usr/bin/env python3
"""Dependency-free checks for the matcha macarons page."""
import html
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "matcha-macarons.html").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")

SOURCE = "https://tasty.co/recipe/matcha-macarons"
CANONICAL = "https://git.marcuschiu.com/baking/matcha-macarons.html"
# Fixture: the source recipe verbatim, including "Fold until just combined" without a period and "macron".
INGREDIENTS = [
    ("Macaron", ["1 egg white", "¼ cup granulated sugar", "¼ cup almond flour", "⅓ cup powdered sugar",
                 "1 teaspoon matcha"]),
    ("Filling", ["¼ cup cream cheese, room temperature", "½ cup powdered sugar", "1 teaspoon milk"]),
]
METHOD = [
    "In a medium mixing bowl, beat the egg whites with an electric hand mixer on medium speed until soft peaks form. "
    "Add ½ of the granulated sugar and with mixer on high, continue to beat until egg whites are stiff peaks. "
    "Repeat with last ½ of sugar, beating until whites are shiny and fluffy.",
    "Using a fine mesh strainer, sieve the almond flour, powdered sugar, and matcha into the bowl with the egg whites. "
    "Discard any large pieces that remain in the strainer. Fold until just combined",
    "Preheat oven to 300˚F (150˚C).",
    "Fill a piping bag with the macaron mixture and pipe 1½-inch (4 cm) dollops onto a parchment paper-lined baking "
    "sheet. Let the cookies rest until they are no longer wet to the touch and a skin forms on top (can be up to 1 hour).",
    "When the cookies are dry to the touch, bake at 300˚F (150˚C) for 15 minutes.",
    "While resting, make the filling by mixing the cream cheese, powdered sugar and milk in a bowl until smooth. "
    "Transfer to a piping bag and set aside until ready to fill.",
    "Let rest for 10 minutes, or until cool before filling. Pipe the cream cheese mixture on the macron and sandwich "
    "with another one.",
    "Enjoy!",
]
HERO = ("assets/matcha-macarons.webp", (1200, 1200),
        "Three green matcha macarons with white filling, stacked in a pyramid on a light surface.")
NOT_IN_SOURCE = ["tips", "storage", "prep time", "©", "copyright", "all rights reserved", "licensed",
                 "creative commons", "public domain"]


def webp_size(path):
    data = path.read_bytes()[:40]
    assert data[:4] == b"RIFF" and data[8:12] == b"WEBP", f"{path} is not a WebP file"
    if data[12:16] == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    if data[12:16] == b"VP8L":
        bits = struct.unpack("<I", data[21:25])[0]
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    w, h = struct.unpack("<HH", data[26:30])
    return w & 0x3FFF, h & 0x3FFF


clean = lambda s: " ".join(s.split())
section = lambda cls: re.search(rf'<section class="{cls}".*?</section>', PAGE, re.S)[0]

# Exact source recipe: eight ingredient lines in their two groups, eight method steps, in order.
groups = re.findall(r"<h3>(.*?)</h3>\s*<ul>(.*?)</ul>", section("ingredients"), re.S)
assert [(h, [clean(li) for li in re.findall(r"<li>(.*?)</li>", ul, re.S)]) for h, ul in groups] == INGREDIENTS, groups
assert [clean(li) for li in re.findall(r"<li>(.*?)</li>", section("method"), re.S)] == METHOD
assert PAGE.count("<ol>") == 1 and PAGE.count("<li>") == 8 + len(METHOD)

# Summary: source facts only.
text = clean(re.sub(r"<[^>]+>", " ", PAGE)).lower()
for fact in ["yield 9 servings", "oven 300˚f (150˚c)", "bake 15 minutes", "up to 1 hour"]:
    assert fact in text, f"summary is missing: {fact}"
for word in NOT_IN_SOURCE:
    assert word not in text, f"not in the source / no rights claim: {word}"

# One photo, the hero, credited to Tasty; no process photos.
src, size, alt = HERO
assert re.search(rf'<figure class="hero">\s*<img src="{src}" width="{size[0]}" height="{size[1]}" fetchpriority="high" '
                 rf'loading="eager" decoding="async" alt="{re.escape(alt)}">\s*<figcaption>Photo: Tasty</figcaption>'
                 r"\s*</figure>", PAGE)
assert PAGE.count("<img") == 1 and PAGE.count("<figure") == 1
assert webp_size(ROOT / src) == size

# Printable attribution (the .notes section prints) linking the source and both authors.
source = section("notes")
for credit in [f'<a href="{SOURCE}">', "Daiki Nakagawa", "Spencer Kombol", "Tasty"]:
    assert credit in source, credit
assert "Photo: Tasty" in PAGE.split("<footer>")[1]

# Dessert ring, from the collection manifest: ← cookies, → the next page after macarons.
RING = json.loads((ROOT / "tests/collection.json").read_text(encoding="utf-8"))["ring"]
i = [x["filename"] for x in RING].index("matcha-macarons.html")
prev, nxt = RING[i - 1], RING[(i + 1) % len(RING)]
assert prev["filename"] == "matcha-cookies.html"
nav = re.search(r'<div class="dessert-nav" role="navigation" aria-label="Desserts">(.*?)</div>', PAGE, re.S)[1]
assert [(h, html.unescape(label), arrow) for h, label, arrow in
        re.findall(r'<a href="([^"]+)" aria-label="([^"]+)">(.)</a>', nav)] == [
    (prev["filename"], f"Previous dessert: {prev['name']}", "←"),
    (nxt["filename"], f"Next dessert: {nxt['name']}", "→")]

# Showcase pattern: title, photo, then the recipe, always visible, with JavaScript only for the photo tilt.
order = [PAGE.index(s) for s in ("<h1>", 'class="dessert-nav"', 'class="hero"', 'href="#recipe"', "window.print()",
                                 'class="intro"', 'id="recipe"', 'id="source"', "<footer>")]
assert order == sorted(order), order
assert "<details" not in PAGE and "<summary" not in PAGE and "View recipe" not in PAGE and " hidden" not in PAGE
assert PAGE.count('id="recipe"') == 1 and PAGE.count("<button") == 1 and 'onclick="window.print()"' in PAGE
assert PAGE.count("<script") == 1 and '<script src="showcase.js" defer></script>' in PAGE
assert '<link rel="stylesheet" href="styles.css">' in PAGE and PAGE.count("<style") == 0

# Relative, existing assets only: no runtime fetches.
for ref in re.findall(r'(?:src|href)="([^"]+)"', PAGE):
    if ref.startswith("#") or ref in (SOURCE, CANONICAL):
        continue
    assert not re.match(r"[a-z]+:|/", ref), f"not a relative reference: {ref}"
    assert (ROOT / ref).is_file(), f"missing asset: {ref}"

for needle in ["python3 tests/macarons.py", SOURCE, "Daiki Nakagawa", "Spencer Kombol"]:
    assert needle in README, needle

print("ok")
