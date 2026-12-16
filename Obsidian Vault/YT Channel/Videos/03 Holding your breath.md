---
tags: [video, yt-channel]
status: v2 done, reviewed, ready to post (audio checked, competitor checked)
length: 45s
made: 2026-12-03
---
# 03 Holding your breath

**Hook:** "Hold your breath. Out of oxygen?"
**Twist:** when you gasp you're NOT out of oxygen. CO₂ builds up, turns into acid in the brain's fluid, brainstem sensors read it, and the breathing rhythm never actually stops. You only hold the brake. ("Alarm, not empty".)
**Anatomy refs:** [[Breathing]]

## v2 (2026-12-03): avatar, grand opening, 45 s
**File:** `Projects/pixel-studio/out/breath2.mp4` (45 s, loops 0 px diff). **Code:** `scenes_breath2.py`, `audio_breath2.py`, `render_breath2.py` (scenes: hook, alveolus, acid, brain, sensor, rhythm, twitch, gasp, out, end). **Briefs:** `out/breath_v2/beat_sheet.md`, `out/breath_v2/anatomy_brief.md`.
- New: reusable avatar (`avatar.py`, variant A teal hoodie; variant B amber tee kept for later), scanner-reveal opening, easier captions (plain word first, max 2 labels), smoke-alarm comparison, carotid inset dropped.
- **Review round 1:** no blockers. Should-fixes: two captions too short ("Hold your breath." 3.0 s, "You only hold it back." 2.2 s); face rose through the caption in the dive; CO₂/acid dots too small in the brainstem scene; science sub-words + HUD text too small; avatar missing 5–31 s. Nits: idle first half-second, harsh flash, dive aimed at the liver, mini-map marker hard to see, loop not pixel-exact in the MP4. The O₂-gauge worry was dismissed (it's inside the safe zone).
- **Fixed:** captions retimed (all ≥3.5 s; beat 6 now 25–32 s, beat 7 32–36 s), caption fades before the dive, dive aims at the left lung base, softer flash, 16 px dots with a yellow acid pop and a lighter brain-fluid pool, "BRAINSTEM" → "BRAIN FLUID" label swap, bigger sub-words + HUD, pulsing mini-map ring, **avatar cameo portrait top-right 5.5–32 s** (calm → tense → sweat → strain), loop 0 px diff even in the encoded MP4.
- **Review round 2:** ready to post. Nits left: "PHRENIC" sub-word ~22 px; the cameo could shrink ~15%; ~0.3 s caption gap at the 25 s wipe.
- Audio checked by me: good. @8bit_sciences checked: no overlap.

![[breath-v2-frames.png]]

## v1

**File:** `Projects/pixel-studio/out/breath.mp4` (1080×1920, 30 fps, loops: 0 px diff first vs last)
**Code:** `scenes_breath.py`, `audio_breath.py`, `render_breath.py`. Run `python render_breath.py --sheet` for a contact sheet, or `python render_breath.py <scene>` to re-render one scene (scenes: hook, alveolus, acid, sensor, rhythm, twitch, gasp, loop).
**Briefs:** `out/breath/beat_sheet.md` (beat sheet + fact table), `out/breath/anatomy_brief.md`

![[breath-v1-frames.png]]

## Beat sheet (final)
| Time | On screen | Caption |
|---|---|---|
| 0–3 s | Faceless silhouette at rest, chest breathes in and freezes full, dive into the chest, flash + bass hit | Hold your **breath**. / Out of **oxygen**? |
| 3–8 s | Alveolus + capillary, cells stay bright red. Meter "O2: LOWER, NOT EMPTY". Mini-map on | Oxygen **dips**… / but isn't **gone** |
| 8–13 s | ▶▶ EASY PHASE. Tissue capillary: CO₂ enters a red cell → H⁺ ("H+ = acid") | **CO2** piles up. / Blood turns **acidic**. |
| 13–18 s | Brainstem front view, paired CO₂/acid sensors on the front of the medulla. Inset: CO₂ crosses from blood into brain fluid and becomes H⁺. Inset: carotid body "extra sensor" + nerve IX | Brain **sensors** / read the **acid** |
| 18–22 s | Cutaway into the medulla: rhythm cluster keeps firing under a "YOU: HOLD" brake from above | Your brain **never** / stops the rhythm |
| 22–26 s | ▶▶ STRUGGLE PHASE. Glottis shut, pulses down the phrenic nerves, diaphragm twitches, no air moves | **Diaphragm** twitches. / No air moves. |
| 26–28.5 s | Glottis opens, chest gasps wide, O₂ meter unchanged, stamp "ALARM, NOT EMPTY" | You gasp with / oxygen **left** |
| 28.5–30 s | Zoom out, chest breathes out to rest = frame 0 | (beat 1 caption) |

## Review (2 rounds)
- **Anatomist caught:** H⁺ can't cross the blood-brain barrier, CO₂ does (beat 4 redrawn); loop pose conflict (frame 0 = resting chest); sensor is a pair, rhythm-maker is deeper; carotid body ≠ sinus; hold brake comes from the cortex above.
- **Reviewer round 1:** text under the Shorts UI (bottom 300 px / right edge), labels too small, inset "empty rings" glitch at 18 s, wipes 0.1–0.3 s late, sternum read as trachea over the heart, weak gasp. All fixed.
- **Round 2:** ready to post, with 4 nits.
- **Detail pass (my request, 2026-12-03):** much more detailed organs: shaded lungs with lobes/fissures + bronchial tree, heart with chambers + great vessels + coronaries, two-dome diaphragm with central tendon, ribs + cartilage, liver/stomach/spleen, tracheal rings + larynx, a folded brain with cerebellum instead of the flat slab, biconcave red cells, detailed carotid + glottis insets. Fixed all nits: trachea behind the heart, sensor labels un-stacked, bold gasp with air rushing in, carotid body a proper oval (internal carotid posterolateral), heart shifted right, phrenic nerve off the aortic arch, "YOU: HOLD" leader untangled. Extra review: ready to post. The heart shift is one constant (`HEART_DX` in scenes_breath.py) if it should go further right.
- Not reviewed: audio (check it yourself).

## Sources used on screen (checked 2026-12-03)
- Cross et al. 2013, PLoS ONE, PMC3694127: easy phase with glottis closed, struggle phase starts with involuntary contractions (full text read)
- Parkes 2006, Exp Physiol, doi:10.1113/expphysiol.2005.031625: rhythm continues, breakpoint not explained by blood gases alone (abstract)
- Dujić et al. 2009, J Appl Physiol, doi:10.1152/japplphysiol.00334.2009: involuntary movements more frequent + shorter late (abstract)
- Nattie & Li 2012, Compr Physiol, **doi:10.1002/cphy.c100083** (the DOI below was wrong): central chemoreception, many brainstem sites (abstract)
- OpenStax A&P 22.3 (CO₂ crosses the blood-brain barrier → H⁺) and 22.5 (CO₂ → H⁺ + bicarbonate in red cells, chloride shift) (full pages read)
- Carotid body reviews, e.g. Physiol Rev 2021 PMC8526340 (excerpts only)
- StatPearls / NCBI Bookshelf pages could not be opened (captcha), so they're not used. NBK545289 may not be about chemoreceptors.

---
*Research notes below are from before the build.*

## ⚠️ Fix the angle first
"CO₂, not low O₂, makes you gasp" is **too simple**, and the sources below don't fully back it:
- The urge to breathe is driven mainly by **CO₂ building up**. ✅
- But oxygen still matters: breathing pure O₂ first almost **doubles** breath-hold time, and breathing low-O₂ air first almost **halves** it (Parkes).
- What triggers the final gasp (the "breakpoint") is **still not fully known**. It isn't explained by blood gases or the carotid bodies alone. One idea is sensors in the diaphragm itself (Parkes).
- When you give up, you still have plenty of oxygen: arterial O₂ is about 62 mmHg at the breakpoint vs about 100 normally (Parkes, citing Lin 1974).

**Safer angle:** "You're NOT out of oxygen when you gasp. The alarm is mostly CO₂ building up, and your brain never actually stops the breathing rhythm."

## Facts + sources
**CO₂ is the main alarm. The sensor sits on the front of the medulla.**
- Central chemoreceptors sit in the anterior / ventrolateral medulla. They react to pH dropping as CO₂ builds up in the brain fluid, and they dominate breathing drive normally. StatPearls (NIH Bookshelf): https://www.ncbi.nlm.nih.gov/books/NBK545289/ and https://www.ncbi.nlm.nih.gov/books/NBK482456/ (⚠️ search summary only)
- Review: Nattie & Li 2012, *Central Chemoreceptors: Locations and Functions*, Comprehensive Physiology. doi:10.1002/j.2040-4603.2012.tb00403.x (⚠️ not read, fetch blocked)

**Carotid bodies = backup sensors (O₂, CO₂, acid).**
- The carotid body senses a rise in CO₂, a drop in O₂ and a drop in pH, and signals the brain through the glossopharyngeal nerve. StatPearls: https://www.ncbi.nlm.nih.gov/books/NBK482456/ (⚠️ search summary only)
- Review: Prabhakar 2000, *Oxygen sensing by the carotid body chemoreceptors*, J Appl Physiol. doi:10.1152/jappl.2000.88.6.2287 (⚠️ not read)

**Your brain never stops breathing. You only suppress it.**
- The central respiratory rhythm keeps going during breath-holding. You can't stop it voluntarily, and normal people can't hold their breath until they pass out. Parkes 2006, *Breath-holding and its breakpoint*, Exp Physiol 91(1):1–15. doi:10.1113/expphysiol.2005.031625 (✅ abstract read via search)

**The struggle phase: the diaphragm twitches on its own.**
- A maximal breath-hold has an easy phase and a struggle phase. In the struggle phase, the breathing muscles contract involuntarily against the closed glottis, more often and harder over time. These are "involuntary breathing movements" (IBMs), and no air moves. Bangor Univ. paper (2024) + Cross et al. 2013, PLoS ONE. doi:10.1371/journal.pone.0066950 (✅ abstract read via search)
- Dujić et al. 2009, J Appl Physiol: IBMs get about twice as frequent toward the end. doi:10.1152/japplphysiol.00334.2009 (✅ abstract summary)

**Hyperventilating first is dangerous (only if this goes in the video).**
- Hyperventilating lowers CO₂, which delays the urge to breathe while oxygen keeps falling. This is the main cause of shallow water / hypoxic blackout. StatPearls *Shallow Water Blackout*: https://www.ncbi.nlm.nih.gov/books/NBK554620/ (⚠️ search summary only)
- US military HPRC: there's little evidence it helps you hold your breath longer, and it's extremely dangerous. https://hprc-online.org/physical-fitness/injury-prevention/prevent-shallow-water-blackout (⚠️ search summary only)
- If used: frame it as **"never do this"**, never as a trick. Better: leave it out.

## Do NOT put on screen
- "Low oxygen has nothing to do with it" (false, see above)
- "CO₂ alone causes the gasp" (the breakpoint isn't fully explained)
- Breath-hold times, or any "try this" / "hold longer" tip

## To do
- [x] Choose the angle (safer angle chosen 2026-12-02)
- [ ] Open the StatPearls pages + Nattie & Li by hand to confirm
- [x] Check @8bit_sciences for a breath-hold Short
- [x] Beat sheet
- [x] Listen to the audio
- [x] Check @8bit_sciences before posting

## Related
[[Channel idea]] · [[Style guide]] · [[Breathing]] · [[02 Swallowing gum]]
