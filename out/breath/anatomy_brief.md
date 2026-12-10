# 03 Holding your breath: anatomy brief

Canvas 270x480 drawn, scaled x4. Front view: person's left = viewer's RIGHT, person's right = viewer's LEFT (unless a beat says otherwise). "World" coordinates = the gum-Short body coordinates in `scenes_gum.py` (use the same `T()` transform: screen = (world - centre) * z + (135, 240)).
Vault note used: `Anatomy/Breathing.md` (owner). Refs looked at for position only: brainstem-ventral-in-situ, glottis-open-closed-hromi, carotid-body-grays, phrenic-nerves-front-botos, thorax-ribs-diaphragm-alila.

---------------------------------------------------------------------------------------------------

## 0. FLAGS (beat sheet and the gum constants)

### BLOCKER
- **B1. Beat 4: "H+ reaches a glowing patch" implies blood H+ travels to the medulla.** It doesn't. H+ and bicarbonate barely cross the blood-brain barrier; CO2 does (it is lipid-soluble). The sensor neurons sit in brain fluid and sense H+ made there, from CO2 that diffused in from the capillary, via CO2 + H2O -> H+ + HCO3-. Fix: in beat 4 draw a small capillary beside the sensor patch (red cells inside, thick wall line). Grey CO2 dots cross the wall into a pale teal-grey "brain fluid" area. Yellow-orange H+ dots appear in that fluid, on the patch side, and the patch pulses. Do NOT draw H+ dots flowing out of the vessel or travelling up from the lungs. Beat 3's red-cell H+ stays as is (that is the blood-side chemistry). Caption "read the acid" is fine as written. Source: Nattie & Li 2012 (doi:10.1002/cphy.c100083); Parkes 2006.
- **B2. Loop contradiction, beats 1 vs 8.** Beat 1 starts with the chest rising then freezing full, but beat 8's last frame (chest full and frozen) must equal frame 0. Frame 0 cannot be both "before the rise" and "full". Pick one: (A, recommended) frame 0 = rest chest (relaxed, diaphragm domed). Beat 8 ends with a short exhale settle back to that exact rest pose, and beat 1 inhales from it. Real people exhale after a hold anyway. (B) frame 0 = already full and frozen; beat 1 has no visible rise, and the "soft inhale" SFX plays at the tail of beat 8 under the wipe/zoom-out. Animator must reuse one pose function for frame 0 and the last frame.

### SHOULD-FIX
- **S1. Sensor patch ("glowing patch on the front of the medulla").** Make it a PAIR of patches (one each side of the midline), on the front surface at the top of the medulla, right where it meets the pons (ventral surface, near the pontomedullary junction; this is the retrotrapezoid-nucleus area per Nattie & Li 2012 / Guyenet reviews, PMC6825900). Label "CO2 / acid sensors". Never "the" centre, never mid-medulla. The pre-Bötzinger rhythm-maker (beat 5) is a different, deeper, more caudal cell group in the ventrolateral medulla and does not sit on the surface. So beat 5 must be a cutaway/window into the medulla, not a zoom on the glowing patch. The sensors talk to the rhythm group (RTN neurons project to the pre-Bötzinger complex). Draw a short line patch -> rhythm cluster.
- **S2. Beat 2 -> 3 colour logic.** Beat 2: "bright red stays bright"; beat 3: "cells darken slightly". The darkening is falling O2 saturation, not acid. Do not make the cell darken at the moment H+ appears; darken it slowly (one palette step) across beats 3-4, with no label tying colour to acid. Also: beat 3 is a systemic capillary (CO2 coming from tissue), not the alveolus. Say so with a "tissue" cell beside the capillary, or keep generic. Inside the cell, most H+ is buffered by haemoglobin and most bicarbonate leaves; "dots pile up" is schematic. Fine, but let a few H+ vanish into dark Hb dots and a few pale HCO3- dots exit, so it is not misleading (OpenStax ref: co2-transport-rbc-openstax.png).
- **S3. Carotid inset scale and wording.** The carotid body is about 3-5 mm, the common carotid about 6-8 mm: the body is ROUGHLY HALF the artery's width, an oval lump, not a speck. It sits in the crotch of the fork, tucked on the back wall (peeks into the V from behind). Draw the ICA/ECA as plain tubes (NO bulge at the start of the ICA; the bulge is the sinus = pressure, not in this video). "Backup" is a bit low-key: carotid bodies do sense O2/CO2/acid and contribute; Parkes 2006 says the gasp isn't explained by blood gases / carotid bodies alone. Suggest label "small extra sensor" (storywriter owns the wording). Give it a thin cream nerve (IX) running to the medulla.
- **S4. The "hold brake" in beat 5.** The voluntary hold comes from higher brain (cortex) acting on the breathing circuits, not from the pons or medulla. Draw the brake as a small block or arrow arriving from ABOVE (off the top of the frame / from the cerebrum underside) pressing on the output side of the rhythm cluster, labelled "you: hold". Not from the pons.
- **S5. Beat 6 amplitude.** With the glottis shut, the diaphragm contracts but almost no air can enter, so keep the twitch SMALL (dome down about 4 px, not the 12-14 px of a real breath), lungs stay drawn at the frozen full size, ribs jitter 1 px. Intervals should shorten over the beat (Dujić 2009: more frequent). "Glottis closed in struggle phase" is "unverified" in the fact table: a review (PMC4540420) describes the struggle phase as involuntary contractions against a closed glottis; it is not universal (some people hold with the glottis open and use muscle tone). Owner to read the Dujić 2009 full text before keeping the "SHUT" claim as absolute.
- **S6. Brainstem orientation traps.** The owner's best ref (brainstem-ventral-in-situ.png) is the brain seen from BELOW; in that view the person's left is the viewer's left. Don't copy any asymmetric detail. Draw the brainstem symmetric about x=135, and only the carotid/IX nerve is asymmetric (placed on the viewer's left = person's right, see beat 4).
- **S7. Gum silhouette: reuse most, fix these** (see section 1).

