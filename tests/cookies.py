#!/usr/bin/env python3
"""Dependency-free checks for the matcha cookies page and the dessert nav on both pages."""
import hashlib
import re
import struct
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
read = lambda name: (ROOT / name).read_text(encoding="utf-8")
sha = lambda data: hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()
INDEX, PAGE, CSS = read("index.html"), read("matcha-cookies.html"), read("styles.css")

SOURCE = "https://justinesnacks.com/matcha-cookies/"
# Fixture: the current (2026) recipe card of SOURCE, verbatim except the site owner's bake time (source: 10-12 minutes)
# and portion (source: 15 equal balls, about 85 grams each).
# The page's 2021 "Old Version" is not used.
INGREDIENTS = [
    "1 cup (226g) unsalted butter",
    "2 tablespoons (32g) whole milk",
    "2 large eggs",
    "3/4 cup (150g) densely packed dark brown sugar",
    "3/4 cup and 1 tablespoon (180g) granulated sugar",
    "2 cups and 2 tablespoons (300g) all-purpose flour",
    "1/4 cup (30g) matcha powder",
    "1 teaspoon Diamond Crystal kosher salt",
    "1/2 teaspoon baking soda",
    "1 teaspoon baking powder",
    "1 1/2 cups (270g) chopped white chocolate",
]
METHOD = [
    "Either on the stove or in the microwave, melt 1 cup of butter in a large bowl until just melted, but not hot. "
    "(Ideally you want some of it still not fully melted and you can whisk it in with the rest of the butter to melt "
    "into a nice milky texture).",
    "Whisk in the 32g of milk. Crack in two eggs and mix. Add 150 grams of brown sugar and 180 grams of granulated "
    "sugar and whisk until combined.",
    "In a medium bowl to the side, whisk together 300 grams flour, 30 grams matcha powder, 1 teaspoon kosher salt, "
    "1/2 teaspoon baking soda, and 1 teaspoon baking powder. Add this to the wet ingredients in two batches and mix "
    "into a dough. Fold in 270 grams of white chocolate, reserving about 1/4 cup for toppings.",
    "Scoop the dough into balls, 50 grams each.",
    "Place these in the fridge to chill while you preheat the oven to 350F convection (375°F standard).",
    "When you are ready to bake, place the cookies on a parchment lined baking sheet. Press a few pieces of white "
    "chocolate into each cookie, then bake for 15-17 minutes.",
    "When the cookies are done, give the sheet pan a smack on the counter to help them flatten. Let them cool for "
    "15 minutes before transferring off the baking sheet, then enjoy!",
]
HERO = ("assets/matcha-cookies.webp", (1100, 1375))
# (index into METHOD, src, size, caption)
PROCESS = [
    (1, "assets/cookies-wet.webp", (819, 1024), "Wet ingredients whisked together"),
    (2, "assets/cookies-dry.webp", (819, 1024), "Dry ingredients, before whisking"),
    (5, "assets/cookies-dough.webp", (819, 1024), "Dough balls on a parchment-lined baking sheet"),
]
OLD_2021 = ["cornstarch", "400°f", "8 servings", "75 g", "12-14 minutes", "use a mixer"]
NO_CLAIMS = ["©", "copyright", "all rights reserved", "licensed", "creative commons", "public domain"]

