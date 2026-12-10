# 03 Holding your breath, v2: anatomy brief (changes vs v1)

Reads with `D:\Projects\pixel-studio\out\breath\anatomy_brief.md` (v1). Anything not mentioned here = v1 still valid (v1 sec 2 alveolus, sec 3 red-cell chemistry, sec 6 glottis inset content / diaphragm twitch maths, sec 7 gasp, B1 and S1 to S5, N-items). Dropped from v1: carotid inset, nerve IX (v1 sec 4 carotid parts), v1 B2 (loop) is now solved by the neutral frame 0.

Front view: person's left = viewer's RIGHT. "World" = avatar world coords (BODY_C = AX,AY = (135,240); midline x = 135; `screen = (world - c) * z + (135,240)`; with the avatar use `cx,cy,s = anchor_from_cam(z, c)` and `lay.T` for everything, so organs and body can never drift).
Sources: vault `Anatomy/Breathing.md` (owner; trachea/carina, lobes, diaphragm, phrenic, glottis, brainstem, chemoreceptor facts), `avatar.py` (variant A), `scenes_breath.py` + `scenes_gum.py` (organ constants), `out/avatar_sheet_preview.png`. Real-world checks (skull-base levels, heart borders) are standard anatomy from memory, not looked up.

---------------------------------------------------------------------------------------------------

## 0. FLAGS (v2 beat sheet + organ-to-avatar fit)

### BLOCKER
None in the beat sheet. The v1 blockers (B1 H+ route, B2 loop) are already fixed in v2.

