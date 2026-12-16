---
tags: [video, yt-channel]
status: done, reviewed (2 rounds, verdict SHIP); audio not checked yet
length: 45s
made: 2026-12-12
---
# 09 Fresh sweat has no smell. So who made the stink?

**Story spine:** you lift an arm on a hot day, sniff and recoil → *but* fresh sweat has no smell → *so* who did it? Suspect 1 (cooling sweat) and suspect 2 (thick armpit sweat) don't smell → suspect 3: the bacteria living on your skin → a bacterium pulls in a wrapped package, snips it and pops the smell free → reveal: the smell was in the thick sweat all along, wrapped up → gag: the avatar waves at its tiny tenants, one curl puffs back, it leans away.
**Hook (frame 0 and last frame):** "Fresh sweat has no smell. / So who made the **stink?**"
**Twist:** bacteria don't make the smell from nothing; they unwrap one that was secreted odourless.
**Anatomy refs:** [[Sweat glands and skin bacteria]] (image-scout, 23 refs), [[Armpit glands and odour pathway]] (anatomist), [[Skin and sunburn]].

## v1 (2026-12-12)
**File:** `Projects/pixel-studio/out/sweat.mp4` (1080×1920, 30 fps, 45 s; decoded frame 1349 = frame 0, 0 px).
**Caption choice (owner, 2026-12-12):** the "secret" caption at 17 s ships, because the first wording gave away "wrapped" before the twist. The first wording ("The thick sweat hides wrapped / smells. Who can unwrap them?") is kept in `out/sweat_alt.mp4`, not for posting.
**Code:** `scenes_sweat.py`, `audio_sweat.py`, `render_sweat.py` (scenes: hook, cool, thick, crowd, wrapped, gate, snip, free, twist, end, settle; `--alt` renders the unused first wording; `SWEAT_WORKERS`, default 1). `kit.py` gained `cell_interior(view, spec)` and its helpers (additions only). `avatar.py`/`lib.py` untouched.
**Briefs:** `out/sweat/beat_sheet.md`, `out/sweat/anatomy_brief.md`.

![[sweat-v1-frames.png]]

## Beat sheet (final)
| Time | Scene | On screen | Caption |
|---|---|---|---|
| 0–4.6 | hook | Arm up, sniff, recoil, mustard curls; scan to x-ray, armpit stays skin; flash, dive | Fresh sweat has no smell. / So who made the **stink?** |
| 4.6–8.6 | cool | Skin cutaway; small coil, liquid column up a corkscrew duct to a pore | **Suspect 1** of 3: cooling sweat. / Mostly water. No smell. |
| 8.6–12.6 | thick | Bigger, wider coil; cream into the hair follicle | **Suspect 2** of 3: thick armpit / sweat. No smell either. |
| 12.6–16.6 | crowd | Lights up on round and rod bacteria; cream slides onto them | But your skin has tenants. / **Suspect 3** of 3: bacteria. |
| 16.6–20.6 | wrapped | Inside a cream droplet: curl + sulphur dot + two-bead tag | Thick sweat hides a **secret.** / Who can open it? |
| 20.6–24.6 | gate | Deepest: one bacterium edge to edge; two-lobed gate rocks a package in | **Step 1** of 3: a bacterium / pulls one package in. |
| 24.6–28.6 | snip | Peptidase removes the end bead; meter still empty | **Step 2:** an enzyme snips off / one end of the tag. |
| 28.6–32.6 | free | Lyase frees the curl; meter climbs; zoom out to the skin | **Step 3:** a second enzyme / pops the smell **free.** |
| 32.6–36.4 | twist | Bacteria puff curls; cards wrapped → freed | The smell came **wrapped up.** / Bacteria unwrapped it. |
| 36.4–44 | end | Reverse scan, relieved, sniff, shrug, wave, last puff, lean-away | Blame the tiny **tenants,** / not the sweat. → hook at 43.7 |
| 44–45 | settle | = frame 0 | hook |

Meter "SMELL" (empty until ~29.3 s). HUD in words only: no source gives a time until odour develops.

