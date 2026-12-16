---
tags: [sem5, data-mining, basketiq, design]
date: 2026-12-10
---
# Design

Back to [[00 Overview]].

## Goal
Visitors are the lecturer and classmates, mostly not data people, on a laptop or a phone. Rules from `PRODUCT.md`:
1. Answer first, explanation second: every page leads with one plain sentence.
2. Plain words over jargon; each metric explained where it appears.
3. Every number comes from the published results, never made up.
4. Works on a phone as well as a laptop.

## Skills used
- **impeccable**: wrote `PRODUCT.md` (impeccable init) and guided the redesign.
- **taste** (design-taste-frontend).
- Both installed at `D:\claude-skills\`, linked into `C:\Users\User\.claude\skills`.

## Shared look
- Tab bar in the header (instead of a sidebar), bottom tab bar on phones, `#page` deep links.
- Fonts: **Instrument Sans** + **IBM Plex Mono** (for numbers). I tried Fraunces serif headings and reverted.
- Kept the per-algorithm colours and the green/amber result colours.

## Layout per page
- **Overview:** featured block + 3 cards + the KDD steps.
- **Recommendations:** search on the left, a receipt-style ranked list on the right, plus a "How to read the receipt" card explaining each number.
- **Benchmark** and **Validation:** show everything, no "Show details" folds.

## Palette history
1. Warm paper with orange underline (first redesign).
2. Tried options: A ember + teal, B navy + coral + blue, C plum + raspberry + mustard, D, E terracotta + mustard + cream. Picked **E** (cream `#FAF4E8`, brown `#2B2118`, terracotta `#B5532E`, mustard `#D9A21B`) with a warm brown-black dark mode.
3. Still felt bland, so I tried white + black + one lime.
4. **Final: light grey with a lime accent** ✅
   - Page `#f4f4f5`, white cards, grey Overview featured card `#e4e4e7`.
   - Lime `#c4f82a` only as a small accent; olive `#3f6212` when lime text sits on white.
   - Logo tile `#0a0a0a`.
   - Live since 2026-12-10.
5. **Dark grey cards: rejected** ❌

Notes for later: I don't like cold or tinted dark modes. Palette might get another look (see [[To-do]]).

| Final (light) | Final (dark) | Rejected: dark grey cards |
|---|---|---|
| ![[grey-overview-light.jpg]] | ![[grey-overview-dark.jpg]] | ![[darkgrey-cards-light.jpg]] |

![[lime-recommendations-light.jpg]]
*Recommendations page with the lime accent.*

All other shots (palettes A–E, before/after per page, phone views): `D:\Projects\DM\basketiq-review`.

## Animation
- Plan: GSAP + ScrollTrigger (headings appear word by word on scroll) and Lenis for smooth scroll. Tip followed: pick GSAP *or* Motion, not both, so Motion was left out.
- Built in `www/motion.js`: GSAP 3.15.1 (ScrollTrigger, SplitText) + Lenis 1.3.30 from jsDelivr.
- Turned off when the visitor prefers reduced motion.
