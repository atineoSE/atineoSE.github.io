# Design guide — adriantineo.com

The site matches Adrian's printed one-pagers. This guide is the rule for every change
to `index.html`, `style.css` and `carousel.js`. `python3 scripts/check.py` enforces the
typography rules below; run it before every commit.

## Typography

**One font family.** `"Avenir Next", "Inter", "Helvetica Neue", Arial, sans-serif`,
set once on `body` as `var(--font)`. Mac and iPhone visitors see Avenir Next, as on the
one-pagers. Everyone else sees Inter, loaded from Google Fonts in two weights only.
Nothing else sets `font-family`.

**Six sizes.** Every `font-size` uses one of these tokens. Do not add a size; pick the
nearest one.

| Token | Mobile | Desktop (860px+) | Use |
|---|---|---|---|
| `--fs-xs` | 0.8rem | 0.8rem | Credential small line, card notes, copyright |
| `--fs-sm` | 0.9rem | 0.9rem | Secondary text in cards: step text, testimonial names, "Coming soon" |
| `--fs-base` | 1.0625rem | 1.125rem | Body text, testimonial quotes, every all-caps line |
| `--fs-md` | 1.2rem | 1.2rem | Card titles, credential big line, the header line |
| `--fs-lg` | 1.5rem | 1.5rem | Contact line, carousel arrows |
| `--fs-xl` | 2.1rem | 2.8rem | Page title (`h1`) and the name in the header |

**Two weights.** `--fw-regular` (400) for text, `--fw-bold` (700) for titles, labels,
names and buttons. No 500 or 600.

**No italics.** Quotes are set upright, in quotation marks.

**One all-caps style.** Every uppercase line — the role under the name, the line above
the page title, the section labels — shares one rule: `--fs-base`, `--fw-bold`,
`--tracking` (0.14em). Only the colour changes: accent on dark, deep on light.
`--tracking` is used nowhere else.

## Colour

| Token | Value | Use |
|---|---|---|
| `--accent` | #8CBE3C | Role line, buttons, step numbers, list markers, focus outline |
| `--dark` | #14240E | Header and contact background |
| `--deep` | #3f6a14 | Headings and labels on light backgrounds, links |
| `--ink` | #1d2a17 | Body text |
| `--muted` | #5b6b52 | Secondary text |
| `--tint` | #f3f7ee | Light section background, step cards |
| `--line` | #d7e3c8 | Borders and dividers |
| `--cred-line` / `--cred-bg` | #3b5a26 / #1c3013 | Credential badges in the header |
| `--soft` | #c9d6bd | Small text on dark backgrounds |

No other colours, except inside logos and photos.

## Images

- Credential logos: square, 48px, rounded corners, unpadded source files.
- Proof logos: up to 56px high, on white. A logo made for dark backgrounds gets a dark
  copy (see `img/stupa-logo-dark.svg`).
- Faces: round, 64px.

## Copy

- Plain English: short sentences, plain words. No prices, no "Fractional".
- One email: adrian@adriantineo.com.