### NIT
- N1. Beat 7: after a hold, people usually puff out some air, then gasp in. One 0.15 s outward puff of the chest before the big inhale is optional; not required.
- N2. Phrenic branches: the motor branches mostly spread on the UNDERSIDE (abdominal surface) of the diaphragm. Owner's note says "from above", which is fine for a simple front view: end each nerve in a short 3-4 twig fan in the muscle band of the dome, don't draw the nerve crossing the central tendon.
- N3. Beat 5 rings pulse at about 1 per second for readability; real resting breathing is about 12-15/min. Fine, but don't say a rate.
- N4. O2 particle colour is not defined in the beat sheet. Suggest pale cyan-white small dots with a 1 px ring (not blue-red blood confusion; blood remains red). CO2 grey-white, H+ yellow-orange, HCO3- pale lilac, as per house palette.
- N5. In the hold, alveolar CO2 also builds up (gradient flattens), so CO2 dots should hesitate/leave slowly in beat 2, and the O2 dots keep coming in at a lower rate. Avoid any dot count that implies "empty".
- N6. Fact-table items still unverified (NBK545289, NBK482456, OpenStax URL, glottis). My search found the phrenic course in StatPearls NBK513325 (title not checked) and a review for RTN location (PMC6825900); owner to check.

---------------------------------------------------------------------------------------------------

## 1. Silhouette beats 1 and 8 (outside view, plus the dive)

**Reuse from `scenes_gum.py` unchanged:** BODY_C (135,240), HEAD, NECK, TORSO (about 120 px wide at the chest, shoulders y 170-195, hips about 336-356), BODY_FILL / BODY_LINE, SPINE, RIB / RIB_ENV / ENV_POLY, LUNG colours, LIV / SPLEEN / DIAPH colours, LUNG_R, LUNG_LT base shapes, LIVER_PTS, floaters, MINI settings (MINI_Z 0.22, 32x64 at (6,39), centre (135,250)).

