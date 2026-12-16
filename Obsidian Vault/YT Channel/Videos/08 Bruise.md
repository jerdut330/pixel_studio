---
tags: [video, yt-channel]
status: done, reviewed (2 rounds, verdict SHIP, then one face fix); audio not checked yet
length: 45s
made: 2026-12-11
---
# 08 Why does a bruise go green when your blood is red?

**Story spine:** you bump your shin on the coffee table → *but* the mark goes green although your blood is red → *so* what's happening under the skin? → blood pools (no cut to leave by), red cells burst → clean-up cells swallow the mess, snip the red dye: green, then yellow, carried away → reveal: nothing green was added, it's your red taken apart → bonus myth-bust: colour is no reliable clock → gag: finger wag at the table.
**Hook (frame 0 and last frame):** "Your blood is red. / So why is a bruise **green?**"
**Twist:** the colours are your own haemoglobin being broken down (haem → biliverdin, green → bilirubin, yellow), and bruise colour can't reliably date a bruise.
**Anatomy refs:** [[Blood, bruises and clean-up cells]] (new image-scout note, ~26 refs), [[Skin and sunburn]].

## v1 (2026-12-11)
**File:** `Projects/pixel-studio/out/bruise.mp4` (1080×1920, 30 fps, 45 s; decoded frame 1349 = frame 0, 0 px).
**Code:** `scenes_bruise.py`, `audio_bruise.py`, `render_bruise.py` (scenes: hook, leak, burst, crew, snip, yellow, twist, clock, end, settle; qp15 seam on `hook` and `settle`; WMI patch, 1 worker by default, `BRUISE_WORKERS`). `kit.py` gained new helpers only (`vor2`, `tone_idx`, `paint`, `blend_px`, `Cells`, `speckle`, `bands`). `avatar.py`/`lib.py` untouched: shorts + bare-shin sprite pass, hop leg, finger, `side_r` eyes and the expressions worried, hopeful, ah_ha, shrug, stern, glance_r are added at runtime.
**Briefs:** `out/bruise/beat_sheet.md` (approved with defaults 2026-12-10), `out/bruise/anatomy_brief.md`.

![[bruise-v1-frames.png]]

## Beat sheet (final)
| Time | Scene | On screen | Caption |
|---|---|---|---|
| 0–5 s | hook | Neutral avatar in hoodie + shorts, table at viewer's right (camera z 0.75) → sidestep, left shin hits the corner (yellow-white star, table jolt) → hop, arms flapping → red mark → scan → flash → dive | Your blood is red. / So why is a bruise **green?** |
| 5–12.5 s | leak | Leg x-ray → dither into shin cutaway (skin, fat lobules, periosteum, osteon tibia); capillary cracks at 7.3 s, red cells pour out and pool under the sealed skin | **Step 1** of 3: you bump it. / Tiny blood vessels crack. · There's no cut to leave by, / so your blood **pools.** |
| 12.5–17 s | burst | ▶▶ SOON AFTER. Push in, surroundings dimmed, one cell swells 2.6× and pops (flash + shock ring), bright-red dye cloud ages to red-brown | But outside a vessel, red / cells **burst.** Dye spills out. |
| 17–21 s | crew | ▶▶ NEXT DAYS. Cream clean-up cells squeeze through the vessel wall one after the other, grow ruffles, swallow red cells | **Step 2:** clean-up cells rush / in and swallow the mess. |
| 21–25 s | snip | Deepest: inside one macrophage edge to edge (nucleus pores, rough ER, Golgi, mitochondria, lysosomes, digesting vesicles, ferritin). Haem ring + iron dot bitten open → vivid green | **Step 3:** they snip your red / dye. Out comes **green.** |
| 25–29 s | yellow | Green strip bends to yellow; yellow dots leave in the plasma between red cells | Snip again: **yellow.** / Then it's carried away. |
| 29–33 s | twist | Outside shin, olive-yellow bruise; paint can slashed out; red → green → yellow chips | Nothing green was added. / It's your red, **taken apart.** |
| 33–37.5 s | clock | Two same-green patches "newer"/"older", clock with "?" | Same green, different ages. / Colour's no reliable **clock.** |
| 37.5–44 s | end | ▶▶ WITHIN 2 WEEKS fades; reverse scan; smile; side-eye + finger wag at the table | Red, green, yellow, gone. / Your blood's been **busy.** → hook pops in at 43.7 s |
| 44–45 s | settle | = frame 0 | hook |

Surface inset "ON YOUR SKIN" (5–29 s): red-purple → dark red-brown → purple-brown with olive rim → muted olive (23.6 s) → yellow (27.5 s). Meter "TRAPPED BLOOD" 5.3–29 s.

