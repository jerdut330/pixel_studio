# 04 Brain freeze: anatomy brief (for the animator)

Conventions: front view, person's left = viewer's right (VR). Avatar world coords (anchor BODY_C (135,240)); canvas 270x480, x4 to 1080x1920. Safe zone on canvas: nothing important below y 405, nor right of x 237 when y is 225-400. Mirror x as 270-x for the other side.
Mapping rule: all head organs below are polygons in avatar world coords; scenes draw them through the scene camera T (zoom z, centre c) exactly like breath2. A scene at zoom z shows (270/z) x (480/z) world px. Screen pos = 135 + (wx - cx)*z, 240 + (wy - cy)*z.

## 0. Avatar head landmarks (from avatar.py)
- Head ellipse box (111,97)-(159,151), centre (135,124); jaw polygon to chin (135,157). Hair tuft top y 85, fringe edge y 108-120. Neck box x128-142, y148-181.
- Eyes: L (VL) x123-127, R x143-147, rows y126-132. Brows y 122-123. Nose x135, y139-141. Mouth stamp centre (135,147), y146-148. ANCHORS: mouth (135,147), nose (135,140), head (135,124), chin (135,156).
- X-ray: `xray` (0-1) ghosts hoodie/arms; `xray_head` (0-1) ghosts the head (hair, skin, eyes fade; organs show). Orbits/teeth/skull must be drawn by the scene (the eyes vanish under xray_head).
- Chibi proportion check: real palate-to-vertex ~14 cm = ~46 px here, real brain width ~14 cm = ~42 px. The avatar head fits real anatomy within ~10 %. No proportion fix needed, but the cranial cavity (brain) must be drawn ABOVE y 135 and the palate at y 140-144; both fit.

## 1. Structure table in head coords (use these numbers)
| Structure | Position (world) | Notes |
|---|---|---|
| Cranium bone ring | outer ellipse (113,98)-(157,143); cavity x116-154, y101-136 (floor y135 at the sides, y138 in the middle = clivus) | bone thickness 2 px |
| Orbits | VL ellipse (119,122)-(131,134); VR (139,122)-(151,134) | beat 1 only |
| Nasal opening / cavity | pear (132,134),(138,134),(139,142),(135,144),(131,142); cavity above palate x127-143, y134-140 | midline septum x135 |
| Maxilla block | x119-151, y135-146 (maxillary sinus = dark air pocket VL (121,135)-(130,142), VR (140,135)-(149,142)) | |
| Upper teeth row | x122-148, y143-146 (6 white blocks per side, front view) | |
| Hard palate | arch: bone shelf top y139 at midline, y142 at the alveolar ridges (x122, x148); mucosa 1-1.5 px under it, lowest y144 | underside faces the mouth |
| Mouth gap (normal / eating) | y144-147 closed look; y144-150 when open to eat (beats 2-3, scene-only exaggeration) | |
| Tongue | dome x124-146, top y147 (pressed, beat 8: top y144.5) or y150 (lowered, beats 2-3); base y155 | |
| Lower teeth + mandible | teeth y148-151; mandible U from (113,137) down to chin (135,157) | |
| Pons | x127-143, y127-135 (bulge) | midbrain neck x131-139, y119-127; medulla x131-139 y135-142 fading out behind the nose |
| Trigeminal ganglion | VR (146,129)-(150,134) a flat bean; VL mirror | lies on the middle-fossa floor beside the pons |
| Sensory root | ganglion (146,131) to pons side (143,129) | short, thick |
| V2 route (VR) | palate shelf (144,143) -> up the canal (146,139) -> (148,136) skull base hole (foramen rotundum) -> ganglion (148,133) | draw both sides; VL mirrored |
| Cerebrum (VL hemisphere) | (135,102),(128,101),(121,104),(117,111),(116,119),(118,127),(122,132),(128,133),(133,130),(135,124); VR = 270-x | fissure at x135, y101-124 |
| Temporal lobe (inside the polygon) | (116,121),(127,123),(131,130),(127,133),(121,132),(117,127), separated by a dark lateral fissure line (117,121)-(127,123) | |
| Cerebellum (ghost, behind) | VL x118-133, y129-139; VR mirror | dim, only to show "behind" |
| Thalamus (relay) | two small ovals (131,114)-(135,120) and (135,114)-(139,120) | only glows in beat 5 |
| ACA pair | x134.2 and x135.8, y104-124, from the ring at y123 | |
| Circle of Willis (flat strip in front view) | ICAs rise at x125.5 / x144.5 from y136 to y124; A1 segments run inward to (134,123)/(136,123); anterior communicating at (135,123); MCAs go outward-up from (126,124)/(144,124) through the lateral fissure to (119,121)/(151,121), then fan up over the lateral surface to y106 | |
| Forehead zone (V1 territory, symbolic) | band of scalp/frontal bone: x120-150, y103-113 (an arc hugging the top-front of the cranium) | lit, not a drawn pathway |