# Frozen before this change; the dessert nav and the appended CSS are the only edits to existing files.
UNCHANGED = {
    ".nojekyll": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "assets/cake.webp": "b3229dd4d1960d93ddbcc68f9911812daaea0940ce1c123767a81c73c78ee7c2",
    "assets/cooling-cake.webp": "8c1134fbab7929c4a5108407aaf3f7bc8a52fde077ab6d9f7d9e7f6ccad7b081",
    "assets/egg-yolk-mixture.webp": "b3c27395b0d4c3ad189028206012ecf5a26a3d6c8b692ba065322e2e54805a1e",
    "assets/finished-cake.webp": "7c1ce27c7f2bf32c4601102a8902be12f1823a750c327ebbda443bb198651e61",
    "assets/fonts/JetBrainsMono-OFL.txt": "b2fe5e8987594e9ffd1d2ca52a2f5d73eb8335243893c5d6254b5ad69269591d",
    "assets/fonts/JetBrainsMono.ttf": "48715a42ec242c21e9f02692891e147d022299a52e48d5e413e1a942193ffeda",
    "assets/fonts/Newsreader-Italic.ttf": "796668611f80b64d5adf182fde3b6f29ed83b4e7cbec7b96937e84ac01364792",
    "assets/fonts/Newsreader-OFL.txt": "fdfad38143ec470553cae82a1e45320bdd1b9ec70415d37bd0171051d8a4ded8",
    "assets/fonts/Newsreader.ttf": "8a08d13f8a6c0d51be379a60af84f945f65369a67e509ee3c3bdcc421254d7c1",
    "assets/matcha-batter.webp": "a32b6e3b0850b92e154923438de7fc25606e0cc96a6f08e68d2d9c59ee04e7ed",
    "assets/whipped-egg-whites.webp": "a40fe27ac64d9db3096c2d45089fd87625e12e56742d55cb1a1177d80030544e",
    "favicon.svg": "fc560f899917325a138a7c140f6fad0f8677fb77625819c3dcd570d8142b07fd",
    "showcase.js": "b62bda648dfd7dc753cd51e1bb6ce052fbbe3873f7131a89805d3dc8a63bc461",
    "tests/static.py": "379537ad4ddc2a141b9eec358e0867f18ac2681a70b673d1cceaf17e10120b9f",
}
INDEX_BEFORE = "fd7976597db5e12ab7d1372155b22250fa05341be58e153e1b4a965e461e4b98"
CSS_BEFORE = "071064e103c8a94543194a40b5ebae009f79149cd72c8831f1f474bbc67f4ead"
CSS_MARKER = "/* Dessert nav, on both pages: "
NAV_RE = r'  <div class="dessert-nav" role="navigation" aria-label="Desserts">\n.*?\n  </div>\n'


class Page(HTMLParser):
    """Tags in order, plus the text of each <li> per section id; figure captions are kept apart."""
    def __init__(self, html):
        super().__init__()
        self.tags, self.items, self.figures = [], {}, []
        self.section, self.li, self.figure = None, None, None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if tag == "section":
            self.section = attrs.get("id")
        if tag == "li":
            self.li = len(self.items.setdefault(self.section, []))
            self.items[self.section].append("")
        if tag == "figure" and self.li is not None:
            self.figure = {"step": self.li, "text": self.items[self.section][self.li], "caption": ""}
        if tag == "img" and self.figure:
            self.figure["img"] = attrs

    def handle_endtag(self, tag):
        if tag == "li":
            self.li = None
        if tag == "figure" and self.figure:
            self.figures.append(self.figure)
            self.figure = None

    def handle_data(self, data):
        if self.figure:
            self.figure["caption"] += data
        elif self.li is not None:
            self.items[self.section][self.li] += data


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

# Existing files: byte-identical, except the one nav block in index.html and CSS appended after the original.
for name, digest in UNCHANGED.items():
    assert sha((ROOT / name).read_bytes()) == digest, f"changed: {name}"
assert len(re.findall(NAV_RE, INDEX, re.S)) == 1, "index.html needs exactly one dessert nav block"
assert sha(re.sub(NAV_RE, "", INDEX, flags=re.S)) == INDEX_BEFORE, "index.html changed beyond the dessert nav"
assert CSS.count(CSS_MARKER) == 1 and sha(CSS[:CSS.index(CSS_MARKER)]) == CSS_BEFORE, "original CSS changed"
ADDED_CSS = CSS[CSS.index(CSS_MARKER):]

# Dessert nav: left and right links on each page, both to the other page, named by destination.
for html, own, other, href in [(INDEX, "Matcha Chiffon Cake", "Matcha Cookies", "matcha-cookies.html"),
                               (PAGE, "Matcha Cookies", "Matcha Chiffon Cake", "index.html")]:
    nav = re.findall(NAV_RE, html, re.S)
    assert len(nav) == 1, own
    assert re.search(r'<header class="masthead">\s*<h1>' + own + r"</h1>\n" + re.escape(nav[0]) + r"</header>", html), own
    links = re.findall(r'<a href="([^"]+)" aria-label="([^"]+)">(.)</a>', nav[0])
    assert links == [(href, f"Previous dessert: {other}", "←"), (href, f"Next dessert: {other}", "→")], links
    assert (ROOT / href).is_file()
    assert html.index('class="dessert-nav"') < html.index('class="hero"')
