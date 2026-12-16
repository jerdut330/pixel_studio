---
tags: [video, yt-channel]
status: done, reviewed (2 rounds, verdict SHIP); audio + @8bit_sciences not checked yet
length: 45s
made: 2026-12-09
---
# 07 Not heat: why a sunburn shows up hours later

**Story spine:** you doze at the beach and wake up feeling fine → *but* hours later your skin goes red → *so* what is burning? → reveal: nothing burned; UV glued your DNA and your skin cells rang an alarm that takes hours → the top layer peels → gag: "Skin alarms are slow. Hats aren't."
**Hook:** the avatar dozes in a warm glow, wakes, pats its forearm, "fine" shrug. "You wake from a sun nap. / Skin feels **fine.**" → "So why does it **burn** / hours later?"
**Twist:** it isn't heat. UVB is absorbed by DNA and glues two neighbouring letters together; some badly damaged skin cells self-destruct (sunburn cells); damaged cells send alarm signals, dermal capillaries widen, more blood = the red. It takes hours (onset ~2–6 h, peak 12–24 h), peeling days later.
**Anatomy refs:** [[Skin and sunburn]] (new image-scout note, 14 refs)

## v1 (2026-12-09)
**File:** `Projects/pixel-studio/out/sunburn.mp4` (1080×1920, 30 fps, 45 s; decoded frame 1349 = frame 0, 0 px).
**Code:** `scenes_sunburn.py`, `audio_sunburn.py`, `render_sunburn.py` (scenes: hook, rays, dna, selfdestruct, alarm, twist, peel, end, settle; qp15 seam on `hook` and `settle`). `python render_sunburn.py --sheet`, `python render_sunburn.py <scene>`, `--audio`. `avatar.py`/`lib.py` untouched: the 5 new expressions (dozy, worried, strained_red, ahha, smug) are added at runtime in the scene file.
**Briefs:** `out/sunburn/beat_sheet.md` (beat sheet, fact table, owner decisions), `out/sunburn/anatomy_brief.md`.

![[sunburn-v1-frames.png]]

## Beat sheet (final)
| Time | Scene | On screen | Caption |
|---|---|---|---|
| 0–5 s | hook | Neutral avatar → dozes in a sun glow → wakes, lifts the forearm across the chest and pats it, shrug → arms down 2.95 s → scan: hoodie → ribs/organs + forearm bones → flash 4.4 s → dive to the viewer's-right forearm | You wake from a sun nap. / Skin feels **fine.** |
| 5–11.5 s | rays | Scene-local forearm x-ray (muscle, bones, vessels) → dither into a skin cutaway; violet UV stops in the epidermis, faint UVA deeper | So why does it **burn** / hours later? · Rays you can't feel / reach your **skin.** |
| 11.5–16 s | dna | Dither into a keratinocyte nucleus; shaded helix; a photon fuses two neighbouring T's into an orange lump, ~15–20° kink | But a ray glues two / DNA letters **together.** |
| 16–21 s | selfdestruct | ▶▶ HOURS LATER. Repair crew in a magnifier inset fails; some suprabasal cells shrink in place, bright pink, dark nucleus | Too broken to repair, so / some cells **self-destruct.** |
| 21–28 s | alarm | Deepest scene edge to edge: yellow alarm dots from damaged cells, capillary loops widen ~3×, red cells rush, strong red wash | Hurt cells ring an alarm, / so blood vessels **widen.** · More blood floods in. / That's the **red.** |
| 28–32.5 s | twist | ▶▶ NEXT DAY. Rolled-sleeve red forearm and hand, "heat" wash slashed out, the DNA kink glows under it | Not heat. A DNA alarm / that takes **hours.** |
| 32.5–36.5 s | peel | ▶▶ DAYS LATER. Red fades, thin pale flakes of the dead layer lift and dither away, vessels narrow | So the top layer **peels.** / Fresh skin waits below. |
| 36.5–44 s | end | Zoom out, reverse scan, smile; gag: hat drops onto the head, smug brim tip, tossed sideways at 43.0 s | Alarm over. Skin's **fine.** · Skin alarms are slow. / **Hats** aren't. |
| 44–45 s | settle | Exactly frame 0 | — |

