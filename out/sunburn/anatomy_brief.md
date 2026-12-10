# 07 Sunburn: anatomy brief (for the animator)

Conventions: front view, person's left = viewer's right (VR); person's right = viewer's left (VL). Avatar world coords (anchor BODY_C (135,240)); canvas 270x480, x4 to 1080x1920. Scene-local drawings use canvas coords. Safe zone: nothing important below canvas y 405, nor right of x 237 when y is 225-400. Caption/HUD/meter/cameo take the top: keep subject detail below canvas y ~110. Palette hints are for a dark bg (#0e1219); keep every tissue brighter than the grid.

## Sources used
- Vault `Anatomy/Skin and sunburn.md` (image-scout, note text + refs). Images opened: `skin-layers-section-openstax.webp` (S), `epidermis-layers-diagram-openstax.webp` (E), `melanocyte-melanin-transfer-openstax.webp` (M), `dna-direct-damage-helix-wikimedia.png` (D), `uv-penetration-skin-cross-section-wikimedia.png` (U), `apoptotic-keratinocytes-uvb-he-mdpi.png` (R, mouse, redness/thickness timeline), `skin-peeling-photo-wikimedia.jpg` (P), `forearm-radius-ulna-openstax.webp` (F, RIGHT arm). Not opened (note text only): dermis-layers-histology, epidermal-layers-he, thymine-dimer-kink-pdb101, sunburn-cells-he-mouse, desquamation photo.
- OpenStax A&P 2e 5.1 (https://openstax.org/books/anatomy-and-physiology-2e/pages/5-1-layers-of-the-skin, fetched): epidermis "avascular" (no vessels); stratum corneum "15 to 30 layers" of cells, renewed over ~4 weeks; papillary layer has "an abundance of small blood vessels"; melanocytes "scattered throughout the stratum basale"; dermal papilla = finger-like fold; reticular layer 3x thicker than papillary; melanin "protects the DNA of epidermal cells from UV". The page gives NO millimetre thicknesses and does not mention melanin caps (caps come from fig M and the beat sheet's PMC3634415 flag).
- Gap fills: sunburn-cell location and look from literature search summaries (unverified at full-text level): a UVB histology report says UVB induces sunburn cells "within the suprabasal compartment of the epidermis" (PMC11628926, Langerhans cells and apoptosis of DNA-damaged keratinocytes); classic description = pyknotic nucleus + eosinophilic cytoplasm (Young 1987, via JCI reference page); one human-volunteer study: pyknotic keratinocytes from ~6 h, sunburn cells ~12 h after UVB (https://pubmed.ncbi.nlm.nih.gov/14507442). A "halo" round the cell was NOT found in a source: optional, draw as 1-px gap only.
- Beat sheet fact table (DermNet, PMC13692463, PMC8477449, PMC3634415) for UVB/UVA depth, dimers, mediators.
- Avatar geometry from `D:\Projects\pixel-studio\avatar.py` (`ARM_R`, `HAND_R`, `SHOULDER`, `_posed_arm`, `mini_xy`, `ANCHORS`) and 06's brief (arm/bone drawing, F2 render note).
- Thicknesses in micrometres below are standard-anatomy estimates for proportion only (OpenStax gives none); everything marked "schematic" is exaggerated on purpose.

## 0. Avatar landmarks for this video (world coords)
| Landmark | Value | Note |
|---|---|---|
| VR arm (person's left, ZOOM TARGET) | `ARM_R`: x 199-213, y 246-318 (13-14 px wide); shoulder (196,192); elbow fold y ~262; hoodie cuff y 309; hand `HAND_R` x 199-214, y 316-338 | forearm = y 262-312, centre **(206,286)** |
| VL arm (person's right) | mirror: x 57-71; shoulder (74,192) | |
| Head / face | head centre (135,124); eyes y 129 at x 126 / 144; mouth (135,147); chin (135,156); head top ~y 96 | cheeks ~ (119,140) and (151,140); neck y 157-180 |
| Dive camera | z 4.0 centred on (206,286): visible x 172-240, y 226-346 (forearm + elbow fold + wrist + hand top) | hand sprite is blocky at z4: dissolve into the scene-local x-ray/cutaway before it shows |
| Mini-map icon (24x40) | VR arm is drawn at fixed pixel columns x 21-22, y 14-30 (see 06 F3; `mini_xy(206,286)` = (19.7, 26.7) lands left of the drawn arm) | **marker at (21.5, 26.5)**, dot r 1 + pulsing ring r 2-3, spans x 19-24 inside the 24 px icon. Do not mark the VL arm (x 1-2). Beat 2 start: highlight the VR arm rectangle y 24-29, then the dot. Beats 3-7 the dot stays |

## 1. Beat 1 (0-5 s): hook pose and scanner
### Poses (all return to `arms=None` default sprite by 3.0 s, so frame 0 is not disturbed)
- Doze (0.4-1.6 s): sun glow from top-left is light only (soft orange `#ffb060` alpha <= 0.25 gradient from the top-left corner, never over the avatar face as a wash after 3.0 s). Head tip-back: the avatar has no head rotation that I can see in `avatar.py` (unverified); safe fallback = eyes-closed expression + chin-up 2 px head shift or just "dozy" expression + small body sway.
- Pat the forearm (1.6-2.6 s): **cannot be done literally** (flag 1). The VL hand (shoulder (74,192)) cannot reach the VR forearm hanging at x 206: distance to (206,286) is ~162 px, over the ~15 % stretch limit (arm ~126 px + hand). Smallest fix: the VR forearm lifts across the chest and the VL hand pats it. Pose tuples (side, elbow x, y, hand x, y): VR `("R", 202, 252, 160, 226)` (forearm lies across the chest, sleeve to the cuff), VL `("L", 68, 252, 146, 232)` drawn IN FRONT, patting 2 px up and down twice on the VR sleeve at ~(150,230). Both hands finish well below the chin (y 157). Then shrug = both elbows y -3 for 0.3 s, then arms back to `arms=None` by 3.0 s.
- The skin of the forearm is **under the hoodie sleeve**: only the hands, face and neck are bare skin in the sprite. See flag 2 for the red wash.

### Scanner, layer order (front to back, peeling top to bottom)
1. hoodie / sleeves / cuffs, bare skin of face, neck, hands  2. skin: ghost skin outline of arm and torso (`#161e2f` fill, `#6e82a7` line)  3. ribs, sternum  4. lungs/heart/organs (dim; last 0.5 s only, as in breath2)  5. arm and hand bones (bright; scanner ends on the VR forearm)  6. spine (ghost).
Bones are drawn in a post pass after `draw_avatar`, clipped to the arm mask (06 F2: arms are opaque in the front layer).

Forearm bones (VR arm, avatar world coords; same as 06 so the studio's arm is consistent): ivory `#e8dcc0`, light `#f6ecd0`, shade `#bfae8a`, outline `#6a5f48`.
| Bone | Position | Look |
|---|---|---|
| Humerus | shaft x 206, y 198-258, head circle (198,194) r 4 | 3 px wide |
| Elbow | knob y 260-264 | olecranon pointing down/back |
| Radius | line x 204, y 266-312 | 1 px at the elbow end widening to 2 px at the wrist (radius is wider at the wrist) |
| Ulna | line x 208, y 266-312 | 2 px at the elbow widening is reversed: 2 px at the elbow, 1 px at the wrist (ulna wider at the elbow); small knob at the wrist (ulnar styloid) y 311 |
| Gap | 1-px dark gap between them (the thin interosseous membrane: a faint 1-px `#7a6e56` hatch, optional) | |
Mirror note: ref F is a RIGHT forearm, anterior view (radius on the viewer's left, ulna on the viewer's right, radius broad at the wrist, ulna broad at the elbow with the olecranon at the top). Mirroring for the avatar's LEFT forearm in true anatomical position (palm forward) puts the radius on the OUTER side (x ~208). 06 put the radius at x 204 (body side) because the sprite's thumb hint sits on the body side (palm-in pose). Keep 06's x 204 for consistency with the hand sprite; the 4-px difference is invisible at this scale. Do not swap them back and forth between videos.
Last scan frame: forearm bones bright + throb with the heartbeat, rest dim, flash 4.4 s, dive to (206,286).
- How to explain: the scanner slides off the clothes down to the arm we are about to look into.
- Mistakes: radius and ulna crossed in the forearm (they are parallel at rest in this pose); bones drawn in the callback (hidden by the arm); hands drawn gripping.

## 2. Beat 2 (5-11.5 s): `rays`, skin side cutaway
### 2a. Handover
Dive to z 4 on (206,286) (see section 0), at ~5.8 s dither/slice into the scene-local cutaway. Shot logic: the camera "slices" the forearm skin vertically and shows the cut face. Surface on top (sun side), body below.

### 2b. Cutaway layout (canvas, overview scale; 1 px ~ 2.3 micrometres in the epidermis; schematic)
Real proportions (standard estimates): stratum corneum ~15-20 um (15-30 cell layers), whole epidermis on a forearm ~50-100 um (the beat sheet's ~0.1 mm), dermis ~1-2 mm (about 10-20x the epidermis; the scout's cube picture is ~1:10), UVB ends in the epidermis, UVA reaches ~0.8 mm. The dermis cannot be drawn to scale in the frame; draw its top ~190 px with a small "break" cue at the bottom (a zigzag edge or a fade) and let the slide-down in beat 5 show more. Do not label thickness.
| Band | y (canvas) | Look |
|---|---|---|
| Sky / UV source | 110-168 | rays enter from the top-left, at ~15 degrees from vertical so they read as sun, slightly spread |
| Stratum corneum | 170-177 (7 px) | stack of 3-4 rows of very flat scales 2 px tall, 12-18 px long, offset like bricks, pale `#f3dcc8` / `#e3c3ab`, 1-px edge `#b48a76`, no nuclei. Top edge slightly wavy (+/-1 px), a few lifting scale tips |
| Granular layer | 177-185 | 2 rows of flat cells (4 px tall, 14 wide) with a dark flat nucleus 5x2 and a few 1-px dark-berry dots (`#8a4a52`) |
| Spinous layer (the bulk) | 185-205 | 3-4 rows of polygon cells 8-10 px wide, 6-8 tall, rounded, with oval nuclei 4x3 (`#8f6a9a`, dark core `#6b4a78`), pink `#f2b3a2` / `#e39a8f` / edge `#c97d78`; rows get rounder and taller downward |
| Basal layer | 205-213 | ONE row of taller cells (6 px wide, 8 tall), darker `#e8977f` / `#cf7c6e`, nuclei `#6f4a7e`, standing on the wavy boundary; melanocytes in this row (below) |
| Dermis | 213-405 | warm `#d9826f` to `#c4685e` darker down; papillae poke up into the epidermis every ~20-24 px (bumps ~10-12 px high, 12 px wide), so the boundary is a wave y 205-218 |
Neighbours/fill (beat 2 is "medium" detail): 2 hair follicles (cream `#f6dfc8` tube, hair `#6a4a34` sticking out through the stratum corneum, oil gland 10-px lobes `#e9c98a` beside), a coiled sweat duct (pale yellow `#e9c98a`, 3-px tube, opening at the surface as a dark 2-px pore), collagen as wavy 1-px pale lines `#f0c4b0` (papillary layer fine and loose, lower dermis thicker bundles = reticular, 3x thicker than papillary per OpenStax), free nerve endings as thin cream `#f0e0a8` lines with tiny forks reaching up between basal cells, capillary loops in each papilla (section 5), one larger red/dark-red vessel pair near the bottom (artery `#e0404a`, vein dark red `#7a1c2a`, never blue), fat cells edge at y 395+ (`#c8b070`). Grid dimmer behind everything.
Source for layout and neighbours: S (cube: epidermis thin on top, papillae, loops in papillae, sweat duct, follicle + gland, nerves, vessels at the base) and E (layer cell shapes).

### 2c. UV rays (what stops where)
| Ray | Look | Stops |
|---|---|---|
| UVB ("UV light", the star) | violet `#9a6bff`, 3 px wide soft beam + photon dots `#c4a8ff` 1-2 px sliding along it | absorbed in the epidermis: most photons flash and vanish in the stratum corneum and upper cell rows; a few reach the basal row (y ~210). **Nothing violet below y 215.** (Source: DermNet / PMC13692463 ~0.1 mm; ref U shows the 320 nm bar ending in the epidermis: UV-B is shorter than 320 nm, so it stops there or earlier) |
| UVA (no caption) | fainter, thinner, `#6a4fb0` alpha 0.5, 1-2 px | passes the epidermis into the upper dermis, fading out ~y 300 (schematic for ~0.8 mm); no damage flash |
| Warm light (beat 1/2) | faint orange `#ffb060` alpha <= 0.2 | decoration only, stays above the skin surface; it must not enter the skin (that would suggest heat) |
Rays are a diagonal bundle of 4-5 lines + 10-14 photon dots moving at ~60 px/s; a tiny 2-px violet flash and a dimming of the hit cell's rim where a photon is absorbed.
- Labels: "UV light" leader to the beam (top), "skin cells (keratinocytes)" leader to a spinous cell (~(130,195)).
- How to explain: the sun sends invisible rays; most are stopped by the outer layers of your skin.
- Mistakes: UVA drawn as strong as UVB; UV reaching the capillaries; rays drawn as heat waves; blue-saturated rays (use violet).

## 3. Beat 3 (11.5-16 s): one cell, DNA, the dimer
### 3a. Dither into one keratinocyte (a spinous cell, mid epidermis, ~y 195)
Scale ~14x: canvas shows ONE cell ~150 px across (round-polygon, pink `#f2b3a2` / `#e39a8f` with a darker 2-px rim `#c97d78`), a nucleus ~64 px (oval, `#8f6a9a` body, `#a98ab8` lighter rim, dark `#6b4a78` shadow side) opening (pores/doors: the nuclear envelope splits like a two-row curtain) to reveal DNA. Neighbour cells' edges + their nuclei visible on all sides at 40-60 % brightness (fill, no bare grid); a thin melanin cap (brown `#6a4328`, 6-10 dots) on the top-left (sun side) of the nucleus; a few small pale organelle blobs (mitochondria 8x4 px `#d98a7a`, tiny) in the cytoplasm for texture; the sun-side rim shows dim violet rays arriving.
Melanocyte detail (ref M, E): melanocyte body in the basal row, long branching arms (grey-brown `#8a6a4a`, 3 px) reaching up between keratinocytes; melanosomes = brown dots `#5a3a24` 1-2 px travelling up the arms and gathering as a cap on the sun side of each keratinocyte nucleus; light skin = few, pale dots; dark skin = many. Avatar variant A: use few-to-medium. (Caps: from ref M and the beat sheet's PMC3634415 flag; not in the OpenStax text.)

### 3b. DNA helix (schematic, not molecular detail)
- Two strands, a stylised double helix drawn vertical (as a ladder twisting), ~130 px tall x 40 px wide in the nucleus, 3 full twists. Strand A `#bcd8ff` (3 px), strand B `#6f93d6` (3 px), crossing every ~40 px with a darker over/under shade. Rungs = small 4-px blocks on each strand, joined by 2 pixel bridges, colours: four base letters as 4 tints (`#f0a35e`, `#7fd8a8`, `#c58bff`, `#f2e07a`) at 70 % brightness, dark gaps between. Cool blue-white overall, nothing orange/red until the dimer.
- Place: the helix in the centre of the opened nucleus; the camera ends with the helix filling x 100-170, y 160-320.
### 3c. The dimer (ref D, PMC8477449)
- WHAT: UVB makes two **neighbouring** thymine (T) letters on the SAME strand stick together; not across the ladder, not the two strands joined. In the scheme D the two thymines sit stacked one above the other along one backbone and a 4-sided (cyclobutane) ring joins them.
- Draw: pick one strand (strand A, the sun-facing one). Two adjacent rungs on strand A (the T letters, same tint, 5x4 px each) sit one above the other with a 2-px gap. A violet photon (`#c4a8ff` 3 px with a 6-px glow) strikes at them from the top-left; white flash 2 frames; the two blocks slide together and fuse into ONE hot orange-red lump `#ff6a3a` / `#ff9a4a`, bright core `#ffd08a`, ~5 px wide x 9 tall, with a tiny square (2x2 px dark outline) between them to hint the 4-sided ring. The helix gets a kink at that spot: the part above shifts 3-5 px sideways and tilts ~15-20 degrees (kink = a bend; ref PDB-101 shows a bent, stiffened helix there). The lump stays; a faint orange glow `#ff6a3a` alpha 0.25 pulses slowly.
- The cell goes on quietly: neighbours' nuclei unchanged, the cell's pink rim steady; maybe a 1-px steady glow only. No sound of alarm yet.
- Motion: helix gently rotates/breathes (strands slide ~1 px/s so the rungs stay in place); photon lands in 0.3 s; fuse 0.4 s; kink settles in 0.3 s. A second faint photon missing is fine.
- Labels: "glued letters (thymine dimer)" leader to the lump (~(135,240)); "DNA" leader to a clean part of the helix.
- How to explain: DNA is a twisted ladder of letters; a UV ray can glue two neighbouring letters on one side together and bend the ladder.
- Mistakes: gluing across the ladder (rung to rung); dimer on both strands; the lump drawn in a letter pair that are not neighbours; breaking the strand (a dimer kinks, it does not cut); "heat" glow (keep it a small hot lump, not a fire).

## 4. Beat 4 (16-21 s): `selfdestruct`
- Back to a mid-zoom of the epidermis (z ~6 vs beat 3: 8-12 cells across, 3-4 rows, y 170-260, with dermis edge at the bottom). Neighbour cells ordinary.
- Repair crew: 8-12 small pale-green dots `#7fe0c8` 2-3 px (no faces; proteins as clumps) swarm the kink in the nucleus, pile on it, jostle, 3-4 drop away "give up" (drift off). Struggle = a 1-px tremble.
- Sunburn cell (ref R/note: shrunken, dark pyknotic nucleus, bright pink cytoplasm; location = middle/upper living layers, "suprabasal", not the basal row and not the dead surface layer): in the spinous/granular layers, 3-5 cells out of ~30 visible. Look: the cell shrinks to ~60-65 % of its neighbours' size over ~2 s (surrounding cells keep their size, a 1-px dark gap opens around it = the "halo", unverified, optional); cytoplasm turns bright glassy pink `#ff6fa8` / `#ff9fc4` highlight / `#d44a86` shade; nucleus shrinks to a small dense blob `#2a1038` (3-4 px, near black-purple, 1 px lighter rim `#5a3a78`) and the cell edge looks crisp and slightly scalloped. Neighbours stay pale pink with big purple nuclei: the contrast sells it.
- Timing: sunburn cells appear around hours, so the HUD says HOURS LATER. Sources: pyknotic nuclei from ~6 h, sunburn cells ~12 h in one volunteer (search summary).
- "Shrivel out of the layer": flag 4. Source: fate of sunburn cells is unsettled (beat sheet fact 14). Draw them shrinking and staying in their place (dimming slightly at the end, no route shown), no "ejected up through the surface" and no "eaten". If a motion is wanted, normal upward drift of cells 1 px is fine.
- Labels: "sunburn cell" leader to one; "self-destruct (apoptosis)" leader to the group (or one-word near the shrinking motion).
- Meter SKIN ALARM rising. Hollow pop per cell = tiny 3-px pink ring pulse.
- How to explain: some cells are too damaged to fix, so they shrink and shut themselves down for the good of the neighbours.
- Mistakes: sunburn cells in the basal row or the dead top scales; swollen/burst cells (apoptosis is shrinking, not bursting); neighbours also shrinking; blood or white cells present yet; cell faces.

## 5. Beat 5 (21-28 s): `alarm`, DEEPEST, edge to edge
Pull back to the full layer stack plus dermis (about the 2b layout, ~1.3x bigger: epidermis y 150-215, dermis 215-405+). Every pixel carries tissue; grid only peeks at corners and is dimmer than text.
### 5a. Epidermis (top ~30 % of the frame)
As 2b but detailed: stratum corneum scales (4 rows), granular layer with berry dots, spinous rows with melanin dots on the top-left of nuclei, basal row with 2-3 melanocytes (round body `#8a6a4a`, 3-4 arms up between cells, brown dots), 1 Merkel cell (`#6aa8d8` is blue: skip it, not needed), nerve endings between basal cells. 4-6 sunburn cells scattered in the middle rows. Yellow alarm dots appear from **many** hit cells, sunburn cells and ones that still look normal (the caption says "hurt cells ring an alarm", and the redness starts hours before sunburn cells are numerous: flag 5).
### 5b. Alarm signals
Small yellow dots `#ffd84a` (1-2 px, bright core + dim 1-px glow; blurred 4-6 px versions in the foreground), released from hit cells and drifting DOWN: through the basal layer, across the boundary into the dermis, spreading out and slowing ~10-20 px/s, ending at the capillary walls where they flash and fade. Epidermis has no vessels, so the dots must travel to the dermis. A few dots also reach the nerve endings (tiny 2-px twinkle, no claim).
### 5c. Dermis and capillaries (the redness)
- Where: **capillary loops live in the dermal papillae of the upper (papillary) dermis**, one loop per papilla, just below the basal layer (ref S: red/blue loops reaching up into the papillae; OpenStax: papillary layer has many small vessels; epidermis avascular). Redness = blood in these vessels and the layer below (the plexus); nothing red inside the epidermis.
- Loop look: a U-shaped 2-limb loop, tip ~3-4 px under the basal layer in each papilla (every ~22 px); both limbs red (ascending limb bright `#e0404a`, descending limb darker `#a8283a`; normal width 2 px). **Widening**: ramp both limbs to 5 px over ~3 s, tip rounder, colour brightening to `#ff5a52` core with 1-px rim `#7a1c2a`. A deeper horizontal plexus under the papillae (3 px tubes `#a8283a`) with feeder vessels, plus 1-2 larger vessels at the bottom (artery `#e0404a`, vein dark red `#7a1c2a`, **no blue**).
- Red cells: 2-px biconcave discs, dark red `#7a1c2a` to bright red `#e0404a` with a 1-px highlight `#ff8a7a`. Normal: 1-2 cells per loop crawling at ~15 px/s in single file. Alarm: 5-8 cells per loop, ~40 px/s, a stream. Cells go up the artery limb and back down the other.
- Red wash: dermis overall shifts from `#d9826f` to `#e2554e`; at the peak a faint 20-30 % red tint over the upper dermis and basal cells. Epidermis keeps its pink.
- White cells (no caption): 3-5 roundish cells 5-6 px, pale `#e8e0f0` with a lobed dark nucleus `#7a6a9a`, squeezing out of a capillary and creeping up (neutrophils, small, slow ~6 px/s). They are not the star.
- Fill neighbours: collagen lines, sweat duct coil, follicle + oil gland, nerve strands with tiny blobs, fat cell edge at the bottom, some elastic-looking dark strands optional.
- Labels (max 2): "blood vessels (capillaries)" leader to a widened loop (~(110,235)); "alarm signals" leader to a yellow dot swarm (~(135,200)).
- Meter peak; cameo red cheeks.
- How to explain: hurt cells send out signals; the nearby blood vessels widen and more blood flows in, which is the red.
- Mistakes: blood in the epidermis; blue vessels; loops sprouting new vessels (they only widen); red wash on the dead top layer; signals drifting upward out of the skin.

## 6. Beat 6 (28-32.5 s): `twist`, NEXT DAY
- Pull out to the whole VR forearm (z 4 on (206,286)). The red must be visible: flag 2. Smallest fix: the hoodie sleeve is pushed up for the shot: draw a skin-coloured forearm patch (skin tone from the avatar's `sk` palette for variant A, plus a red wash) over the sleeve between y 266 (a rolled teal cuff bunch 4 px tall at y 262-266, `tc` colour) and the cuff y 309; the hand keeps its default. The wash is deeper red `#e2554e` at alpha ~0.35 over skin with 2-3 darker 1-px mottling patches; edges of the sleeve line stay clean.
- The "heat" wash: orange `#ffb060` alpha 0.3 flicks on across the forearm, a clean white slash line (2 px) crosses it out, then drains away; underneath, the nano-scale DNA kink is a small glowing orange-red dot cloud (4 px) placed on the forearm at ~(206,282) with a violet ring; schematic metaphor (beat sheet risk 8). Nothing says "no UV", only "not heat".
- Skin timing: red peak ~12-24 h (DermNet); the mouse timeline (ref R) shows erythema rising to a peak at 12 h then fading by 24-48 h: use only as the shape (rise, peak, fade), not for numbers. HUD words only.
- How to explain: the redness is not a heat burn; it is your skin's reaction to DNA damage and takes hours to show.
- Mistakes: orange glow staying on the skin as the "cause"; wash on the hoodie sleeve; the forearm drawn with blue veins.

## 7. Beat 7 (32.5-36.5 s): `peel`, DAYS LATER
- Back to the side cutaway (2b/5 layout, zoomed to the top ~25 % of the epidermis and the boundary) or a surface close-up. Thickness of a flake = the stratum corneum plus at most the top 1-2 flattened rows: **about 7-10 px at the 2b scale, 1/5 to 1/4 of the epidermis (43 px), and NEVER the whole epidermis**. Fresh pink layer (the remaining epidermis, `#f2b3a2`, now with a pale new top 2 rows) underneath. The flake is a sheet of 4-6 flat rows; edges lift first (a 3-px curl), then the sheet rolls up and away over ~2 s; thin, translucent, papery.
- Look (ref P): flake colour pale cream/white `#f3ead8` with alpha 0.75, a bright rim `#ffffff` alpha 0.9 on the lifted edge, 1-px darker underside `#c9b89a`; torn edges slightly ragged; 3-5 flakes of 18-40 px and 6-10 tiny specks (1-2 px). Flat sheets, not sand.
- Colour clean-up: red fades (the dermis returns to `#d9826f`), the widened capillary loops narrow back 5 -> 2 px, red cells slow, yellow dots fade, white cells thin out. Sunburn cells in the lifted layer fade to the cream/pink and go with the flake (the sources do not say how they leave: the visual only shows the top layer lifting, with the shrunken pink dots drifting off inside it, no claim).
- Label: "peeling (shedding)" leader to the lifting flake. Normal shedding takes ~4 weeks per OpenStax; sunburn peel is the same top layer coming off sooner.
- How to explain: the damaged top layer lifts off, and fresh skin is already waiting below.
- Mistakes: flakes thicker than the whole epidermis; the dermis exposed (raw red) under the flake; "new skin" growing out of the dermis; bright red under the peel.

## 8. Beat 8 (36.5-44 s): reverse scan and hat gag
- Reverse scan: forearm bones fade first, then organs, ribs, hoodie (bones post pass again). Red wash on cheeks fades from 36.5 to ~40 s; cheeks/neck/hand colours back to the sprite's default by 43.6 s.
- Hat gag (40.6-43.0 s): hat = scene-local sprite on the head (not part of the avatar): crown 34 px wide x 14 tall centred (135,92), brim ellipse 78 x 12 centred (135,101) (head top ~y 96, head x 112-158), straw `#e8c878` / `#c9a24f` / `#9a7a38`, band `#c0504a`, 1-px edge `#6a5430`. Hand to the brim: VR `("R", 204, 150, 160, 108)` (shoulder (196,192) to hand ~84 px, ok) tips the brim (brim dips 2 px); toss = hat arcs up and right off screen in ~0.4 s. Sun glow peeks from the top-left, gone with the hat. Hands back to `arms=None` by 43.6 s.
- How to explain: the joke needs no organ.
- Mistakes: hat leaving a mark or being part of frame 0; posed arms not returned to `arms=None` (shifts cuffs and thumb hint pixels; 06 F9).

## 9. Flags (anatomy / feasibility)
1. Beat 1 "pats its viewer's-right forearm": the VL hand cannot reach the hanging VR forearm (162 px, limit ~145). Fix: raise the VR forearm across the chest (poses in section 1) and pat it there; arms back to `arms=None` by 3.0 s.
2. Beats 1, 6, 8 "red on the visible arm / whole forearm skin red": the forearm is covered by the hoodie sleeve (cuff y 309); only face, neck and hands are bare skin in the sprite. Fix: red wash on cheeks, nose, neck and hands in the full-avatar shots; for beat 6 use the scene-local rolled-sleeve skin patch (section 6). Do not tint the sleeve.
3. Beat 2 "slide to a side cutaway ... pink cell layers, dermis": the epidermis is ~1/10-1/20 of the dermis, so a true-scale cutaway shows a thin strip on a huge dermis. Fix: keep the epidermis exaggerated (~43 px) and show only the top ~190 px of dermis with a break cue; never label thickness.
4. Beat 4 "shrivel out of the layer": the fate of sunburn cells is unsettled (beat sheet fact 14; "desquamation and/or phagocytosis"). Fix: cells shrink in place (suprabasal rows) and stay; leaving via the peel is shown only in beat 7 as flakes lifting.
5. Beats 4 to 5 order: redness begins ~2-6 h after exposure, sunburn cells appear later (~6-12 h in one human volunteer), so apoptosis before the alarm is a story compression, not the true order. Fix: in beat 5 the alarm dots come from many damaged cells (also those not shrunk), as the caption "hurt cells ring an alarm" says; nothing shows "dying cells cause the red".
6. Beat 3 "glue two DNA letters": correct only if both letters are neighbours on ONE strand (thymine pairs stacked along the backbone). Fix: draw as section 3c; the caption's "two DNA letters" is fine.
7. UVA drawn deeper "no caption": fine; keep it fainter and fade in the upper dermis. UVB must not enter the dermis in the picture.
8. Capillary loops sit in the dermal papillae, not in the epidermis; the scout's ref S blue vessels are veins: draw dark red, not blue (house rule).
9. Peeling flake thickness: flag only for the animator, see beat 7: sheet = stratum corneum plus at most 1-2 rows, not the whole epidermis.
10. Doze (beat 1): head tip-back requires head rotation that I could not find in `avatar.py` (unverified); use the expression/body sway fallback and keep the pose fully off by 3.0 s.
11. Loop: frame 0 and the last frame are `arms=None`, no hat, glow, red tint, HUD or caption; red on cheeks must be at 0 alpha at 43.6 s, not just low.
12. Hat gag: not an anatomy issue; it can read as advice (beat sheet risk 1). Fallback: flick a peel flake off the arm.
No wrong route found otherwise: UV in at the surface, damage in the nucleus, cells hit in the epidermis, alarm travels DOWN to the dermis capillaries, redness from dermal vessels, peel from the top layer.

## 10. Palette cheat sheet (3-4 tones; dark bg)
| Thing | Light / mid / dark / edge |
|---|---|
| Dead surface scales | `#f3dcc8` / `#e3c3ab` / `#c9a38c` / `#b48a76` |
| Spinous keratinocyte | `#f2b3a2` / `#e39a8f` / `#c97d78`; nucleus `#8f6a9a` / `#6b4a78` |
| Basal keratinocyte | `#e8977f` / `#cf7c6e` / `#b25f58`; nucleus `#6f4a7e` |
| Melanocyte | body `#8a6a4a`, arms `#a98458`, melanosomes `#5a3a24`, cap `#6a4328` |
| Dermis | `#d9826f` / `#c4685e` / `#a94f50`; collagen `#f0c4b0` |
| Blood and vessels | `#ff6a5a` bright / `#e0404a` / `#a8283a` / `#7a1c2a` dark; never blue |
| Nerves, sweat duct, follicle | `#f0e0a8`, `#e9c98a`, `#f6dfc8` (hair `#6a4a34`) |
| UVB / UVA / photon | `#9a6bff` / `#6a4fb0` / `#c4a8ff` |
| DNA strands, bases | `#bcd8ff`, `#6f93d6`; bases `#f0a35e`, `#7fd8a8`, `#c58bff`, `#f2e07a` |
| Dimer lump | `#ff6a3a` / `#ff9a4a` / core `#ffd08a` |
| Sunburn cell | `#ff6fa8` / `#ff9fc4` / `#d44a86`; nucleus `#2a1038` |
| Alarm dots, repair dots | `#ffd84a`; `#7fe0c8` |
| Peel flake | `#f3ead8` alpha 0.75, rim `#ffffff`, underside `#c9b89a` |
| Heat wash / sun glow | `#ffb060` alpha <= 0.3 |

## 11. Sources
- Vault: `Anatomy/Skin and sunburn.md` (image-scout; refs listed there).
- OpenStax A&P 2e, 5.1 Layers of the skin: https://openstax.org/books/anatomy-and-physiology-2e/pages/5-1-layers-of-the-skin (fetched).
- Beat sheet fact table sources: DermNet https://dermnetnz.org/topics/sunburn ; PMC13692463 ; PMC3634415 ; PMC8477449.
- Sunburn-cell location/look (search summaries, unverified at full text): https://pmc.ncbi.nlm.nih.gov/articles/PMC11628926/ ; https://pubmed.ncbi.nlm.nih.gov/14507442 ; Young 1987 via https://www.jci.org/references/scholar/23303/B25
- Avatar code: `D:\Projects\pixel-studio\avatar.py`; 06 brief `D:\Projects\pixel-studio\out\knuckles\anatomy_brief.md`.
- No new vault notes created.
