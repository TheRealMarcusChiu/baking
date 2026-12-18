# Matcha Chiffon Cake

31 static matcha dessert recipe pages: matcha chiffon cake (`index.html`), matcha cookies, matcha macarons, and 28 recipes from Tasty, Sift & Simmer and Chopstick Chronicles. Plain HTML and CSS plus one small script, no build step, no dependencies, and no third-party requests at runtime. The ← → links beside each title go round one ring of all 31 pages: → from cake to cookies to macarons, then through the 28 others in the order listed on `recipes.html`, and back to cake; ← the other way. `recipes.html` shows every page as an image-only card: a link holding just that page's whole hero photograph, named for screen readers by title, source and author, in a responsive grid. Each page's recipe controls link to it ("All recipes").

## Showcase

The first screen is the title and the whole photograph; the recipe follows directly below, always visible as you scroll. Links to `#recipe` jump to it. Printing leaves out photos and navigation and keeps the recipe, notes and source; the short recipes fit one page, longer ones continue onto further pages. Any recipe added later must behave the same way (see `AGENTS.md`).

`showcase.js` tilts the photograph by at most 6° on each axis (plus up to 12 pixels of shift, in 1000px perspective) as a mouse moves across the window, easing back to rest at the center, when the pointer leaves the window, or when the window loses focus. It is a flat photograph turning slightly in CSS perspective, not a 3D model of the cake: no depth map, WebGL, cropping or recoloring. The photo is loaded and shown first; the motion starts only afterwards. It stays still for touch, coarse pointers and reduced-motion settings, and animation frames run only while the photo is settling after pointer movement, never while idle, hidden or scrolled out of view.

Limitations: process photographs are lazy-loaded only when JavaScript is on. Browsers turn native lazy loading off when scripting is disabled, so without JavaScript all of them download up front. The motion was checked in Chromium and WebKit test engines, not on physical Safari or iOS devices.

Sources: web.dev, "How to create high-performance CSS animations"; MDN, "Animation performance and frame rate"; the HTML Standard's lazy-loading rules.

## Preview

```sh
python3 -m http.server 8000
```

Then open <http://localhost:8000/>. All asset paths are relative, so the page also works when served under `/baking/`.

## Test

```sh
python3 tests/static.py
```

Checks the exact recipe text, the asset references, the image dimensions and the showcase structure (photo first, then the always-visible recipe with its print button and link, no disclosure), using only the Python standard library.

```sh
python3 tests/cookies.py
```

Checks `matcha-cookies.html` against the source recipe word for word (apart from the site owner's bake time and portion size), the step photos and their sizes, the ← → dessert ring on all three pages, the always-visible recipe, and that the photographs, fonts, licenses and favicon are byte-identical.

```sh
python3 tests/macarons.py
```

Checks `matcha-macarons.html` against the source recipe word for word (both ingredient groups and all eight steps), the summary facts, the single credited photo and its size, the source and author attribution, the ← → links, the always-visible recipe, and that every asset is relative and present.

```sh
python3 tests/collection.py
```

Checks the 28 collected pages against `tests/collection.json`, a normalized copy of each source recipe (title, authors, source link, ingredient and method groups with their headings, notes, summary facts and photo; no upstream HTML): exact text and order, the credited local photo and its size, unique ids, no hidden or click-to-reveal recipe, no unknown tags or remote runtime assets, the full 31-page ← → ring in both directions, the All recipes link on every page, and that `recipes.html` has one image-only card per page in ring order, each with its page's own hero photo (src, alt, size), a source-and-author link name and no visible caption. `tests/cookies.py` and `tests/macarons.py` read the ring from the same file.

## Collected recipes

Each of the 28 pages quotes its source recipe card verbatim (HTML entities decoded and whitespace tidied), keeping its group headings, step order and notes; summary facts are only the source's own yield and times. Every page names the authors, links the source and credits the photo, which is the source's own, converted to WebP in `assets/`. Two notes: the warabi mochi is plain, with matcha only in the optional topping, and the matcha almond flour brownies also contain wheat flour, so they are not gluten-free. This repository claims no rights to these recipes or photographs; `recipes.html` and `tests/collection.json` list every source and author.

## Matcha cookies

`matcha-cookies.html` uses the same showcase pattern and `showcase.js`. Its recipe is Justine Doiron's (Justine Snacks), <https://justinesnacks.com/matcha-cookies/>: the current 2026 recipe card, quoted verbatim except the bake time and portion size, which the site owner changed from 10–12 to 15–17 minutes and from 15 balls of about 85 grams to 50-gram balls (no yield is given), not the 2021 "Old Version" further down that page. `assets/matcha-cookies.webp`, `assets/cookies-wet.webp`, `assets/cookies-dry.webp` and `assets/cookies-dough.webp` are Justine Doiron's photographs from that post, converted to WebP and credited on the page. The site owner authorized using them here; that is not a license to reuse them, and this repository claims no rights to the recipe or the photographs.

## Matcha macarons

`matcha-macarons.html` uses the same showcase pattern and `showcase.js`. Its recipe is by Daiki Nakagawa and Spencer Kombol for Tasty, <https://tasty.co/recipe/matcha-macarons>, quoted verbatim, original wording and typos included. The summary gives only the source's facts: 9 servings, 300˚F (150˚C), a 15-minute bake and up to 1 hour of resting. `assets/matcha-macarons.webp` is Tasty's photograph from that recipe, converted to WebP and credited on the page; this repository claims no rights to the recipe or the photograph.

## Source faithfulness

The ingredients, quantities, sequence and portion counts come from the recipe's author and must not be changed or added to. Only typography (°F, ½, ¾) and light readability wording differ from the original. The page deliberately gives no prep time, yield, pan size, oil type, nutrition, doneness test, pan preparation or storage advice, because the recipe gives none.

## Credits

- `assets/cake.webp` is the author's own photograph of the finished cake, supplied for this page.
- `assets/egg-yolk-mixture.webp`, `assets/matcha-batter.webp`, `assets/whipped-egg-whites.webp` and `assets/cooling-cake.webp` are photographs of the recipe process, supplied for this page.
- [Newsreader](assets/fonts/Newsreader-OFL.txt) and [JetBrains Mono](assets/fonts/JetBrainsMono-OFL.txt) are used under the SIL Open Font License 1.1 and served from this repository.
