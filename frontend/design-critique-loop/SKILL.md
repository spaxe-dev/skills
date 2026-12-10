---
name: Design Critique Loop
description: A build-critique-fix loop for interfaces that must look designed rather than AI-generated - pick a direction, build one real screen, screenshot it at three widths, score it against a concrete rubric, then fix the specific failures. Use when a UI looks generic, template-like, or "AI slop", when polishing before launch, or when the user asks for a design review, UI audit or visual quality pass.
---

# Design Critique Loop

Generic AI interfaces come from skipping decisions, not from bad CSS. This skill
forces a loop: **decide -> build one screen -> look at it -> score it -> fix the
score**. The scoring is the point; without numbers, "make it better" produces
endless churn.

## When to use

- "This looks AI-generated / templated / like every other dashboard"
- "Review my UI", "audit the design", "make it premium"
- Before shipping any user-facing surface.
- Not for backend work, or when the task is only a bug fix with no visual change.

## Step 0 - Decide before you build

Load `frontend-design` for direction and `ui-ux-pro-max` when you need concrete
palettes, font pairings or UX rules for a product type. Write these five lines
into the repo (e.g. `docs/design-brief.md`) before touching CSS:

```
Subject:      <what is being sold/shown, to whom>
Mode:         persuade | operate | read | experience
Type:         <one family for body; optional second for display>
Palette:      <neutral base + exactly one accent, with hex values>
Signature:    <the one element this page is remembered by>
```

A "signature" is mandatory. It can be a typographic scale, an unusual grid, a
product photograph treatment, a single animated moment. No signature = generic.

Then load `ui-craft` (plus `ui-craft-minimal`, `ui-craft-editorial` or
`ui-craft-dense-dashboard` matching the brief) for the implementation rules.

## Step 1 - Build one real screen

One screen, real content, real states. Not five placeholder sections. Real copy
beats lorem ipsum: lorem hides hierarchy problems because every line is the same
length.

Required states for anything interactive: default, hover, focus-visible,
disabled, loading, empty, error.

## Step 2 - Look at it (never review from source alone)

Take screenshots with the project's existing tooling, or load `webapp-testing`:

```bash
python scripts/with_server.py --server "npm run dev" --port 5173 -- python shot.py
```

Capture at **390 / 768 / 1440** px. Also capture one "first 5 seconds" state
(above the fold only) and one scrolled state. Reading the DOM is not looking at
the page; you will miss overlapping text, clipped focus rings and 11 px body copy.

## Step 3 - Score it

Score each row 0-2 (0 fail, 1 partial, 2 pass). Total /20.

| # | Dimension        | 2 points means                                                        |
|---|------------------|-----------------------------------------------------------------------|
| 1 | Hierarchy        | One primary action per screen; eye lands where intended at 390 and 1440 |
| 2 | Typography       | Deliberate family, clear scale, body >= 16px, line length < 80ch, tight tracking on display |
| 3 | Colour           | Neutral base + one accent; contrast >= 4.5:1 for text; no purple-blue gradient default |
| 4 | Layout systems   | Grid consistent across widths, spacing from a scale, no magic numbers |
| 5 | Signature        | The one memorable element exists and is intentional                    |
| 6 | States           | Hover/focus/loading/empty/error all designed, not browser defaults     |
| 7 | Motion           | Motion explains a change, respects `prefers-reduced-motion`, no decoration-only animation |
| 8 | Copy             | Real, specific, sentence case; no "Elevate your workflow" filler        |
| 9 | Accessibility    | Keyboard reachable, visible focus, labels not placeholders, alt text, no colour-only meaning |
| 10| Craft            | Radii varied on purpose, real SVG icons, aligned edges, no orphaned spacing |

**Ship threshold: 16/20, and no row at 0.**

## Step 4 - The cliché detector

Any of these in the screenshot costs a point on the row it belongs to and must
be justified in `docs/design-brief.md` or removed:

| Cliché                                             | Row  |
|----------------------------------------------------|------|
| Purple-to-blue gradient hero + glassmorphism cards  | 3    |
| Three equal feature cards, icon-left, same shape    | 4    |
| Inter/Geist body with a huge centered hero and one subtitle | 2 |
| Eyebrow label above every heading                   | 2    |
| Uniform `rounded-xl` on every element               | 10   |
| Emoji used as icons                                 | 10   |
| Dashboard = sidebar + 4 KPI cards + line chart      | 4, 5 |
| Hover-only interactions on touch surfaces           | 6    |

## Step 5 - Fix by score, not by taste

Fix rows bottom-up: **0 rows first, then 1s, then 2s**. Two rounds maximum per
session, then stop and ship. Format for each round:

```
Round N  (score /20)
  [row] problem -> exact change -> evidence (screenshot / selector)
```

Verification: re-screenshot after the fixes at the same three widths and diff
the two sets. A fix that cannot be seen in a screenshot did not happen.

## What this loop is not

- Not a redesign request. If the brief says "refine", keep the incumbent identity.
- Not permission to add animation, gradients or 3D as a shortcut to "designed".
- Not a reason to ask the user five questions. Propose a direction with one
  concrete option and one alternative; proceed when they accept.
