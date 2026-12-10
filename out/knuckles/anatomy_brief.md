# 06 What is that pop? (knuckle cracking): anatomy brief (for the animator)

Conventions: front view, person's left = viewer's right (VR); person's right = viewer's left (VL). Avatar world coords (anchor BODY_C (135,240)); canvas 270x480, x4 to 1080x1920. Safe zone on canvas: nothing important below y 405, nor right of x 237 when y is 225-400. Screen pos = 135 + (wx - cx)*z, 240 + (wy - cy)*z. Cameo top-right, caption/HUD/meter top: keep detail below canvas y ~110 where possible.

Sources used
- Vault `Anatomy/Hand and finger joints.md` (image-scout). Images opened: `mcp-mri-cavitation-fig3-kawchuk.jpg` (K3), `hand-wrist-bones-openstax.webp` (H), `mcp-lateral-ligaments-volar-plate-mskey.jpg` (L). Not opened (note text only): fig2/fig4 Kawchuk, synovial-joint-openstax, mcp-extensor-mechanism, bassett cadaver, cartilage-zones, synovial-membrane histology.
- Kawchuk 2015 full text via fetch summary (https://pmc.ncbi.nlm.nih.gov/articles/PMC4398549): finger in a finger trap, subject prone; joint space 0.93 +/- 0.73 mm before the crack vs 1.89 +/- 0.59 mm after (about double); post-crack void "varied in size, shape and location", dark on cine/T1, and "typically disappeared from view when distraction was removed". The paper does NOT say which side of the MRI is dorsal.
- OpenStax A&P 2e 9.4 (https://openstax.org/books/anatomy-and-physiology-2e/pages/9-4-synovial-joints), fetched: articular cartilage is thin hyaline cartilage covering the whole articulating surface, "does not contain blood vessels", nourished by synovial fluid; capsule = fibrous tissue attached to each bone just outside the articulating surface, lined by a thin synovial membrane whose cells make the fluid; fluid is "thick, slimy"; MCP = condyloid joint.
- Avatar geometry from `D:\Projects\pixel-studio\avatar.py` (`ARM_R`, `HAND_R`, `SHOULDER`, `_posed_arm`, `mini_xy`, `_mini`).
- Dimensions in mm are standard-anatomy estimates for scale only (not sourced); everything below marked "schematic" is exaggerated on purpose.

## 0. Avatar arm and hand landmarks (world coords)
| Landmark | Value | Note |
|---|---|---|
| VR arm (person's left, `ARM_R`) | x 199-213 at y 246-318, 13-14 px wide; shoulder joint (196,192); elbow fold y ~262; cuff y 309 | `_posed_arm("R", elbow, hand)` shoulder (196,192) |
| VL arm (person's right) | mirror: x 57-71 | shoulder (74,192) |
| VR hand (`HAND_R`) | x 199-214, y 316-338 (15 x 22 px), centre ~(206,327) | default sprite: thumb hint = 6-px dark line at x 203, y 320-325 (body side); finger hint 3 px at (207,333-335) |
| Index MCP knuckle, VR hand | world (205,327) | index ray sits next to the thumb: x ~205 |
| Posed hand blob | 13 x 14 ellipse, no fingers | `_posed_arm` wrist 8 px before hand centre |

Scale reality check: the avatar arm is chibi (arm+hand ~150 px for a ~65 cm arm = ~2.2 px/cm; the hand is ~1.2 px/cm = 12 px wide). The MCP knuckle is a 2-3 px feature in the avatar, so the zoom to the joint cannot be a camera zoom of the sprite alone: see Beat 2 for the handover to a scene-local drawing. Flag F1 and F2.

## 1. Beat 1 (0-5 s) grand opening: hook pose and scanner

### Hook pose (front view, hoodie on)
Right hand (VL arm) grips and pulls the left hand's (VR arm) fingers, both in front of the chest, palms toward the body. Use `arms=` with two posed arms (front view, elbows out and down, hands at chest/sternum height y ~226; shoulders (74,192)/(196,192), reach within the allowed ~15 % stretch):
| Arm | Pose tuple (side, elbow, hand) | Reads as |
|---|---|---|
| VR (person's left, pulled hand) | ("R", 202, 252, 152, 226) | hand blob centre (152,226), fingers point toward the VL (to the pulling hand); knuckles (MCP row) are on its VR end ~(158,224) |
| VL (person's right, gripping hand) | ("L", 68, 252, 134, 226) | blob centre (134,226), drawn IN FRONT, covers the VR hand's finger area; thumb and 4 finger stripes wrap over |
Reading at 270x480: two 13-px blobs touching at the sternum, VL one in front. Needs a 1-2 px overlay by the scene (the posed hand has no fingers): on the VL blob draw 4 tiny 1-px dark finger-gap lines across it (grip) and a 2-px lighter thumb on top; on the VR blob 2 pixels of fingertips poking out at the VL edge of the grip. Pull = the VL hand moves 3-4 px further to the VL for ~0.5 s with a 1-px tremble, hold, pop. Pop flash: a small star burst (4-6 px, white `#ffffff`, 4 spokes + 2 diagonal) at the VR end of the gripped hand ~(158,223), 0.15 s, no speech bubble. Common mistakes: gripping hand drawn behind the pulled hand; fingers pointing away from the pulling hand; hands at the face/belly; both hands the same blob with no overlap cue.
Hands lowered: arms back along the sides (x < 73 and > 199) by 3.0 s, exactly the frame-0 sprite (`arms=None`) before the scanner reaches the shoulders (y ~180).

### Scanner and layer order (front to back, peeling top to bottom)
1. hoodie / sleeves / cuffs, skin of hands  2. ghost skin outline (arm + hand silhouette)  3. ribs, sternum  4. lungs/heart/organs as in the breath avatar (dim; they are not the point, last 0.5 s only)  5. arm and hand bones (bright ivory, they stay bright because the scanner ends on the VR hand)  6. spine (ghost).
Scan line travels down, so arm bones appear in order: shoulder blade tip/clavicle end (y ~185) -> humerus (y 195-258) -> elbow -> forearm (y 262-312) -> wrist -> hand (y 316-338). Last scan frame: VR hand bones bright + throb, everything else dim, then flash and dive to world (206,327).

Arm/hand bone drawing in avatar world coords (VR arm; mirror x -> 270-x for the VL arm). Colours: bone `#e8dcc0` / shade `#bfae8a` / outline `#6a5f48`; the ghost arm fill is `#161e2f`:
| Bone | Position | Size |
|---|---|---|
| Humerus head | circle at shoulder (198,194), r 4 | round ball in the shoulder |
| Humerus shaft | line x 206, y 198 -> 258 | 3 px wide, slightly wider at the ends |
| Elbow | y 260-264, small knob | |
| Radius + ulna | two parallel lines x 204 and x 208, y 266 -> 312 | 1-2 px each; radius = thumb side = x 204 (body side in this sprite), ulna = x 208; they stay 1 px apart |
| Wrist (carpals) | 2 rows of 2-px blocks, x 202-211, y 314-320 | 6-8 blobs, read as one bumpy block |
| Metacarpals | 5 thin 1-px lines fanning from y 320 to y 327 at x 202 (thumb) / 205 (index) / 207.5 (middle) / 210 (ring) / 212 (little) | knuckles = 2-px bright dots at y 327 |
| Phalanges | 1-px lines y 328-337, 3 segments with a gap dot between | fingers fan slightly; the thumb is the short one at x 201-202 |
The index MCP dot at (205,327) is the one that pulses brighter in the last scan frame.

Important rendering note (F2): `avatar_layers` paints arms and hands as an OPAQUE ghost silhouette in the FRONT layer (`out = below & ~win & gsil`), so bones drawn in the `organs` callback (between back and front) are hidden under the arm. Smallest fix: draw the arm/hand bones after `draw_avatar` (post pass), clipped to the arm/hand mask, with alpha following the scan line; the torso window (ribs/organs) stays in the callback as in breath2.
Source: skeleton figure (`skeleton-axial-appendicular-openstax.webp`, note text only) says the arms hang beside the ribcage, hand ending about at the top of the thigh; the sprite hand ends at y 338 (hem 336), consistent.

Mini-map not shown in beat 1.

## 2. Beat 2 (5-9 s): hand x-ray, then the knuckle, side cutaway

### 2a. Dive and handover
Camera on the avatar: dive to z 4.0 centred on (206,326): visible x 172-240, y 266-386. The sprite hand is 60 px wide here, blocky: dither-dissolve into the scene-local hand x-ray below at ~5.8 s.

### 2b. Scene-local hand x-ray (palm view, fingers down)
- View: the avatar's left hand in anatomical position, palm toward us, fingers down. Thumb on the viewer's RIGHT (lateral = outward), so index is the finger just left of the thumb. This is the OpenStax figure H "Left hand, anterior view" (thumb on the viewer's left, fingers up) rotated 180 degrees. I checked the label by hand logic: a left hand seen from the palm side with fingers up has the thumb on the viewer's left, so the label is CORRECT; the scout's warning does not apply. (Rotating 180 puts the thumb on the right. Right-hand thumbnail top-left of H is a different hand, ignore.)
- Canvas layout at ~1.1 px/mm (real size, hand ~66 px across the knuckles): wrist/radius+ulna ends y 100-150; carpals y 150-185; metacarpal heads (knuckle row, slightly arched): index (170,252), middle (148,246), ring (126,252), little (104,262); thumb out at x ~205, y 200-290 angled. Metacarpals y 185-250 (index MC2 ~ 70 px). Proximal phalanges y 255-300, middle 300-328, distal 328-348 (middle finger ~15 px longer). Widths: metacarpal shaft ~8 px, phalanx shaft ~7 px. Heads are small round 10-px knobs.
- Bone look: ivory `#e8dcc0`, 3-tone shade (light left edge `#f6ecd0`, dark right `#bfae8a`), 1-px dark outline; joints = darker 1-px gaps with a pale-blue-white cartilage cap sliver `#cfe6f0`.
- Soft tissue (x-ray ghost, dim): skin outline `#2a3347`; flexor tendons as thin pale grey-pink bands `#b89aa0` running down each finger on the palm side with a faint 1-px pulley mark at each knuckle; extensor tendons dimmer `#7a6a70` on the far (dorsal) side only as short stubs; tiny vessel + red dot dashes at the wrist; skip thenar muscle detail or draw it as a dim ghost pad. Keep to "bones + tendons" at this level (beat sheet).
- Neighbours to fill the frame: forearm bones entering from the top edge (radius on the thumb side = viewer's right, ulna on the left = pinky side), faint dark skin outline, grid dimmer than the hand.
- Index MCP highlight: ring + pulse at (170,252); label "knuckle joint (MCP)" leader to it; label "bone" leader to the index metacarpal shaft (170,215).
- Camera then slides/zooms to (170,252) and rotates (slice-wipe) into the cutaway: "we slice the finger lengthwise and look at the cut face".

### 2c. Side cutaway orientation (use for beats 2-8)
- Finger axis vertical. PROXIMAL = metacarpal = TOP, DISTAL = phalanx = BOTTOM.
- DORSAL (back of hand, extensor tendon) = screen LEFT. PALMAR / VOLAR (flexor tendons, volar plate, palm skin) = screen RIGHT.
- This matches the Kawchuk MRI frame (A left, finger vertical, proximal bone on top), so frames can be compared 1:1. The paper does not state which side is dorsal; it is fixed here by our own anatomy: the thick fatty/tendon side with the pulleys is the palm. Do not copy the MRI's soft-tissue brightness; follow the layer table below.
- Pull = the phalanx and everything below it slides DOWN the screen along the finger axis; the metacarpal stays fixed. No sideways sliding, no bending.

### 2d. Cutaway layout (canvas, ~4.5 px/mm; joint centre y 250 at rest; finger axis x 118)
| Part | Position (canvas) | Look |
|---|---|---|
| Metacarpal (top bone) | shaft x 98-138 at y 100-170 (~40 px, 9 mm), flares to the head; head = circle centre (118,212) r 34, rounded bottom reaching y 246 (convex, longer on the palmar side) | ivory cortex ring 3-4 px, inside cancellous bone: cream `#d9c9a0` with darker speckle (trabeculae) |
| Cartilage cap on head | 5-6 px band hugging the convex bottom from the dorsal edge to the palmar edge | pale blue-white `#cfe6f0` with a lighter line on the surface `#eaf6fb`, thicker at the centre |
| Proximal phalanx (bottom bone) | base: shallow cup, top at y ~254 centre, rim ~y 246 at both sides, width 58 px (x 89-147); shaft x 99-137 narrowing to 36 px by y 400 | same bone look; cup is a SHALLOW dish (not a ball-and-socket) |
| Cartilage cap on cup | 4-5 px band in the cup | same pale blue-white |
| Joint gap | rest: cartilage faces touch with a 1-px fluid film at y 252; before the pop (beat 4): film 4 px; after the pop (beat 5-6): 8-10 px | amber `#e8c070` clear, 20-30 % alpha |
| Capsule (dorsal) | thin tan band, 4 px, from just above the head cartilage to just below it on the phalanx base (attaches outside each cartilage edge, per OpenStax) | `#b89a68`; inner 1-px orange-red synovial lining `#c4703c`, outer grey fibrous line `#8a8278` |
| Extensor tendon + sagittal band | pale grey-pink band 10 px thick running along the dorsal capsule (x ~66-80), a dimmer slightly thicker hood over the joint | `#b8a0a4`, longitudinal fibre lines 1 px |
| Subcutaneous fat (dorsal) | x 54-66 | pale yellow `#c8b070`, round fat cells outlined |
| Skin (dorsal) | x 46-54 | tan `#a8806a`, 2-px dark outline `#5a3a30` |
| Volar plate | on the palmar side, attached firmly to the phalanx base lip, spans the joint like a pad 12 px thick, loosely attached to the metacarpal neck | thick tan-white fibrocartilage `#d8c8a8` with a tight fine texture |
| Flexor tendons | two round-cut bands on the palmar side of the volar plate: FDS (nearer the skin) and FDP (nearer the bone), 14 px each, x 168-198 | pale grey-pink `#c0a8ac`, longitudinal fibre lines |
| A1 pulley | tan arc/band hugging the tendons over the joint, 4 px thick, y 235-270 | `#b89a68` |
| Palmar fat pad | x 198-224 | pale yellow, fat cells |
| Palmar skin | x 224-240 | tan, thicker than dorsal, with 1-px ridge ticks on the outer edge |
| Vessels / nerves | only in capsule, fat and the tendon sheath: small round vessel cross-sections (dark red `#7a1c2a` vein, red `#e0404a` artery) 3-5 px in the palmar fat pad and beside the volar plate, a tiny nerve dot-strand beside them; red cells flow dark to bright red | never inside bone cartilage or the gap |
| Outside the hand (x < 46, x > 240) | blurred foreground particles, dim grid | |
Ghost hint beyond the slice: collateral ligaments (beat 3, see below).
Real MCP detail checks: no sesamoid bones in the index MCP in the typical hand (the thumb MCP has two; some people have a tiny one on the index, so do not draw any). Source: L (MSKey) shows only metacarpal head, phalanx base, plate, pulleys, tendons. (Statement about the index sesamoid is general anatomy, not checked in a source here.)

Beat 2 shot: pale small gap between the bone ends visible, extensor tendon over the top on the dorsal (left) side, labels "knuckle joint (MCP)" at the gap/capsule (118,250) and "bone" to the metacarpal shaft (118,150).
Mini-map: hand highlighted then knuckle marker (see section 8).
How to explain: a knuckle is where two bones meet; a thin gap and some soft pieces hold them together.

## 3. Beat 3 (9-13 s): the capsule and the fluid
- What it is: a closed soft sleeve (joint capsule) round the gap, filled with slippery fluid (synovial fluid); the sleeve is attached to each bone just outside its cartilage.
- Look: draw the capsule as above (tan sleeve, orange-red inner lining, grey outer line) now bright; the gap interior filled with pale amber fluid with tiny drifting 1-px pale dots `#9fb8c8` (40 % alpha, 6-10 dots, slow Brownian drift 2-4 px/s, no direction) in the gap and in the recesses above/below the cartilage edges (the pouches of the capsule are slightly bigger on the dorsal and palmar sides: draw small folds of lining there).
- Collateral ligaments: not in the cut plane (they run on the sides of the joint). Show them as a "cut-away" ghost layer BEHIND the plane at 50 % alpha: 4-5 parallel tan fibre strands (`#c8aa78`) from the side of the metacarpal head (dorsal-proximal, around (100,215)) running obliquely down and toward the palm to the side of the phalanx base (palmar-distal, around (125,262)). A second thinner "accessory" fan runs from the same area palmarward to the volar plate. Source: L (MSKey lateral view): collateral ligament from the dorsal head to the base of the proximal phalanx, accessory collateral toward the palmar plate. Ligaments are taut when the finger is bent and a bit looser when straight: they just stay still here, no claims.
- Neighbours: tendon sheaths, vessels in the fat with flowing red cells (3-5 cells, 1-2 px biconcave, dark red to bright red, moving up the page in the veins/down in the arteries; no real direction required).
- Motion at rest: dots drift; tiny 1-px wobble of the fluid highlight; red cells flow; nothing else.
- Label: "joint fluid (synovial)" leader to the gap (118,252).
- How to explain: a soft sleeve holds slippery fluid, like oil in a hinge.
- Mistakes: bone ends touching with no film drawn; capsule drawn as a big air balloon; ligaments drawn inside the gap.

## 4. Beat 4 (13-17.5 s): the pull (distraction)
- Motion: the phalanx (and all structures below the joint: bone, tendon, skin) slides DOWN along the axis. Film 1 -> 4 px over ~4 s, ease-in with a faint 1-px tremble at the end; the capsule's fibre lines straighten (waves become taut lines), the volar plate tilts slightly, flexor/extensor tendons straighten, skin lines stretch. Metacarpal fixed. Real tug in the paper: the finger is held in a finger trap and pulled (Kawchuk): same direction.
- Gap schematic: real joint space about 0.9 mm before the crack vs 1.9 mm after (Kawchuk, mean); the animation ratio rest:before-pop:after-pop = 1 : 4 : 9 px film (exaggerated, schematic). Meter JOINT GAP rises with the film.
- Dissolved gas: the same faint dots, now drifting TOWARD the centre of the gap (the lowest-pressure point between the cartilage faces), slowly gathering, 10-20 dots, 1 px, pale cyan-white. Label "gas, dissolved".
- Source: SciAm / Harvard per the beat-sheet fact table (gas dissolved in the fluid comes out when the joint is pulled). The route of the dots toward the centre is a schematic hint of tribonucleation (Kawchuk: cavity forms in the gap when the surfaces separate), not a measured path.
- How to explain: the fluid contains hidden gas, like the fizz in a soda.

## 5. Beat 5 (17.5-23.5 s) DEEPEST: the gap close-up and the pop
Dither-dissolve from the cutaway into a scene-local close-up of the gap (~20 px/mm; canvas covers ~13 mm: the whole width of the head, from dorsal capsule edge on the left to the volar plate on the right). Finger axis still vertical, dorsal left, palmar right, gap = a horizontal band at y ~250.

Layer stack (top = metacarpal side, bottom = phalanx side, mirrored; thicknesses exaggerated for legibility, i.e. cartilage drawn ~2-3 times thicker than the 0.9 mm joint-space measurement would imply; label nothing about thickness):
| y (canvas) | Layer | Look |
|---|---|---|
| 100-135 | subchondral bone / marrow of the head | cream `#d9c9a0` with dark trabecular lines, a few fat cells |
| ~135-138 | tide line (thin wavy darker line where cartilage meets bone) | `#8a7a5c`, 1-2 px wavy |
| 138-172 | deep zone cartilage | big oval chondrocytes (5-7 px, dark nuclei dot) standing in vertical columns 2-4 high, pale blue-white matrix `#b8d4e0` |
| 172-198 | middle zone | sparser round cells (4-5 px) scattered in the matrix `#c4dcea` |
| 198-214 | superficial zone | small flat cells (4x2 px) lying parallel to the surface, lighter matrix `#dff0f8` |
| 214-216 | the surface | smooth bright line `#eaf6fb` |
| ~216-284 | joint gap / fluid | amber `#e8c070` at 20-30 %, fluid film with dots; at the pop opens to ~36 px high at the centre (the pocket) |
| 284-286 and below | phalanx cartilage mirrored (superficial at top, deep at bottom), then bone | same, a bit thinner |
Source: cartilage three-zone description in the vault note (superficial small flat cells, middle round sparse cells, deep large oval cells in columns, wavy line at the bone, no vessels); micrograph file `cartilage-zones-histology-wikimedia.jpg` not opened here. OpenStax: hyaline cartilage, no blood vessels, nourished by synovial fluid.

Edge to edge: left edge = dorsal capsule wall cut: grey outer fibrous layer, thin orange-red lining, loose pink tissue under it with small vessels (a dark-red vein 6 px, a red artery 4 px, capillary loops 2 px with red cells 1-2 px biconcave flowing), fat cells, plus the extensor tendon fibres as vertical stripes at the far left. Right edge = volar plate (tan-white, fine texture) and a tendon sheath with FDS/FDP stripes; the pale synovial fold peeking into the gap at the palmar end. Beyond the bone ends, above/below the cartilage, marrow and the cortex line. Vessels exist ONLY in the left/right soft-tissue columns, never in cartilage, never in the gap. A few nerve strands (thin yellow-cream lines `#f0e0a8`) in the capsule are optional. Blurred foreground: 10-16 px dim gas specks/fluid drops drifting slowly.

Process (follow Kawchuk Fig 3 frames A->C, K3):
1. 17.7-19.5 s: the gap is a thin film; the two cartilage faces nearly touch at the centre; the film holds (tension: a 1-px shake, faint creak).
2. ~19.5 s (snap): within 2-3 frames the faces separate (gap film -> ~9-10 px of the cutaway scale; here ~36 px high) and a pocket forms in the CENTRE of the gap, between the two cartilage faces, never inside cartilage or bone. Flash white + 2-3 expanding rings (thin 1-px arcs, `#cfe8f0`) leaving the gap sideways through the capsule edges, fluid ripple (wavy 1-px lines) and fluid drops pushed outward to the capsule edges. Dissolved dots near the centre vanish into the pocket.
3. Pocket look vs the paper: K3 frame C shows the gap wider and a dark void in the middle of the gap, a thin lens-shaped region with the bones' round ends on either side; the void takes up the centre, about half to two thirds of the joint width, and is not a round balloon. Draw a lens/flat-oval, widest at the centre, pinched toward the edges, ~120-150 px wide x 30-36 px tall in the close-up. Colour: dark core `#1a2028` (as the MRI void) with a bright 1-2 px rim `#e8f4ff` and a soft pale grey `#cfd8e3` haze inside (beat sheet "soft white-grey blob with bright rim": the rim + haze satisfy that; the dark core is the MRI fidelity). Fluid stays at both edges of the gap (amber at left and right ends), not displaced from the capsule. Texture: 2-3 tiny satellite bubbles 2-3 px near the ends of the lens that merge into it.
4. 20.5-23.3 s: pocket holds; surfaces now clearly apart, cartilage cap curved around it; JOINT GAP meter jumps at ~19.5 s and stays high.
- Labels: "gas pocket (cavity)" leader to the lens (135,250); "cartilage" leader to the cartilage layer (60,170).
- How to explain: when the bones pull apart, a pocket of gas appears in the gap between them, at the same moment as the pop.
- Mistakes: gas inside cartilage or bone; pocket as a round balloon bigger than the gap; gap closing instantly after the pop; vessels in cartilage; cartilage drawn blue-saturated (keep pale); fluid vanishing.

## 6. Beat 6 (23.5-28 s): pull back, the sound is debated
- Camera: step back to the cutaway layout of 2d with the gap open at 9-10 px (about 2x the pre-crack film), pocket a small lens in the middle, finger still being pulled (the cavity is seen while the finger is held: in Kawchuk it typically vanished from view when the pull was released).
- Sound rings: 3-4 thin arcs from the pocket outward (`#cfe8f0`, 1 px, alpha 0.8 -> 0.1, ~40 px), passing through the capsule and skin at left and right, then fade.
- Two soft symbols, no new organs: "forms" = a small dotted circle appearing (a growing outline); "partly collapses" = the same circle with the dotted outline shrinking to a smaller circle. Keep them as plain icons beside the rings, no faces, no text claim. (Kawchuk: cavity forms at joint separation with the sound; Chandran Suja and Barakat 2018 model: partial collapse of a bubble; beat-sheet fact 8; sources still disagree.)
- Motion: the pocket wobbles a few px, the rings repeat once.
- How to explain: the pocket is real, but scientists still argue about exactly what makes the sound.

## 7. Beats 7-8 (28-38 s)
### Beat 7 (28-32.5 s) relax and dissolve
- The finger relaxes: the phalanx slides back UP along the axis, film 9 -> 1-2 px over ~3 s; the pocket shrinks as the gap closes and its pale haze breaks into 10-15 faint 1-px dots scattering into the fluid; they fade (the "gas dissolves back" moment). The fate of the gas is not shown by the sources (Kawchuk: cavity typically vanished from view when the pull was removed; whether it dissolved was not measured): schematic, hedged. Capsule waves return (loose), tendons curve slightly, skin relaxes. HUD "ABOUT 20 MIN LATER": add a few slow 1-px soft ticks on the HUD only. Meter falls.
- Label: "gas dissolves back" leader to the dots.
- How to explain: the gas goes back into the fluid, and that takes time before the joint can crack again.

### Beat 8 (32.5-38 s) twist
- Show the close-up layout of beat 5 (or its mid-zoom variant) at rest: smooth bright cartilage surface, columns of cells intact, tide line wavy, no cracks, thin fluid film, capsule vessels still flowing. Calm teal-warm light. A small cluster of 3-4 red cells passing in the capsule vessel.
- Mark "smooth and intact": a faint highlight sweep along the cartilage surface (a glint travelling left -> right), nothing else.
- How to explain: after all that, the surfaces are unchanged; studies did not find more arthritis in people who crack.

## 8. Mini-map (`mini_xy`, body scale 0.115)
- Icon `mini_icon("A", xray=1, organs=False)` (24x40). In the icon, the arms are drawn at fixed pixel columns x 21-22 (VR) and x 1-2 (VL), y 14-30, hand rectangle y 31-32. So the true `mini_xy(205,327)` = (19.6, 31.3) falls on the torso edge, NOT on the hand. Use the drawn hand pixel instead.
| Beat | Marker | Icon px |
|---|---|---|
| 2 start (hand highlighted) | fill the 2x2 VR hand rectangle bright + 1-px ring r 2 | (21.5, 31.5) |
| 2-8 (knuckle) | dot r 1 + pulsing ring r 2-3, still around the hand | (21.5, 31.5) |
The ring spans x 19-24, y 29-34, inside the 24x40 icon. Do not mark the VL hand (x 1-2).

## 9. Beat 9-10 reverse scan and the gag
- Reverse scan: arm/hand bones fade first (hands -> forearm -> humerus), then organs, ribs, hoodie (post-pass bones again, F2).
- Gag (~42.0 s): hoodie back on, same hook pose tuples as beat 1, pull 0.4 s, then NO pop flash, puzzled expression ("puzzled" exists), shrug = both shoulders up 2-3 px (`dya` is the chest swing; use elbow y -3 on both posed arms for 0.3 s). Hands down by 43.6 s; the last frame equals frame 0 (`arms=None` default sprite: no posed arm, thumb/finger hint pixels as in frame 0).
- Posed arms are painted in front of the head by the avatar; the hook hands at y ~226 do not reach the chin (y 157), so no face overlap.

## 10. Flags
- F1 (scale / avatar, smallest fix: none needed): the avatar hand is ~15x22 px, the MCP knuckle a 2-px dot. Do not try to zoom the sprite beyond z ~4; dissolve into the scene-local palm-view x-ray (section 2b) and then the cutaway. Hook pose readability uses a 1-2 px overlay on the posed hand blobs (fingers/grip), see section 1.
- F2 (scanner, smallest fix: draw order): arms and hands are painted opaque in the avatar FRONT layer, so bones put in the `organs` callback are invisible. Draw arm/hand bones in a post pass after `draw_avatar`, clipped to the arm/hand masks.
- F3 (mini-map): `mini_xy(205,327)` lands at (19.6,31.3), on the torso edge, not the drawn hand (x 21-22, y 31-32). Mark (21.5, 31.5).
- F4 (beat 2 "tendon on top"): orientation must be fixed: finger vertical, proximal up, dorsal LEFT (extensor tendon on the left of the bones), palmar RIGHT (volar plate, flexor tendons, pulleys on the right). "On top" would be wrong for a vertical finger; call it "on the back of the finger".
- F5 (beat 3 "ligaments on the sides"): collateral ligaments lie on the sides of the joint and are not in a mid-sagittal slice; show them as a cut-away ghost layer behind the plane (section 3). Not a mistake in the sheet, but needs this treatment.
- F6 (beats 5-7, gas fate): Kawchuk reports the void "typically disappeared from view when distraction was removed", and did not measure whether gas dissolved. Beat 6 (pocket sits there) is right only while the finger is still pulled; beat 7's "dissolves back" is a schematic, hedged as the beat-sheet already says. No change needed, just keep the gap open through beat 6.
- F7 (scale): real joint space doubled (0.9 -> 1.9 mm, mean). The schematic gap in beats 4-5 is exaggerated (1 : 4 : 9 px); keep the meter wording to the ratio only, no mm on screen.
- F8 (image-scout warning): the OpenStax "left hand, anterior view" thumb-on-the-viewer's-left is correct for a left hand seen from the palm with fingers up (and the "posterior" panel has the thumb on the viewer's right, also correct). Only the small "Right hand" thumbnail is a different hand. No mirroring needed; rotate 180 degrees for the fingers-down hanging hand (thumb ends on the viewer's right).
- F9 (loop/pose): frame 0 and the last frame are `arms=None` with no posed arm; hook and gag use posed arms, must return to `arms=None` (not "default-looking posed arms", which would shift the hint pixels and the cuffs) by 3.0 s and 43.6 s. Wait until the animator confirms the last frame diff.
- F10 (Kawchuk orientation): the paper does not say which side of the MRI is dorsal. The image-scout's "dorsum on the left" is consistent with our own anatomy-based layout but is not sourced; our drawing's orientation comes from the anatomy of the layers, not the MRI.
- No wrong route / order found: the pull is along the finger axis (distraction), the pocket forms in the fluid gap between cartilage faces, vessels only in capsule/soft tissue. The beat-sheet wording "cartilage smooth and unchanged" is a visual statement about the studies, no health claim added.

## 11. Sources
- Vault: `Anatomy/Hand and finger joints.md` (image-scout; all refs listed there).
- Kawchuk et al. 2015, PLOS ONE 10(4):e0119470, https://pmc.ncbi.nlm.nih.gov/articles/PMC4398549 (CC BY) via fetch summary; K3 image opened.
- OpenStax A&P 2e: 9.4 Synovial joints https://openstax.org/books/anatomy-and-physiology-2e/pages/9-4-synovial-joints (fetched); 8.2 hand figure H (opened).
- Musculoskeletal Key MCP lateral drawing https://musculoskeletalkey.com/35-the-metacarpophalangeal-joints/ (image L opened, reference only).
- No new vault notes created.
