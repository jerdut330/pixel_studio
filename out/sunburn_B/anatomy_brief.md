# 07 Sunburn, B version: anatomy brief (delta only)

**Everything else = A's anatomy brief `out/sunburn/anatomy_brief.md`, unchanged**: all skin layers, UV depth, DNA dimer, sunburn cells, alarm and capillaries, peel, mini-map marker (21.5, 26.5), palette. Conventions as A: front view, person's left = viewer's right (VR), world coords anchor BODY_C (135,240), canvas 270x480. Hook camera is z 1.0 at c (135,230), so canvas y = world y + 10 and the canvas ends at world y 470.

Sources: `avatar.py` (tee path, lines ~292-315, 392-406, 629-641), `scenes_sunburn.py` (hook camera, `skin_red`, `sun_glow`, `hook_arms`), A's brief, vault `Videos/07 Sunburn.md` and `Anatomy/Skin and sunburn.md` (as A). No new outside sources: nothing here needs a health claim.

## 1. Beach outfit: what is bare, what reddens
`top="tee"` in `avatar.py` already gives: short sleeve ending at world y 228 (+dya) on both arms (dark hem row `tc[0]` at y 228, `tc[1]` row above), bare arm below it, bare hands, crew collar around the bare neck, tee hem y 331. Only the legs need a runtime change (pants are full length).

| Region | World coords | Bare? | Reddens? |
|---|---|---|---|
| Face, ears, neck | head x 112-158, y 97-157; neck x 128-142, y 148-181 | yes | yes (cheeks, nose, forehead under the fringe, ears, neck above the collar y ~165). Hair covers scalp: no red under it |
| Shoulders, upper arm to y 228 | shoulder (196,192) / (74,192) | **no, tee sleeve** | **no**. Use the tee, not a tank (a tank needs a new sprite and a shoulder/strap tan line) |
| Upper arm below the hem to the elbow | y 229-262 | yes | yes |
| Forearms (zoom target = VR, x 199-213) | y 262-312 | yes | yes (both forearms; the VL one is on the sun side) |
| Hands | y 316-338 | yes | yes (backs of hands; no need to treat palms) |
| Thighs | y 329 to shorts hem | **no, shorts** | no |
| Lower legs (shins, calves) | below hem to the shoe top y 494 | yes | yes |
| Feet | y 494-509 | shoes | no |

**Sharp edge (the tan line):** red stops exactly at the tee hem (y 228, both arms), the collar line (neck), and the shorts hem. Above or under cloth = normal skin colour (nothing visible, since cloth covers it). Because `skin_red` only tints pixels that match the skin ramp, the tee, collar and shorts stay un-tinted automatically, so the edge is crisp. Keep it crisp: no feathering at the hem. Optional: 1 px of un-reddened skin right under the hem (hem shadow).

**Shorts (runtime variant in the B scene file):** pants ramp stays for y 329 to hem; below the hem repaint the same `legs` mask with the **skin ramp `sk`** (same shading call as the forearm, `0.6 - 0.45*_run_nx`), so it is the same palette `skin_red` already matches. Hem at **world y 380** (crotch is y 356; knee would be ~y 430, so above-knee board shorts). Add a 1-px darker hem row at y 379 and a lighter row at 378; keep the centre seam as is. Shorts colour: a mid-tone that reads on the dark bg and is **not red/pink/orange/skin** (it would read as sunburn): e.g. sky blue ramp `#1d3f66 / #2d5f95 / #3f82c4 / #6aa8e0`. No pocket detail needed. In the hook shot only y 380-470 of shin is on canvas and the Shorts safe line is canvas y 405 (world 395), so the shins are mostly decoration: do not put anything important there.

**Add `SK[0]` (and the posed-arm edge colour `sk[0]`) to `SKIN_COLS`** in B's `skin_red`: the posed-arm outline is painted `sk[0]`, otherwise a pale rim shows around a red forearm.