## 2. Scene-by-scene

### Beat 1 (0-5 s): grand opening + scanner
- Layers, front to back at the scanner: hoodie and arms (peel with `xray`), hair + skin + face (`xray_head`), facial skeleton (orbits, nasal opening, maxilla, upper/lower teeth, mandible, cranium ring), tongue (behind the lower teeth, y147-155), hard palate arch (behind upper teeth, y139-144), nasal cavity (air, y134-140), brain (cerebrum y101-134 with the pons and cerebellum ghost behind). Scan order: hoodie -> skin/hair -> skull -> brain + palate. In the final scan frame brain and palate glow together (mouth bright, forehead dim) before the flash.
- Look: x-ray head = dark `#161e2f` fill, outline `#6e82a7`. Bone `#a89a84`/`#6a5f52` at 55 % brightness. Teeth `#f3efe6`. Brain 4-tone `#4a2a3a #7a4a5a #a8707a #c88a90` with folds from the sin-field in `brain_draw2`. Palate pink `#8c4252`/`#c06a72`.
- Dive target: mouth. Mini-map not yet shown.
- Poses (new, owner-approved): see section 4. Hand-to-forehead must be gone before the scanner reaches the head (see flag B).

### Beat 2 (5-9 s): cold hits the palate. VIEW DECISION (open point 1)
- Front view, coronal section through the mouth at molar level (a cut, not a side view). Person's left = viewer's right, no mini-map re-orientation needed. Cold scoop sits in the mouth gap under the palate arch; the tongue is lowered.
- Camera: z 8.5, centre (135,143): shows x119-151, y115-171. Palate arch centred at canvas y ~238, gap ~y 272.
- Fill, top to bottom: y115-128 dim base of brain with pons (ghost) and temporal lobes; y128-138 skull base bone (cream, spongy dots) with the dark air pocket of the sphenoid sinus; y134-140 nasal cavity (dark air, pink lining with two curly turbinates each side, septum line at x135); y139-144 hard palate (bone shelf + pink mucosa, fine red capillary lines, 3-4 faint rugae bumps); y144-150 mouth gap with the frosty scoop; y147-155 tongue (rough papillae dots `#e49a9a`, midline groove); y155-160 floor of mouth; y160-171 neck muscle bands (mylohyoid) dim. Sides: maxilla with 3 molars each side (white) and maxillary sinus (dark); cheeks (buccinator) pink bands.
- Scoop: pink-cream ice cream 3-tone (`#f0a0b8 #f8c8d4 #fff0f4` plus cyan frost rim `#bfefff`), 8-9 px wide, pressed to the palate centre. Frost particles `#e8fbff/#7acbe6`, only on the palate surface and the scoop, never in the nose or brain.
- Motion: frost shimmer, a few cells (dark `#7a1c2a` to bright `#e0404a`, 1-2 px biconcave) drifting in palate capillaries; nerve threads dim yellow idle.
- Label (max 2): "roof of mouth (palate)" at canvas x 8-130, y 150-185 (left, over the nasal cavity), leader to the arch at (135,238). HUD/meter top-left, cameo top-right y < 225.
- Explain: the roof of the mouth is the first place the cold touches.
- Mistakes: do not draw the palate as a ceiling above the lips in a face front view; do not put frost on the tongue only; palate is thin, nose cavity is right above it.