## Review
**Round 1 — FIX (no blockers).** Should-fix: burst too busy for "Dye spills out" to read; "red dye" leader ended on a plain cell; cells leaving the vessel too small, no wall gap; impact star a dark blob, no table jolt, small mark; captions fading in over five wipes. Nits: navy x-ray ghost, black rings over the pool, plate positions, STEP chip switching early, molecules under the inset, empty lower third in twist/clock.
**Round 2 — SHIP.** All fixes landed. One should-fix: pale clean-up cells read as faces (two dots over a bean nucleus, teardrop tail like a speech bubble) at 18–19 s → fixed by the animator on the owner's request (lobe instead of tail, dots scattered, cells enter one after the other), checked by the director at 18.5 s; no third review round.

## Nits left
- The dye cloud reads as a pink haze plus specks, not a dramatic red billow.
- The vessel wall never shows a clear hole where the cells squeeze out (red tick marks only).
- The red mark on the shin at 2.5 s is readable but small (~35 px).
- Scan thorax (lungs/ribs) dark navy for ~0.5 s in hook and end (shared body overlay).
- "Snip again: yellow": the second step is a reduction, not a cut (picture shows a bend). Owner kept the wording.
- "Nothing green was added" partly restates "Out comes green".
- The "red dye" leader is long (~400 px) across pool cells.
- Caption gaps at wipes are ~0.45 s (rule relaxed to ≤0.5 s).

## Competitor
@8bit_sciences has a bruise video (strip in [[Style guide]] → References): log hits a wrist, red-cell heap in skin layers, white macrophages, green → yellow, DAY HUD. Overlap is the topic and the burst/crew middle. Ours differs: avatar + shin/table hook, frame-0 question, dive inside one macrophage to the molecule, "nothing green was added" twist, "colour is no clock" myth-bust, word-only stages. Owner chose to keep it (2026-12-10).

## Detail upgrade (over 07)
New tissue layers drawn with the any-zoom `kit.Cells` (fat lobules with signet nuclei and septa vessels, periosteum fibrous + cambium layers, cortical tibia with osteons, lamellae, canals, lacunae) and a new deepest level: inside one cell, edge to edge, with organelles, then the molecule-level haem → biliverdin → bilirubin change.

## Next upgrade (for 09)
Move the organelle painters from `mc_static` into `kit.py` as `cell_interior(view, spec)` on top of `Cells`, so any cell type becomes a parameter list for the deepest scene. Also consider moving `lay_at`/`ds43` (avatar at z < 1 with outline-priority downsampling) into `avatar.py` as an opt-in.

## Lessons added (step 7)
- Style guide: "Learned on [[08 Bruise]]".
- `ideator.md`: new Lessons section — check the Style guide's competitor references and flag overlap before pitching.
- `storywriter.md`: new Lessons section — avatar actions must fit the sprite (arm reach, trousers, framing); match the verb to the chemistry.
- `animator.md`: crowd-event spotlight rule, captions 0.4 s into wipes, cells never read as faces, leaders from the target's geometry, fade by dither/shrink, no blue in the x-ray ghost; minimum bar moved to `scenes_bruise.py`.
- `reviewer.md`: repeat-offender checks for face-like cells, dark-hole fades, navy ghost.

## Sources used on screen
- Cleveland Clinic, Bruises — https://my.clevelandclinic.org/health/symptoms/15235-bruises (leak from vessels under the skin; red/purplish → brown, green, yellow; fade within ~2 weeks).
- Jeney V, Eaton JW, Balla G, Balla J. Natural history of the bruise. Oxid Med Cell Longev 2013. PMC3671564, DOI 10.1155/2013/703571 (red cells burst outside vessels; HO-1 cleaves haem → biliverdin + iron → ferritin; macrophage haemoglobin uptake).
- OpenStax Anatomy & Physiology 2e, 18.3 Erythrocytes — https://openstax.org/books/anatomy-and-physiology-2e/pages/18-3-erythrocytes (macrophages; biliverdin green, bilirubin yellow; bruise colours; bilirubin carried in blood).
- Maguire S, Mann MK, Sibert J, Kemp A. Can you age bruises accurately in children? Arch Dis Child 2005;90:187–189. PMC1720275 (colour is no reliable clock; abstract level only).
- Supporting, not on screen: Langlois NE et al. 2015 (HO-1 timing, abstract); Gozzelino, Jeney, Soares 2010 (biliverdin reductase, search only); The Scientist (colour varies with depth, skin tone).

## To do
- Owner: check audio.
- Post kit in [[Social media]] when ready.

## Related
[[07 Sunburn]] · [[Blood, bruises and clean-up cells]] · [[Skin and sunburn]] · [[Style guide]]
