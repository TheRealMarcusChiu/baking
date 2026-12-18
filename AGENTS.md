# Agent rules

## Recipe pages

Every recipe page, including any added later, follows the showcase pattern of `index.html` and `matcha-cookies.html`:

- Photo first: title, then the hero photograph, then the recipe.
- The recipe is always in normal document flow, read by scrolling. Never hide it behind a click-to-reveal control (`<details>`/`<summary>`, a "View recipe" button, or a script toggle).
- It must work with JavaScript off.
- Keep the `id="recipe"` anchor with an `href="#recipe"` link to it, and the print button.

## Index

`recipes.html` is a static list of image-only cards, one per page in ring order: each a native link with only that page's current hero image (same src, alt, width, height; lazy, async decode), named by `aria-label` as title, source and author. No visible captions. `python3 tests/collection.py` checks this.

## Checks

`python3 tests/static.py` checks the recipe-page rules on every root `*.html` page containing `id="recipe"`.
