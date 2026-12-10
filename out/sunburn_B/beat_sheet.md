# 07 Sunburn, B version: beat sheet, 45 s (APPROVED by owner 2026-12-09)

## Owner + director decisions (2026-12-09)
- Owner: **beach outfit + visible sun** in B (tee/tank + shorts, bare forearms; frame 0 and the loop use it too). Sun as proposed: hook 0–2.8 s and back faintly 40–45 s.
- Director: hook wording changed to **"Sunburn isn't heat damage. / So what is it?"** — sunburn *is* medically a (radiation) burn, so "isn't a burn" would break the honest-promise rule. Beat 6 "It wasn't heat." pays it off.
- Director: C6 line break → "Step 3: hurt cells ring / an alarm. Vessels widen."
- Owner (after anatomist flags): **tank top**, not tee: shoulders and whole arms bare (new runtime sprite in the B scene file). Director: C8 "Nothing was hot." → **"It wasn't heat."** (sunlit skin does warm; anatomist flag 1).
- Step chip, hat gag and the hard H1 swap at 43.7 s kept as proposed (animator may drop the chip if it clutters the meter).

Written by `storywriter-b` (A/B experiment). Saved by the director (the agent has no write tool). B reuses A's fact table; no new sources opened.

**Story spine:** You feel fine after a sun nap, but the hook says it isn't heat damage. So what is it? → three steps: invisible rays → one ray glues your DNA → cells can't repair it and some give up (the struggle) → hurt cells ring an alarm, vessels widen, you go red → reveal: nothing was hot, the alarm just takes hours → top layer peels → gag: skin alarms are slow, hats aren't → the loop hands straight back to "Sunburn isn't heat damage."

## How B differs from A
1. **Hook on screen from frame 0.** A's frame 0 was a bare avatar. B's frame 0 shows the hook question, a visible sun and the neutral avatar. The same caption is on the last frame, so the loop stays pixel-exact.
2. **Strange-fact hook** ("Sunburn isn't heat damage. / So what is it?"; storywriter wrote "isn't a burn", changed by director). A opened on a scene and held "Not heat" back to beat 6. B states the strange fact up front. The held-back answer is now what it actually is and why it takes hours.
3. **Open loops with numbered steps.** "Step 1 of 3 / Step 2 / Step 3", step chips in the HUD, and the teaser "Hours later, you're red". "Step 3 ... That's the red" and the twist close the loops.
4. **Tighter caption set.** Ten caption blocks including the hook, each ≥ 3.5 s; the whole story reads with the sound off. A's "Alarm over. Skin's fine." is cut. A silent picture beat (reverse scan, relief) sits before the gag.
5. **Engineered loop through text.** Last caption "Skin alarms are slow. Hats aren't." → pop-swap at 43.7 s → "Sunburn isn't heat damage. So what is it?" on the last frame and frame 0.
6. **A change every 2–4 s**, listed per beat. The hook's pat and shrug are compressed so the scan starts at 2.8 s.
7. **Visible sun with rays** from frame 0 (owner note), phase-locked so frame 0 equals the last frame.
8. **Same facts, same visual blocks, same detail level.** Only the telling and pacing differ.