## 2. What changes vs A's anatomist fixes
| A fix | In B |
|---|---|
| Flag 1: VL hand cannot reach the hanging VR forearm (162 px, limit ~145) | **Still true**, bare forearm does not shorten the reach. Simplest correct pat = **A's shipped pose** (`PAT_R` VR forearm lifted across the chest, `PAT_L` VL hand patting it; keys can start ~0.15 s earlier so arms are down by 2.8 s as B's beat table says). Do not invent a one-hand self-pat |
| Pat contrast (NEW) | Hoodie sleeve vs hand had contrast; now skin on skin. Keep the patting hand in front, overlap the forearm by <= 3 px, hit the forearm mid-shaft with the **tee chest/torso behind it** (forearm across the chest at y ~226-252 has teal tee behind it), add 2 tiny tap ticks (1 px lines) at each hit. Outline pass already separates parts |
| Flag 2: forearm under the sleeve, red only on face/neck/hands, rolled-sleeve patch in beat 6 | **Dropped.** Red washes the real bare forearm, upper arm below the hem, hands, face, neck, shins (`skin_red` as A, now with `SK[0]`). **No rolled-sleeve patch.** |
| Beat 6 red forearm | Scene-local smooth forearm (as A's beats 2/6) drawn from the **tee hem at the top of the shot** to the hand. Camera z 4 on **(206, 280)** (not 286): visible x 172-240, y 220-340, so the hem row (y 228) sits ~8 px under the top edge. Top strip y 220-228: tee sleeve in `tc` (teal), with its dark hem line and a 1-px shadow under it. Skin below: base skin + wash `#e2554e` alpha ~0.35, deeper on the upper arm and back of the hand, 2-3 darker 1-px mottled patches. The hem is the visible edge: red under it, teal above it, nothing in between. Elbow fold at y 262 is above the visible band if you need it lower: not required |
| Beat 8 / hook: red on visible skin | As A, but also forearms and shins fade with `end_red` (0.55 at 36.5 s to 0 at 39.5 s; must be exactly 0 by 43.6 s) |

## 3. Scan reveal with the outfit (front to back; scan line goes top to bottom, S0 166 to S1 372)
1. tee (sleeves, collar, pocket), shorts, bare skin of face/neck/forearms/hands/shins  2. ghost skin outline of the whole body (`#161e2f` fill, `#6e82a7` line), including the shins  3. ribs, sternum  4. lungs/heart/organs (dim, last 0.5 s)  5. arm and hand bones (bright, scanner ends on the VR forearm)  6. spine, ghost.
- Same as A otherwise (bones post-pass clipped to arm masks, ivory `#e8dcc0`, radius x 204 / ulna x 208, throb on the VR forearm).
- **Skin issue vs A:** forearms and hands are skin (not clothes), so they go skin to ghost as the line passes y 229-338, same time as the bones light up. Fine and consistent.
- **Shorts:** S1 = 372 is above the hem (380). Let the line run to ~385 (or just fade the shorts with the tee at y 331-380) so the shorts peel; the shins become ghost outline only.
- **Legs: no bones.** No femur/tibia, no pelvis detail beyond A: it is a 45 s Short and the legs sit under the safe zone. Ghost outline only.
- Mistake to avoid: bones drawn in the organs callback (hidden by arms), organs below the diaphragm drawn into the shorts.

## 4. Sun and light direction
- Sun top-left (x 15-85, y 115-170 canvas, between the caption band and the head, clear of the VL shoulder (74,202) and head x 112-158). Rays go down-right. This matches the avatar's own sprite lighting (lit top-left, shaded right edge) and A's UV bundle in beat 2 (enters from top-left, ~15 degrees from vertical). UV itself stays as A (violet, invisible in the hook; do not draw violet rays from the sun in the hook).
- Warm light may appear: on the sun, a soft gradient on the **grid/background** top-left, and (faint) the avatar's lit top-left edge. **Redness never comes from the sun's glow**: red appears only from `skin_red` after 21.5 s. Warm orange (`#ffb060`) must never enter the skin cutaway (A rule).
- The VR arm (zoom target) is on the side away from the sun. That is fine: sky scatter and reflection reach it, and both forearms go red in full-body shots, so no one asks why the far arm burned.
- Pixel sun: pale yellow disc + 8 short rays, not orange (orange reads as heat); shimmer = ray length/brightness +-1 px.

## 5. Frame 0 = last frame
- Pose: neutral, `arms=None`, level head, eyes open (no blink at frame 0), tee + shorts, hands down, no red, no hat, no HUD/meter/cameo, no sun glow wash, H1 caption full opacity (no fade-in).
- Sun at full strength in frame 0 and in the last frame at identical pixels. Drive the sun shimmer by `tau_end(t)` in `end`/`settle` (0 on the last frame) and by plain t in `hook` (0 at frame 0); the period 1.5 s then gives identical phase.
- Hat sprite, `hat_arms` and the `end_glow` wash must be off by 43.6 s; `skin_red` at exactly 0.

## 6. Check of B's captions vs A's fact table
- "Sunburn isn't heat damage. So what is it?": OK (facts 1-2: UV not heat; DermNet).
- "You feel fine now. Hours later, you're red.": OK (fact 11, onset ~2-6 h, peak 12-24 h). Placed before the DNA beat as a teaser, fine as long as HUD stays "SUN" and no red appears before 21.5 s.
- "Step 1 of 3: invisible rays reach your skin cells.": OK (UVB mostly stops in the epidermis, facts 2-3; show most photons absorbed in the upper rows as A).
- "Step 2: one ray glues two DNA letters together.": OK (one UVB photon makes one dimer between two adjacent bases on ONE strand, fact 4; draw as A's 3c).
- "Can't be repaired? Some cells self-destruct.": OK as A (shrink in place, fate unsettled). It is **not a numbered step**, good: the true chain is rays, DNA damage, alarm. Make sure the picture doesn't say "dying cells cause the red" (A flag 5: alarm dots from many damaged cells, not only shrunken ones).
- "Step 3: hurt cells ring an alarm. Vessels widen.": OK (facts 9-10; mediators PGE2/TNF/IL-1b, vasodilation). Dots travel DOWN to the dermis; capillaries sit in the papillae.
- "Blood floods in. That's the red.": OK (more blood in dilated vessels). Keep red only in dermal vessels plus the skin tone wash.
- **"Nothing was hot." (flag 1 below): inaccurate as worded.**
- "The alarm takes hours.": OK (fact 11-12), though why hours is not explained (same as A).
- "So the top layer peels, fresh skin below.": OK (fact 13, peel ~4-7 days; flake = stratum corneum + at most 1-2 rows).
- "Skin alarms are slow. Hats aren't." / H1 swap: OK, no anatomy claim.

## 7. Flags (decisions for the director/owner)
1. **"Nothing was hot."** is literally untrue: sunlit skin does warm (infrared, fact 2), the video shows a hot-looking sun, and a viewer can feel the contradiction. Suggest **"It wasn't heat."** (or "Heat did nothing."); keeps the payoff of H1 and the orange-wash-slashed-out visual.
2. **Sun is "faint" 40-45 s but must equal frame 0 on the last frame.** Frame 0 has the sun at full. Either ramp the sun to full strength by 43.7 s (before the H1 swap) or draw it faint on frame 0 too. Recommended: ramp to full by 43.7 s.
3. **Shorts length / legs barely visible.** At the hook camera only canvas y <= 480 (world 470) shows, shins sit around the safe-zone edge (canvas 405). Choose hem y 380 as briefed, accept that bare legs are decoration, and extend the scan line to ~385 so shorts peel. If the owner wants the bare legs read clearly, the hook camera must move up (c y ~250) and the head loses caption room: not recommended.
4. **Tee, not tank**, so shoulders are covered. A tank needs a new sprite; say so if the owner meant a tank.
5. **Pat on bare skin:** skin-on-skin contrast; use the mitigation in section 2 (tee behind, overlap <= 3 px, tap ticks). If it still reads as a blob, fall back to A's "VR forearm lifted across the chest, look at it" with one pat.
6. **Warm glow wash (`sun_glow`)** is applied over the whole frame incl. the avatar's face in A (alpha up to 0.25). With a visible sun and the caption "isn't heat", lower it to <= 0.15 and keep it on the background; B's caption wants "warm" to feel harmless.
7. **Mini-map:** icon (24x40) already shows the tee sleeve ending y 20 and bare forearm below; the legs end at world y ~403 in the icon, so shorts are not visible there. No change; marker stays (21.5, 26.5).
8. **Pat timing:** A's arm keys run to 2.95 s; B's beat table has arms down at 2.8 s and the scan from 3.0 s. Shift the keys ~0.15 s earlier.
9. Head tip-back is still not possible (no head rotation in `avatar.py`): sway + dozy expression, as A.
10. `avatar.py` untouched: tee comes from the existing `top="tee"` path via a scene-side variant dict (`VARIANTS["A"]` copy with `top="tee"`), legs repaint is a post-pass in the B scene file using the `legs` mask equivalents (`tor & YY >= hem`, shape from `torso_poly(0)`).

## 8. Palette additions (only new vs A)
| Thing | Colours |
|---|---|
| Pixel sun | disc `#fff0a8` / `#ffd966`, rays `#ffe08a`, outline none; glow `#ffb060` alpha <= 0.15 on background |
| Board shorts | `#1d3f66` / `#2d5f95` / `#3f82c4` / `#6aa8e0`, hem rows 1-2 px, no red/pink/orange |
| Tee | A's teal `top_c` ramp (tee path) |
| Sunburned skin (full-body shots) | `skin_red`: `#e0404a` at 0.38 x red; beat-6 forearm: `#e2554e` alpha ~0.35 plus 1-px darker mottles |

---
## OWNER DECISION (2026-12-09, overrides the tee sections above): TANK TOP
The owner chose a **tank top**, not the tee. Everything above that says "tee", "sleeve ends at y 228" or "shoulders covered" is replaced by this:
- **Sprite:** start from the `top="tee"` path via the scene-side variant dict, then post-pass repaint the sleeves as bare skin (skin ramp, same shading as the forearm), so the top becomes a tank: two shoulder straps ~4–5 px wide over each shoulder (inner half of the shoulder; the outer shoulder/deltoid is bare), a scoop neckline a little lower than the crew collar, armholes cut under the shoulder. Keep the teal `top_c` ramp and the tee hem (y 331). Do it in `scenes_sunburn_b.py`; `avatar.py` stays untouched.
- **Exposed + reddens:** face, neck, upper chest above the scoop, shoulders outside the straps, whole upper arms, forearms, hands, shins below the shorts hem. Covered: under the straps and the tank, under the shorts.
- **Tan line (sharp red edge):** along the strap edges, the neckline and the armholes, plus the shorts hem. Keep it crisp (`skin_red` only tints skin-ramp pixels, so cloth stays clean). Make sure the repainted bare-arm pixels use exactly the skin ramp (incl. `SK[0]` outline) so they redden too.
- **Beat 6 red arm:** no sleeve hem at the top of the shot any more. Frame the shot to include the shoulder with a strap edge at the top (camera shifted up, e.g. centre y ~250 at z ~3) so the tan line at the strap reads, or simply show the red upper arm + forearm + hand with no edge. Animator's call; the strap edge is the nicer payoff.
- **Pat:** unchanged (forearm lifted across the chest, other hand pats it); the tank torso is behind the forearm for contrast.
- **Scan:** peel tank + shorts first, rest as above.
- **Mini-map icon:** paint the icon's sleeve pixels skin too (tank), if it's cheap; otherwise leave it.
