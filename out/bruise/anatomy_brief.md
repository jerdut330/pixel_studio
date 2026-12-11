# 08 Bruise: anatomy brief (for the animator)

Conventions: front view, person's left = viewer's right (VR); person's right = viewer's left (VL). Avatar world coords (anchor BODY_C (135,240)); canvas 270x480, x4 to 1080x1920. Scene-local drawings use canvas coords. Safe zone: nothing important below canvas y 405, nor right of x 237 when y is 225-400. Caption/HUD/meter/cameo own the top: keep subject detail below canvas y ~110 in inside scenes. Palette hints are for a dark bg (#0e1219); every tissue brighter than the grid. Blood is dark red to bright red; no blue or violet anywhere in the body.

## Flags (read first)

### Real errors / things the avatar cannot do (need a fix)
1. **Beat 1 "both hands on shin" is impossible.** Arm reach is ~126 px (limit ~145 with the usual 15 % stretch); VR shoulder is (196,192), the bruise spot is (172,452): 260 px away. Even a lifted shin cannot meet the hands without a bent-over torso, and the sprite is one rigid piece. Smallest fix: drop "hands on shin". Hop with arms out and flapping (hands down by the sides, pose keys like `("R",214,262,224,300)` / `("L",56,262,46,300)`, flapping 3 px), which also keeps the red mark visible. A real bend-over pose would need a new torso sprite (large job); not recommended.
2. **The avatar has no bare shins and no shorts.** In `avatar.py` the legs are one pants-coloured mass (torso polygon to y 500, `legs = tor & YY >= hem-2`, hoodie hem y 336); shoes are y 494-509; there is no knee. Fix (scene-local, same method as 07's rolled-sleeve patch): paint skin over the leg mask for world y 404-492 (shorts hem at y 404), after `draw_avatar`. Spec in section 1. Same overlay in frame 0 and the last frame.
3. **Frame 0 shows no feet and no shins at the usual framing.** At z 1.0 the canvas ends at world y ~470 and the Shorts-safe line is world ~395, but the shins are y 430-490 and the shoes y 494-509. Fix: hook and end camera `HOOK_Z = 0.75`, `HOOK_C = (135, 276)`: head top (y 83) lands at canvas y 95 (under the caption), shins at canvas y 354-399, soles at 409. Risk: `avatar_layers` samples nearest-neighbour, so z 0.75 drops one of every four sprite rows/columns and breaks 1-px outlines (z < 1 was never used for the avatar in 04-07). Smallest fix: render the world sprite at z 1.0 into a 270x520 image, then downsample 4 to 3 with outline priority (keep the darkest pixel of each 4-px run), and paste it. Check on the contact sheet before building on it. The dive keeps 07's `DIVE_Z 5.5`, target (172, 452).
4. **Mini-map icon stops above the shin.** `mini_icon` is 24x40 and `mini_xy` maps world y 403 to its last row; the shin would be at y 43-50. `mini_xy(172,452)` = (15.8, 45.6): off the icon. Fix: scene-local copy of `_mini` with `MINI_H = 54` (same `mini_xy`, same body, add skin-coloured lower legs below world y 404 and 2-px shoes at y 51-52). Marker: dot r 1 at **(15.5, 45.5)** with pulsing ring r 2-3, spanning x 12.5-18.5, which is the VR leg (x 12-19). Do not mark the VL leg (x 5-11). Allow +14 canvas px (56 screen px) of height next to the meter/step chip; the animator may scale the icon if it clutters.
5. **Hop on one foot (beat 1):** the sprite legs are static. Smallest fix: whole-avatar bounce (existing `sway`/cy offset, -6 px up at the peak) plus a scene-local lifted left foot: cut the rendered VR leg below y 428 (leg polygon, x 138-196, includes the shoe), repaste 18 px higher and 6 px to the viewer's right for 0.8 s (1.4-2.2 s), with a 1-px darker crease `#c27a62` at the knee seam; fill the vacated pixels with the bg. Keep the VL foot planted, with a ground shadow (static, in frame 0 too) that shrinks while the avatar is airborne. The sidestep is a slide (+14 world px) with a 2-frame bob; no leg animation (acceptable).
6. **Cameo/avatar expressions missing.** Existing: `wince`, `strain`, `curious`, `puzzled`, `relieved`, `smile`, `surprised`, `glance`, `glance_worry`, `focused`, `tense`, `smug` (07). Add with `EXPRESSIONS.setdefault` as 07 did: `worried` = ("open","raised","press",0,0.1,False); `hopeful` = ("open","soft","smile",0,0,False); `ah_ha` = ("open","raised","grin",0,0,False); `shrug` = `puzzled` plus both elbows up 3 px for 0.3 s (pose keys); `stern` = `smug` or `focused` for the finger wag. **Side-eye at the table needs the pupils to look to the viewer's RIGHT** but `"side"` looks to the viewer's left: add `EYES["side_r"]` = each row of `"side"` reversed (`row[::-1]`) and `"glance_r" = ("side_r","flat","smile",0,0,False)`.
7. **Finger wag:** hands are blobs with no index finger. Draw a scene-local finger: 2x6 px skin rectangle (`#e6a483` with a 1-px `#c27a62` right edge) on top of the VR hand, pointing up and slightly toward the table. Pose: VR arm `("R", 214, 256, 210, 222)` (shoulder to hand ~ 100 px, reachable; hand at canvas y ~196, well under the caption band), then wag the hand x +-3 px at ~4 Hz, 4 cycles. Arms back to `arms=None` by 43.6 s; keep it out of frame 0.

### Simplifications that are OK (keep, with the drawing rule given)
- **Impact side:** the table stands beside the VR foot, so in a front view the corner touches the shin's outer-front edge, not its straight front. Real bumps are usually front-on. Fine: put the red mark on the outer-front half of the shin ((172,452), a bit lateral of the shin crest at x ~166).
- **Where the blood pools:** dermis vs fat is simplified. Source (vault note: text of PMC5771278): fresh bruise = red cells in the hypodermis along the fibrous septa (and dermis). On the shin the fat layer is thin and the tibia is just under it, so draw the puddle in the thin fat layer and the lower dermis, spreading flat along the septa and over the bone's covering (periosteum). **Never in the epidermis** (no vessels there; the skin stays a sealed lid).
- **"Red cells burst" (beat 3):** the source (Jeney 2013, fact 4) says red cells outside vessels lyse quickly. The only picture we have is a hypotonic swelling (Blausen), which is osmosis in water. Draw the cell rounding, puffing and popping from the membrane failing; **no water arrows, no "osmosis"**. Tissue fluid is not water.
- **"Clean-up cells squeeze out through the vessel wall"** (beat 4): correct for blood monocytes that become macrophages (OpenStax ref: phagocytes squeezing out of the vessel). Some macrophages already sit in the tissue. Fine; caption says "clean-up cells". Neutrophils arrive first (hours): skipped, fine.
- **Swallow whole cells + free dye:** macrophages do both (CDC smear shows whole red cells in vacuoles; Jeney: free haemoglobin via CD163). Fine.
- **"Snip" for the first step** (haem ring opened, iron released): matches haem oxygenase. OK.
- **"Snip again: yellow" (beat 6):** second step is biliverdin reductase adding hydrogens (a middle bridge changes), the chain does NOT get cut again. Misleading only if drawn as a second cut. Draw it as a **tweak**: the enzyme bites the middle bridge, the green strip relaxes into a slightly bent yellow strip, same length. Caption wording is the storywriter's call.
- **Bilirubin carried away:** travels in the plasma bound to albumin (OpenStax 18.3) to the liver (off screen). Draw pale-yellow dots in the plasma gaps BETWEEN red cells, not inside them; no lymph.
- **Red mark at 2.2 s:** a bump leaves a red mark at once but the bruise colour takes minutes to hours to show. Fine as a "mark"; the inset starts red-purple at ~10.5 s.
- **Green on skin:** real photos show only faint green-yellow (image-scout, Cleveland says "brown, green or yellow"). Honest rule: the surface inset's green is a muted **olive-green** (hue 75-90 degrees, saturation <= 0.55, value <= 0.7), never emerald. Vivid green (`#5fd05a`) is allowed only on the biliverdin molecule, as the textbook colour-coded pigment (ref HO1.jpg). Colours of the refs `heme-breakdown-pathway` (bilirubin red, biliverdin dark green) and the OpenStax life-cycle figure (blue biliverdin) are wrong for us; use HO1.jpg: haem red, biliverdin green, bilirubin yellow.
- **Colour clock beat (8):** consistent with Maguire 2005 (fact 11). Nothing anatomical on screen.

## 0. Avatar geometry used (world coords, variant A, `avatar.py`)
| Item | Value |
|---|---|
| Torso/leg outline (VR half) | outer `(197,244) (194,284) (197,318) (201,340) (197,390) (191,450) (187,500)`; inner (crotch) `(135,356) (139,372) (141,430) (143,500)`; VL mirrors with x -> 270-x |
| VR leg at shin height | x 142-190 at y 440 (48 px wide, chibi: about 1.4x real width); centre x ~166; gap between legs x 127-143 at y 500 |
| Hoodie hem / pocket | hem y 336; kangaroo pocket y 292-330 |
| Shoes | VR x 140-190, y 494-509 (VL x 80-130). Soles at y 506-509 |
| Floor line | world y 509; at z 0.75 / c (135,276): canvas y 409 |
| Key points | head top ~y 83, chin 156, neck 157-180, shoulder VR (196,192) VL (74,192), hand VR (206,330) |
| Camera for hook/end | `HOOK_Z 0.75`, `HOOK_C (135,276)`: canvas = (135 + (x-135)*0.75, 240 + (y-276)*0.75) |
| Dive target | bruise centre **(172,452)**; mini-map marker (15.5, 45.5) on the taller icon |
| Leg proportions (my estimate) | crotch 356, knee centre ~420, ankle ~488, floor 509. Shin y 430-490 (60 px) |

## 1. Beat 1 (0-5 s) `hook`: frame 0, the bump, the scan
### 1a. Frame 0 = last frame (pixel-identical)
Neutral clothed avatar (`arms=None`, expression `neutral`, no blink, `breath 0`), H1 caption, static table and ground shadow, no bruise, no HUD. Scene-local overlay on the VR and VL legs (build once, deterministic; clip to the avatar leg mask `AV._pmask(AV.torso_poly(0))`, keep the outer 1-px outline pixels as they are):
| Part | World y | Look |
|---|---|---|
| Shorts (the sprite's pants, unchanged) | 336-404 | pants ramp `#0d1018 / #1f2636 / #2c364c / #3d4a66`; add a 2-px hem band at y 402-404 in `#1f2636` with a 1-px lighter top edge `#3d4a66`; centre seam stays |
| Bare thigh/knee | 405-428 | skin ramp below; knee: patella 2x3 px highlight `#ffe0c0` at (166,415) and a 1-px darker line `#c27a62` under it |
| Shin | 429-490 | skin; **shin crest** highlight strip 2 px wide `#f6c49f` at x 163-166 (anterior border), mid `#e6a483` across, shade `#c27a62` on the outer 5 px (x 184-189), outline `#4a2630`; add 2 tiny hair-like `#c27a62` dots optional |
| Ankle | 491-493 | skin, 2 px narrower than the leg, then the shoe (sprite) |
Skin ramp (variant A): outline `#4a2630`, dark `#c27a62`, base `#e6a483`, light `#f6c49f`, highlight `#ffe0c0`. Same overlay mirrored for the VL leg (light on the viewer's left like the sprite's `_run_nx` shading).
How to explain: a normal person in shorts, bare shins, next to a low table.
Mistakes: shorts or skin overlay missing from the last frame; overlay painted outside the leg mask (into the leg gap); a visible seam at the shoe.

### 1b. Prop and ground
Low pixel table at the viewer's right, **drawn before the avatar**: tabletop front face world y 448-456, top face a 3-px lit strip above it (y 445-448), x 204-266 (canvas x 187-233, inside the right safe edge 237), thick square legs 6 px wide at x 206-212 and 258-264 down to y 509, one under-shelf line at y 486. Wood palette (warm): top `#c8905a`, front `#a86c3e`, shade `#7a4a2a`, edge `#4a2a18`. Static pixels in frame 0. Ground shadow: flat ellipse `#0a0d13` alpha 0.5 under both shoes, x 76-196, y 506-512, static.
Neighbours: table touches nothing in frame 0; gap to the VR shoe 14 px (shoe edge x 190, table edge x 204).
Mistakes: table in front of the leg (hides the shin); table taller than the shin (top above y 440); mug or extras (beat sheet says none).

### 1c. The bump (0.4-2.8 s), feasibility
| Step | Do | Verdict |
|---|---|---|
| 0.4 sidestep right | slide whole avatar +14 world px (canvas +10.5) with a 2-frame bob; VR shin outer edge (x 190+14 = 204) now touches the table's left edge | OK (slide, no leg animation) |
| 1.0 hit | impact star at world (204,452); table jolts +3 px to the viewer's right for 4 frames; avatar expression `wince` | OK |
| 1.4 hop | bounce -6 px, lifted left foot per flag 5, arms flapping (flag 1), `surprised` then `wince` | OK with flags 1 and 5, NOT with hands on shin |
| 2.2 foot down | back to the sprite, small red mark on the shin: ellipse 10 x 14 px at (172,452), `#c9404a` centre, `#e08070` rim, alpha 0.9; expression `worried` | OK |
Loop: all of this is gone by 2.95 s; the scanner starts from the clean avatar.

### 1d. Scanner reveal: front-to-back layer order (peeling top to bottom)
Scan line y 166 to ~470 world (the VR shin is the last row).
1. Hoodie, shorts, shoes; bare skin of face, neck, hands, thighs-below-hem, knees, shins.
2. Skin: ghost body outline (`#161e2f` fill, `#6e82a7` line), shin skin 1-2 px thicker over the tibia.
3. Ribs, sternum (reuse `GR.ribs_layer`, dim overlay as in breath v2 flag S4).
4. Heart (x 127-167, y 193-232, apex lowest right, label point (148,215); throb 1.08 about (147,215)) and lungs (VL lung x 81-130, VR lung x 141-189, apex y 173), liver/stomach dim; reuse `GR` and the breath v2 constants. Heart throb with the scan's last third.
5. Pelvis, thigh and leg muscle (dim), leg vessels.
6. Leg bones, bright: femur, kneecap, tibia, fibula (below).
7. Spine (ghost, backmost; ends at y ~356).
Leg bones and vessels (VR leg; mirror for VL with x -> 270-x), ivory `#e8dcc0`, light `#f6ecd0`, shade `#bfae8a`, outline `#6a5f48`, drawn as a post pass clipped to the leg mask:
| Structure | World position | Look |
|---|---|---|
| Pelvis (hip bone) | iliac crest y 292-300, x 85-185 (outer), narrowing to the pubic joint at (135,352); hip socket (172,346) | butterfly, dim |
| Femur | head circle r 7 at (172,346); shaft from (176,360) to the knee (167,420), 8 px wide widening to 14 at the knee (x 160-174, y 412-424) | slants slightly inward to the knee |
| Kneecap (patella) | (167,413), r 5 | lighter, sits in front of the femur end |
| Tibia | plateau y 424-428, x 158-176; shaft down to the ankle, 8-9 px wide, widening to 14 at the ankle; **centre x ~164, anterior border (front edge) x ~166, just under the skin**; medial ankle knob (160,488) | the big shin bone, closest to the skin |
| Fibula | thin 4 px bone on the OUTER side, x ~181, from head (180,426) to outer ankle knob (181,490) (about 3 px lower than the tibia's) | mostly hidden by muscle |
| Interosseous membrane | faint hatch between tibia and fibula, x 169-177 | optional |
| Tibialis anterior (muscle) | strip x 169-180, y 432-480, outer side of the tibia | `#8a3a3a / #6a2a2e / #a84a46`, tendon pale `#d9c7a8` crossing to the foot |
| Calf (gastrocnemius/soleus) | only side bulges in a front view: x 143-157 and x 178-190, y 425-462 | darker `#6a2a2e`, behind the shin |
| Vessels | anterior tibial artery 1 px `#a8283a` along x 172, y 430-485; femoral artery inner thigh (155,350) to (160,415); veins `#7a1c2a` | no blue, thin |
Sources: image `tibia-fibula-anterior-posterior-openstax.webp` (tibia medial, fibula lateral and thinner; lateral ankle knob lower than the medial; anterior border is the front edge; the image is a RIGHT leg, mirrored here), `leg-cross-section-gray440-wikimedia.png` (tibia one corner thin under the skin; tibialis anterior beside it; fibula small outer-back; calf fills the back half; a RIGHT leg), vault note text. Hip/femur positions are standard anatomy scaled to the avatar's chibi torso (my estimate).
How to explain: your shin bone is right under the skin, with almost no padding.
Mistakes: tibia and fibula swapped (the thicker bone is the inner one); fibula as thick as the tibia; calf muscles drawn in front of the shin; blue veins; skeleton drawn where the shorts/hoodie still show.
Last scan frame: tibia bright and the red mark's spot outlined, flash at 4.4 s, dive to (172,452).

## 2. Beat 2 (5-12.5 s) `leak`: shin cutaway, capillary, pool
Scene-local vertical cut through the shin skin at the bruise spot. Surface on top, bone at the bottom. Overview layout (canvas px, schematic and exaggerated; real thin-skin epidermis is ~0.1 mm, dermis ~1-1.5 mm, fat on the shin only a few mm; no thickness labels):
| Band | y | Look |
|---|---|---|
| Epidermis | 140-164 (24 px) | reuse 07's strata in a thinner form (flat scales on top, 2-3 rows of pink cells, basal row on a wavy edge), `#f2b3a2 / #e39a8f / #c97d78`, nuclei `#8f6a9a` (a nucleus colour in a cell, fine) |
| Dermis | 164-262 | `#d9826f / #c4685e / #a94f50`, wavy collagen lines `#f0c4b0`, capillary loops under the epidermis (y 166-178), deeper vessel plexus y ~230-262, a hair follicle and a sweat coil as 07 |
| Subcutaneous fat (thin) | 262-338 | fat cells = round-polygon rings 14-22 px wide, `#c8b070` fill, `#a88a48` edge, `#e8d898` highlight; fibrous septa between them as 1-2 px pale lines `#e6c9a0`; small vessels run along the septa |
| Periosteum + tibia | 338-345 line; tibia cortex 345-480 | bone ivory `#e8dcc0 / #bfae8a / #6a5f48`, marrow edge specks `#d9c7a8`; only a thin edge shown |
Neighbours (fill every pixel): skin layers over fat over bone; on the left and right edges the same layers continue; a few other capillaries with moving red cells.
Hit sequence:
- **6.6 s:** the shock ripple squashes the layers a few px (all tissue, top to bottom), then one capillary at the dermis/fat boundary (y ~262, x ~150) shows a gap. Capillary: tube 6-8 px wide, wall = 1-px endothelial rim `#e8a090` with a darker line `#a8283a`, a small oval nucleus bump `#8a4a50`; red cells inside in single file. A **leak**: the wall keeps its shape except one 4-6 px notch (white flash line 2 frames, then a dark gap).
- **7.8 s:** red cells squeeze out of the gap through it one by one (they deform to a bean/pill shape in the gap, round again outside), then a stream.
- **9.0 s:** push in on the crack (z ~2.5); the epidermis above is a lid: draw a thin bright rim line along its underside, and no cells cross it.
- **10.5 s:** the puddle: a mass of red cells and darker fluid fills the gaps between fat cells along the septa and as a flat sheet over the bone covering, ~60 px wide and 30 px tall at this scale, bulging the lower dermis up by 6 px. Colour `#7a1c2a` core, `#a8283a`, edge `#c9404a`; the puddle darkens toward the end. Individual red cells show at the edges.
Red blood cell (7 um discs): 5 px discs in the capillary at this scale (about 1/4 the width of a 20-px fat cell: exaggerated on purpose), biconcave: disc `#e0404a`, dimple `#a8283a`, rim highlight `#ff8a7a`; some drawn edge-on as 5x2 rods. Dark `#7a1c2a` to bright `#ff6a5a`.
Labels (max 2): "blood vessel (capillary)", "red cells (erythrocytes)".
Motion: capillary red cells move at ~20 px/s, speeding up through the gap; the puddle's edge creeps ~4 px/s; the shock ripple 0.3 s.
How to explain: a bump cracks a tiny vessel under the skin; blood leaks out but the skin above is unbroken, so it has nowhere to go.
Mistakes: blood in the epidermis; the whole vessel snapped in two; veins blue; blood coming out through the skin; the leak drawn above the dermis; puddle shaped like a clean ellipse (make it ragged).

## 3. Beat 3 (12.5-17 s) `burst` (the struggle)
Zoom to ~z 6 on the puddle edge: red cells ~12 px, with the vessel wall visible at one side and a pale fat-cell edge at the other.
- **Burst cell:** one red cell swells (disc to ball, dimple fills in, colour thins to pink-orange `#e8806a`, 14 px) then pops: the membrane gives out at one point and a cloud of **bright-red dye specks** (1-2 px `#ff4a3a`, 20-30 of them, haemoglobin) spreads out ~25 px. The cloud then darkens to red-brown `#8a3a2a` / `#6a3024` (the dye changes in the tissue) at 14.3 s. More cells pop on 2 s, 3 s. No water arrows (see flag).
- Haemoglobin dye: bright-red speck clusters, 3-6 specks clumped; each a 2-px dot with a 1-px darker rim.
- Neighbours: puddle of intact red cells, fat cells, septa lines, the cracked capillary at the top left; the inset gets darker.
- **16.3 s:** a few pale cells show at the vessel wall (preview of beat 4).
Motion: swell 0.5 s, pop 3 frames, cloud expands then drifts ~4 px/s.
Label: "burst red cell", "red dye (haemoglobin)".
How to explain: outside a vessel, red cells don't last; they burst and spill their red dye.
Mistakes: cloud as smoke or fire; cell with a face; blue/violet; popping all cells at once; haemoglobin drawn as one big red dot.

## 4. Beat 4 (17-21 s) `crew`: the clean-up cells
- **Clean-up cell (macrophage):** irregular blob 28-36 px at this scale (about 2.5-3x a red cell's width; real 15-20 um vs 7 um), ruffled edge with 5-8 short pseudopods and 1-2 long finger-like ones reaching toward the target. Colours: warm cream, never lilac: `#f3e2c0` body, `#fff2d6` highlight on the upper left, `#d9bd8c` shade, edge `#a98458`. Nucleus: bean shape, off-centre, `#b59470` with `#8a6a48` shadow side, 1-2 tiny `#6a4a30` dots; vesicles = 3-5 small round bubbles with a `#f9ecd0` rim and `#c9a878` edge. No eyes.
- Entrance (17.0-18.4 s): 2-3 pale rounder cells (smaller, 18-22 px, `#f3e2c0` with a lobed nucleus) squeeze through the wall near the crack (the cell stretches to a dumbbell in the gap, then re-rounds on the tissue side). They then grow ruffles as they crawl (about 10 px/s).
- 19.2 s: swallow: a pseudopod wraps a red cell into a round vacuole (CDC smear shows whole cells in clear round vacuoles, drawn without the lilac stain), and others sip the dye cloud (small pits on the edge pull in specks).
- 20.2 s: each cell now holds dark-red stuffed vesicles `#a8283a / #7a1c2a`; as the days go on some granules appear golden-brown `#b8862a` (iron stores; PMC5771278: brown-gold granules at ~5 days, vault note).
- Neighbours: puddle shrinking; fat cells, septa, the capillary; the inset purple-brown.
Source images: `inflammatory-response-injury-openstax.webp` (cells leaving a vessel to the tissue; the lobed small cells with a purple stain: ignore colour), `rbc-lifecycle-heme-breakdown-openstax.webp` (cream-yellow spiky macrophage with a vacuole holding a red cell; **colour taken from here**), `macrophage-with-rbcs-cdc-phil-10613.jpg` (several round vacuoles each with a red cell), `siderophage` (coarse brown granules).
Label: "clean-up cell (macrophage)".
Motion: slow crawl, pseudopods reach and pull, vesicles drift, a faint breathing of the outline +-1 px.
How to explain: special cells crawl in and eat the mess.
Mistakes: lilac/blue cells; faces; macrophage smaller than a red cell; cells that move fast; swallowing the capillary; arriving before the burst.

## 5. Beat 5 (21-25 s) `snip` (deepest, edge to edge)
Inside one macrophage: its cytoplasm fills the frame (cream `#f3e2c0 / #e9d3a8 / #d9bd8c`, grainy texture of tiny dots `#c9a878`), the off-centre bean nucleus in a corner (about 80x60 px, `#b59470`, with pores as small dark dots), the cell membrane edge visible at one border, ~8 vesicles 40-90 px wide with a 2-px rim `#c9a878`, two or three holding whole swallowed red cells (red disc 60 px, dark red). Fill the rest with small structures: tiny round mitochondria 12x6 px `#d9a070`, tiny cream dots, golden-brown iron stores (see below). No bare grid (07's deepest-scene rule).
- **Haemoglobin cluster** (21.8 s): inside a vesicle, 4 globin balls (curled tubes, 36 px each, red `#e0404a / #a8283a / #ff6a5a`) with a flat haem disc on each (a pale-orange coin `#f2b070` with a red centre `#c9404a`; ref `hemoglobin-structure-heme-formula-openstax.webp`). The balls come apart and float apart, leaving the **haem ring** free.
- **Haem ring:** a flat square-ish ring of 4 small rings (a 2x2 block of pyrrole circles, each 10 px, red `#e0404a` with a `#7a1c2a` edge) around a **dark iron dot** (`#4a3a3a` with a `#8a8aa0` shine, 6 px) in the middle, and two short tails (acid groups) at the bottom (HO1.jpg and the OpenStax formula). About 44x44 px at this scale.
- **Enzyme:** a small round "pac-bite" shape, `#d9a640` with `#a87a20` edge, no face; a quarter-bite notch faces the ring. 22.8 s: it snips the ring at one corner; the iron dot drops out and rolls into a **store ball** (a round ball 18 px, golden-brown `#d9a640 / #b8862a / #6a4a18`, little dots on the surface; ferritin, per OpenStax/Jeney).
- 23.4 s: the opened ring straightens to an open ring/chain, **bright green** `#5fd05a / #a8f08a / #2f8a3a / #1d5a2a` (yellow-green, not teal), same colouring for the green bits that multiply as more rings are cut.
- 24.3 s: the inset greens from the rim inward (muted olive-green, see flags).
Labels (max 2): "red dye (haem)", "green dye (biliverdin)". HUD ▶▶ DAYS LATER.
Motion: globin balls tumble slowly; rings drift 8 px/s; enzyme bites in 0.2 s; green bits sparkle.
How to explain: inside the cell, the red dye is cut open and loses its iron; the opened dye is green.
Mistakes: a face on the enzyme; the iron staying in the ring; a green ring still with an iron dot; blue-green teal; the whole cell turning green; molecules shown with chemical letters (not needed).

## 6. Beat 6 (25-29 s) `yellow`
- Same inner-cell view, panned to a vesicle edge near the cell membrane. A second small enzyme (a different colour `#e8b04a` bite) touches the middle of each green strip: the strip relaxes into a slightly bent **yellow** strip (`#ffd84a / #f2b01e / #a87a10`), same length (a tweak, not a cut).
- 26.2 s: yellow bits slip out of the cell's edge (small bubbles budding out of the membrane) into the tissue gap, then across the capillary wall.
- 27.4 s: dots ride in the **plasma** of a capillary (pale-yellow 2-3 px dots between the red cells, flowing toward the viewer's top edge / off screen), red cells in single file around them. Capillary: tube 14 px wide here, wall `#e8a090`, red cells 6 px discs `#e0404a`.
- 28.2 s: inset yellow then pale. Meter low.
Labels: "yellow dye (bilirubin)", "carried away". How to explain: the green is changed once more to yellow and the blood carries it off (to the liver, off screen).
Mistakes: yellow dots inside red cells; flow against the red cells; lymph vessels; whole capillary turning yellow.

## 7. Surface inset ("what you see"), all inside scenes
Skin patch of the avatar's VR shin, canvas ~80x80 px (320 px), left, above y 1600 (canvas 400). Skin base `#e6a483` (shin crest highlight `#f6c49f`, shade `#c27a62`); bruise blob irregular, ~3:4 oval, 40 px wide, soft dither edge (Bayer), colour changes from the rim:
| Time | Centre / rim colour | Note |
|---|---|---|
| 5-10.5 s | skin, a faint `#c9404a` flush | just bumped |
| 10.5 s | `#8c2a40` / `#a83a52` red-purple (not blue; B/R <= 0.5) | fresh |
| 15.5 s | `#6e2a2e` dark red-brown, brown edge `#8a5a30` | darkest |
| 20.2 s | `#6a3a40` purple-brown (muted, B/R <= 0.6), rim `#8a8a3c` greenish | |
| 24.3 s | `#7f9e3e` olive-green, rim `#a4b84e` (muted) | green |
| 28.2 s | `#d9b850` yellow, rim `#e8cc6a`, centre fading first | yellow |
| 29+ | `#e6bc8f` pale, near skin | |
The centre clears first and a ring remains for a while (ref `bruise-ring-resolution-wikimedia.jpg`: dark purple blob, then red-brown ring, then orange-yellow ring, then pale). Reds are `#c9404a`-family, no pure blue; the bruise-photo refs that are blue-violet (SIU, the 9-day grid) are not used.
Mistakes: green stronger than olive; whole patch changing colour at once; blue/violet; the bruise perfectly round.

## 8. Beat 7 (29-33 s) `twist`: outside shin
Scene-local VR shin (canvas 120 px tall, skin as above, front view, tibia crest line as a light strip down its centre-left, no knee, ankle at the bottom), bruise yellow-green (`#a4b84e` rim, `#d9b850` centre). A pixel paint can (grey `#8a92a0 / #5a6270 / #c0c8d4`) slides in and is crossed out by a clean 2-px slash. Three chips: red ring `#e0404a`, green strip `#5fd05a`, yellow strip `#ffd84a` (same molecule colours as beats 5-6).
How to explain: the colours were never paint; it is your own red, changed. Mistakes: paint can drawn as a medicine/advice; shin proportions different from the cutaway side.

## 9. Beat 8 (33-37.5 s) `clock`
Two shin patches side by side (same olive-green `#7f9e3e`, same shape ~30 px), tags "newer"/"older" swap; a pixel clock (round, `#c0c8d4` rim, `#161e2f` face) with a "?" between. The hand ticks wildly. Not anatomy. How to explain: you cannot read a bruise's age from its colour (systematic review).

## 10. Beat 9-10 (37.5-45 s) `end` / `settle`
- Zoom back to `HOOK_Z 0.75`, `HOOK_C (135,276)`. Reverse scan in the reverse of the layer order: bones, leg vessels/muscle, organs, ribs, then clothes; the scan line ends at y 166 / above the head; shin skin overlay stays on (it is part of frame 0).
- 39.8 relieved then smile; shin clean (no mark).
- 40.6 side-eye to the table with `glance_r` (pupils to the viewer's right); 41.6 finger wag (flag 7); 43.6 hands down, neutral, head level, `arms=None`. Pop to H1 at 43.7 s.
- Frame 0 = last frame: avatar sprite `arms=None`, neutral, no blink, table, ground shadow, shorts/bare-shin overlay, no mark, no inset/meter/HUD, no impact star, red cheeks at 0 alpha (not just low).

## 11. Mini-map and cameo targets
- **Mini-map:** top-left; the taller icon from flag 4; VR leg shin dot at (15.5,45.5). Highlight the VR leg rectangle x 12-19, y 40-51 first, then the dot; the dot stays through the inside scenes, off at 29 s as the meter.
- **Cameo arc:** wince, worried, strain, hopeful, curious, ah_ha, shrug, relieved/smile (flag 6 for new expressions).

## 12. Palette cheat sheet (dark bg)
| Thing | Light / mid / dark / edge |
|---|---|
| Skin (variant A) | `#f6c49f` / `#e6a483` / `#c27a62` / `#4a2630`, highlight `#ffe0c0` |
| Shorts | `#3d4a66` / `#2c364c` / `#1f2636` / `#0d1018` |
| Epidermis / dermis | `#f2b3a2` `#e39a8f` `#c97d78`; `#d9826f` `#c4685e` `#a94f50`; collagen `#f0c4b0` |
| Fat, septa | `#e8d898` / `#c8b070` / `#a88a48`; septa `#e6c9a0` |
| Bone | `#f6ecd0` / `#e8dcc0` / `#bfae8a` / `#6a5f48` |
| Muscle | `#a84a46` / `#8a3a3a` / `#6a2a2e`; tendon `#d9c7a8` |
| Blood | `#ff8a7a` highlight / `#ff6a5a` / `#e0404a` / `#a8283a` / `#7a1c2a`; free dye `#ff4a3a`; aged dye `#8a3a2a` `#6a3024` |
| Capillary wall | rim `#e8a090`, line `#a8283a`, nucleus `#8a4a50` |
| Macrophage | `#fff2d6` / `#f3e2c0` / `#d9bd8c` / `#a98458`; nucleus `#b59470` `#8a6a48`; vesicle rim `#f9ecd0`, edge `#c9a878` |
| Iron store, enzyme | `#d9a640` `#b8862a` `#6a4a18`; enzyme `#d9a640` / `#a87a20` |
| Haem, iron dot | ring `#e0404a` edge `#7a1c2a`; iron `#4a3a3a`, shine `#8a8aa0` |
| Biliverdin (green) | `#a8f08a` / `#5fd05a` / `#2f8a3a` / `#1d5a2a` |
| Bilirubin (yellow) | `#ffd84a` / `#f2b01e` / `#a87a10` |
| Bruise on skin | `#8c2a40` `#6e2a2e` `#6a3a40` `#7f9e3e` `#d9b850` `#e6bc8f` |
| Table | `#c8905a` / `#a86c3e` / `#7a4a2a` / `#4a2a18` |

## 13. Sources
- Vault: `Anatomy/Blood, bruises and clean-up cells.md` (image-scout; opened images: tibia-fibula-anterior-posterior-openstax, leg-cross-section-gray440, capillary-types-continuous-openstax, inflammatory-response-injury-openstax, rbc-lifecycle-heme-breakdown-openstax, heme-biliverdin-bilirubin-colours-wikimedia (HO1.jpg), bruise-ring-resolution-wikimedia, macrophage-with-rbcs-cdc-phil-10613); `Anatomy/Skin and sunburn.md` (skin layers, epidermis strata, dermis); `out/sunburn/anatomy_brief.md` (format, skin colours, 07 layout); `out/breath_v2/anatomy_brief.md` (heart/lung/rib positions and ribs-after-heart rule).
- Text only (not opened as images): PMC5771278 Histological Characteristics of Bruises with Different Age, Maced J Med Sci 2017 (as quoted in the vault note: red cells in hypodermis septa; brown-gold hemosiderin macrophages at 5 days).
- Beat sheet fact table: Cleveland Clinic bruises; Jeney 2013 PMC3671564; OpenStax A&P 2e 18.3 Erythrocytes; Maguire 2005 PMC1720275.
- Avatar code: `D:\Projects\pixel-studio\avatar.py` (`_TO`, `_TI`, `torso_poly`, shoes, `mini_xy`, `EXPRESSIONS`, `EYES`), `scenes_sunburn.py` (hook camera, `body_view`, `hook_arms`).
- Not verified from a source: leg bone positions inside the chibi legs, the hip joint, cell sizes in px (my scaling), pooled depth on a shin (text source only).
- No new vault notes created.
