# 05 Why your stomach growls: anatomy brief (for the animator)

Conventions: front view, person's left = viewer's right (VR); person's right = viewer's left (VL). Avatar world coords (anchor BODY_C (135,240)); canvas 270x480, x4 to 1080x1920. Safe zone on canvas: nothing important below y 405, nor right of x 237 when y is 225-400. Screen pos = 135 + (wx - cx)*z, 240 + (wy - cy)*z. Cameo top-right and caption/HUD/meter top: keep gut detail below canvas y ~110.

Sources used: vault `Anatomy/Stomach and small intestine.md` (image-scout) and its images, read: `digestive-system-components-openstax.webp` (D), `torso-viscera-in-situ-eb1911-wikimedia.jpg` (E), `small-intestine-regions-openstax.webp` (S), `small-intestine-histology-openstax.webp` (H), `chest-xray-erect-gastric-bubble-wikimedia.jpg` (X), `mmc-antroduodenal-phase3-frontiers.webp` (M). Not opened (note text only): stomach-regions-section, stomach-external-schematic, villus-crypt-organization, peristalsis-segmentation, alimentary-canal-layers. `Anatomy/Breathing.md` (read-only): diaphragm is a dome, right side a bit higher (liver below it). Avatar geometry from `avatar.py` (`_TO`, `STERN2`/`MINI_K` in breath2/avatar) and the breath/gum organ layout (lung bases ~y 246 at the sides, liver top ~224).

## 0. Avatar torso landmarks (world coords)
| Landmark | Value | Note |
|---|---|---|
| Torso outer edge | x 73 / 197 at y 245-320 (`_TO`) | usable gut width ~120 px |
| Shoulders / neck base | y ~183 / y 170 | |
| Sternum + xiphoid | sternum x130-140, ends (135,229) (`STERN2`) | costal margin starts here |
| Diaphragm domes (sit over the lung bases) | right dome apex (108,224), left dome apex (165,229), centre dips to ~y 236 at x135; sides drop to ~246 | right a bit higher (Breathing note). Reuse the breath2 `DIAPH` polygon if you can; these numbers only tell you where the stomach/liver tops go |
| Costal margin (lower rib edge) | from xiphoid (135,229) out and down to the lowest rib tips ~(80,284) VL and (190,284) VR | reuse `ribs_overlay`, extend the last arches |
| Navel (umbilicus) | (135,305) (ANCHORS belly = (135,290) is just above it) | E: navel at the centre, level with the lower coils |
| Pelvis / hem | iliac crests ~y 322, hoodie hem y 336, crotch (135,356) | |
| Abdominal cavity | y 229 (under domes) to ~y 352 | ~123 px = ~30 cm, so ~4.3 px/cm |

Proportion check: the avatar's belly is short and narrow on its VR side (x 197). A real empty stomach (~18 cm tall) = ~76 px, fits. A FED stomach (~12 cm wide) would poke through the skin line if it only grows sideways: see flag F2. Small-intestine tube is really ~3 cm = 13 px thick; with ~6 m of gut that cannot fit, so draw coils schematic (6-7 px tube, 5-6 stacked loops). No avatar change needed.