## Review
**Anatomist (before the build):** bacteria can't crawl toward food; ducts carry a liquid column, not drops; the armpit coil is bigger, not deeper; the gate is a rocker in the membrane only; the step 2 enzyme is PepV, not PepA; a full overhead arm raise hides the armpit.
**Round 1 — FIX (no blockers).** Sheared head tilt looked deformed; sun and face slid under the hook caption during the dive; "wrapped smells" at 17 s gives the twist away; 4 s without a caption in the ending. Nits: small puffs, small meter label, navy armpit hairs, duplicate SUSPECT/STEP chips, muddy droplet, gate touching the wall.
**Round 2 — SHIP.** All ten fixes landed; loop exact in both files.

## Nits left
- 41.8 s: neck a little long and the sleeve edge stair-stepped in the lean-away.
- 33–35.5 s: a few curls overlap the bacteria, pass behind the "freed smell" card or drift into the right-hand UI strip.
- 36.6–37.0 s: faded HUD remnant for ~0.2 s.
- 3.7–4.9 s and 36.3–38.9 s: no caption (dive, reverse scan).
- Bacteria, gate and enzymes are far bigger than life; no scale is claimed.

## Competitor
Web search found no @8bit_sciences video on sweat or armpit smell (2026-12-12). Their YouTube Shorts page was checked directly the same day: jellyfish stings, splinters, funny bone, bone healing, no sweat. @bodyinpixels' YouTube Shorts page (11 videos): no sweat either. TikTok's video list didn't load and Instagram was not checked.

## Detail upgrade (over 08)
A whole bacterium edge to edge, zooming 1× → 3.3×: mesh wall, two-layer membrane, two-part ribosomes, twisted DNA tangle, a rocking two-lobed gate with protons. New surface scene (stacked flakes, hair cuticle scales, dividing cocci, club rods) and working glands with pulsing liquid columns.

## Next upgrade (for 10)
Move the posed-arm, head-tilt, shrug, lean and open-hand layer (`_sprite_p`, `limb_field`, `arm_pose`) and the warm thorax (`organs_layer`, `arm_bones`) from `scenes_sweat.py` into a shared `body.py`. Then try a second cell type through `cell_interior`, adding `nucleus` and `vesicles` keys.

## Lessons added (step 7)
- Style guide: "Learned on [[09 Sweat has no smell]]".
- `storywriter.md`: keep the twist word out of earlier captions; one numbered counter per video; microbes and fluids must move as they really do.
- `animator.md`: no sheared heads; captions out before a camera push; labels end before a camera move; no paired round glints; minimum bar moved to `scenes_sweat.py`.
- `reviewer.md`: repeat-offender checks for the same.
- `image-scout.md`: process diagrams missing three times → go to Europe PMC figures first.

## Sources used on screen
- Natsch A, Emter R. The specific biochemistry of human axilla odour formation. Philos Trans R Soc B 2020;375:20190269. PMC7209930 (odourless precursors; enzymes inside bacteria). Most of the text read.
- Rudden M et al. Sci Rep 2020. PMC7385124, DOI 10.1038/s41598-020-68860-z (uptake and release of 3M3SH in *S. hominis*). Most of the text read.
- Identification of a staphylococcal dipeptidase involved in the production of human body odor. J Biol Chem 2024, DOI 10.1016/j.jbc.2024.107928, PMC11742315 (PepV removes the end bead).
- OpenStax Anatomy & Physiology 5.2 — https://openstax.org/books/anatomy-and-physiology/pages/5-2-accessory-structures-of-the-skin (eccrine and apocrine glands).
- Cleveland Clinic, Body odor — https://my.clevelandclinic.org/health/symptoms/17865-body-odor
- Supporting: ASM, Microbial Origins of Body Odor (2021), "almost entirely odorless", why the hook says "fresh"; Shinaoka 2021, PMC8118561 (gland depths, search summary only).

## To do
- Owner: check audio.
- Post with the kit in [[Social media]] (cover: `out/sweat_cover.png`).

## Related
[[07 Sunburn]] · [[08 Bruise]] · [[Style guide]]