**Correct / add (the gum chest is static and a bit crude):**
1. The gum "breathing" scales the lungs 3.5 percent and clips to a static rib envelope. For a breath-hold hook the chest itself must visibly rise. Make `rib_env`, TORSO chest points and the diaphragm functions of a breath parameter b (0 = rest, 1 = full).
2. Diaphragm is drawn as a single line: draw it as a filled band (2-3 px thick, #7a4a62) with its two domes. Keep DIAPH_PTS geometry (right dome apex (112,222), central dip (136,232), left dome apex (162,228); the right is about 6 px higher over the liver). At b=1 move every point except the lateral attachments down: right apex 222 -> 234, centre 232 -> 240, left apex 228 -> 240; lateral ends (78,246) / (194,250) down only 4. At b=1 it looks flatter.
3. Lungs follow the diaphragm: apex fixed at y 168; bottom edge = diaphragm line. Stretch vertically about 6 percent (bottom edge down about 10 px) and widen 3 percent. The liver moves down with the right dome (+10 px), the heart drops about 3 px.
4. Chest outline at b=1: TORSO chest points (y 195-300) out 2 px per side; ribs rotate up/out (each rib's lateral end up 1-2 px); shoulders up 1 px. Rib envelope +3 px. Sternum forward is invisible in front view, leave it.
5. Heart: gum HEART_PTS (x 130-164, y 198-230) is a bit small: scale by 1.1 about (147,215) so the right border sits about 10 px right of midline and apex about 30 px left of midline (viewer's right). Keep apex down and to the viewer's right.
6. Bronchi are drawn on top of the heart in `organs_front`. Draw the carina at (134,197) and the two main bronchi BEFORE the heart (heart covers the bronchi) or dim them. Right main bronchus (viewer's left): shorter, steeper, to (118,212). Left (viewer's right): longer, flatter, to (154,214).
7. Lung lobes (needed for "3 lobes viewer's-left / 2 + notch viewer's-right"), as 1 px darker lines, LUNG_L colour:
   - Viewer's-left lung (right lung, 3 lobes): horizontal fissure (84,207) -> (127,207); oblique fissure (84,207) -> (113,226). The wedge between them is the middle lobe; above the horizontal = upper; below/lateral = lower.
   - Viewer's-right lung (left lung, 2 lobes): oblique fissure (188,205) -> (163,229). Cardiac notch is already in LUNG_LT: keep the notch against the heart at about (141-152, 190-226).
8. The lung widths in the gum are slightly odd (left lung bbox 52 wide vs right 49); make the left lung 3-4 px narrower at the bottom (the heart takes the space) and keep both lateral edges 3-4 px inside the rib envelope.
9. Ribs: there are only 8 pairs drawn. OK for a Short. Fill the gaps between ribs with a 1-2 px dim red-brown muscle line (#4a2a30, intercostals; external fibres slope down and toward the midline "hands in pockets") so beat 6/7 jitter has something to move.
10. Mini-map markers: see section 8.

**Dive:** centre world (135,212), z 1 -> about 2.2 over the last 0.5 s of beat 1, then flash at 2.5 s. At z 2.2 the screen shows world x 12-258 and y 104-322: both lungs, ribs, heart, diaphragm dome, liver edge, and the stomach top, which is what beat 1 says. Keep the faint floaters.

Full-body proportions at z=1: head 56 px tall (y 100-156), neck y 150-172, chest y 170-260, trachea x 134 from y 150 to the carina (197), clavicles y 176-184, hips about y 340.

Palette (on #0e1219 bg): body fill #161e2f, line #6e82a7, lung #2a2236 / edge #4a3858, heart #62202e / #7e2a3a, liver #3a2420 / #5a382a, diaphragm #7a4a62, ribs #3e4a62.

---------------------------------------------------------------------------------------------------

## 2. Beat 2: alveolus with a thin capillary line

| Item | Look | Where / size | Neighbours / motion | Plain line |
|---|---|---|---|---|
| Alveolus | Thin-walled round air sac, drawn as a dark-teal hollow (#10222c) with a very thin pale-pink rim (1 px), about 90 px across | Centre-left of frame (cx about 120, cy about 270). A cluster, not one lone bubble | Packed with 5-7 neighbour alveoli in a grape cluster around an alveolar duct; the duct runs up (toward top) to a terminal bronchiole (tube with a slightly thicker pink-grey wall, small smooth-muscle dashes). Walls shared between neighbours (septa) | Air sac where oxygen gets into blood |
| Capillary | One thin line hugging the alveolar wall; 8-10 px wide (red cells go single file) | Along the right half of the sac wall, curving round | Inside, the wall is "1 cell + 1 cell" so draw ONE line, not a thick wall. Red cells flow along it slowly, left to right | Tiny blood vessel that touches the sac |
| Pulmonary arteriole / venule | Branches in the neighbouring septa: arteriole dark red alongside the bronchiole, venule bright red | At the edges and corners | Arteriole feeds the capillary net, venule drains it; flow toward the venule | Vessels bringing and taking blood |
| Red blood cell | Biconcave disc: 8-9 px wide, 3-4 px thick side view; face-on a round disc with a lighter dimple. Cell is about 1/28 the alveolus width, do not make it bigger | Single file in the capillary | Bright red #d8323c on bright cells, dark red #8a1e2e for low-O2 | Carries oxygen |
| O2 dots | Pale cyan-white 2 px dots (see N4) | Move from the sac into the cell | Fewer/slower later in the beat, but never zero | Oxygen is dipping, not gone |
| CO2 dots | Grey-white 2 px | Leave the capillary toward the sac | Linger in the sac; the sac air slowly fills with grey, slowly | Waste gas piles up |
| Optional extras | Type II cell (small round bump in the wall, pink), alveolar macrophage (a bigger grey blob, about 14 px, drifting in the sac) | One of each | Nice for density | |

Motion: sacs expand/hold, frozen full (they do not breathe during the hold); only the red cells and dots move. Meter "O2: LOWER, NOT EMPTY": keep the bar clearly more than half.
Mistakes to avoid: thick walls; red cells as big as the alveolus; blue venous blood; sacs drawn as single round balloons (alveoli are polygons packed together).

---------------------------------------------------------------------------------------------------

## 3. Beat 3: red cell, CO2 -> H+

- **Scene:** a capillary (horizontal tube, 22-28 px wide in this zoom) at the top-left third; red cells 16-18 px across (face-on and tilted); a tissue cell (large pale round cell with nucleus, 50 px) below the tube for the CO2 source. Neighbours: more capillaries with flowing cells, a couple of tissue cells, thin fibres. Dim, below subject brightness.
- **Red cell contents (one zoomed cell, 60-70 px):** disc with a dimple, a few dark dots for haemoglobin, a small "CA" enzyme blob (optional).
- **Particle path:** CO2 (grey-white) from the tissue cell -> through the tube wall -> plasma -> into the cell -> + water (tiny "H2O" dot) -> a brief "carbonic acid" flash (white) -> splits into H+ (yellow-orange) and HCO3- (pale lilac). HCO3- exits the cell; H+ stays and gathers; a few H+ vanish into the Hb dots (buffering). Optional: a green Cl- dot enters as the HCO3- leaves (chloride shift).
- **Labels:** "CO2", "H+ = acid". Colour shift across the beat: bright -> one step darker.
- **Plain line:** Carbon dioxide turns into acid inside blood.
- **Mistakes:** CO2 flowing the wrong direction (it goes INTO blood in tissue); drawing H+ as coming from the lungs; blue cells.

---------------------------------------------------------------------------------------------------

## 4. Beat 4: brainstem from the front, with sensors and carotid inset

**What it is:** the stalk under the brain: midbrain (top) -> pons (the bulge) -> medulla (tapers into the spinal cord). From the front it sits in front of the cerebellum, which peeks out from behind both sides.

**Layout on the 270x480 canvas** (keep y < 110 free for the caption and top-left mini-map at x 4-40, y 37-105):

| Part | Position / size (screen px) | Look |
|---|---|---|
| Midbrain | y 130-184; width about 56 at the top, x 107-163, the two peduncles splay upward like a V with a small notch between (interpeduncular fossa) at (135,142) | Warm grey-pink #9a7a86 on dark bg |
| Pons | y 184-246; bulge width 84 (x 93-177) at y 215, narrowing to 64 at y 246. A vertical groove x=135 (basilar artery, 3 px, bright red) | Same hue, a bit lighter; faint horizontal fibre lines |
| Medulla | y 246-312; width 46 (x 112-158) at top tapering to 30 (x 120-150) at y 312 | Slightly paler #b08c98 |
| Pyramids | two vertical ridges either side of the midline fissure, x 126-134 and 136-144, y 250-306 | Subtle highlight line |
| Olives | ovals about 12x26 at (113,272) and (157,272), bulging 3-4 px past the medulla edge | Slightly darker bumps |
| Spinal cord | x 121-149, from y 312 to the bottom of the frame | Continues the medulla, same width |
| Vertebral arteries | (116,312)->(122,282)->(132,248) and the mirror; join the basilar at (135,246) | Bright red tubes 2-3 px, with tiny moving cells |
| Sensor patches (pair) | (119,255) and (151,255), each about 11x7 px, ventral surface at the top of the medulla | Glow: core #ffd070 with a 3 px orange halo, pulse 1 s; ring of H+ dots around them |
| Cranial nerve stubs | IX / X rootlets beside each olive at (106,282) and (164,282), short cream lines; VII/VIII at the pontomedullary corners (108,248)/(162,248) | Cream #e8d8a8, 1-2 px |
| Cerebellum | behind and either side of the medulla/pons: x 40-105 and 165-230, y 230-340 | Dark ribbed folia (concentric thin lines), #3a2230 |
| Cerebrum (undersurface) | temporal lobes either side of the midbrain: x 30-100 and 170-240, y 120-260, rounded with gyri lines; hypothalamus/mammillary bumps at (135,128) | Dim pink-brown #3a2a34 |
| Blood-brain-barrier vessel | small vessel beside the left sensor patch, about 6 px wide, coming from the vertebral artery at (112,262) | Red, thick wall line #6a2a34 |

- **Beat action (B1 fix):** CO2 dots cross the vessel wall into the teal-grey fluid, H+ dots appear next to the patch, the patches pulse faster; ping SFX speeding up.
- **Carotid inset (lower left, circle about r 40 centred (58,400), clear of the spinal cord x 121-149):** shows one carotid fork (person's right = viewer's left; the other side is symmetric and not drawn). Common carotid 26 px wide at the bottom, splitting into ECA (toward the viewer's left) and ICA (viewer's right/straight up), uniform tubes (no sinus bulge). Carotid body = oval 12-14 px x 8-10 px, tan-orange #c8a070, tucked in the crotch at the V, slightly behind the tubes. Behind the artery, the internal jugular vein is darker (purple-red #5a1e3a, not blue); the vagus runs as a thin cream line beside. Nerve IX: thin cream line from the body up and out of the inset, running to the medulla's viewer's-left side at (108,268), with small pulses. Leader line "Carotid body" and a tiny "Nerve IX".
- **Where the fork sits in the world:** at jaw/chin level in the neck, about (127,154) on the viewer's left (and (143,154) mirror), where the mini-map marker should flash.
- **Neighbours to pack:** the vertebral/basilar arteries, cerebellum, temporal lobes, spinal cord, the cranial-nerve stubs, small vessel net in the brain tissue, a few glial/neuron icons in the dim background.
- **Plain line:** Your brain has sensors that notice the acid.
- **Mistakes:** drawing the sinus bulge; sensors in the middle of the medulla; a single central patch; the cerebellum in front of the brainstem; asymmetric brainstem; red cells drawn in the CSF.

---------------------------------------------------------------------------------------------------

## 5. Beat 5: the rhythm-maker in the medulla (cutaway)

- **Framing:** a see-through window cut into the medulla about 120x120 px, centred (135,270). Background layers, dim: neuron cell bodies (round 8-10 px with 3-4 short dendrite lines), star-shaped glia (dimmer), a capillary with dark-red cells, vertical fibre bundles.
- **Rhythm clusters:** two paired groups of 6-8 neurons, one each side of the midline, in the lower-lateral part of the window at about (110,285) and (160,285), each about 28 px across (small, deep). Ring pulses expand from each cluster every 1 s (cream-white ring expanding 28 -> 60 px, fading); the two sides pulse together.
- **Connections:** short line from each sensor patch (top of the window, at (119,255) and (151,255)) into the nearest cluster; output: a thicker fibre from each cluster that runs down to the bottom edge and off, toward the spinal cord (it leads to the phrenic nerves in beat 6).
- **Brake icon:** a small block/arrow from the TOP of the frame onto the output fibres (see S4), a small icon labelled "hold". Pulses continue under it.
- **Label:** "RHYTHM: still on".
- **Plain line:** Even while you hold, the breathing rhythm keeps firing; you're just holding it back.
- **Mistakes:** rhythm cells on the surface; one centre in the middle of the medulla; pulses that stop when the brake appears.

---------------------------------------------------------------------------------------------------

## 6. Beat 6: glottis shut, phrenic nerves, diaphragm twitch

**Layout:** the thorax from the dive, z=1.9, centred world (135,205) (screen = (world - (135,205)) * 1.9 + (135,240)); this shows world y 79-331, so the neck (y 150-172) is near the top of the frame and the diaphragm and liver edge near the bottom. Use the section-1 body, chest frozen at b=1, everything dim except the nerves and diaphragm.

**Glottis inset** (circle, r about 38, at screen (205,120), leader line to the larynx at world (135,158)):
- View from ABOVE (superior view, the owner's best ref glottis-open-closed-hromi.png). FRONT of the person at the BOTTOM of the inset, BACK at the TOP.
- Bottom: the epiglottis, a pale cream leaf/arc spanning the lower third (#c9a48a), points toward the viewer (bottom edge).
- Top: oesophagus entrance/dark band, and two small rounded arytenoid lumps (cream) on the top edge.
- Vocal folds: two pale pink-white bands (#e0c8c0), 3 px wide each, from a point at the bottom centre (anterior commissure, local (60,78) in a 120x120 local frame) to the arytenoids at the top.
  - OPEN (breathing): V shape, arytenoids apart at (42,22) and (78,22); the space between the folds is a dark triangle (#3a1220) = the glottis, with a slightly lighter pink pit (trachea) visible. Triangle about 36 px wide at the back, 56 px tall.
  - CLOSED (hold): arytenoids move together to (55,22) and (65,22); the folds lie against each other = ONE pale vertical line (about 5-6 px wide), no dark gap. V -> line.
- Surrounding walls: tan-brown mucosa #8a5a52 with soft darker rim.
- Plain line: the door in your throat is shut, so no air can come in.

**Phrenic nerves** (cream-yellow #e8d68a, 1 px, pulse dashes 3 px moving down at about 70 px/s, from the neck to the diaphragm):
- Start at the neck, C3-C5 (mostly C4), at the side of the neck just beside the spinal column; show them as coming from the spinal cord at (128,160) and (142,160) (two small roots joining).
- Run down in front of the lung roots, between the lung and the heart, along the pericardium (the sac around the heart).
- Viewer's-left (person's right): (126,158) -> (124,174) -> (126,190) -> (128,205) -> (126,220) -> ends in a 3-4 twig fan into the right dome at about (118,226). Runs along the right heart border, then down with the vena cava.
- Viewer's-right (person's left): (144,158) -> (146,174) -> (151,190) -> (163,206) -> (167,220) -> a fan into the left dome at about (166,230). Runs over the front of the left ventricle, toward the apex.
- They stay in front of the lungs' medial edge. Don't draw them crossing the central tendon.
- Pulse timing: each twitch sends one pulse from the neck, arriving at the dome 0.25 s later; the dome twitches on arrival.

**Diaphragm** (band with central tendon):
- Muscle ring is the thick red-purple band (#7a4a62 -> #8a4a64 when contracting); the middle (central tendon) is a flat pale-white-pink patch (#d8c0c8) about 40 px wide under the heart at (140,230). Aorta, IVC and oesophagus pass through it (skip).
- Twitch (b=1 frozen pose): right apex y 234 -> 238 -> 234 (down 4 px), centre 240 -> 244 -> 240, left apex 240 -> 244 -> 240; 0.12 s down, 0.2 s back. At 0.6 s, 1.5 s, 2.2 s, 2.8 s, 3.3 s, 3.7 s into the beat (shortening intervals); amplitude may rise 20 percent over the beat. Ribs jitter 1 px; intercostal strips flicker; lungs do NOT change size; liver nudges +/-1 px.
- "Air in" arrow: a short grey arrow on the trachea that flickers to a tiny stub and dies, with a "blocked" tick; never fills.
- Neighbours to pack: liver under the viewer's-left dome, stomach top under the viewer's-right dome, spleen at the far right behind it, heart with a beat (dim), lungs full, ribs, spine, aorta's shadow, the stomach air bubble optional.
- Plain line: Your diaphragm keeps trying to breathe, but the door is shut.

Mistakes: phrenic nerve starting from the skull; running behind the heart; both nerves on one side; glottis seen from the side; epiglottis at the top; lungs inflating in the twitch; the diaphragm drawn flat with no dome.

---------------------------------------------------------------------------------------------------

## 7. Beat 7: the gasp

- Glottis inset: closed line -> open V in 0.2 s (same inset, same place). Bass-free whoosh.
- Chest: b 1 (frozen full) -> a big, fast breath. (If you used B2 option A, the chest would have fallen slightly toward rest during the hold; otherwise just a visible fresh surge.) Diaphragm: moves by the full amount: right apex 234 -> 242, left 240 -> 248 (flattening), ribs up/out 2 px, intercostals tighten, lung bottoms follow, liver +6 px. Air-in arrow turns green-white and runs down the trachea into the lungs. Optional: tiny puff out first (N1).
- Meter: O2 bar unchanged and clearly above the bottom. Stamp "ALARM, NOT EMPTY".
- Plain line: The gasp comes while oxygen is still there.

## 8. Beat 8 and mini-map markers

Beat 8: wipe + zoom out from z 2.2 to 1.0, back to the section-1 silhouette. See B2 for the loop pose.

Mini-map (gum settings: MINI_Z 0.22, 32x64 at screen (6,39), centre world (135,250); mini px = (world - (135,250)) * 0.22 + (16,32); screen px = mini px + (6,39)). Marker = 1-2 px bright dot, blinking.

| Beat | Marker world pos | Mini px | Screen px |
|---|---|---|---|
| 2 alveolus | (104,214), lower part of the viewer's-left lung | (9,24) | (15,63) |
| 3 red cell | same lung area, or the heart (147,214) if the capillary is systemic | (9,24) or (19,24) | (15,63) or (25,63) |
| 4 brainstem + sensors | (135,140), skull base in the head | (16,8) | (22,47) |
| 4 carotid inset (flash for 1 s) | (127,154) | (14,11) | (20,50) |
| 5 rhythm-maker | (135,142), same dot, pulsing | (16,8) | (22,47) |
| 6 glottis (first 0.8 s) | (135,158) | (16,12) | (22,51) |
| 6 diaphragm / phrenic (rest) | (135,228) | (16,27) | (22,66) |
| 7 gasp | glottis (135,158), then lungs/diaphragm (135,228) | (16,12) then (16,27) | (22,51) then (22,66) |

The mini-map is only drawn in beats 2-7 (as the beat sheet says). The mini-map's body is only 0.22 scale, so the brain and neck positions differ by about 3-4 px: don't expect precision.

---------------------------------------------------------------------------------------------------

## 9. Structures in the "anatomy to brief" list not yet covered above (short)

- **Bronchioles / alveolar duct / cluster:** see beat 2. Bronchiole = thin tube with muscle dashes; duct = a smooth channel studded with 5-7 round sacs ("grape bunch").
- **Intercostals:** thin strips between the ribs; external fibres slope down toward the midline; inhale = they lift the ribs. Drawn as dim red-brown lines (beats 1, 6, 7).
- **Sternum / ribs / trachea:** as in the gum code; the trachea is the grey ringed tube at x 134 from the larynx to the carina at y 197.
- **Neighbours of the lungs to pack:** heart (viewer's right of midline), great vessels at the top of the heart, thymus/shadow optional, liver (viewer's left, below the right dome), stomach and spleen (viewer's right, below the left dome), clavicles and first ribs above the lung apex.
- **No lung-to-brain vessel:** keep the wipe between beats 3 and 4 and avoid any continuous vessel route.

---------------------------------------------------------------------------------------------------

## Sources

- Owner's vault note: `C:\Users\User\Documents\Obsidian Vault\YT Channel\Anatomy\Breathing.md` (and the refs listed there).
- Gum silhouette constants: `D:\Projects\pixel-studio\scenes_gum.py` lines 143-260, 350-390.
- Nattie & Li 2012, Compr Physiol, doi:10.1002/cphy.c100083 (from the beat-sheet fact table).
- RTN location / pre-Bötzinger distinction: https://pmc.ncbi.nlm.nih.gov/articles/PMC6825900 and the Frontiers review https://www.frontiersin.org/articles/10.3389/fphys.2023.1241662 (search snippets only; the owner should confirm).
- Struggle-phase contractions against a closed glottis: https://pmc.ncbi.nlm.nih.gov/articles/PMC4540420 (snippet only; unverified).
- Dujić 2009 J Appl Physiol 107:1840-1846 (bib listing: https://www.bib.irb.hr/449114).
- Phrenic nerve origin and course (C3-C5, beside the pericardium): https://www.ncbi.nlm.nih.gov/books/NBK513325/ and https://teachmeanatomy.info/NECK/NERVES/PHRENIC/
- Sizes (carotid body about 3-5 mm, common carotid 6-8 mm, red cell about 7 um, alveolus about 200 um) are standard anatomy values from memory, not looked up; they are only used for proportions.