## 1. Organ map (all positions world coords, front view)
Layer order front to back at the scanner (beat 1), and also the draw order for beats 2-8 cutaway:
1. hoodie + arms (peel with `xray`) 2. skin/belly outline (ghost) 3. ribs, costal cartilage, sternum, xiphoid (dim) 4. liver (VL, over the stomach's upper inner edge) with gallbladder under its edge 5. transverse colon sag band (dim) 6. stomach (VR) 7. small-intestine coils (jejunum VR-upper, ileum lower/VL) 8. duodenum C-loop + pancreas + spleen (behind) 9. spine (ghost, x 131-139). Last scan frame: stomach + coils bright, liver/colon/ribs dim, then flash. Source: D, E, S.

| Organ | Polygon / position (world) | Look |
|---|---|---|
| Esophagus stub | (139,214)-(143,232), a 5-px tube coming down through the diaphragm just left of midline into the cardia | pale pink `#e0a090`, it is the ONLY entrance for food in beat 8 |
| Stomach (empty, J shape) | greater curve: fundus top (170,228) - (186,236) - (192,250) - (190,268) - (182,284) - (172,296) - (158,303) - (144,300) - (134,296) - pylorus lower lip (123,291). Lesser curve: cardia (150,238) - (152,256) - (150,272) - (142,282) - incisura (136,283) - (130,282) - pylorus upper lip (123,284) | 4 parts: fundus (dome, top, x 158-188, y 228-250); body (x 146-192, y 250-290); antrum (the hook, x 124-160, y 283-303, crosses the midline); pylorus = thick ring at (123,287), left of midline (VL). Rugae: 4-5 wavy darker fold lines along the body when empty. Wall ramp salmon `#8a4a48 #b86a64 #d88c80 #f0b0a0`, muscle ring at pylorus brighter pink `#ff9a9a` |
| Stomach (fed, beat 2/8) | same outline, body widened: greater curve bulges to x 190 max (keep inside the skin, x 197) and drops to y 312; lesser curve unchanged | filled with dull brown/tan food `#7a5a3c #a07c52 #c8a070`, crumb texture |
| Gas bubble standing (beat 3) | in the fundus: roughly x 158-184, y 232-246, dome-shaped with a FLAT lower edge at y 246 (air-fluid level), and a small bubble under the cardia | Source X: dark patch at the top of the stomach under the VR (person's left) dome, flat lower edge. Pale grey-white `#d8dce4` outline, darker fill `#2a2f3c` inside the stomach lumen. Fluid pools BELOW the flat edge and along the greater curve low point (158,300) |
| Duodenum (C-loop) | D1 pylorus (123,287) - (112,284) - bend (106,288); D2 down the VL side x 104-110, y 288-312; D3 crosses at the bottom y 314-316 from x 108 to 148; D4 up to the duodenojejunal bend (150,296) | tube 7 px, slightly brighter salmon than coils (it is where motilin cells are). C opens toward VR (person's left). Source S (hooked tube at top centre), E |
| Pancreas (neighbour inside the C) | head x 112-142, y 290-312 in the C; body runs up-right behind the stomach to the tail near the spleen (184,270) | yellow-tan `#c8a860`, dim |
| Jejunum (upper left coils) | VR-upper block x 138-192, y 304-332: 3 stacked horizontal loops | salmon `#c46e68`; S shows it upper-left |
| Ileum (lower/right coils) | block x 96-168, y 326-352: 3-4 loops, vertical-ish loops at the bottom, ends toward the VL pelvis ~ (96,346) into the colon | slightly pinker `#d4807c`; S |
| Transverse colon + colon frame | ascending x 78-88 (VL) y 296-348, hepatic bend (86,292) under the liver; transverse sag band y 298-308 from x 90 to 184 (dips to y 312 at midline); splenic bend high at (188,270); descending x 184-194 (VR) y 270-348 | dim, 8 px, haustra bumps `#7a4e4a`, drawn BEHIND the coils so only the frame shows. Source D, E |
| Liver | top follows the dome (96,228) (112,224) (126,228) (140,234); left-lobe tip ends (156,246); lower edge (84,262) - (100,268) - (120,266) - (140,258) - (156,248) | maroon-brown `#5a382a #7a4a3a`; covers the stomach's upper-inner corner but NOT the cardia (150,238) |
| Gallbladder | small pear at (112,270) under the liver edge, next to D1/D2 | dim olive-brown, not green-bright |
| Spleen | x 184-194, y 238-266, tucked behind the stomach's VR edge | purple `#5a2a52`, dim |
| Diaphragm | undersides of the domes above; draw as a thin pink band `#c07090` at y 224-232 (VL) / 229-236 (VR) | 2-px band is enough |

Neighbours per organ: stomach = liver on VL and over its upper-inner edge, spleen behind on the far VR, pancreas behind/under, transverse colon below the greater curve, diaphragm above. Small intestine = colon frame around, stomach/liver above, bladder not drawn.
Motion at rest: stomach ripples = shallow waves from the body to the antrum (3 per minute, shown ~1 per 3 s, slow), coils: slow gentle local squeezes. Mixing in coils (segmentation) is separate squeezes that go back and forth: show only a faint idle in beat 2, never confuse with the cleaning wave (note: peristalsis vs segmentation ref).
Common mistakes: stomach on the VL side; stomach drawn above the diaphragm; stomach as a bean in the middle (it is J-shaped and tucked under the VR ribs, antrum hooks to the right of the midline); gas at the bottom; pylorus on the VR side; coils above the stomach; colon inside the coils instead of framing them; duodenum drawn as a free tube instead of a C around the pancreas.

## 2. Scene by scene

### Beat 1 (0-5 s) grand opening
- Frame 0 neutral clothed. Belly rumble at ~1.0 s = body shake lines only (no organ change). Hands-to-belly pose: hand targets about (112,292) VL hand and (158,292) VR hand, elbows out-and-down (use `_posed_arm`, shoulders (74,192) / (196,192), reach ~120 px: allowed with ~15 % stretch). Glance = side eyes, then look down. Hands must be fully off the torso by 3.0 s (arms back along the sides, x < 73 and > 199). Scan 3.0-4.3 s: hoodie -> ribs -> liver/colon -> stomach + coils (layer order above). Final scan frame: stomach and coils glow together, a slow throb.
- Dive target: stomach, world (165,265). Mini-map not yet shown.

### Beats 2-3 (5-13 s) cutaway of the upper belly
- Camera: z 2.0, centre (135,298): visible x 67-202, y 178-418. Fundus lands at canvas y ~100, coils bottom ~y 348, caption above y 90.
- Beat 2 fed: stomach with food filling the body (outline fed version), food slightly layered; small intestine has dull chyme blobs; rings are 1-2 faint, dim, stop at the food surface (muffled). Esophagus stub at the top.
- Beat 3 empty (time skip): food shrinks along the whole stomach toward the pylorus and out in small portions; the stomach collapses: walls come together, rugae visible, a flat gas pocket top of fundus (flat bottom edge), a thin amber fluid film and 2-3 drops in the antrum/low point. In the coils 4-6 gas bubbles in pockets and drops. A squeeze ring (1 px band, 3 px wide) passes along 2-3 loops pushing bubbles; rings from the gas get bigger and brighter (sound rings: 3 thin arcs).
- Labels: beat 2 "stomach" leader to (180,262); "small intestine" leader to (110,336). Beat 3 one label "gas + fluid" leader to the fundus bubble (170,240).
- Mini-map: beat 2 marker on the stomach `mini_xy(165,262)` = (14.95, 23.8) then (beat 2 second label) on small intestine `mini_xy(140,328)` = (12.1, 31.4). Icon `mini_icon("A", xray=1, organs=False)` or dressed; its torso is 24x40, hem ~y 32. Use ring+dot r 2-3.
- How to explain: when the gut is full, food muffles; when it is empty, a pocket of gas and water gets pushed along by muscle squeezes.
- Common mistakes: gas at the bottom of the stomach; bubbles drawn as thick bubbles with faces.

### Beat 4 (13-17.5 s) the cleaning wave (MMC phase III), whole gut
- Camera: z 1.8, centre (135,292): x 60-210, y 159-425; gut canvas y ~125-350.
- What it is: a stretch of rapid, regular, strong muscle squeezes that moves down the gut from the stomach/duodenum, about every 90-120 min while fasting (fact 6). Real trace (ref M): quiet, then irregular activity, then phase III as a dense run of tall, regular spikes that shows up one channel after another going down the small intestine; stomach channels stay irregular. In the trace the intestinal run lasts ~5 min and the spikes are ~11 per minute (search summary, not opened: PubMed 1563314, PMC6326202; whole complex advances ~5 cm/min; these numbers stay off screen).
- Drawing: NOT one big ring. A moving zone about 40-50 px of tube long made of 3 narrow squeeze rings (each 4-5 px wide along the tube, ~12 px apart, tube width 7 -> 3 px at the ring peak, pulsing ~2 Hz) inside a soft teal-white glow `#9fe8de` -> `#e8fffa` brightest at the leading ring, fading behind. Ahead of the front the tube is slightly widened (8 px, contents pushed forward). Direction: antrum -> pylorus -> duodenum C -> jejunum (VR upper) -> ileum (lower) -> end at the colon junction (96,346) = down the page.
- Start: answers the beat-sheet flag. Phase III can start in the antrum OR the duodenum (Deloose). Show the glow beginning at the lower antrum (150,296) with a faint same-moment flash in D1/D2 (112,290), then moving on as one band. Timing: front at the antrum 13.8 s, duodenum 14.8 s, jejunum 15.8 s, ileum 17.2 s (stylised, sped up; the HUD stage says "sped up" only by the time-skip look, no numbers).
- Pylorus: ring opens (widens to 5 px) while the band passes; no claims about it on screen.
- Motilin dots (answers the Motilin flag, vault note confirms): confirmed source = enteroendocrine M/Mo cells in the mucosal epithelium of the duodenum, numerous in crypts of the duodenum and jejunum (PMC6533539; Wikipedia citing Poitras and Peeters 2008). So 4-6 lime dots `#b8ee5a` with a tiny halo, only in D1-D3 and the upper VR coil, emerging from the wall and entering the nearest red vessel in the wall (not flying straight at the muscle). Motilin levels track the human gastric phase III (fact 7). The "enters the bloodstream and reaches the gut muscle" route is the textbook route but was NOT checked in a source here: keep it as a short hop into the red vessel, no caption about it. Keep the label "timer signal (motilin)" for beat 7 only.
- Label: "cleaning wave (MMC)" leader to the glow front, text on the VL side at canvas x 8-130, y 150-185. Keep the VR stomach clear for the cameo.
- Common mistakes: wave moving upward; wave drawn as a single ring; wave starting at the colon; ring moving through the liver.

### Beat 5 (17.5-23.5 s) DEEPEST: small-intestine wall close-up (scene-local, not world)
- Source: H (OpenStax Fig 23.19, layers and villus), alimentary-canal-layers, Gray 1058 (wall-layer order in vault). Orientation: sliced along the tube, the lumen is a horizontal channel in the middle, two mirrored walls above and below. Flow goes left -> right (same as the wave). Dither-dissolve from the world view.
- Canvas layout (important content between y 85 and 405):
  | y (canvas) | Layer (top wall, bottom wall mirrored) | Look |
  |---|---|---|
  | 85-105 / 385-405 | serosa (smooth 2-px pale pink line with tiny vessels) | outermost, dimmest |
  | 105-125 / 365-385 | longitudinal muscle: thin, fibres drawn as stripes running along the flow | pink `#b8686a` stripes |
  | 125-150 / 340-365 | circular muscle: thick, seen as rows of ovals (cut-ends) | brighter pink `#e87c80`, brightens + thickens at the ring (this is the squeeze) |
  | 150-168 / 322-340 | submucosa: red artery (`#e0404a`), dark-maroon vein (`#7a1c2a`, never blue), cream lymph tube (`#f0e0a8`), nerve-plexus dots, a duodenal gland cluster or two | pale grey-pink `#a08888` base |
  | ~170 / ~320 | muscularis mucosae: thin wavy cream line | |
  | 170-185 / 305-320 | crypts: short wells between villus bases; 1 lime dot `#b8ee5a` (motilin cell) at the crypt walls of the duodenum, maybe 3 on screen in total | teal cells in the OpenStax picture are endocrine cells; use lime here |
  | 185-225 / 265-305 | villi: finger-like, ~9 px wide, 12 px apart (~22 across), 35-40 px tall, point into the lumen, tips bend downstream | tissue pink `#f0b0a0` tips, edge cells in alternating tone, a few cream goblet dots, tiny brush-border fuzz |
  | 225-265 | lumen channel: at rest 40 px high; at the ring it pinches to ~12 px while the walls thicken; ahead it widens | dark `#1a1218` with particles |
- Inside each villus: a capillary loop (red up one side, maroon down the other, cells 1-2 px biconcave flowing dark red -> bright red) and a central cream lacteal.
- Motion: the wave front is a squeeze that enters from the left, travels right across the ~4 s; the circular muscle ring bulges inward, villi in the ring bend flat, particles ahead of the ring get pushed right; segment behind relaxes. Do not draw segmentation back-and-forth.
- Particles (canvas px): gas bubble 4-7 px, pale grey outline + highlight; fluid drop 2-3 px amber `#e8c070`; crumb 2-4 px angular tan `#c8a070`; mucus strand 10-18 px wavy cream-yellow 1 px `#f0e0a8`; bacteria 3x2 px rods in pale violet-grey `#b89ad0`, a few (this upper small intestine has few; they are thought to be swept along, fact 9, keep it hedged). All move left -> right, faster at the ring. Blurred foreground bubbles/crumbs bigger (10-16 px) and dim.
- Label (max 2): "gut muscle" leader to the circular layer (bottom wall, ~ (100,350)); "leftovers + germs" leader to the cluster in the lumen. Cameo at x < 237.
- Explain: gut muscle squeezes ring by ring and pushes leftovers, mucus and germs on toward the colon.
- Common mistakes: circular muscle outside the longitudinal; villi drawn as hairs on the OUTSIDE of the tube; blue vein; mucosa without crypts; particles moving against the wave.

### Beat 6 (23.5-28.5 s) pull back, both organs sound
- Camera: z 2.0, centre (135,298) (as beats 2-3). Wave glow now spread: stomach lit with a gentle antral glow, the jejunum zone glowing (don't light the whole gut at once; one band mid-coils plus the stomach ripple). Sound rings: from the stomach point (170,262) and the coil point (150,326), 3-4 thin pale arcs (`#cfe8f0`, 1 px, alpha 0.8 -> 0.1) expanding ~40 px, passing the ribs/skin outline (x 73/197, the stomach rings crossing the ribs dimly, the coil rings going straight out through the front wall), then fade. Rings are the schematic sound; no ears, no speech bubbles. Padding = nothing between wall and gas; keep food mass absent.
- Labels: "stomach" leader to (180,262); "small intestine" leader to (130,336).
- Explain: with nothing in the gut to soften it, the gas-and-fluid sound carries.

### Beat 7 (28.5-36 s) twist
- Same camera as beat 2-3. Gut calm-lit; HUD "THE TRUTH". Hormone dots (lime) tick near D2/D3 as a ticking timer, wave glow repeats once along a loop of coils. The "hunger" icon must be a plain fork/apple HUD icon, no face (the beat sheet writes "mouth/food icon"). Label "timer signal (motilin)" leader to a lime dot at the crypt/duodenum (110,298).
- Explain: the gut keeps its own clock; a growl can be the clean-up crew, not a request for food.

### Beat 8 (36-40 s) eating
- Food enters from the TOP: a tan bolus slides down the esophagus stub (141,214 -> 143,232), passes the cardia and fills the body of the stomach (fed outline, x <= 190). The cleaning wave stops (glow fades from the stomach first), rings go small and dim, the food acts as padding. Gentle mixing ripples (the fed pattern) and faint quiet gurgle rings remain. Label "food = wave off".
- Mistakes: food entering the stomach from the side; wave still running through the food.

### Beats 9-10 reverse scan + loop
- Reverse order: coils -> stomach/liver -> ribs -> hoodie. Gag: belly rumble at ~42.6 s (shake only) and one hand pats the belly. Use the VR hand (person's left) to target (158,292) with the elbow out; hand leaves the belly and the arm is fully down by 43.6 s. Frame 0 = last frame: arms down, no shake, no blink, no HUD/caption.

## 3. Mini-map (`mini_xy`, body scale 0.115, y = 11.6 + (wy-156)*0.115)
| Beat | Marker world pt | Icon px |
|---|---|---|
| torso / start | (135,290) | (11.5, 27.0) |
| stomach (2, 3, 6) | (165,262) | (14.95, 23.8) |
| duodenum (4 start) | (118,296) | (9.5, 27.1) |
| small intestine coils (2 second label, 4 end, 5, 6) | (140,328) | (12.1, 31.4) |
Marker slides stomach -> duodenum -> coils during beat 4 with the wave.

## 4. Flags
- F1 (loop/pose, OK with timing): hands-to-belly covers the belly from 1.3 s; they must be off the torso by 3.0 s (the scanner reaches the belly ~3.8 s). Pat gag ends 43.6 s. Fine as written; arms should be drawn with `_posed_arm`, targets above.
- F2 (avatar proportion): the avatar's torso is narrow on the VR side (skin edge x 197). A fed stomach must grow downward (to y 312) not sideways: keep x <= 190. Smallest fix: none needed; follow the outline above. The small-intestine tube is schematic (6-7 px, 5-6 loops), not to scale.
- F3 (beat 4, wave shape): the cleaning wave is a run of repeated rapid squeezes (about 11 per minute in the duodenum/jejunum) over several minutes, not a single squeeze. Draw a travelling zone of 3 rings with a glow, not one ring. On-screen speed is stylised/sped up.
- F4 (beat 4, start point): both antrum and duodenum are real starting points; the glow starts at the antrum with a faint duodenal flash (as above). Do not label either as "the" start.
- F5 (beat 4, motilin): confirmed source is the duodenum/upper jejunum crypt epithelium (vault note, PMC6533539). Keep 4-6 dots only there. Fix the beat sheet wording "toward the muscle": dots should hop into the nearby red vessel; the exact route to the muscle is not sourced here.
- F6 (beat 3): an empty stomach is a collapsed sac with rugae, not a tube. Standing, the gas is at the TOP (fundus, flat lower edge), the fluid at the bottom (greater curve low point, antrum). Gas in the coils is in pockets, no fixed place.
- F7 (beat 6): glow on "both" organs at once is fine for the sound, but do not light the whole gut in one wave band; the wave band is local. Rings pass the ribs on the stomach side (it is under the ribs) and the front wall on the coil side.
- F8 (beat 8): food must come down the esophagus into the cardia (top), not from the side. During eating the gut shows the mixing/fed pattern (quiet ripples), and the cleaning wave is off.
- F9 (beat 7): the "hunger" icon is a HUD icon, not a face on an organ; use fork/apple, no mouth.
- F10 (beat 5): bacteria stay few and tiny in the upper small intestine; the "germs" word is hedged by fact 9.
- No impossible route found. Beats 2-8 route: esophagus -> stomach -> pylorus -> duodenum C -> jejunum -> ileum -> colon is correct and all beats follow it.

## 5. Sources and verification
- Vault: `Anatomy/Stomach and small intestine.md` (image-scout) with images listed in the header; `Anatomy/Breathing.md` (owner's note, read only).
- Placement from images: stomach, spleen, liver, duodenum, coils and colon frame from D (OpenStax torso, correct sides) and S (duodenum hook, jejunum upper-left, ileum lower); ribs + navel + stomach under the costal margin from E (EB1911); gas bubble at the top of the fundus under the person's-left dome from X (chest X-ray). Wall layers from H and the image note.
- MMC numbers: Takahashi 2012 (PMC3400812, 90-120 min); trace shape from M (Frontiers 2011, Sanger et al, https://www.frontiersin.org/articles/10.3389/fphar.2010.00145); duration, frequency (~11/min) and propagation (~5 cm/min) are from search summaries only (https://pubmed.ncbi.nlm.nih.gov/1563314/, https://pmc.ncbi.nlm.nih.gov/articles/PMC6326202, https://en.wikipedia.org/wiki/Migrating_motor_complex): unverified, off screen. Europe PMC fetch for PMC3400812 timed out this session.
- Motilin source: PMC6533539 (https://pmc.ncbi.nlm.nih.gov/articles/PMC6533539), per the vault note.
- All numbers for proportions (4.3 px/cm, dome heights) are my estimates from the avatar's own landmarks; adjust to the breath2 `DIAPH` polygon if they disagree.
- No new vault notes created.
