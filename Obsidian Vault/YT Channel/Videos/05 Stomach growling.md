---
tags: [video, yt-channel]
status: v1 done, reviewed (2 rounds + 1 final fix pass checked by director); audio + @8bit_sciences not checked yet
length: 45s
made: 2026-12-05
---
# 05 Why your stomach growls (it's not begging for food)

**Hook:** quiet room, the avatar's belly growls out loud. "Quiet room. Tummy growls. / Is it hungry? Not quite."
**Twist:** a growl doesn't always mean hungry. Gut muscle squeezes gas and fluid along (stomach *and* small intestine). Between meals a cleaning wave (migrating motor complex, phase III) sweeps leftovers, mucus and germs through about every 90–120 min, timed by motilin; eating switches it off. An empty gut is louder because there's no food to muffle it.
**Anatomy refs:** [[Stomach and small intestine]] · [[Breathing]] (ribs/diaphragm)

## v1 (2026-12-05)
**File:** `Projects/pixel-studio/out/stomachgrowl.mp4` (1080×1920, 30 fps, 45 s, loop 0 px in the decoded MP4).
**Code:** `scenes_stomachgrowl.py`, `audio_stomachgrowl.py`, `render_stomachgrowl.py` (scenes: hook, fed, empty, wave, wall, sound, truth, eat, out, end). `python render_stomachgrowl.py --sheet` for a contact sheet, `python render_stomachgrowl.py <scene>` to re-render one.
**Briefs:** `out/stomachgrowl/beat_sheet.md` (beat sheet, fact table, owner decisions), `out/stomachgrowl/anatomy_brief.md`.
- New in `avatar.py` (append-only, old sprites 0 px mismatch): expressions `glance_worry`, `embarrassed`, `bored`, `curious`; eyes `down`, mouth `wavy`; poses `POSE_HANDS_BELLY`, `POSE_PAT_R`; `belly_rumble()` shake marks; optional 6th posed-arm value = draw the arm over the clothing seams.
- Detail bar raised over 04: J-shaped stomach cut open (serosa/muscle/mucosa, rugae, gas pocket with flat air–fluid level, churning food), duodenum C-loop round the pancreas, six cut-open coils with plicae, colon frame with haustra, liver, gallbladder, spleen, two-dome diaphragm, ribs, lungs/heart, pelvis, bladder, aorta/IVC/mesenteric/iliac vessels with flowing red cells, mesenteric fat everywhere. Deepest scene: small-intestine wall edge to edge (fat, mesenteric vessels, serosa, longitudinal muscle, myenteric ganglia, circular muscle, submucosa, muscularis mucosae, crypts with lime motilin cells, villi with lacteals and capillary loops) with 3 squeeze rings pinching the lumen.
- Image-scout run 2 (trial): new note [[Stomach and small intestine]], ~24 refs over two passes (second pass at the owner's request for the standing gas bubble, ribs + gut together, retried Wikimedia files).

![[stomachgrowl-v1-frames.png]]

## Beat sheet (final)
| Time | On screen | Caption |
|---|---|---|
| 0–5 s | Neutral avatar → belly rumble → hands to belly, worried glance, look down (hands off by ~2.9 s) → scanner: hoodie → ribs → gut → flash 4.3 s → dive in | Quiet room. Tummy **growls**. / Is it **hungry**? Not quite. |
| 5–9 s | ▶▶ AFTER A MEAL. Full stomach, churning food, muffled rings | Full gut: food **muffles** / the noise. |
| 9–13 s | ▶▶ HOURS LATER (fast-forward glitch). Food gone, gas + fluid squirt along | Squeeze **gas** and water / and it gurgles. |
| 13–17.5 s | ▶▶ CLEAN-UP WAVE. Teal glow zone with 3 squeeze rings from the antrum (faint duodenal flash) down the coils; motilin dots hop into vessels | Every couple of hours, a / **cleaning** wave sweeps by. |
| 17.5–23.5 s | Deepest scene: intestine wall, rings pinch the lumen and push crumbs, mucus, bacteria | It **sweeps** out leftovers, / mucus and germs. |
| 23.5–28.5 s | Stomach ripple + coil band; rings leave the stomach (dim through ribs) and coils | Not just the stomach. / **Empty** gut = no padding. |
| 28.5–36 s | ▶▶ THE TRUTH. Fork + apple icon slashed, 12 lime timer dots tick round | A growl doesn't always / mean **hungry**. // It's the **cleaning** crew / on a fasting timer. |
| 36–40 s | ▶▶ EAT AGAIN. Food enters down the esophagus, wave off, rings muffled | Eat, and the wave **stops**. / Sounds get muffled. |
| 40–45 s | Zoom out, reverse scan, relieved → small rumble → 3 belly pats + smile, settle on frame 0 | Just **housekeeping**. / Carry on. |

## Review
- **Storywriter caught:** "it's not about being empty" is half true (empty = louder) → title changed to "not begging for food"; ghrelin dropped (sources conflict); counter dropped (90–120 min is the gap between waves, not time since meal); Cleveland Clinic page not found, Colorado State page cert error → not cited.
- **Anatomist caught (10 flags, all applied):** wave = zone of repeated squeezes, not one ring; start at antrum with duodenal flash (sources say antrum or duodenum); motilin dots hop into a vessel, not "toward the muscle"; empty stomach = collapsed sac with rugae, gas at top of fundus; food enters from the top; fork/apple icon instead of a "mouth" icon; stomach grows down not sideways (avatar torso width).
- **Animator deviations:** cameras pulled back a bit (cameo covered the fundus); fundus moved under the diaphragm band; transverse colon drawn behind the duodenum so the C-loop reads.
- **Reviewer round 1 (FIX, no blockers):** "blue vessel" (actually the slate-tinted spine → bone colour), deepest scene not edge to edge, grey glitch block in the squeezed lumen, label under the cameo, wave too small, belly pat at the hip with a frown. All fixed.
- **Reviewer round 2 (FIX):** wave still small, wave-label leader 300–450 px across the stomach, jagged villi, messy dissolve; "detached hand" blocker was really the pocket seam drawn over the hand. Owner asked for one more fix pass (no third review): all fixed; director checked frames at 15.8/16.4/20.5/42.8 s and the decoded loop (max diff 0).
- **Nits left:** bent villi edges have 1-px stair steps; the moving wave label passes over the antrum/upper coils; lower third (pelvis/thighs) still reads a bit like filler; chest wireframe is blue-violet (ribs, not blood); "MOTILIN" sub-line is small.
- Not reviewed: audio (belly-rumble synth, pats, ticks, lo-fi pad) — check by ear.

## Sources used on screen
- Takahashi 2012, J Neurogastroenterol Motil 18(3):246, PMC3400812: MMC phases, phase III every 90–120 min in humans, motilin tracks phase III, feeding stops it (full text)
- Sanger et al 2011, Front Pharmacol, PMC3174087: meal replaces MMC with a feeding pattern; phase III cleansing (full text, partial)
- Deloose et al 2012, Nat Rev Gastroenterol Hepatol 9:271, doi:10.1038/nrgastro.2012.57: MMC definition, purpose not fully understood (abstract only)
- Tomomasa et al 1999, Am J Gastroenterol 94(2):374, PMID 10022632: gut sounds rise and fall with MMC phases (abstract only)
- Scientific American, *Why does your stomach growl?*: sound "just as often" from the small intestine; louder when empty (page read)
- Harvard Health, *Stomach growling and other digestive noise*: gas moved by contractions; a noisy abdomen doesn't necessarily mean hungry (page read)
- Motilin cell location: Front Endocrinol 2019;10:278, PMC6533539 (image-scout read; used for the dot placement only)

## To do
- [ ] Listen to the audio
- [ ] Check @8bit_sciences for a stomach-growl Short before posting

## Related
[[Channel idea]] · [[Style guide]] · [[04 Brain freeze (ice cream too fast)]]