### Beat 3 (9-13 s): nerve endings (micro scene, schematic, not head coords)
- Camera: zoom into the arch mucosa, scene-local view. Keep the true orientation: mouth SURFACE AT THE BOTTOM, tissue stacks upward. Place the surface at canvas y ~360 so everything important sits above y 405.
- Layers bottom to top: crystals `#e8fbff` y 365-400 and saliva film; epithelium (4 rows of flat pink cells with nuclei `#8c4252`, 60 px tall, y 300-360); wavy basement membrane (`#d8a0a0` line); lamina propria y 180-300 pink fibre dots with capillary loops (dark red to bright red cells, loops rising into the epithelium humps) and nerve trunks (yellow threads) that branch and end as bare tips in the lower epithelium (y 310-345); deeper: minor salivary gland (cluster of 6-8 round acini `#c8808a`) and the bone shelf (cream `#a89a84`, y 60-120) at the top. Caption zone (top 70 px) is bone/glands, dim.
- Motion: each crystal touching a tip makes a yellow-white spark `#fff2a0` that runs up its thread; sparks speed up. Cells flow in capillaries.
- Label: "nerve endings (cold sensors)" at x 8-140, y 120-150, leader to a tip at canvas (150,330).
- Explain: tiny bare nerve tips right under the surface act as cold sensors.
- Source for layers: `oral-mucosa-photo-wikimedia.jpg` (student poster, low-trust; layers only), `oral-mucosa-layers-wikimedia.png`, `free-nerve-endings-blausen.png`.

### Beat 4 (13-17.5 s): nerve route (open point 3)
- Draw literally: palate -> V2 (palatine branch + maxillary nerve) -> trigeminal ganglion -> sensory root -> pons. Nothing more. Both sides symmetric, pulses alternate sides and merge at the pons. Do not draw the pterygopalatine ganglion as a separate object (just a slight thickening at (146,139); fact 13 keeps it off screen).
- Camera: starts z 8.5 on (141,143), eases to z 8, pans up to (140,132). Visible x124-158.
- Fill: skull base bone (spongy cream, cavities), sphenoid sinus dark (x131-139, y133-139), maxillary sinuses (dim air, nerve glows OVER them), carotid arteries (dim dark red, cells moving) at x125.5/144.5, y124-140, muscle bands (pterygoid, pink-brown `#6a3a3a`) lateral to the maxilla, temporal-lobe bottoms above the floor, cerebellum ghost, pons in the final third of the shot.
- Nerve: cable 1.2-1.5 px wide (screen 10-12 px), pale yellow ramp `#6a5a2a #b09a40 #e8d060 #fff2a0`; unlit parts dim `#8a7a40`; pulses are bright 3-px dashes moving upward, speeding up.
- Label: "face nerve (trigeminal)" at canvas x 8-150, y 330-365 left, leader to the cable at about (175,300). Mini-map marker moves mouth -> skull base.
- Explain: one thick cable carries the signal from the mouth roof to the brainstem.
- Mistakes: nerve goes UP and INWARD to the pons, not into the brain top; ganglion is beside the pons, not on top of the cerebrum; do not draw glossopharyngeal/vagus.