### SHOULD-FIX
- **S1. Voice box / trachea start is too high for this avatar.** v1 `airway()` puts the thyroid shield at y 151-161 and the glottis inset target at (135,158). On the avatar the jaw/chin reaches y 157 (JAW polygon, chin anchor (135,156)), so that larynx would sit behind the face and the ANCHORS "throat" (135,160) is only the upper throat. Visible neck = y 157 to about 170 (torso top edge y 170 at x 125-145; neck box 128-142 x 148-181). Fix (see sec 1): thyroid shield y 159-169, **glottis at (135,165)**, cricoid 171-173, trachea 173 -> carina (135,198). Inset leader and mini-map marker use (135,165).
- **S2. Heart is too far to the viewer's right.** `HEART_DX = 6` with the 1.1 scale puts the heart at x 133-173 (right atrial border ON the midline, apex 38 px left of midline): the whole heart ends up on the person's left. Real heart spans about 12 px right of midline to about 31 px left of it (right border ~1/3 across). Set **HEART_DX = 0** (spans x 127-167; right border 8 px right of the midline, apex 32 px left; matches the avatar's MINI_ORGANS heart 134-165 and the v1 brief) and move ANCHORS["heart"] label point from (153,215) to (148,215). SVC/aortic top stay as is. Phrenic paths in sec 3 assume DX=0.
- **S3. Lungs' flat top and apex outside the torso.** Lung points start at y 168 (apex at (118,168), (152,168)) but the torso top edge is y 170 at the neck and slopes to y 176 at x 105/165, so the apices poke ~4 px outside the avatar at the neck base; `paint_lungs_b` also clips the lungs flat at y 176 (env polygon starts at y 176). Smallest fix: lung apex y = 173 (change both 168 in `LUNG_R`/`LUNG_LT_B`/`lung_tf`), start the rib-envelope polygon at y 172, and multiply every organ layer by `lay.win` (the avatar x-ray window) so nothing can leave the torso or cover the arms.
- **S4. Layer order: sternum/ribs vs heart.** `body_draw_b` draws ribs and sternum BEFORE the heart, so the heart covers the sternum and costal cartilages; in reality the sternum is in front of the heart. Correct front-to-back is in sec 2. Smallest fix: draw ribs, cartilages, sternum and intercostals AFTER the heart/airway as a dim overlay (alpha about 0.55 on ribs, 0.4 on intercostals), keep the heart fully readable under them.
- **S5. Beat 6 "hold" block must not look like it cuts the output.** Beat 7 shows rhythm pulses reaching the diaphragm through the phrenic nerves, so the block should be a squeeze (pulses visibly pass underneath, dimmer / thinner), not a gate that stops them. Otherwise beat 6 -> 7 reads as a contradiction. Keep the label "you: hold" only (fact table: pathway unsourced). Draw the block coming from the top edge, not from the pons.
- **S6. Beat 4 capillary placement.** v1 put the capillary beside the left patch, but there is only 3 to 4 px between the patch and the medulla's edge. New geometry in sec 3 (capillary loop BELOW the patch pair, brain-fluid pool between).

### NIT
- N1. Spleen ellipse in `abdo_draw` (x 186-196) touches the avatar outline (x 195-197 at y 250-265) and the arm. Move to x 180-190, y 246-262 and let the stomach overlap its front (the spleen is posterior and only peeks out lateral to the stomach).
- N2. Lowest ribs end flush with the body outline (rib env 61 at y 262 = x 74/196; torso edge x 73/197). Reduce `RIB_ENV` last entries to (244,58), (262,57) so a skin margin of about 3 px remains at rest.
- N3. Sternal angle (manubrium/body joint) is drawn at y 187-188 but the carina is at y 198, which is about 10 px (about 2.7 cm) below it; real carina is about at the sternal angle. Make the manubrium y 178-191 and the body y 192-221 in `STERN`.
- N4. v1 dive text says "z 2.2 shows world x 12-258". Wrong: at z 2.2 the frame shows world x 74-196, y 104-322 (both lungs, x 81-189, still fit).
- N5. Avatar head top is y 83 (hair tuft) vs 100 for the old silhouette. At z=1 (beats 1 and 9) the caption block must end above screen y about 80, or shift the avatar down: `anchor_from_cam(1.0, (135,230))` moves everything 10 px down (then add +10 to every y below).
- N6. Puffed cheeks in the "hold" expression are a cartoon cue; the air is in the lungs, not the cheeks. Fine for a Short; keep the chest rise and lung fill as the real "air in" signal.
- N7. Beat 7 shows the glottis V closing to a line. People usually already hold with a closed glottis; reads fine if the beat starts "surprised" (V open for 0.3 s) then clamps. Do not show it open for long.
- N8. Beat 5 line "sensors -> rhythm group": the rhythm group is deeper and more caudal than the surface sensors, so it must be a see-through ghost (dashed) inside the medulla, not a surface patch (v1 S1, kept). Do not say "same spot".

### OK as written (checked)
Beat 2 (oxygen lower, not empty), beat 3 chemistry (CO2 into red cell -> H+ + HCO3-, some H+ buffered), beat 4 (CO2 crosses into brain fluid, H+ made there), beat 8 (gasp with O2 bar unchanged), beat 9 reverse scan, beat 10 = frame 0. Lung fill state: b=1 held through beats 1-7 (v1 sec 1), gasp b up to 1.65, rest b=0 for frame 0 and the last frame.

---------------------------------------------------------------------------------------------------

## 1. Organ fit inside the avatar (world coords, b=0 rest unless stated)

Avatar facts used: torso outline x 70-200 at the chest (symmetric about x=135); shoulders y 170-183; neck x 128-142; head ellipse (111,97)-(159,151) plus jaw to y 157; hem 336; arms hang at the sides (x 62-75 and 195-213) and are outside the x-ray window. Chest scale about 3.5 px per real cm (lung-to-lung 106 px for about 29 cm); the avatar's neck is short (chibi), see S1.

| Structure | Position (world) | Check / change vs v1 |
|---|---|---|
| Cervical spine (new, behind the trachea) | x 131-139, y 146 -> 172, dim; continues as the existing SPINE rects from y 172 | Joins skull base to the chest column so the stack reads as one body |
| Thyroid shield (voice-box front) | polygon (130,159) (140,159) (139,166) (135,170) (131,166); notch at (135,159) | v1 at y 151-161 (hidden behind jaw): shift +8, width 10 |
| **Glottis (vocal folds)** | **(135,165)**, behind the shield (x-ray: draw 2 tiny pale lines at (133,165)-(135,168) and (137,165)-(135,168), only if the inset is not shown) | inset leader + mini-map marker + beat 7 labels target this point |
| Cricoid ring | (131,171)-(139,173), lighter than the rings | new |
| Trachea | x 135 (w 4: 133-137), y 173 -> 198, rings every 2.5 px, colour TRACH #4a5a70 | v1 x 134, y 161-197: re-centre to the midline |
| Carina / main bronchi | carina (135,198); right (viewer's left): (126,205) -> (118,212); left: (146,205) -> (154,214); drawn BEFORE the heart | v1 (134,197): ok, +1 |
| Lungs | apex y 173 (S3); viewer's-left lung x 81-130, viewer's-right lung x 141-189 (cardiac notch at x 141-156, y 190-226); bottoms ride the diaphragm; lateral edges 4 to 8 px inside the torso outline and 3 px inside the rib envelope | gum shapes kept; heart moved per S2 changes the notch fit by only 0-6 px |
| Lobes | v1 sec 1 item 7 fissures unchanged | |
| Heart | HEART_DX = 0: x 127-167, y 193-232 (RA at the viewer's left, apex lowest at about (162,231)), label point (148,215); beat scale 1.08 about (147,215); drops 3 px at b=1 | S2 |
| Great vessels | aortic arch top y 184-186, SVC (125-132, 184-204), pulmonary trunk (148,205)-(152,193) as v1 | v1 constants fine at DX=0 |
| Diaphragm domes (band, 4 px) | right dome apex (112,222), centre dip (136,235), left dome apex (162,228), lateral ends (78,246) and (194,250) at b=0; at b=1 apexes (112,234), (136,240), (162,240); at b=1.65 (gasp) (112,246.5), (162,252) | scenes_breath numbers (DIAPH0 + DIAPH_DY * diaph_be); gasp drop about 24 px is at the top of what is realistic, do not go beyond |
| Liver | LIVER_PTS (x 82-166, y 224-266; viewer's left, crossing the midline under the right dome; gallbladder tip (111,262)); +10 px at b=1, +20 at b=1.65 | torso edge x 73: 9 px margin, fine |
| Stomach | GUT_STOM, viewer's right, x about 148-190, y about 236-282 (fundus gas bubble at (166,243)); +8 px at b=1 | under the left dome, to the right of the liver tip |
| Spleen | x 180-190, y 246-262 (N1), behind the stomach's edge | |
| Ribs / sternum / clavicles | as scenes_breath (8 pairs, clavicles y 176-184, sternum x 130-140, y 178-221 with N3 joint at 191/192) | clavicles sit on the torso's shoulder line: ok |
| Brainstem (inside the head) | see below; no head x-ray needed | |

**Brainstem in the head (mini-map marker; no zoom path needed).** Skull ellipse (111,97)-(159,151), centre (135,124); ears at y 124-137; eyes y 126-133; nose (135,140), mouth (135,147). Standard skull-base landmarks (from memory): midbrain about at ear-top/temple level, pons about at the ear-canal level, medulla ends at the foramen magnum about at the level of the hard palate. Mapped to the avatar (brainstem is symmetric about x=135, deep, centred a little behind the middle of the head, so front-view position is just the midline):
- midbrain (135,124), pons (135,131), **pontomedullary junction / acid sensors (135,137)**, medulla body (135,141), foramen magnum / start of the spinal cord (135,145), cord continues down the neck (135,145 -> 172), hidden behind the trachea in front view.
- Beats 4-6 are wipe scenes (no zoom out of the head). If the animator wants a faint x-ray head for the dive, use `xray_head` and draw the brainstem as a 9 px wide stalk at these y values; cerebellum is behind it, never in front.

**Avatar proportions that limit correct anatomy, with the smallest fix:**
1. Neck is short (chin 157 to shoulder line 170-176). Fix: compress the larynx (S1). Cost: trachea is 25 px long (about 7 cm at 3.5 px/cm) instead of about 11 cm; acceptable, nobody can measure it. Do not move the neck box.
2. Shoulder line cuts the lung apex (S3): lung apex y 173 instead of "above the collarbone". Fix is the 5 px move; clavicles at y 176 still sit just below the apex, the owner's "lungs above the collarbone" is only roughly kept.
3. Torso is broad (about 130 px wide at the chest, about 1.4x real versus height). Organs are scaled to the torso, not to the height, so the heart/liver proportions are right inside the body; do not rescale them to leg length.
4. Arms hang against the ribcage edge; the x-ray window excludes arms (`lay.win`), so the lateral 2 to 4 px of the lungs/ribs at the shoulders are hidden by the arm outlines. No fix needed.

---------------------------------------------------------------------------------------------------

## 2. Beat 1 scanner reveal and beat 9 reverse

**Layer order, front to back, as the viewer sees through the body:**
1. Hoodie / skin (avatar `front` layer; fades with `xray`, seams stay as ghost lines 0.3 alpha)
2. Ribs, costal cartilage, sternum, clavicles, intercostal lines (dim overlay, S4)
3. Heart + pericardium + great vessels (in front of the lungs' medial edge and the trachea, behind the sternum)
4. Lungs (lateral, behind the ribs, wrapping the heart; cardiac notch shows the heart)
5. Diaphragm band (the floor under the lungs, roof over the liver and stomach)
6. Liver (viewer's left, under the dome), stomach (viewer's right), spleen tip
7. Trachea/bronchi (behind the heart, inside the lungs), spine (backmost)
8. Ghost body fill + outline (`back` layer)

Painter's order in code (back to front): `lay.back`, spine, trachea/bronchi, lungs, liver/stomach/spleen, diaphragm, heart, ribs/sternum overlay, then `lay.front`, all organs masked by `lay.win`. The face stays dressed (`xray_head = 0`) the whole time.

**Scan (beat 1, one sweep, top to bottom):** scan line moves from world y 168 to y 300 over about 2.4 s (starts at the collar, ends under the diaphragm/liver). Per row, with s = scan y: hoodie fades where y < s (12 px soft edge); ribs/sternum appear where y < s - 8; lungs where y < s - 20; heart, diaphragm, liver, stomach where y < s - 32. The deeper layers lag the line, so you see "hoodie goes, ribs, then lungs, then heart/diaphragm/liver" in that order inside the band. Because `xray` is a scalar, composite per row yourself: render the dressed frame (xray 0) and the x-ray frame (xray 1), blend with the row mask. Scan line: thin bright cyan-white 1 px with a 3 px soft glow, slightly wider than the torso.
**Chest state during the scan:** inhaled and held (b = 1), cheeks puffed per beat sheet; heart beating (hb pulse every 0.8 s) from the moment the heart appears.
**Reverse (beat 9):** the same masks run upward (scan line from y 300 to 168): heart/diaphragm/liver vanish first, then lungs, then ribs, then the hoodie returns from the bottom up; time order exactly reversed so the last pixels to change are the collar. The avatar exhales while this runs (b: 1.65 -> 0 by the end of beat 9, diaphragm domes back up), expression relieved -> smile, no organs at all in the final frames (they must equal frame 0).
**Frame 0 / last frame:** `xray = 0`, no organs, `expr = "neutral"`, b = 0, no HUD, no caption. Do not call the organ drawing at all when xray = 0.

---------------------------------------------------------------------------------------------------

## 3. Beats 3 to 8

### Beat 3: tissue capillary + tissue cell (adds to v1 sec 3 and S2)
| Item | Look and place |
|---|---|
| Capillary | Horizontal tube as in the v1 code (y about 124-132, 22-28 px wide). Single-cell thin wall (1-2 px line, #6a2a34), one flat endothelial nucleus bump on the lower wall at about x 40 |
| Tissue cell (new, the CO2 source) | Large pale round-polygon cell directly below the tube, top membrane 8 px under the lower wall: about 54 x 46 px (about 3x a red cell's width), cytoplasm dark lilac-grey #2c2638 with a 1 px outline #5a4e70; nucleus round 16 px, darker #1c1828 with a lighter rim, slightly off-centre; 4 bean-shaped mitochondria (9 x 5 px, orange-brown #8a5a30 with a 1 px lighter inner line) around it; a few dots of cytoplasm texture. Gap between cell and capillary = interstitial fluid, 8 px of dim teal #12242c |
| Particle path | CO2 grey-white dots leave the mitochondria -> out through the cell membrane -> across the gap -> through the capillary wall -> plasma -> into the red cell. O2 (pale cyan) travels the other way, from the red cell to the cell, 1 dot per 3 CO2 (optional, makes the exchange read as two-way) |
| Red cell | 16-18 px discs flowing left to right; the zoomed one (60-70 px) as v1; slow darkening one palette step across the beat (v1 S2) |
| Neighbours | 2 dim tissue cells (partly cropped), a second capillary segment with cells, fibres; all below subject brightness |
| Label | "CO2 (waste gas)" on the tissue-side stream; "H+ (acid)" on the red cell. No label on the tissue cell (max 2) |
| Mistake to avoid | CO2 drawn leaving the capillary into the cell (wrong way); H+ coming from the lungs; blue cells |

### Beats 4-5: one brainstem scene (v1 sec 4 layout kept: midbrain/pons/medulla/olives/cerebellum/temporal lobes/vertebral arteries; carotid inset and nerve IX deleted)
Symmetric about x=135. Changes:
| Part | World/screen px (z=1 for beat 4) | Look |
|---|---|---|
| Sensor patches (pair) | centres (122,254) and (148,254), each 11 x 7, on the front surface at the pontomedullary junction (medulla width there 46: x 112-158) | core #ffd070, 3 px orange halo; pulse 1 s in beat 4, faster in beat 5 |
| Pyramids | ridges start at y 270 (not 250), x 126-134 and 136-144, to y 306 | subtle highlight lines |
| Brain-fluid pool | thin soft band between the patches and the capillary: x 114-156, y 258-265 | pale teal-grey #1f3b44, 1 px lighter specks |
| Capillary (small, new) | one U-shaped tube 5 px wide: (114,284) -> (114,272) -> (122,267) -> (135,266) -> (148,267) -> (156,272) -> (156,284); feeds from the vertebral arteries at its two ends; thick wall line #6a2a34, 1-2 red cells moving slowly | sits just BELOW the patches; the pool is between them |
| Particles beat 4 | CO2 grey dots cross the capillary's upper wall into the pool (3-5 at a time), then yellow-orange H+ dots appear in the POOL next to the patches and the patches brighten. Nothing yellow in the vessel, no H+ moving up from below | v1 B1 |
| Beat 5 camera | z=2.0 centre (135,262) (screen = (world - (135,262)) * 2 + (135,240)); patches 22 x 14 px, pool 16 px thick, capillary 10 px | keeps y 0-110 free for caption and mini-map |
| Bell icon (new, annotation) | 9 x 10 px bell, orange outline #ffb347, at (135,238) just above the midline between the patches; two 1 px orange lines to the patches; two small ring arcs pulse beside it | not an organ: keep outline-only so it can't be read as tissue |
| Rhythm group (ghost) | two dim dashed-outline clusters of 5-6 neuron dots, each about 12 x 12, at (124,298) and (146,298), inside the medulla (medulla x 118-152 at y 298). Dashed line (cream-white 1 px) from each patch down to its cluster, passing over the capillary's top bar | label "breathing rhythm" at the clusters |
| Output | one fibre from each cluster down to the cord at (128,312) / (142,312) and off the bottom | leads to the phrenic nerves later |

**Beat 4 -> 5 caption logic:** acid sensors (pair) -> alarm (orange) -> line to the rhythm group. No O2 or carotid anything.

### Beat 6: medulla cutaway (v1 sec 5, with these changes)
- Same rhythm clusters, now solid: cutaway is a 2.3x zoom about (135,298), so the beat 5 ghost clusters (124,298), (146,298) grow to cluster centres at (110,285) and (160,285) (v1 numbers), each 28 px, 6-8 neuron cell bodies with 3-4 dendrite lines. Rings (cream-white, expanding 28 -> 60 px, fading) every beat from both clusters at the same time, never skipping.
- Sensor patches enter from the top edge as two orange lines ending at the clusters.
- **Hold block (S5):** a grey-lilac bar from the top edge, pressing onto the two output fibres 15 px below the clusters, with a down arrow and the label "you: hold". Pulses pass under it as dimmer, thinner rings (alpha 0.5); they never stop. Block rhythm: it is steady, the pulses are the thing that never changes.
- Packing: neurons, glia, a capillary with dark-red cells, vertical fibre bundles, all dim. Deepest/densest scene.
- Mistake to avoid: rings that fade or stop under the block; clusters on the surface; asymmetry.

### Beat 7: mid-shot of the x-ray avatar with voice-box inset and phrenic nerves
Camera: `cx, cy, s = anchor_from_cam(1.3, (135,182))` = (135, 315.4, 1.3). Screen = (world - (135,182)) * 1.3 + (135,240).
- Frame check: hair top (world y 83) lands at screen y 113, chin (157) at 207, glottis (135,165) at screen (135,218), carina (135,198) at 261, diaphragm right apex (112,234 at b=1) at 308, liver bottom (266+10) at about 429, hem (336) at 440. World y -3 to 366 is visible. Face stays below the caption (screen y 113-208) and right of the mini-map (head left edge at screen x 101; mini icon at x 6-30).
- Body at b = 1 (frozen full), x-ray 1.0, organs dimmed to about 60 percent, nerves and diaphragm at full brightness. Avatar expression surprised -> hold (tense brows, closed squeezed eyes, sweat drop).
- **Voice-box inset:** circle r about 34 at screen (213,150) (above the shoulders, right of the head; shoulder tops are at screen y about 235). Leader line: (190,172) -> (172,212) -> (144,218) (elbow so it doesn't cross the jaw) to the glottis at world (135,165). Inset content as v1 sec 6 (view from above: FRONT of the person at the BOTTOM of the circle, epiglottis at the bottom, arytenoids at the top; open = V, closed = one pale line). Sequence: V for 0.3 s, then closes to a line, stays closed to the end of the beat.
- **Air-in arrow:** short grey arrow in the throat gap, from world (135,159) to (135,164), a "blocked" tick (1 px bar) at y 165 (the closed glottis); flickers to a stub and fades. Trachea below it stays dark/empty.
- **Phrenic nerves** (cream-yellow #e8d68a, 1 px, 3 px pulse dashes travelling down at about 70 px/s world), paths for HEART_DX = 0:
  - Viewer's-left (person's right): start (130,164) beside the trachea, (128,172) -> (125,180) behind the clavicle -> (124,190) -> (126,205) along the right heart border / SVC -> (125,220) -> 3-4 twig fan ending in the muscle band of the right dome at (118,228).
  - Viewer's-right (person's left): start (140,164), (142,172) -> (146,180) -> (151,190) -> (160,204) -> (166,218) over the left ventricle's lateral border -> fan into the left dome at about (167,231).
  - Drawn over the lungs/heart's lateral edge (in front of the lungs, never through the central tendon), over the dimmed organs. Roots start at the neck edges beside the trachea (C3-C5 is not labeled on screen; the starting y 164 is the glottis level, roughly C4/5, close enough).
- **Diaphragm twitch:** v1 sec 6 numbers (4 px down, 0.12 s down, 0.2 s back, intervals shortening, +20 percent amplitude over the beat); lungs do NOT resize; ribs jitter 1 px; liver nudges 1 px. Each twitch sends one pulse from the neck, arriving 0.25 s later.
- Neighbours to show: lungs (full), heart (dim beat), liver, stomach, spleen tip, spine, ribs; hoodie is a ghost outline only. Bottom of the frame: legs as ghost outline.
- Plain line: Your diaphragm keeps trying to breathe, but the door in your throat is shut.
- Mistakes: nerve starting from the skull or the face; both nerves on one side; nerve behind the heart; glottis seen from the side; the avatar's face under the caption.

### Beat 8: gasp
- Same camera as beat 7. Glottis inset: line -> V in 0.2 s. Avatar `gasp` expression; breath b 1 -> 1.65 in about 0.5 s (chest outline +9 px per side, rib envelope +11, diaphragm right apex (112,246), left (162,252), lungs stretch about 33 percent vertically and 9 percent in width, liver +20, heart +5 px).
- Air: pale arrow runs from the throat (135,162) down the trachea (135,173 -> 198), splits at the carina into both bronchi, ends in the lungs; lungs brighten slightly.
- O2 bar (same bar as beat 2): clearly above empty, unchanged. Stamp "ALARM, NOT EMPTY" (second label).
- Intercostals tighten, ribs up and out about 2 px (v1 sec 7).

---------------------------------------------------------------------------------------------------

## 4. Mini-map markers (avatar.mini_icon 24x40, `mini_xy`; midline between columns 11 and 12)

`mini_xy(wx, wy)`: wy <= 156: x = 11.5 + (wx-135)*0.22, y = 0.5 + (wy-96)*0.185 (enlarged head); wy > 156: x = 11.5 + (wx-135)*0.115, y = 11.6 + (wy-156)*0.115. Use `mini_icon(xray=1.0, organs=True)`. Marker = 2 x 2 px bright dot (blink 0.5 s on / 0.5 s off) in `#ffd070` with a 1 px dark outline; screen = icon origin + icon px. Icon px given as pixel (column,row) of the top-left of the 2x2.

| Beat | World point | mini_xy | 2x2 dot top-left |
|---|---|---|---|
| 2 alveolus | (104,210), viewer's-left lung lower lobe | (7.9, 17.8) | (7,17) |
| 3 tissue capillary | (112,345), viewer's-left thigh (body tissue, not lung/heart) | (8.9, 33.5) | (8,33) |
| 4 brainstem + acid sensors | (135,137), pontomedullary junction | (11.5, 8.1) | (11,7) |
| 5 same (dot pulses, faster) | (135,137) | (11.5, 8.1) | (11,7) |
| 6 medulla cutaway (rhythm) | (135,141) | (11.5, 8.8) | (11,8) |
| 7 voice box (glottis, 0 to 1.5 s) | (135,165) | (11.5, 12.6) | (11,12) |
| 7 phrenic / diaphragm (rest of beat) | (135,232) between the two domes | (11.5, 20.3) | (11,19) |
| 8 glottis (first 0.8 s) then lungs/diaphragm | (135,165) then (135,232) | (11.5,12.6) then (11.5,20.3) | (11,12) then (11,19) |

Notes: the mini head is a chibi face (12 rows), so the beat 4-6 dot lies over the eye/cheek rows; use a bright colour so it reads. Beat 3 dot sits on the pants colour (bright is fine). Beat 6 is 1 px below beat 5, so keep the same dot and just change the pulse to a ring. Mini-map only in beats 2-8 (per beat sheet; v2 says 2-8 and beat 8 uses the same icon).

---------------------------------------------------------------------------------------------------

## 5. Notes for the animator
- Compose organs in world coords and push everything through `lay.T`; mask every organ layer with `lay.win`.
- Heart pulse hb = 1 + 0.08 * sin(...)^6 every 0.8 s (v1 code) keeps working; do not scale the heart's label point.
- Palette (on #0e1219): lung #2a2236 / edge #4a3858, heart #62202e / #7e2a3a, liver #3a2420, diaphragm #7a4a62 (#8a4a64 contracting), ribs #3e4a62 / #46526a, trachea #4a5a70, phrenic #e8d68a, sensor glow #ffd070 + orange halo, bell #ffb347, brain fluid #1f3b44, tissue cell #2c2638.
- No new organs beyond the list; no carotid, no nerve IX.

## Sources
- Vault: `C:\Users\User\Documents\Obsidian Vault\YT Channel\Anatomy\Breathing.md` (owner; refs in `Attachments\refs\anatomy\`, positions only).
- Code: `D:\Projects\pixel-studio\avatar.py`, `scenes_breath.py`, `scenes_gum.py`; image `out\avatar_sheet_preview.png`.
- Fact-table sources (storywriter's): Nattie & Li 2012 doi:10.1002/cphy.c100083; Parkes 2006 doi:10.1113/expphysiol.2005.031625; Cross 2013 PMC3694127; Dujic 2009 doi:10.1152/japplphysiol.00334.2009; OpenStax A&P 22.3 and 22.5.
- Skull-base levels, heart border distances and scale (3.5 px/cm) are standard-anatomy estimates from memory; not looked up this round. No new vault note created.
