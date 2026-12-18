#!/usr/bin/env python3
"""Dependency-free checks for all recipe pages and recipes.html against tests/collection.json,
the normalized source fixture: exact recipe text, credits, photos, the ← → ring and the index."""
import html
import json
import re
import struct
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
read = lambda name: (ROOT / name).read_text(encoding="utf-8")
FIXTURE = read("tests/collection.json")
RING, RECIPES = json.loads(FIXTURE)["ring"], json.loads(FIXTURE)["recipes"]
NAMES = [x["filename"] for x in RING]
TAGS = {"html", "head", "meta", "title", "link", "script", "body", "header", "h1", "h2", "h3", "div", "a", "main",
        "figure", "img", "figcaption", "nav", "button", "p", "dl", "dt", "dd", "section", "ul", "ol", "li", "footer", "span"}
PRIVATE = ("/root/", ".hermes", "file:", "local_path", "raw_html", "raw_recipe")
clean = lambda s: " ".join(s.split())


class Page(HTMLParser):
    """h1 text, ids, images, and per section id a list of [heading or "", [li texts]] groups.
    An h3 names the list after it; a <p> in the method section is a source label with no steps."""
    def __init__(self, src):
        super().__init__()
        self.h1, self.ids, self.imgs, self.groups = "", [], [], {}
        self.section, self.tag, self.text, self.named = None, None, "", False
        self.feed(src)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids += [a["id"]] if "id" in a else []
        self.imgs += [a] if tag == "img" else []
        if tag == "section":
            self.section = a.get("id")
        if tag in ("ul", "ol"):
            if not self.named:
                self.groups.setdefault(self.section, []).append(["", []])
            self.named = False
        if tag in ("h1", "h3", "li") or tag == "p" and self.section == "method":
            self.tag, self.text = tag, ""

    def handle_endtag(self, tag):
        if tag != self.tag:
            return
        self.tag, s = None, clean(self.text)
        if tag == "h1":
            self.h1 = s
        elif tag in ("h3", "p"):
            self.groups.setdefault(self.section, []).append([s, []])
            self.named = tag == "h3"
        else:
            self.groups[self.section][-1][1].append(s)

    def handle_data(self, data):
        if self.tag:
            self.text += data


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


def static_only(name, src):
    """Known tags only, no hidden gates or handlers, and every runtime asset local and present."""
    assert set(re.findall(r"</?([a-zA-Z0-9]+)", src)) <= TAGS, (name, set(re.findall(r"</?([a-zA-Z0-9]+)", src)) - TAGS)
    tags = re.findall(r"<[^>]+>", src)
    assert not [t for t in tags if re.search(r"\shidden[\s>=]|\son\w+=", t) and 'onclick="window.print()"' not in t], name
    assert not any(s in src for s in PRIVATE), name
    for tag in re.findall(r"<(?:img|script|link)\b[^>]*>", src):
        for ref in re.findall(r'(?:src|href)="([^"]+)"', tag):
            assert 'rel="canonical"' in tag or not re.match(r"[a-z]+:|/", ref) and (ROOT / ref).is_file(), (name, ref)
    for ref in re.findall(r'<a href="([^"#][^"]*)"', src):
        assert ref.startswith("https://") or (ROOT / ref).is_file(), (name, ref)


# Fixture: normalized source text only, no raw HTML or private paths.
assert not re.search(r"<[A-Za-z/!]", FIXTURE) and not any(s in FIXTURE for s in PRIVATE)
assert len(RING) == len(set(NAMES)) == 31 and len(RECIPES) == 28
assert NAMES[:3] == ["index.html", "matcha-cookies.html", "matcha-macarons.html"]
assert NAMES[3:] == [r["filename"] for r in RECIPES]

# Ring: every page's ← → go to its neighbours, named by destination; each has one All recipes link in its controls.
for i, x in enumerate(RING):
    src = read(x["filename"])
    prev, nxt = RING[i - 1], RING[(i + 1) % len(RING)]
    nav = re.findall(r'<div class="dessert-nav" role="navigation" aria-label="Desserts">(.*?)</div>', src, re.S)
    assert len(nav) == 1, x
    links = [(h, html.unescape(label), arrow) for h, label, arrow in
             re.findall(r'<a href="([^"]+)" aria-label="([^"]+)">(.)</a>', nav[0])]
    assert links == [(prev["filename"], f"Previous dessert: {prev['name']}", "←"),
                     (nxt["filename"], f"Next dessert: {nxt['name']}", "→")], (x, links)
    assert re.search(f'<h1( class="long")?>{re.escape(html.escape(x["title"]))}</h1>', src), x
    assert src.count('href="recipes.html"') == 1, x
    assert re.search(r'<nav aria-label="Recipe">[^<]*<a href="#recipe">.*?<a href="recipes.html">All recipes</a>\s*</nav>',
                     src, re.S), x
    assert "<details" not in src and "<summary" not in src and "View recipe" not in src, x

