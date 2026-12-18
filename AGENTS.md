# Agent rules

## Recipe pages

Every recipe page, including any added later, follows the showcase pattern of `index.html` and `matcha-cookies.html`:

- Photo first: title, then the hero photograph, then the recipe.
- The recipe is always in normal document flow, read by scrolling. Never hide it behind a click-to-reveal control (`<details>`/`<summary>`, a "View recipe" button, or a script toggle).
- It must work with JavaScript off.
- Keep the `id="recipe"` anchor with an `href="#recipe"` link to it, and the print button.

`python3 tests/static.py` checks this on every root `*.html` page containing `id="recipe"`.