for needle in [".dessert-nav a {", "min-width: 44px", "min-height: 44px"]:
    assert needle in ADDED_CSS, needle
assert re.search(r"@media print \{[^}]*\.dessert-nav \{ display: none; \}", ADDED_CSS)
assert all(rule.startswith((".dessert-nav", "@media", "}")) for rule in re.findall(r"^\S[^\n]*", ADDED_CSS, re.M)[1:]), \
    "appended CSS must only use the new .dessert-nav selectors"

# Cookies page: exact source recipe, in order.
page = Page(PAGE)
assert [clean(i) for i in page.items["ingredients"]] == INGREDIENTS, page.items["ingredients"]
assert [clean(i) for i in page.items["method"]] == METHOD, page.items["method"]
assert sum(t == "ol" for t, a in page.tags) == 1 and sum(t == "li" for t, a in page.tags) == len(INGREDIENTS) + len(METHOD)

text = clean(re.sub(r"<[^>]+>", " ", PAGE)).lower()
for fact in ["portion 50 grams each", "350°f convection", "375°f standard", "15–17 minutes",
             "15 minutes on the baking sheet"]:
    assert fact in text, f"summary is missing: {fact}"
for gone in ["85 grams", "15 cookies", "15 equal balls", "Makes"]:
    assert gone not in PAGE, f"obsolete portion or yield: {gone}"
assert "baked 15–17 minutes" in PAGE and not re.search("10[-–]12", PAGE), "bake time must be 15–17 everywhere"
for word in OLD_2021 + NO_CLAIMS:
    assert word not in text, f"not from the current recipe / no rights claim: {word}"

# Photos: dominant hero first, then step photos inside the matching method steps, in source order.
imgs = [a for t, a in page.tags if t == "img"]
hero = imgs[0]
assert (hero["src"], (int(hero["width"]), int(hero["height"]))) == HERO and hero["alt"]
assert hero["fetchpriority"] == "high" and hero["loading"] == "eager"
assert [a["src"] for a in imgs] == [HERO[0]] + [p[1] for p in PROCESS]
assert len(page.figures) == len(PROCESS)
for fig, (step, src, size, caption) in zip(page.figures, PROCESS):
    assert fig["step"] == step and clean(fig["text"]) == METHOD[step], (src, fig)
    assert clean(fig["caption"]) == caption, (src, fig["caption"])
    a = fig["img"]
    assert a["src"] == src and a["alt"], a
    assert ((int(a["width"]), int(a["height"])), a["loading"], a["decoding"]) == (size, "lazy", "async"), a
for src, size in [HERO] + [(p[1], p[2]) for p in PROCESS]:
    assert webp_size(ROOT / src) == size, src

# Attribution: source-linked author and photographer credit, no ownership claim.
assert f'<a href="{SOURCE}">' in PAGE
for credit in ["Justine Doiron", "Justine Snacks", "Photos: Justine Doiron"]:
    assert credit in PAGE, credit

# Same showcase pattern as index.html, so the unchanged showcase.js handles #recipe and print.
order = [PAGE.index(s) for s in ("<h1>", 'class="hero"', '<details class="recipe-toggle">', "<summary>View recipe</summary>",
                                 'href="#recipe"', "window.print()", 'class="intro"', 'id="recipe"', "<footer>", "</details>")]
assert order == sorted(order), order
assert PAGE.count("<details") == 1 and "<details open" not in PAGE and PAGE.count("<summary") == 1
assert PAGE.count('id="recipe"') == 1 and PAGE.count("<button") == 1
assert '<script src="showcase.js" defer></script>' in PAGE and '<link rel="stylesheet" href="styles.css">' in PAGE
assert '<meta name="theme-color" content="#0f0c09">' in PAGE and '<link rel="icon" href="favicon.svg"' in PAGE
assert '<html lang="en">' in PAGE and '<meta name="viewport"' in PAGE

for ref in [a[k] for t, a in page.tags for k in ("src", "href") if k in a and t != "meta" and a.get("rel") != "canonical"]:
    if ref.startswith("#") or ref == SOURCE:
        continue
    assert not re.match(r"[a-z]+:|/", ref), f"not a relative reference: {ref}"
    assert (ROOT / ref).is_file(), f"missing asset: {ref}"

README = read("README.md")
for needle in ["python3 tests/cookies.py", SOURCE, "Justine Doiron"]:
    assert needle in README, needle

print("ok")
