---
tags: [video, yt-channel]
status: v1 done, reviewed (2 rounds, verdict ship); audio + @8bit_sciences not checked yet
length: 45s
made: 2026-12-04
---
# 04 Brain freeze (ice cream too fast)

**Hook:** "Ice cream hurts your head. Your brain can't feel pain."
**Twist:** nothing froze in your head. Cold on the roof of the mouth sets off nerve endings, the signal rides the trigeminal (main face) nerve, and the brain files it as "forehead" (referred pain). Brain *tissue* feels no pain. Head vessels *may* widen too, but experts still debate it.
**Anatomy refs:** [[Mouth and palate]] · [[Face nerves and pain (trigeminal)]] · [[Brain, meninges and brain arteries]]

## v1 (2026-12-04)
**File:** `Projects/pixel-studio/out/brainfreeze.mp4` (1080×1920, 30 fps, 45 s, loops 0 px diff in the encoded MP4).
**Code:** `scenes_brainfreeze.py`, `audio_brainfreeze.py`, `render_brainfreeze.py` (scenes: hook, palate, endings, route, brain, artery, truth, warm, out, end). `python render_brainfreeze.py --sheet` for a contact sheet, `python render_brainfreeze.py <scene>` to re-render one.
**Briefs:** `out/brainfreeze/beat_sheet.md` (beat sheet, fact table, owner decisions), `out/brainfreeze/anatomy_brief.md`.
- New in `avatar.py`: expressions `wince`, `strain` (squeeze eyes + tense brows + new `grit` mouth, no puffed cheeks), `glance` (`side` eyes); hook poses with a cone in the viewer's-left hand and the viewer's-right hand on the forehead. Old expressions unchanged (0 px mismatch on the avatar sheet).
- Detail bar raised over breath2: front-view head section with skull, dura/CSF/pia, folded brain, falx, paired ACAs + MCAs, ganglia + pons, palate mucosa section with capillaries and nerve endings, frost particles, domed tongue.
- First image-scout run (trial): 3 new anatomy notes, ~60 refs after a second pass for missing views. Owner said it's good, so the trial stop can come out of CLAUDE.md.

![[brainfreeze-v1-frames.png]]

## Beat sheet (final)
| Time | On screen | Caption |
|---|---|---|
| 0–5 s | Neutral avatar → cone → big bite → wince, hand to forehead (down by 3.1 s) → scanner: hoodie → skull → brain → flash 4.3 s → dive into the mouth | Ice cream hurts your **head**. / Your brain can't feel pain. |
| 5–9 s | ▶▶ COLD HITS. Front-view mouth section, frosty scoop on the palate | Cold hits the **roof** / of your mouth. |
| 9–13 s | ▶▶ SIGNAL. Palate lining section, nerve endings spark (dither dissolve in) | Nerve **endings** there / shout: it's **freezing**! (9.5–13.0) |
| 13–17.5 s | Sparks ride the V2 cable through the skull base to the ganglion | The signal rides the / face's main **nerve**. (from 13.5) |
| 17.5–23.5 s | ▶▶ PAIN PEAK. Deepest scene: brain from the front, roots into the pons, forehead scalp/bone band glows orange | **Wrong caller ID**: the / brain says "forehead". |
| 23.5–28.5 s | Brain artery between the hemispheres, dashed "maybe" swell + "?" | Head vessels may **widen** too. / Experts still **debate** it. |
| 28.5–36 s | ▶▶ THE TRUTH. Probe through a skull window touches cortex: nothing lights; only the mouth nerve glows | Nothing **froze** in your head. / Brain tissue feels no pain. // The **alarm** starts in your / mouth, not the brain. |
| 36–40 s | ▶▶ WARM-UP. Tongue domes up against the palate, frost melts, meter drains | Tongue on the **roof** of your / mouth can **help**. |
| 40–45 s | Zoom out, reverse scan, smile, cone gag (avatar lifts the cone in its hand ~43 s, glances, lowers it out of frame by 44.15 s), settle on frame 0 | Next bite? Go **slow**. |

## Review (2 rounds)
- **Storywriter caught:** the pitch's "Mündel 2012" source doesn't exist; the ACA-widening study is a 2012 conference abstract that Hensel 2019 calls non-significant → vessel beat hedged; "brain has no pain nerves" is half true → twist says "brain tissue".
- **Anatomist caught:** forehead hand would cover the scan; forehead glow must be on scalp/bone, not cortex; probe must touch cortex, not dura/vessels; forehead stays a symbolic zone (V1/V2 relay not sourced); mouth gap exaggerated (schematic). Re-verified the pain-sensitivity fact (Fontaine 2018); BrainFacts URL dead.
- **Render bug (me):** hook post-flash zoom box ran past the canvas (crash); fixed with a clamp.
- **Reviewer round 1:** no blockers. Should-fix: orange glow spilling onto the cortex (brain outline poked past the dura), gap between ganglia and pons, label sub-lines ~21 px. Nits: label ghosting at the 9 s cut, hand down late, stray rings round crystals, faint "?", blue falx, blocky tongue, no probe window. All fixed.
- **Reviewer round 2:** SHIP, all 10 fixes pass.
- **After review (owner asked, 2026-12-04):** end-gag cone no longer floats: the avatar's own viewer-left arm lifts it beside the shoulder (43.0–43.8 s), glances, and lowers it out of frame (gone by 44.15 s). Loop still 0 px.
- **Nits left:** thalamus flash is a dotted tan diamond on the cortex surface (18–23 s); "?" pulse dips to olive/near-black and sits ~100 px from the artery; "BRAIN TISSUE" label lingers after the probe retracts (33–36 s); "TONGUE" plate crowds the left V2 cable (37–39.5 s); probe window small and near-black; cameo fades in over the right nerve at 5.5 s; label plates are bigger now (56/48) — fallback 48/48 if they feel heavy.
- Not reviewed: audio (check it yourself).

## Sources used on screen
- Harvard Health, *What happens during a brain freeze*: https://www.harvardhealth.org/pain/what-happens-during-a-brain-freeze-and-is-it-harmful (page read)
- UCLA Health, *Physiology of an ice cream headache*: https://www.uclahealth.org/news/article/physiology-ice-cream-headache (page read)
- Hensel et al. 2019, Front Neurol 10:677, doi:10.3389/fneur.2019.00677: trigeminal cold receptors, MCA flow up more with headache, mechanisms unclear (full text)
- Fontaine et al. 2018, Brain 141(4):1040: dura + nearest vessels pain-sensitive, brain tissue not (intro read)
- Sebastianelli et al. 2025, J Headache Pain, PMC12837522: ICHD-3 cold-stimulus headache (partly read)
- Bonemazzi et al. 2023, Life 13:973, PMC10144624: palate trigeminal, constriction then dilation (full text)
- 2012 ACA abstract (Blatt, Falvo, Jasien, Serrador) via ScienceDaily/LiveScience: ⚠️ primary not read; only used as "may widen"

## To do
- [x] Listen to the audio
- [ ] Check @8bit_sciences for a brain-freeze Short before posting
- [x] Fix the floating cone (avatar now holds it)

## Related
[[Channel idea]] · [[Style guide]] · [[03 Holding your breath]]