# Each new page: the exact source recipe, its credits and its one local photo, in the showcase order.
for r in RECIPES:
    name, src, img = r["filename"], read(r["filename"]), r["image"]
    page = Page(src)
    assert page.h1 == r["title"], name
    assert page.groups["ingredients"] == [[g["name"], g["items"]] for g in r["ingredient_groups"]], name
    assert page.groups["method"] == [[g["name"], g["steps"]] for g in r["method_groups"]], name
    assert page.groups.get("notes", [["", []]]) == [["", r["notes"]]], name
    assert len(page.ids) == len(set(page.ids)), name
    text = clean(html.unescape(re.sub(r"<[^>]+>", " ", src)))
    for f in ("description", "yield", "prep_time", "cook_time", "total_time"):
        assert r[f] in text, (name, f)

    assert [(a["src"], a["width"], a["height"]) for a in page.imgs] == [
        (img["asset"], str(img["width"]), str(img["height"]))], name
    assert page.imgs[0]["alt"] == img["alt"] and page.imgs[0]["fetchpriority"] == "high", name
    # New pages only: the hero is sized by its own photo's ratio; old pages keep the fixed .hero geometry.
    assert '<body class="collected">' in src, name
    assert f'<figure class="hero" style="--photo-ratio: {img["width"] / img["height"]:.4f}">' in src, name
    assert webp_size(ROOT / img["asset"]) == (img["width"], img["height"]), name

    source = src.split('id="source"')[1].split("</section>")[0]
    assert f'<a href="{html.escape(r["source_url"])}">' in source, name
    for who in r["authors"] + [r["site"]]:
        assert html.escape(who) in source, (name, who)
    assert f"Photo: {html.escape(r['site'])}" in src.split("<footer>")[1], name

    order = [src.index(s) for s in ("<h1", 'class="dessert-nav"', 'class="hero"', 'href="#recipe"', "window.print()",
                                    'href="recipes.html"', 'id="recipe"', 'id="source"', "<footer>")]
    assert order == sorted(order), (name, order)
    assert src.count("<script") == 1 and '<script src="showcase.js" defer></script>' in src and "<style" not in src
    assert src.count('id="recipe"') == 1 and src.count("<button") == 1 and src.count("<img") == 1, name
    assert f'<link rel="canonical" href="https://git.marcuschiu.com/baking/{name}">' in src, name
    static_only(name, src)

assert "there is no matcha in the recipe itself" in read("warabi-mochi.html")
assert not any("matcha" in i.lower() for g in next(r for r in RECIPES if r["filename"] == "warabi-mochi.html")[
    "ingredient_groups"] for i in g["items"]), "warabi base must stay plain"
for name in NAMES[:3]:
    assert "collected" not in read(name) and "--photo-ratio" not in read(name), name
# Empty method groups are only named source labels, and every recipe has steps.
for r in RECIPES:
    assert all(g["steps"] or g["name"] for g in r["method_groups"]) and any(g["steps"] for g in r["method_groups"])
    assert all(g["items"] for g in r["ingredient_groups"]) and not re.search(r"\bPT\d", json.dumps(r)), r["filename"]
assert not re.search(r"gluten[- ]free", read("matcha-almond-flour-brownies.html"), re.I), "brownies contain wheat flour"

# Index: all 31 pages in ring order as image-only cards. Each link is named by title, source and author so
# variants are told apart, and holds only that page's own hero photo; no visible caption text.
INDEX = read("recipes.html")
items = re.findall(r'<li><a href="([^"]+)" aria-label="([^"]+)"><img [^>]*></a></li>', INDEX)
assert [(h, html.unescape(n)) for h, n in items] == [(x["filename"], f'{x["title"]}, {x["label"]}') for x in RING], items
assert len({h for h, _ in items}) == len({n for _, n in items}) == len(RING) == INDEX.count("<li>")
assert '<ol role="list">' in INDEX and "<span" not in INDEX
assert not clean(re.sub(r"<[^>]+>", "", INDEX.split("<main>")[1].split("<footer>")[0])), "visible card text"
for (h, _), card in zip(items, Page(INDEX).imgs):
    hero = next(a for a in Page(read(h)).imgs if a.get("fetchpriority") == "high")
    assert card == {**{k: hero[k] for k in ("src", "width", "height", "alt")}, "loading": "lazy", "decoding": "async"}, h
    assert webp_size(ROOT / card["src"]) == (int(card["width"]), int(card["height"])), h
assert len({(x["title"], x["label"]) for x in RING}) == len(RING)
for r, x in zip(RECIPES, RING[3:]):
    assert r["site"] in x["label"], x
assert "<script" not in INDEX and '<link rel="stylesheet" href="styles.css">' in INDEX
static_only("recipes.html", INDEX)

CSS = read("styles.css")
assert "nav, .hero, .intro, .process, footer { display: none; }" in CSS
assert "python3 tests/collection.py" in read("README.md")

print("ok")
