---
tags: [index, yt-channel]
author: claude
updated: 2026-12-16
---
# YT Channel: index

Start here. Agents read this first and then open only the notes they need. Claude updates it at the end of every video (lessons step).

## Channel notes
- [[Style guide]]: the look, plus "Learned on …" lessons from every video and the "Story, not a lesson" rules. **Read before every build.**
- [[Studio pipeline]]: the agents, their order, where files live.
- [[Channel idea]]: niche, rules, done and unused topics.
- [[Social media]]: post kits and the posting schedule (YouTube, Instagram, TikTok).
- [[Tools & licences]]: voices, music and fonts, and what's OK for a monetized channel.

## Videos
| # | Video | Status | File | Body area |
|---|---|---|---|---|
| 01 | [[01 Too much protein]] | draft v2 (old layout) | not in the project folder any more (`render.py` rebuilds it in the repo root) | kidneys |
| 02 | [[02 Swallowing gum]] | done, not posted | `out/gum.mp4` | stomach, intestines |
| 03 | [[03 Holding your breath]] | ready to post | `out/breath2.mp4` | lungs, brainstem |
| 04 | [[04 Brain freeze (ice cream too fast)]] | done, check audio + competitor | `out/brainfreeze.mp4` | mouth, face nerves, brain |
| 05 | [[05 Stomach growling]] | done, check audio + competitor | `out/stomachgrowl.mp4` | stomach, small intestine |
| 06 | [[06 Cracking knuckles]] | done (v1 reviewed, v2 hands not), check audio + competitor | `out/knuckles.mp4`, `out/knuckles_v2.mp4` | hand, finger joint |
| 07 | [[07 Sunburn]] | done, reviewed (2 rounds, SHIP), check audio + competitor | `out/sunburn.mp4` | skin, forearm |
| 08 | [[08 Bruise]] | done, reviewed (2 rounds, SHIP), check audio; competitor has a bruise video (different angle) | `out/bruise.mp4` | shin skin, blood, macrophages |
| 09 | [[09 Sweat has no smell]] | done, reviewed (2 rounds, SHIP), post kit ready, check audio | `out/sweat.mp4` | armpit skin, sweat glands, skin bacteria |
| 10 | [[10 Eye floaters]] | done, independent review skipped by request, audio check pending | `out/floaters.mp4` | left eye, vitreous, retina |
| 11 | [[11 Spinning]] | v6 ready to post · audio check pending | `out/spinning_v6.mp4` | left inner ear, balance |
| 12 | [[12 Raisin fingers]] | round 2 passed · audio checked · release pending | `out/wrinkles.mp4` | left index pad, skin, nerves and small blood vessels |

Latest video and minimum detail bar — **12** (`scenes_wrinkles.py`).

## Anatomy coverage
Check here before searching: reuse what exists. Images are in `Attachments/refs/anatomy/`.

| Note | Covers | Refs | By | Used in |
|---|---|---|---|---|
| [[Breathing]] | lungs and lobes, bronchi, trachea, glottis, alveolus, CO₂ in red cells, brainstem, carotid bodies, phrenic nerves, diaphragm, intercostals | 37 | owner | 03 |
| [[Mouth and palate]] | skull front, hard/soft palate, uvula, palate mucosa, tongue, jaw, cold nerve endings, mid-sagittal head | 22 | image-scout | 04 |
| [[Face nerves and pain (trigeminal)]] | trigeminal V1/V2/V3, ganglion, face skin map | 13 | image-scout | 04 |
| [[Brain, meninges and brain arteries]] | brain front, cerebellum, meninges, falx, circle of Willis, internal carotid | 24 | image-scout | 04 |
| [[Stomach and small intestine]] | stomach J-shape and position, duodenum, small-intestine wall layers, peristalsis, cleaning wave, motilin cells, standing gas bubble | 26 | image-scout | 05 |
| [[Hand and finger joints]] | arm/hand skeleton, synovial joint, MCP joint close-up, MRI of a cracking joint, cartilage layers, synovium | 17 | image-scout | 06 |
| [[Skin and sunburn]] | skin layers cutaway, epidermis strata + H&E, melanocyte and melanin transfer, dermis, UV depth, DNA thymine dimer, sunburn cells (mouse H&E), erythema, peeling, forearm radius/ulna | 14 | image-scout | 07 |
| [[Blood, bruises and clean-up cells]] | shin bones front + cross-section, leg muscles, capillary, red cells (normal, swelling, spiky), macrophages + erythrophagocytosis, hemosiderin macrophage, haem → biliverdin → bilirubin, bruise colour photos, top-down props | ~26 | image-scout | 08 |
| [[Sweat glands and skin bacteria]] | eccrine and apocrine glands, armpit surface, hair follicle + oil gland, Staphylococcus and Corynebacterium, inside of a Gram-positive coccus, peptide transporter, dipeptidase, C-S lyase, 3M3SH | 23 | image-scout | 09 |
| [[Armpit glands and odour pathway]] | gland sizes and depths, duct routes, odour pathway (uptake, PepV, PatB), bacteria facts, wall and membrane sizes | uses the refs above | anatomist | 09 |
| [[Eye and floaters]] | lids, orbit, eye muscles, globe section, vitreous fibres and motion, light and shadow, retinal layers, fundus, sky view | 15 new + 4 reused | image-scout | 10 |
| [[Inner ear and spinning]] | semicircular canals, ampulla, endolymph, cupula, hair bundles and vestibular nerve during a turn and stop | 12 new + 7 reused | image-scout | 11 |
| [[Fingertips and water wrinkles]] | fingerprint ridges, immersion folds, finger pulp and bone, sympathetic nerves, arteriole wall, smooth muscle, red cells and mug grip | 8 new + 13 reused | image-scout | 12 |
| [[Clothing and bare shoulders (images)]] | front-view shoulder/deltoid and arm outline, tank tops and board shorts on people, CC0 pixel-art character sheets (16–32 px), pixel-art warm sunlight; images in `Attachments/refs/clothing/` + `refs/anatomy/` | 19 | image-scout | 07 B fixes |

Not covered yet: heart (only as a neighbour in Breathing), liver, kidneys (01 predates the vault), bladder, skeletal muscles, sleep/brain chemistry. Blood/immune cells: red cells and macrophages (08, 12). Microbes: skin bacteria (09).

## Experiments
- A/B storywriter: `storywriter-b` (Shorts retention craft) vs the normal storywriter, first on 07 sunburn. Results go in the 07 note under "B version". **07 B done 2026-12-09:** `out/sunburn_b.mp4` (hook text on frame 0, numbered steps, tank top + sun; review SHIP after 2 rounds). **Decided 2026-12-10: B's storytelling wins.** Its retention rules are now in the main `storywriter.md` (hook caption on frame 0, muted-first, open loops / numbered steps, a change every 2–4 s, last caption leading into the hook); `storywriter-b` is retired. The tank top + sun were topic visuals, not house look.