## 5 hook variants (caption on frame 0)
1. **PICK (as amended):** "Sunburn isn't heat damage. / So what is it?" (originally "isn't a burn") Strange fact + question, readable muted. Beat 6 delivers it ("It wasn't heat.", fact 1). Flows from the final caption "Hats aren't."
2. "You feel fine now. / So why will you be red?" Relatable, weaker as a strange fact.
3. "Your skin is hurt right now. / You just can't feel it." Strong, but "hurt" needs defining; payoff mid-video. Avoid.
4. "Nothing is hot. / So why does it burn?" Good, but spoils the twist words.
5. "Your skin rings an alarm. / It takes hours." Over-promises (the video doesn't explain why hours). Avoid.

## Global (changes vs A only; everything else = A's Global in `out/sunburn/beat_sheet.md`)
- Avatar variant A, front view, person's left = viewer's right. Zoom: avatar's left forearm → skin cutaway → one keratinocyte nucleus.
- Colours, meter "SKIN ALARM" (no numbers, no counter), mini-map, cameo, slice wipes, dither into beat 3, blurred foreground particles and detail build all as A. Redness fully gone by 43.6 s.
- **Stage HUD as A** (▶▶ SUN / HOURS LATER / NEXT DAY / DAYS LATER, words only). **NEW:** a "STEP 1/3, 2/3, 3/3" chip, top-left under the mini-map, beats 2, 3 and 5 only. Animator may drop it if it clutters.
- **Sun (NEW):** pixel sun with ~8 short rays, top-left above the avatar, above y 700. Shimmer period 1.5 s (divides 45 s). Visible 0–2.8 s, fades for the scan, returns faintly 40.0–45 s.
- **Caption mechanics (loop rule):** H1 at full opacity on frame 0 (no fade-in) and on the last frame. K ends 43.7 s; H1 pops in over 3 frames at 43.7 s and holds to 45 s, then through 3.6 s after the loop. Render `hook` and `settle` with identical caption pixels; keep the qp15 seam.
- **Outfit:** works either way. Hoodie: A's workaround (forearm lifted across chest, pat, red on face/neck/hands, rolled-sleeve patch in beat 6). Tee/tank + shorts: bare forearm shows red, direct pat. Matters in beat 1, beat 6 and frame 0/last frame.

## Beat table
| # | Time | Scene | Visual (a change every 2–4 s) | Caption (**bold** = yellow key word) | Labels (max 2) / Meter / HUD | SFX / music |
|---|---|---|---|---|---|---|
| 1 | 0–5 | `hook` | 0: neutral clothed avatar, sun top-left. 0.4: head tips back, eyes closed, dozy. 1.4: head jerks up, eyes open, pats the forearm. 2.3: "fine" shrug. 2.8: sun fades, arms down, head level. 3.0–4.4: scan clothes → ribs → organs → forearm bones, heartbeat throb. 4.4: flash, bass dive. | **H1 (0–3.6):** Sunburn isn't **heat** damage. / So what is it? Then none until 5.3. | none; no meter or HUD | beach hush and waves, pat taps, scan hum, throb, flash + bass drop |
| 2 | 5–12.5 | `rays` | 5.0 wipe, dive to the forearm. 5.8 dither into x-ray (muscle/bone/vessel). 6.6 slide into skin cutaway. 7.4 violet UV pours in. 9.0 push into top layers, photons flash and vanish. 10.5 fainter UVA deeper; a rare photon reaches the base layer, one cell rim dims. | **C2 (5.3–8.8):** You feel **fine** now. / Hours later, you're red. **C3 (9.0–12.5):** **Step 1** of 3: invisible rays / reach your skin cells. | "UV light"; "skin cells (keratinocytes)". Meter off. HUD ▶▶ SUN, step 1/3. Mini-map on. | lo-fi pad, whoosh, shimmer |
| 3 | 12.5–17 | `dna` | 12.5 dither into one cell. 13.4 nucleus opens. 14.2 helix. 15.0 photon hits two neighbouring letters on one strand, fuse into orange lump. 15.8 helix kinks; cell carries on quietly. | **C4 (12.7–16.2):** **Step 2:** one ray glues / two DNA letters together. | "glued letters (thymine dimer)"; "DNA". Meter ticks. HUD ▶▶ SUN, step 2/3. | sizzle-click, tension tone |
| 4 | 17–21.5 | `selfdestruct` | 17.0 ▶▶ HOURS LATER. Repair dots swarm the kink (magnifier inset). 18.3 pile up. 19.2 give up, drift off. 19.8 some hit cells shrink in place, bright pink, dark dense nucleus. 20.5 pops; neighbours intact. | **C5 (17.2–20.8):** Can't be repaired? / Some cells **self-destruct.** | "sunburn cell"; "self-destruct (apoptosis)". Meter rising. HUD ▶▶ HOURS LATER. | strain creaks, hollow pops |
| 5 | 21.5–29 | `alarm` | 21.5 wipe, pull back to layers + dermis, edge to edge (densest). 22.5 yellow alarm dots drift down. 24.0 capillary loops widen, brighten. 25.4 red cells rush, red wash builds. 27.0 a few white cells arrive. Cameo worried, red cheeks. | **C6 (21.8–25.3):** **Step 3:** hurt cells ring / an alarm. Vessels widen. **C7 (25.4–28.9):** Blood floods in. / That's the **red.** | "blood vessels (capillaries)"; "alarm signals". Meter peak. HUD ▶▶ HOURS LATER, step 3/3. | alarm pulses, rushing flow, warm swell |
| 6 | 29–33 | `twist` | 29.0 ▶▶ NEXT DAY. Whole red forearm. 30.0 orange "heat" wash flicks on, slashed out. 31.0 DNA kink glows under it. Cameo strained → ah-ha. | **C8 (29.2–32.8):** It wasn't **heat.** / The alarm takes **hours.** | none. Meter high. HUD ▶▶ NEXT DAY. | record-scratch beat, calm pad |
| 7 | 33–37 | `peel` | 33.0 ▶▶ DAYS LATER. 33.4 red fades. 34.5 top layer lifts in thin flakes. 35.8 fresh pink layer below, vessels narrow. Cameo relieved. | **C9 (33.2–36.7):** So the top layer **peels,** / fresh skin below. | "peeling (shedding)". Meter falling. HUD ▶▶ DAYS LATER. | paper crinkles, chimes |
| 8 | 37–44 | `end` | 37.0 slice-wipe, zoom out. 37.4–39.2 reverse scan, HUD/meter fade. 39.2 relieved → smile, red gone, no caption. 40.0 sun peeks back, sun hat plonked on, smug brim tip. 42.8 hat tossed sideways and low, away from caption band. 43.6 hands down, head level. | **C10 (40.2–43.7):** Skin alarms are slow. / **Hats** aren't. At 43.7 pop-swap to H1. | none. Meter off. | lo-fi outro, boing, whoosh, chime |
| 9 | 44–45 | `settle` | Neutral clothed avatar, arms down, head level, visible sun, no HUD/props/red = exactly frame 0, with H1. | **H1** (same pixels as frame 0) | none | quiet tail wraps into the beach hush |

**Loop:** pose, sun phase and H1 caption pixels match between frame 0 and the last frame. Keep blink, red tint, hat and HUD out of both.

## Captions alone (muted track)
Sunburn isn't heat damage. So what is it? / You feel fine now. Hours later, you're red. / Step 1 of 3: invisible rays reach your skin cells. / Step 2: one ray glues two DNA letters together. / Can't be repaired? Some cells self-destruct. / Step 3: hurt cells ring an alarm. Vessels widen. / Blood floods in. That's the red. / It wasn't heat. The alarm takes hours. / So the top layer peels, fresh skin below. / Skin alarms are slow. Hats aren't. → (loops to) Sunburn isn't heat damage. So what is it?

## Fact table (reused from A, same status markings)
| # | Claim (B caption) | Source | Status |
|---|---|---|---|
| 1 | Sunburn is UV, not heat ("isn't heat damage", "It wasn't heat") | DermNet https://dermnetnz.org/topics/sunburn ; EPA https://www.epa.gov/radtown/ultraviolet-uv-radiation-and-sun-exposure | DermNet page read; EPA search only |
| 2 | Invisible rays you can't feel; warmth is infrared | EPA | search only |
| 3 | UVB almost fully absorbed in the epidermis (~0.1 mm); UVA deeper (~0.8 mm) | DermNet; PMC13692463 §1 | page read / partial full text |
| 4 | UVB joins two adjacent pyrimidines on one strand (dimer) | PMC8477449 | partial full text |
| 5 | UVA mainly oxidative (faint ray, no caption) | PMC8477449; DermNet | partial / page read |
| 6 | High doses → irreversible damage → keratinocyte apoptosis = sunburn cells | DermNet; Lee 2013 PMC3634415 | page read / partial |
| 7 | Sunburn cell look (shrunken, dark nucleus, pink) | PMC13692463 §5; pathology search | partial / search |
| 9 | Keratinocytes release PGE2, TNF-α, IL-1β; nerves release CGRP → vasodilation | PMC13692463 §5, 5.2 | partial |
| 10 | DNA damage → mediators → vasodilation → redness | StatPearls NBK534837 | search only (blocked) |
| 11 | Redness ~2–6 h after, peak 12–24 h, resolves 3–7 days (HUD words only) | DermNet | page read |
| 12 | Other timings agree in shape (Cancer Council "6 to 24 hours"; StatPearls 3–5 h; RSC 2013 6–24 h) | cancer.org.au; pubs.rsc.org c2pp25152c | Cancer Council page read; others search |
| 13 | Peeling ~4–7 days after | DermNet | page read |
| 15 | Neutrophils (small white cells, no caption) | PMC13692463 §5.1 | partial |
| 18–19 | Skin layers; melanin caps (visual only) | OpenStax A&P 2e 5.1; PMC3634415 | anatomist opened OpenStax |

Dropped as in A: p53, "peeling removes cancer-risk cells", hour numbers on screen, cancer-risk lines, "harmless".

## Anatomy to brief (only NEW vs A)
- **NEW: the sun** in frame 0 and the end: pixel sun, ~8 rays, top-left. Must not overlap caption band or head. Decoration only; its warm light must not enter the skin.
- **NEW: frame 0 pose with caption**, sun phase-locked; same as last frame. Hat gone by 43.6 s.
- **NEW (HUD only):** "STEP n/3" chip.
- **Identical to A:** everything else (A's `out/sunburn/anatomy_brief.md`).

## Open decisions for the owner
1. Hook: variant 1 (pick) or 2.
2. Outfit for B: beach tee/tank + shorts, or hoodie as A.
3. Sun: from frame 0 and the end, or only in the hook.
4. Step chip HUD: keep or drop.
5. Hat gag as A, or flick-a-flake alternative.
6. ~~Confirm "isn't a burn"~~ → resolved: "isn't heat damage".
7. Loop swap: hard pop of H1 at 43.7 s, or a 3-frame slide.