## Review
- **Storywriter caught:** "peeling removes cancer-risk cells" has no source → dropped; p53 conflicts inside its own source → off screen; timing sources disagree (2–6 / 3–5 / 6–24 h) → HUD in words only; "dying cells cause the red" not sourced → "hurt cells ring an alarm"; cancer risk off screen (no scare).
- **Director (story pass):** added the but/so links (D "But…", F "…so blood vessels widen", I "So the top layer peels").
- **Owner decisions:** keep the hat gag; keep the sunburn-cell beat (the struggle), cells shrink in place.
- **Image-scout:** 14 refs, mostly OpenStax CC BY. Missing: a clean human sunburn-cell H&E (only mouse figures), capillary loops widening in papillae, a stylised kinked helix. Licences of the Wikimedia epidermis H&E and two MDPI figures unverified.
- **Anatomist caught (12 flags, all applied):** pat out of reach → forearm lifted across the chest; forearm under the sleeve → red on face/neck/hands, rolled-sleeve patch in beat 6; epidermis a thin strip over the dermis; sunburn cells shrink in place (fate unsettled); alarm dots also from intact damaged cells (redness starts before sunburn cells); dimer on one strand, kink not a break; UVB stops in the epidermis; capillaries only in the dermis; flakes thin; no head rotation; loop with zero red alpha.
- **Animator deviations:** deepest scene at z 2.5 (layers fill the frame; deep vessels/fat shown in beat 2 instead); pat pose changed (brief's read as clasped hands); hat drops onto the head as the hand reaches the brim; repair crew in a magnifier inset; scene-local smooth forearm in beats 2 and 6; UV/DNA kept pale violet/blue-white as briefed.
- **Reviewer round 1 (FIX, no blockers):** label plates over keratinocytes and over the nucleus ring; "alarm signals" leader on empty dermis; hat tossed into the caption; thick grey flakes under the cameo. Director added: "that's the red" too subtle, caption H garbled over the dither, stump forearm with no hand, busy dither at 6.5 s. All fixed.
- **Reviewer round 2:** SHIP, all 9 fixes pass, no regressions.
- **Nits left:** "ALARM SIGNALS" leader ends on a nucleus ~30 px from the nearest yellow dots; SKIN CELLS leader ends at the basal boundary between loops, not on a cell; "more blood floods in" fades over the wipe line for a few frames at 28 s; the deepest scene is about as vivid as the subject (could be dimmed); first peel flake briefly touches the "PEELING" leader at ~34.8 s; meter shows (empty) in beat 2; the 6.5–6.9 s dissolve is still lively.
- Not reviewed: audio (beach hush, pats, scan, bass drop, sizzle, pops, alarm pings, crinkles, boing): check by ear. The audio was not rebuilt after round 1, so the flake crinkles now go with thinner flakes.

## B version (A/B storywriter test, 2026-12-09)
**Verdict (owner, 2026-12-10): B's storytelling is better.** B's retention rules went into the main storywriter; the hook caption on frame 0 and the last caption leading into it are now house look. Tank top + sun stay topic-specific.
**File:** `Projects/pixel-studio/out/sunburn_b.mp4` (1080×1920, 30 fps, 45 s; decoded frame 1349 = frame 0, 0 px).
**Code:** `scenes_sunburn_b.py`, `audio_sunburn_b.py`, `render_sunburn_b.py` (A's trio copied; A's drawing kept and re-timed per scene by a B→A time map, so the detail level is identical). `render_sunburn_b.py` defaults to 1 worker (env `SUNBURN_B_WORKERS`) because of low free RAM; the scene file disables Python's WMI CPU query (WMI hung on this machine). A's files, `avatar.py`, `lib.py` untouched (checksums matched).
**Briefs:** `out/sunburn_B/beat_sheet.md`, `out/sunburn_B/anatomy_brief.md` (only what's new vs A).

![[sunburn-B-v1-frames.png]]

### What B changed
- **Hook text from frame 0, on the loop frame too:** "Sunburn isn't **heat** damage. / So what is it?" The last caption "Skin alarms are slow. / Hats aren't." pops into it at 43.7 s, so the replay reads as one sentence chain.
- **Strange-fact hook** instead of A's scene-first opening ("You wake from a sun nap…"); the held-back answer is *what* it is and *why hours*.
- **Numbered open loop:** "Step 1 of 3 / Step 2 / Step 3" captions + a STEP n/3 chip in the HUD row; early teaser "You feel fine now. / Hours later, you're red."
- **10 caption blocks** (A had 11); A's "Alarm over. Skin's fine." cut, reverse scan runs silent.
- **Pacing:** a visual change every 2–4 s; scenes re-timed (rays 5–12.5, dna 12.5–17, selfdestruct 17–21.5, alarm 21.5–29, twist 29–33, peel 33–37, end 37–44).
- **Owner-approved visuals (not story):** beach outfit = teal **tank top + blue shorts** (bare arms/shins, runtime sprite variant), **visible pixel sun** with 8 rays (0–2.8 s, back 40–45 s, phase-locked for the loop), warm glow capped. Twist shot = big red shoulder-to-hand arm with the strap tan line, tank dimmed. These make A vs B not a pure story test.

### Final B beat sheet
| Time | Scene | Caption |
|---|---|---|
| 0–5 s | hook | Sunburn isn't **heat** damage. / So what is it? |
| 5–12.5 s | rays | You feel **fine** now. / Hours later, you're red. · **Step 1** of 3: invisible rays / reach your skin cells. |
| 12.5–17 s | dna | **Step 2:** one ray glues / two DNA letters together. |
| 17–21.5 s | selfdestruct | Can't be repaired? / Some cells **self-destruct.** |
| 21.5–29 s | alarm | **Step 3:** hurt cells ring / an alarm. Vessels widen. · Blood floods in. / That's the **red.** |
| 29–33 s | twist | It wasn't **heat.** / The alarm takes **hours.** |
| 33–37 s | peel | So the top layer **peels,** / fresh skin below. |
| 37–44 s | end | (silent reverse scan) · Skin alarms are slow. / **Hats** aren't. → pop to the hook caption at 43.7 |
| 44–45 s | settle | = frame 0 (with hook caption + sun) |

### Review
- **Director caught:** storywriter-b's hook "Sunburn isn't a burn" is false (sunburn is medically a radiation burn) → "isn't heat damage"; awkward line break in Step 3.
- **Anatomist caught (B delta only):** "Nothing was hot" is wrong (sunlit skin does warm; the sun is on screen) → "It wasn't heat."; sun must be full strength on the last frame; scan must reach the shorts hem; pat stays A's cross-chest pose; red tint must include the arm outline tone; tee vs tank (owner chose tank).
- **Reviewer round 1 (FIX, no blockers):** twist red payoff weak (thin salmon arm, tank filled ~70% of the frame); captions under the wipe line at 29/33/37 s; two label plates over subject cells; hat arc margin.
- **Reviewer round 2:** SHIP, all 4 items pass, no regressions.
- **Nits left:** faint ghost of the fading caption on the first frame of the 29 and 33 s wipes; "skin cells" leader crosses ~150 px of epidermis; stubby bent elbow on the hat-toss frame at 43.0 s; a peel flake passes near the cameo at 35–36 s; soft wrist crease and a few dark edge ticks on the posed arm at 1.4–1.7 s; small jump when arms switch to the posed pose at 1.42 s (A has it too); the bare arms and tank have no visible tan line in the hook (no red there yet, by design).
- Not reviewed: audio (rebuilt for B timings: beach hush, pats, scan, bass drop, sizzle 14.6, pops, alarm pings, scratch, crinkles, shimmer 40.0, boing 40.65, chime at the hook-caption pop).

### A vs B
| | A (storywriter) | B (storywriter-b) |
|---|---|---|
| Hook | Scene first: frame 0 bare avatar, "You wake from a sun nap. / Skin feels fine." then the question at 4 s | Text first: the question is on frame 0 ("Sunburn isn't heat damage. / So what is it?") |
| Pacing | 9 scenes, story beats as they come; "not heat" held to 28 s | Same 9 scenes, numbered Step 1–3 loop, a change every 2–4 s, scan starts 0.2 s earlier |
| Captions | 11 blocks, story voice with but/so | 10 blocks, punchier, "Step n" scaffolding, a teaser up front |
| Ending | "Alarm over. Skin's fine." + hat gag, settles to a bare frame 0 | Silent reverse scan + hat gag, last caption flows into the hook caption |
| Visuals | Hoodie, warm glow only | Tank top + shorts, visible sun (owner fixes from the A to-do) |

Animator lessons proposed (not applied, B is experiment-only): repaint sleeve/wrist/hand as one shape when a limb goes from cloth to skin; re-time old scene code with a time map instead of editing constants; check free RAM before a full render.

## Detail upgrade (over 06)
Four epidermal strata each with its own cell shape and 4-tone per-cell lighting (stacked dead scales, flat granular cells with granules, polygonal spinous cells with bridges and melanin caps, a row of tall basal cells); melanocytes with forked arms and moving granules; bell-shaped papillae with hairpin loops that widen with flowing red cells; papillary vs reticular collagen with fibroblasts and elastic fibres; follicle with oil gland and arrector muscle, coiled sweat duct, nerve with free endings, deep artery/vein, fat; a 3–4-tone DNA helix with the dimer kink. 06's deepest cells were flat 2-tone.

## Next upgrade (for 08)
Move the "any-zoom" tissue renderer into `lib.py` as a reusable helper: `vor2` cellular noise (seed + offset), per-cell domed 4-tone lighting, zoom-scaled borders, the polygon-inset "shrink a cell" pass. Organs then become layer bands + cell parameters that zoom seamlessly from overview to one cell.

## Owner feedback (2026-12-09)
Liked it: the jokes/gag ending, the detailed skin anatomy, and the storytelling getting better. Wants a visible sun shining in the first scene, and a beach outfit instead of the hoodie (see To do).

## Lessons added (step 7)
- `animator.md` Lessons: leader ends exactly on its target; payoff change ≥ obvious; tossed props/particles stay out of the caption band and cameo; nuclei off-centre (not eyes); world-scaled speckle noise; `frame(t)` sweep through transitions before the full render; captions start after a wipe.
- `reviewer.md` repeat offenders: payoff too subtle, leaders off target, flying props in the caption band, captions over a wipe.
- `image-scout.md`: new Lessons section (search process diagrams early; list what's missing).
- Detail bar moved to 07 in `CLAUDE.md` and `animator.md`; storywriter format reference → `out/sunburn/beat_sheet.md`.
- B version (storywriter-b): made 2026-12-09, see "B version" above. No lessons pass for B (owner decides after comparing).

## Sources used on screen
- DermNet, *Sunburn*: https://dermnetnz.org/topics/sunburn (UV not heat; UVB in the epidermis; sunburn cells; redness ~2–6 h, peak 12–24 h; peeling 4–7 days; page read)
- Cancer Council Australia, *Sunburn*: "6 to 24 hours" (page read)
- *Pathophysiological Mechanisms of UVB Irradiation in the Skin*, Pathophysiology 2026, PMC13692463 (UVB depth; sunburn cells hallmark; PGE2/TNF-α/IL-1β, CGRP vasodilation; neutrophils; partial full text)
- Lee et al. 2013, *Int J Mol Sci* 14(3):6414-35, PMC3634415 (UV-induced apoptosis, sunburn cells; partial full text)
- *Mechanisms of UV-induced mutations and skin cancer*, PMC8477449 (UVB → cyclobutane pyrimidine dimers on adjacent bases; UVA mostly oxidative; partial full text)
- OpenStax Anatomy & Physiology 2e, 5.1 *Layers of the Skin* (anatomy; anatomist)
- Search summaries only (unverified): StatPearls *Sunburn* (NBK534837), US EPA UV page, Photochem Photobiol Sci 2013 erythema review, *The sunburn cell revisited* (2002)

## To do
- [ ] Listen to the audio
- [x] Owner (2026-12-09): in the hook, show the sun itself shining down on the avatar (a visible sun with rays), not only a warm glow. Done in B (pixel sun top-left).
- [x] Owner (2026-12-09): crucial flaw: the avatar naps in the sun in its teal hoodie, so the skin that burns would be covered. Change the outfit to fit the beach (e.g. a tee/tank and shorts, bare forearms) for the whole video, so frame 0 and the loop use it too. Done in B (tank top + shorts).
- [ ] **Owner feedback on B frame 0 (2026-12-10), noted only, not fixed yet.** Code: B outfit = runtime variant "T" in `scenes_sunburn_b.py` (`TANK_POLY`, `_sprite_b`, ~l.91–220; `avatar.py` untouched); sun = `sun_glow`.
  - [ ] **Sun rays you can feel.** The sun is just a small icon in the corner. The rays should visibly reach the avatar and feel hot: e.g. beams or light shafts falling onto the skin, a warm shimmer/heat haze, skin catching the light. It's the cause of the whole story, so it has to read as "this is burning you".
  - [ ] **Arms don't join the torso.** The bare upper arms look like separate tubes stuck beside the body: a hard seam at the shoulder, no deltoid cap, and the armhole edge doesn't meet the arm. The shoulder, arm and armhole must read as one body.
  - [ ] **The tank top looks ugly.** Flat teal box with no shape, oversized pale armhole bands, awkward straps. Redraw it from real references.
  - [x] **Find clothing references first** → done 2026-12-10: [[Clothing and bare shoulders (images)]] (19 refs; best tank top `tank-top-grey-man-unsplash.jpg`, best shoulder `deltoid-anterior-grays-wikimedia.png`; still missing: a big licensed pixel-art bare-arm sprite and pixel-art sun rays falling on a character). Original ask (image-scout or director): tank top front view (strap width, armhole and neckline shape, how it hangs and folds at the waist), board shorts, plus good pixel-art sprites of bare shoulders/arms. Save them to `Attachments/refs/clothing/` with source + licence, like the anatomy refs. Reference only, never in videos.
- [ ] Check @8bit_sciences for a sunburn Short before posting

## Related
[[Channel idea]] · [[Style guide]] · [[06 Cracking knuckles]] · [[Skin and sunburn]]
