---
tags: [style, yt-channel]
---
# Style guide

## Current style: "clean cross-section" (v2, chosen 2026-12-02)
- Dark grid background (`#0e1219`, grid `#161c27`)
- Story told by **zoom levels**: outside → cross-section inside the body → back outside
- **Particles** do the work (blood cells, amino acids, urea, water as tiny sprites)
- **Colour change over time** + time-skip HUD (`▶▶ HOUR 3`, `▶▶ DAY 2`)
- Small labels with leader lines, no big text boxes
- **Channel avatar** (since 2026-12-03): one reusable character with a face (`avatar.py`, variant A "teal hoodie"; variant B "amber tee + curls" kept for later). It's the only character: no other mascots, no faces on organs, no speech bubbles.
- Slice-wipe transitions (white line sweeping down)
- Ends by looping back to the first frame (the neutral, clothed avatar)
- Font: Silkscreen (free, OFL)
- Canvas: 270×480 drawn, scaled ×4 → 1080×1920, 30 fps
- Length: ~45 s (under 60 s)
- Captions: 1–2 short lines at the top (until there's a voiceover)
- Audio: soft lo-fi chords + gentle SFX (made in code, no copyright issues)

![[protein-v2-frames.png]]

## Learned on [[02 Swallowing gum]]
- **Correct anatomy**: front view, person's left = viewer's right. Spec every organ's position for the animator before drawing. Use the anatomy notes in this vault once they exist.
- **Packed backgrounds**: inside scenes are full of neighbouring organs, vessels with flowing cells and bacteria. Very little bare grid.
- **Grand opening**: start on the full body silhouette and dive into the organ (flash + bass hit), with a mini-map "you are here" during inside scenes.
- Keep the time HUD + mini-map through the ending, so viewers know where and when we are.

![[gum-v1-frames.png]]

## Learned on [[03 Holding your breath]]
**Went well:** fixing the angle before drawing; checking claims in full text; the anatomist catching real errors before animating (acid can't cross into the brain, only CO₂ can; an impossible loop pose); the pixel-perfect loop; the detailed organs.
**Went badly → new rules:**
- The opening was weak (small faceless outline) → **grand opening on the avatar**: hook action + expression, scanner peels clothes → ribs → organs, heartbeat builds, flash + bass drop + dive. The ending reverses it and settles on frame 0.
- Too much, too fast (8 beats in 30 s, 5–7 labels, unexplained jargon) → **~45 s, one idea per beat, each caption ≥3.5 s, max 2 labels per scene, plain word first ("voice box (glottis)"), one everyday comparison, cut side facts.**
- Detail came last and cost extra rounds → **detail builds up inside each video** (simple outside, richest in the deepest scene) and **each video is more detailed than the last**.
- Round 1 of review was spent on text under the Shorts UI and small labels → **safe zone + label size go in the animator brief from the first build.**
- The time HUD fades out in the last beat, so the loop frame matches exactly.

![[breath-v1-frames.png]]
![[breath-v2-frames.png]]

## Learned on [[04 Brain freeze (ice cream too fast)]], [[05 Stomach growling]], [[06 Cracking knuckles]]
**Went well:** the image-scout + anatomist pair caught real errors before animating (wrong wave shape, empty stomach drawn full, a hand too small to zoom into, collaterals that can't be in that slice); every twist ended up hedged to what the sources really say; all three loops pixel-exact; every video raised the detail bar (head section with meninges → gut wall edge to edge → bone/cartilage zones).
**Went badly → new rules:**
- Sources the pitch named didn't exist or said less than claimed (04 "Mündel 2012", 05 "not about being empty", 06 "harmless") → **the ideator marks its sources as unverified; the storywriter opens each one, and when sources disagree the caption says "still debated" instead of picking one.**
- Labels caused most review fixes in every video (plates over the subject's cells, leaders crossing bone or the whole stomach, labels lingering after their object leaves, sub-lines ~21 px) → **short leaders that don't cross the subject, plates beside the subject not on it, labels fade with their object, sub-lines at least 40 px font too.**
- Anything blue or violet in the body got flagged as a "blue vessel" (falx, spine, rib wireframe) → **no blue/violet tints inside the body; bone is bone-coloured.**
- The cameo covered the subject (fundus, a nerve) and a label sat under it → **plan each camera so the subject and labels stay out of the top-right cameo box.**
- Props and hands broke the illusion (floating cone, belly pat at the hip, a "detached" hand, rough hook hands) → **props are always held by the avatar's own arm, and hand poses are checked at full size on the contact sheet.**
- The image-scout needed a second pass every time for missing views → **it checks every beat's view is covered and runs its own second pass before reporting.**
- Light things read as holes (06 gas pocket drawn dark) → **gas and fluid are pale with a bright rim, never darker than the tissue around them.**

## Learned on [[07 Sunburn]]
**Went well:** first video built on the story rules: problem in the first second, mystery hook, but/so links, "not heat" held back to beat 6, gag ending; the reviewer's story check passed in both rounds. The storywriter dropped two pitch claims it couldn't source (peeling removes cancer-risk cells, p53) instead of softening them. The anatomist caught a pose that couldn't happen (pat out of reach), the forearm hidden under the sleeve, and an implied cause (dying cells → red). Deepest scene is the most detailed yet (4 strata with their own cells, papillae with widening loops). Loop pixel-exact; 2 rounds, SHIP.
**Went badly → new rules:**
- Labels again caused most round-1 fixes (plates over cells, a leader ending on nothing) → **a leader ends exactly on its target; plates go outside rings/insets.**
- The caption's payoff ("That's the red") was too subtle to see → **the change a caption names must be obvious on a phone: ≥1.5× size change and a clear colour shift.**
- A tossed hat flew into the caption and flakes drifted under the cameo → **anything thrown or floating stays out of the caption band and the cameo box.**
- Round nuclei in pink cells read as eyes → **nuclei off-centre and lumpy; cells are inset polygons, not ellipses.**
- Sources: two of the timing sources and the sunburn-cell look are search-level only → keep the HUD in words when sources give ranges.

![[sunburn-v1-frames.png]]

## Learned on [[08 Bruise]]
**Went well:** the twist is one strong colour story (red → green → yellow) and the deepest scene went a level deeper than ever: inside one clean-up cell, then down to the molecule being snipped. The new `kit.Cells` helper drew fat, periosteum and osteon bone at any zoom. The anatomist caught four sprite limits before the build (arms can't reach the shin, no bare legs, feet out of frame at zoom 1, mini icon too short), so the animator built fixes instead of failing. Loop pixel-exact; 2 rounds, SHIP.
**Went badly → new rules:**
- The topic was picked although @8bit_sciences' own bruise video sits in this guide's References → **the ideator checks these references and flags overlap before pitching.** Our angle (inside the cell, "colour is no clock") was kept different.
- Events in a crowd were invisible again (impact star, one bursting cell among 150, cells leaving the vessel) → **push in, dim the rest ~60 %, swell the event ≥2×, hold ~1 s.**
- Effects faded toward the background and turned into dark holes and black rings four times → **fade by dither or shrinking, never by mixing to the background colour.**
- Captions faded in over wipes again (five times) → **start a caption 0.4 s into a slice wipe.**
- Pale cells read as faces with speech-bubble tails → **scatter vesicle dots (never two above one), no bubble-like tails.**
- The x-ray ghost and scan thorax were navy → **no blue in the ghost body either.**
- Real bruises only go faintly green → **honest muted olive on skin; vivid colour only on the colour-coded molecule.**

## Learned on [[09 Sweat has no smell]]
**Went well:** a whodunnit spine (three suspects, then three steps) with a SMELL meter that stays empty until the reveal. The anatomist's check before the build removed moving bacteria, loose drops in ducts and a wrong enzyme at no render cost. `kit.cell_interior` drew a whole new kind of cell for the deepest scene. 2 rounds, SHIP.
**Went badly → new rules:**
- A setup caption at 17 s used the twist word ("wrapped") → **keep the reveal's key word out of every earlier caption; tease with "a secret" instead.**
- "Suspect n of 3" ran straight into "Step n of 3", plus chips repeating both → **one numbered counter per video, and no chip that repeats the caption.**
- The sheared head tilt looked deformed in the hook → **move the head as one piece, let the neck follow, sell it with the eyes and mouth.**
- The camera pushed in while the hook caption was still up, so the sun and face slid under it → **caption out before any push.**
- Bacteria "edging toward" food → **microbes and fluids only move the way they really do.**
- Two round glints on an enzyme and a hollow DNA ring read as eyes → **star glints, off-centre; fill tangles evenly.**

## Learned on [[10 Eye floaters]]
**What worked** — A single bent shape ties the bundle, retinal shadow and sky view together. A fixed landmark makes it clear that the bundle keeps drifting after the eye stops. The contact sheet and the decoded loop both matched at the seam.

**What the contact sheet caught**
- The returning sky inset overlapped the cameo. Fade the cameo as soon as the inset returns. Check the transition as well as each settled shot.
- The outer light paths reached the wall too early. Track every ray tip through the full camera push and keep the reveal outside the crop until its cue.
- Vessel contrast competed with the shadow. Dim neighbouring details until the shadow reads clearly at phone size.

Independent review was skipped at the owner's request. Audio listening is still pending.

![[floaters-v1-frames.png]]

## Learned on [[11 Spinning]]

- **Check the whole room at phone size.** Small hands and oversized legs looked especially odd beside the door. Draw the standing figure and doorway on one floor plane at eye level. Check the head clearance, hand size and reach against the knob before animating.
- **Keep the change in view.** A close-up of a drifting speck hid the moment that explained the dizziness. Hold the same hair bundle and a fixed upright guide in the same crop for all three poses. The tips lean one way, stand upright, then lean the other way.
- **Show what bends.** The jelly wall bows. The hairs pivot together at their narrow bases while the cells stay planted. Drive the gel, hair angle and bend meter from the same motion.
- **Say what the viewer is doing.** “STOP SPINNING” made the moment clearer than “BRAKE”. A short wince connects the stop to the feeling. Then show the fluid moving and the hairs tipping the other way before naming the sensation.

## Learned on [[12 Raisin fingers]]

- **Scan the body part the viewer is watching.** The torso distracted from the wet fingers. Clip both sweeps to the hand and land on the index pad.
- **Let the picture deliver the punchline.** “Time to dry your hands” gives the smile room before the second mug and its lower chime surprise the viewer.
- **Check the frames on both sides of a grip change.** Let the thumb disappear behind the fingers during the turn. Keep the heel of the palm wide enough to taper naturally into the wrist.
- **Clear the label before tissue moves.** Keep one landmark fixed and carry the light across the cut when matching a skin crease to a fabric fold.
- **Keep the music gain fixed when softening an effect.** Check the decoded peak and listen across the loop after the final mix.

## Story, not a lesson (my note, 2026-12-09)
Videos 01–06 felt like a teacher reading the textbook. From 07 on, tell it like the teacher who hooks you with a story:
- The avatar has a **problem** in the first 2 s, and the hook is a **mystery** ("Your brain can't feel pain. So why does it hurt?"), not a topic.
- Beats link with **"but" / "so"**, never "and then". Each beat raises the next question.
- Something **builds** (meter, timer, the face getting worse), with a struggle before the reveal.
- The **answer is held back** until the twist, which lands as a reveal.
- Captions in the **present tense, to "you"** ("You take a bite. Your nerves panic."). No "this is called…".
- **End on a feeling or a gag**, not a summary.
Facts and sources stay exactly as strict as before.

## Later
- Add more **realism** (denser tissue textures, a hand-drawn "outside" shot)
- Voiceover → then shrink/remove captions

## Older experiments
v1 RPG style (too simple):
![[pixel-ref-kidneys.png]]

Mascot-in-rainy-scene test (cute, but not the direction; the channel avatar replaced it):
![[style-test-rain.png]]

## References (NOT mine — reference only, never put in videos)
@8bit_sciences bruise video, 1 frame per second:
![[ref-8bit-sciences-bruise-frames.png]]
What I like: zoom outside→inside, mass particles, time skip, loop.

Scab video ("8BIT EDUCATION" watermark, 27 s), 30 frames (added 2026-12-03):
![[ref-scab-frames.png]]
What's worth learning: one locked cross-section for the whole middle, stacked layers (skin cells with nuclei / pink dermis with vessels / yellow fat) filling the frame; big bold 2-line captions with yellow key words; a colour-coded stage tag (SECOND → MINUTE → DAY → WEEK) plus progress dots; one tiny dark label box; dither dissolve from the knee into the section and back.

Dopamine / texting video (@hormone.levels, 36 s), 30 frames (added 2026-12-03):
![[ref-dopamine-texting-frames.png]]
What's worth learning: a relatable everyday situation (texting at 3 AM) carries the science; painterly, moody lighting on a close-up character; a phone UI inset; one named meter (DOPAMINE) always top-left; an escalating counter (6 → 10 → 147 checks); depth from blurry foreground particles in the synapse; a gag ending ("SMACK!", "GAME OVER, CONTINUE? 3… 1").

![[ref-rainy-cottage.png]]
![[ref-jungle-monkey.gif]]
![[ref-chunky-cat.png]]