### Beat 5 (17.5-23.5 s): deepest, densest. Brain from the front
- Camera: z 6.8, centre (135,124): x115-155 wide, y88.7-159. Brain occupies canvas y 90-350; ganglion/pons ~y 290; palate edge reaches the bottom.
- Brain view decision: stylised front surface view (as `brain-anterior-render-anatomography.png`) with the facial skeleton cut away; pons, midbrain, cerebellum and ganglia shown ghosted behind/below. Brain ramp (brighter than breath2): `#4a2a3a #7a4a5a #a8707a #c88a90 #e4aaa8`, sulci `#2a141e`, fissure `#120c10`. Reuse `brain_draw2` helpers (sin-field `f`, `pial`, `shade`, `vgrad`, cerebellum ridges) with spatial frequencies divided by ~5 (head coords are ~5x smaller than breath2's magnified brain space).
- Meninges (visible, NOT glowing): from outside in, scalp skin 1 px (`#e6a483` dim), frontal bone 2 px cream with spongy dots, dura 0.8 px slate `#4a5a78` (lit `#7890b0` top edge), CSF gap 0.7 px `#1e3a48` with trabecula dots, pia 0.3 px pink `#d08898` hugging the folds. Falx = pale slate line in the fissure. Superior sagittal sinus = small maroon (`#5a2234`, not blue) triangle at the top midline (135,101-103). Middle meningeal vessel tree: dim red branches on the dura at x117-120 and x150-153, y108-128. Pial vessels dark red `#4a1e28`.
- Story elements: bright mouth-line (the V2 cable and pulse) enters from the bottom to the ganglion/pons; from the pons the signal rises along the midline through the thalamus ovals (they flash) and fans up; the forehead band lights orange `#ff9a2e` with glow `#ff7a1a`, ping at the forehead. The pain-lit band is the scalp/bone zone, NOT the frontal lobe cortex (flag D).
- Labels (2): "mouth (signal starts)" text at x 8-130, y 330-365, leader down to the lit cable at (160,385). "forehead (pain felt)" text at x 8-125, y 165-200, leader to the band at about (126,125). Cameo top-right; keep x<237 for y 225-400.
- Motion: pulses up the cable, thalamus flash, forehead pulse 2 Hz, orange glow.
- Explain: the brain gets the mouth signal and files it under "forehead", like a wrong caller ID.
- Mistakes: pons is behind and below the cerebrum, not between hemispheres on top; two hemispheres with a straight midline fissure; temporal lobes at the lower sides; cerebellum not on top.

### Beat 6 (23.5-28.5 s): artery between the hemispheres (open point 2)
- Front-view solution: "parted hemispheres". The fissure opens from 1 px to 3 px (hemispheres slide apart by 1 px each) and shows the falx as a pale slate sheet with two parallel ACAs running up it at x134.2 and x135.8 (y104-124), the circle strip at y123 (ICAs rising at x125.5/144.5 into A1 segments, tiny anterior communicating link) and MCAs fanning outward from (126,124)/(144,124). This follows `cerebral-arteries-anterior-view-wikimedia.png`, which is itself a front view with the ACAs straight up the middle.
- Camera: z 11, centre (135,112): x122.5-147.5, y90.4-133.6. ACAs span canvas y 150-367.
- Look: wall `#6a1c28`, lumen `#b02a38`, highlight `#e04a50`, cells bright `#ff6a6a` (biconcave, 1-2 px) moving up, speeding up. "Maybe" swell: dashed wider outline (`#ff9a2e` 50 %, width 1.4x to 1.8x the lumen) pulsing with a small "?" glint (pixel `?` in `#ffe9a0`), never solid. Dura vessels dim.
- Fill: both hemispheres' folds (dim, close), pia vessels, dura line at the top, pons ghost at the bottom, fine capillary nets on the folds.
- Label: "brain artery (cerebral)" at x 8-110, y 250-285, leader to the ACA at (135,300).
- Explain: the blood pipe running between the two halves may widen, scientists still debate it.
- Mistakes: ACAs are paired and parallel, not one thick tube; MCAs go sideways; no blue vessels.

### Beat 7 (28.5-36 s): twist
- Camera: z 6.8, centre (135,124) (same as beat 5), so palate and brain share the frame: palate arch at canvas y ~355-365, brain y 90-350.
- Frost only on the palate surface (cyan-white `#bfefff`) at the bottom, a lit yellow cable along both sides (the only glowing thing). Brain warm pink, NO frost, no glow, meninges visible but unlit.
- Probe: a thin grey rod `#9aa4b4` with a rounded cream tip, entering from the UPPER LEFT (cameo is top-right) through a clean cutaway window (skull and dura drawn as peeled back at that spot), tip touching the cortex at about (127,106) (canvas ~ (80,118)). Tiny ring of "no spark" pixels in dim grey for 1 s; nothing lights. HUD ">> THE TRUTH".
- Label: "brain tissue (no pain sensors)" at x 8-130, y 180-215, leader to the tip.
- Explain: the brain tissue itself cannot feel the touch; the alarm lives in the mouth line.
- Mistake: do not touch the dura or vessels with the probe (those can hurt); do not say the whole head is pain-free.

### Beat 8 (36-40 s): warm-up
- Same camera as beat 2 (z 8.5, (135,143)). Tongue rises from top y150 to y144.5 pressing the arch (soft deformation, 0.5 px gap of saliva), frost melts to warm pink, sparks stop, cells flow normally, cameo relieved.
- Label: "tongue warms the palate" at x 8-130, y 130-165 left over the nasal cavity, leader to the contact line at (135,238).
- Explain: the tongue is warm, pressing it on the roof warms the cold spot.

### Beat 9-10: reverse scan, loop
- Reverse the scan with arms down, no props; the gag cone slides in at ~43 s with the hand low (see section 4), out before 44.3 s. Frame 0 = last frame: neutral, clothed, no `xray`/`xray_head`, eyes open, no blink.

## 3. Mini-map (`mini_icon("A", xray=0, organs=False)`; the torso organ hints are for breath and are irrelevant here)
Use `mini_xy` (head region: x = 11.5 + (wx-135)*0.22, y = 0.5 + (wy-96)*0.185):
- mouth/palate: world (135,144) -> icon (11.5, 9.4), the mouth row of the chibi face (beats 2, 3, 8).
- skull base/ganglion: world (147,134) -> icon (14.1, 7.5) (beat 4); on the cable, the marker slides from the mouth point to here.
- brain: world (135,114) -> icon (11.5, 3.8) (beats 5-7).
Front view throughout, so there is no orientation change. The icon is 24x40: use a bright ring + dot (r 2-3) pulsing, as in breath2.

## 4. Avatar poses (open point 5)
Arms: viewer's-left arm (person's right) holds the cone; arms are two-bone limbs (upper ~65, fore ~63 px, 15 % stretch allowed), same sleeve width as ARM_R (12-14 px), cuff at the wrist, hand 13x22. Shoulders at about (80,188) VL / (190,188) VR.
- Hand holding a cone (VL): hand held at chest height, target (108,192) resting, rising to (128,176) at the bite; elbow out-and-down. Cone: waffle triangle 12 px wide x 22 tall, point down, with a diagonal grid; ramp `#7a4a1e #b0742e #d89a48 #f0c070`; scoop circle r 8-9 above it (pink-cream 3-tone as above, cyan frost rim after the bite, 1-2 drip px). Cone slides in from the left edge at 0.4 s. The hand is drawn over the cone's lower third (grip). At the bite the scoop covers the mouth (135,147) with mouth `grin` open; a small crescent bite is cut afterwards.
- Hand to forehead (VR hand, person's left): flat hand pressing the brow/hairline target (128,112) (fingers toward the hairline, thumb at the temple); elbow flares out-and-up beside the head (about x 100-105 for the VR arm mirrored: elbow near (172,150)). Solve with 2-bone IK. It must come off the forehead by ~3.0 s and the arm must be fully down again by ~3.6 s (before the scanner reaches the head, and by frame 0 of the loop).
- Cone hand after the freeze: lower the cone to the VL hip (hand ~ (66,300)) at 2.4 s, then drop or slide it out the left edge by 3.2 s so the scan sees an empty hand.
- Freeze/wince face: no puffed cheeks, redness 0. Add `EXPRESSIONS["wince"] = ("squeeze", "tense", "grit", 0, 0.0, False)` and `"strain" = ("squeeze","tense","grit",0,0.0,True)` (sweat drop, the standard one). New mouth `grit` (centred on MOUTH, dx -4, dy -1): `["MMMMMMMMM", "MWWWWWWWM", "MWMWMWMWM", ".MMMMMMM."]` (clenched teeth, M = lip, W = teeth). Brows `tense` (knit crease). A faint pale cyan skin tint (blend `#bfefff` 10 %) is optional; do not use the red blush.
- Cameo ladder: calm = `neutral`; wince = `wince`; strain = `strain`; puzzled = ("open","raised","press",0,0,False) (existing parts, no new art); relieved = `relieved`; end = `smile`.
- Glance for the gag (optional): `EYES["side"]`, same as `open` but with the iris column moved to the viewer's-left edge (`"KKKIK"` rows become `"KIKKK"`). Needs a small code change; skip if short on time.

## 5. Fact re-check (owner decision 6) and flags

Fact 7 re-check: "Brain tissue has no pain receptors; the dura and the proximal large vessels are pain-sensitive."
- Status: VERIFIED for the main claim, with a caveat on the pia. Source read by me (via the publisher page): Fontaine D, Almairac F, Santucci S, Fernandez C, Dallel R, Pallud J, Lanteri-Minet M. "Dural and pial pain-sensitive structures in humans: new inputs from awake craniotomies." Brain 2018;141(4):1040-1048, https://academic.oup.com/brain/article/141/4/1040/4829675. Its introduction reports (Ray and Wolff) that stimulating the dura and the nearest intracerebral vessels caused pain while brain tissue did not, and that the accepted view limits pain-sensitive intracranial structures to the dura mater and its feeding vessels. A search summary of related reviews (e.g. J Headache Pain 2023, https://pmc.ncbi.nlm.nih.gov/articles/PMC9830833; not read in full, PMC blocks automated access) says the same: parenchyma is pain-insensitive; the pia/small arteries are still debated. Europe PMC full text (PMC5083225, PMC8197948) returned 503 timeouts: not read.
- Consequence: on screen say "brain tissue" only (as planned); do not claim the pia or all head vessels are pain-free; draw meninges visible, unlit.
- BrainFacts URL in the fact table returned 404; do not cite it until the correct URL is found.

Flags for the beat sheet:
- A (view, resolved): beats 2 and 8 use a front-view coronal section of the mouth (arch above, tongue below), so the front-view rule holds. The mouth gap is exaggerated (6 px instead of 3) to hold the scoop; call it schematic.
- B (loop/pose): hand-to-forehead at 2.0-4.3 s would cover the head that the scanner is revealing. Lower the hand by ~3.0 s (or use a short 1 s brow tap), and get the cone out of the hand before the scan.
- C (route): the confident route is palate -> V2 -> trigeminal ganglion -> pons (all drawn). The forehead is V1 territory; V1 and V2 both feed the same brainstem relay, which is the usual referred-pain explanation (not sourced in the fact table; fact 8), so keep "forehead" a lit zone and don't draw a cable to it.
- D (label): "forehead (pain felt)" must light the forehead scalp/bone band, not the frontal lobe cortex; pain is not "felt" in the frontal lobe, and a lit frontal lobe would contradict beat 7.
- E (beat 7): the probe must touch the brain surface through a cutaway window, never the dura or vessels. Otherwise it contradicts the "meninges feel pain" fact.
- F (beat 6): the vessel is drawn dashed ("maybe"); do not show the meningeal vessels swelling or glowing, and keep the caption "may".
- G (beat 5/6): sinus is maroon, not blue (blood is never blue).
- H (beat 1): the cone is "slid into hand": the hand holding it must be the VL hand and the cone must be gone before 3.2 s.
