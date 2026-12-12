# 09 Sweat has no smell (slug `sweat`): beat sheet, 45 s

Approved by the owner 2026-12-12, with the director's tweaks merged in. Format follows `out/bruise/beat_sheet.md`.

## Story spine
You lift an arm on a hot day, sniff, and recoil. *But* fresh sweat has no smell, so who made the stink? Cooling sweat is innocent. Thick armpit sweat has no smell either. *So* the third suspect, the bacteria living on your skin, is the only one left. Reveal, held until the last snip: the smell was already in the thick sweat, wrapped up and odourless. A bacterium takes a package in, snips it and pops the smell free. Payoff: the avatar sniffs again, shrugs and waves at its tiny tenants; one last curl puffs back and it leans away. The last caption leads into the hook.

**Loop chain:** "Blame the tiny tenants, / not the sweat." → "Fresh sweat has no smell. / So who made the stink?"

## Global
- **Avatar:** variant A, teal hoodie, front view (person's left = viewer's right). The raised arm is the avatar's LEFT (viewer's right).
- **Frame 0 = last frame:** neutral clothed avatar, arms down, head level, hook caption on, small static pixel sun top-right under the caption band (topic visual, not house look). No sweat drop, curls, blink, HUD, meter or cameo in either frame.
- **Arm pose (anatomist):** high-elbow "W" pose `("R", 252, 184, 236, 128, 0)`, hollow apex about (201,198). A full overhead raise puts the hand in the caption band and flattens the hollow. Head tilt = small shear of the head rows + `glance_r` + sniff dashes. Keep the static sun clear of the hand. The arm ends back at `arms=None`.
- **Armpit exposure:** the arm stays up through the scan. The scanner peels the hoodie to a bare armpit hollow with a few hairs, then ribs and organs. No stains; nobody is shown as dirty.
- **Meter, top-left, inside scenes 4.6–36.4:** "SMELL", mustard-green fill, no numbers. Visibly empty until 28.6 s, climbs 28.6–32.6, peaks in the twist, off from 36.4. No counter.
- **Stage HUD (words only; no source gives a time):** ▶▶ FRESH SWEAT (cool, thick) · ▶▶ ON THE SKIN (crowd, wrapped) · ▶▶ INSIDE A BACTERIUM (gate, snip, free) · ▶▶ THE STINK (twist). Colour-coded, progress dots. Fades before the last frame.
- **Mini-map:** top-left, avatar's left armpit highlighted.
- **Cameo arc (top-right, inside scenes):** puzzled → more puzzled → alert → curious → intrigued → intrigued → wide-eyed "oh" → ah-ha.
- **Colour:** eccrine sweat pale clear cyan-white; apocrine sweat thick milky cream; smell = mustard-green wavy curls with a yellow sulphur dot; bacteria teal-lime. Clearly away from 08's warm cream macrophage. Blood is never blue.
- **Bacteria have no faces and no speech, and must not read as faces.**
- **Blurred foreground particles:** stray sweat droplets, later smell curls.
- **Transitions:** slice wipe at each inside scene. Captions start ≥0.3–0.4 s into the wipe.
- **Detail build:** armpit skin cutaway → skin surface and hair with the bacteria crowd → one bacterium edge to edge (thick lattice wall, membrane, packed ribosomes, DNA tangle, enzymes). Pass 08's "Next upgrade" (`cell_interior(view, spec)`) to the animator.

## Beat table
Bold = yellow key word.

| # | Time | Scene | Visual | Caption | Labels (max 2) / HUD | SFX |
|---|---|---|---|---|---|---|
| 1 | 0–4.6 | `hook` | **0** frame 0. **0.4** sweat drop forms at the temple, sun pulses once. **0.7** left arm lifts. **1.2** head tilts to the armpit, sniff. **1.7** head snaps back, eyes squeezed, mustard curls puff out. **2.4** holds the grimace, arm still up. **2.6–4.2** scan peels hoodie → bare armpit → ribs → organs (heart throb). **4.2** flash + bass drop, dive into the armpit skin. | **H1 (0–4.2):** Fresh sweat has no smell. / So who made the **stink?** | none | sniff, "bleh", scan hum, throb, flash + bass drop |
| 2 | 4.6–8.6 | `cool` | **4.6** wipe, armpit skin cutaway (epidermis, dermis, fat, follicles). **5.2** small coil, duct runs up to a surface pore. **6.0** a clear liquid column rises through the duct in pulses, specks riding in it. **7.0** it beads into a drop at the pore; meter empty. **7.8** cameo puzzled. | **C2 (4.9–8.5):** **Suspect 1** of 3: cooling sweat. / Mostly water. No smell. | "cooling gland (eccrine)"; "pore". ▶▶ FRESH SWEAT | drip, trickle, soft pad |
| 3 | 8.6–12.6 | `thick` | **8.6** wipe, pan to a bigger coil with a much wider tube beside a hair root (about the same depth). **9.3** cream fills the tube as one column, squeezed along in pulses. **10.2** the duct opens into the hair follicle, not onto the skin. **11.0** cream slides up beside the hair. **11.8** meter still empty; cameo more puzzled. | **C3 (8.9–12.5):** **Suspect 2** of 3: thick armpit sweat. / No smell either. | "armpit gland (apocrine)"; "hair root (follicle)". ▶▶ FRESH SWEAT | thick glug, slide, low drone |
| 4 | 12.6–16.6 | `crowd` | **12.6** wipe, side view of skin surface and hair; cream arrives. **13.3** dim shapes flicker into view among the hairs (light only, no drifting). **14.0** lights come up on round clusters and a few rods. **15.0** the cream slides down the hair onto the clusters; the bacteria stay put, the nearest cocci pinch into figure-8 pairs. **15.8** cameo alert. | **C4 (12.9–16.5):** But your skin has tenants. / **Suspect 3** of 3: bacteria. | "round (Staphylococcus)"; "rod (Corynebacterium)". ▶▶ ON THE SKIN | low sting, murmur, pad |
| 5 | 16.6–20.6 | `wrapped` | **16.6** wipe, into one cream droplet touching a round bacterium. **17.4** molecules: mustard curl + yellow sulphur dot, held by a two-bead tag. **18.4** none give off smell. **19.3** a bacterium's wall looms. **19.8** cameo curious. | **C5 (16.9–20.5):** Thick sweat hides a **secret.** / Who can open it? | "sealed package (odourless precursor)". ▶▶ ON THE SKIN | zoom whoosh, tension drone |
| 6 | 20.6–24.6 | `gate` (deepest) | **20.6** dive through the wall into one bacterium, edge to edge. **21.8** the package slips through the mesh wall to a two-lobed gate in the membrane only; its outside mouth opens. **22.6** package and proton step in, the gate rocks, the inside mouth opens (never open at both ends). **23.6** it floats free inside. **24.0** cameo intrigued. | **C6 (20.9–24.5):** **Step 1** of 3: a bacterium / pulls one package in. | "gate (transporter)"; "bacterium (Staphylococcus hominis)". ▶▶ INSIDE A BACTERIUM | gate clunk, proton blips |
| 7 | 24.6–28.6 | `snip` | **24.6** wipe, deeper into the cytoplasm. **25.4** clamp-shaped enzyme grabs the package. **26.2** snip: the end bead drops off. **27.2** meter still empty, curl still held by the last bead (struggle). **27.8** a second enzyme with a glowing dot looms. | **C7 (24.9–28.5):** **Step 2:** an enzyme snips off / one end of the tag. | "enzyme (peptidase)". ▶▶ INSIDE A BACTERIUM | snip click, pad swell |
| 8 | 28.6–32.6 | `free` | **28.6** wipe. **29.2** second enzyme knocks the curl loose. **29.8** curl free; meter starts climbing. **30.6** it drifts out through the wall; zoom out toward the skin, HUD switches to ▶▶ ON THE SKIN. **31.6** curls pop from neighbouring bacteria. **32.0** cameo wide-eyed. | **C8 (28.9–32.5):** **Step 3:** a second enzyme / pops the smell **free.** | "freed smell (3M3SH)". ▶▶ INSIDE A BACTERIUM | pop, whiff, rising bass |
| 9 | 32.6–36.4 | `twist` | **32.6** wipe, skin surface. Round and rod bacteria puff curls. **33.4** a wrapped package and a freed curl side by side. **34.4** meter peaks, cameo ah-ha. **35.4** curls drift up out of frame. | **C9 (32.8–36.3):** The smell came **wrapped up.** / Bacteria unwrapped it. | "freed smell". ▶▶ THE STINK (fades) | record scratch, calm pad |
| 10 | 36.4–44 | `end` | **36.4** wipe, zoom out of the armpit to the full avatar. **36.6–38.6** reverse scan (organs → ribs → hoodie). **38.8** relieved, arm still up. **39.6** sniff, shrug. **40.4** the raised arm's own hand waggles a small wave down at the armpit tenants. **41.4** one last curl puffs back; the avatar leans away with a funny wince. **42.4** arm lowers, curl gone. **43.6** neutral, head level. **43.7** pop to H1. | **C10 (40.2–43.7):** Blame the tiny **tenants,** / not the sweat. | none | lo-fi outro, "boing", tiny puff, chime |
| 11 | 44–45 | `settle` | Neutral clothed avatar, static sun = frame 0. | **H1** (same pixels as frame 0) | none | tail wraps into the opening |

## Honesty notes
- **"Unwrapped", not "made".** The smelly part is secreted odourless, bound to a tag; the bacteria free it.
- **Verbs match the chemistry.** Step 2 is a peptidase (a real cut) = "snip". Step 3 is a C-S β-lyase (elimination, not hydrolysis) = "pops free".
- 3M3SH is one example. Acid smells come by a similar glutamine route in rod bacteria (off screen); both kinds puff curls in the twist.
- Deepest scene is a prokaryote: no nucleus, no organelles.
- Which bacteria dominate is debated (James 2013 favours Corynebacterium; Rudden 2020 shows S. hominis for the thioalcohol). Captions say only "bacteria".
- No hours or minutes: no source gives a time until odour develops.

## Fact table
full = full text opened (most of it read) · page = page read · abstract · search = search summary only, unverified

| # | Claim | Source | Status |
|---|---|---|---|
| 1 | Fresh apocrine secretions are odourless; odour appears after skin bacteria act | Natsch & Emter, Philos Trans R Soc B 2020;375:20190269, PMC7209930, 10.1098/rstb.2019.0269 | full (first 100k of 128k chars) |
| 2 | Sweat itself doesn't smell; odour comes from bacteria interacting with it | Cleveland Clinic, Body odor, https://my.clevelandclinic.org/health/symptoms/17865-body-odor | page |
| 3 | Sweat is "almost entirely odorless" (why we say "fresh") | ASM, Microbial Origins of Body Odor, 2021, https://asm.org/articles/2021/december/microbial-origins-of-body-odor | page |
| 4 | Sweat is odourless at release | Son et al., Int J Mol Sci 2025, PMC12609316 | full (part) |
| 5 | Eccrine glands: all over the skin, duct to a surface pore, mostly water, cooling | OpenStax A&P 5.2, https://openstax.org/books/anatomy-and-physiology/pages/5-2-accessory-structures-of-the-skin | page |
| 6 | Apocrine glands: armpits and groin, with hair follicles, deeper, duct empties into the follicle, thicker sweat | OpenStax 5.2; Cleveland Clinic, Apocrine glands; Rudden 2020 | page / full |
| 7 | Precursors are small conjugates: acids on glutamine, thiol on Cys-Gly | Natsch & Emter 2020 | full |
| 8 | S. hominis imports Cys-Gly-3M3SH via a proton-coupled transporter (DtpT); a dipeptidase removes the glycine inside (PepV, per Herman et al., J Biol Chem 2024, PMC11742315; PepA was the earlier candidate); PatB (C-S β-lyase, PLP) frees 3M3SH; it diffuses or is exported | Rudden et al., Sci Rep 2020, PMC7385124, 10.1038/s41598-020-68860-z | full (all but last 7.5k chars) |
| 9 | Cleaving enzymes sit inside the cells, so uptake is needed | Natsch & Emter 2020 | full |
| 10 | Volatile fatty acids and thioalcohols are the main malodour components | Rudden 2020; Natsch & Emter 2020 | full |
| 11 | Corynebacterium named primary causal agent by one review | James et al., FEMS Microbiol Ecol 2013;83:527, 10.1111/1574-6941.12054 | abstract |
| 12 | No timing found; sterile apocrine sweat stays odourless (Shelley 1953) | 10.1001/archderm.1953.01540100070012 | search, not on screen |

Saved for a later video: ABCC11 gene links dry earwax and weaker armpit odour (Natsch & Emter 2020; Harker 2014, 10.1016/j.jdermsci.2013.08.016, abstract).

## Anatomy to brief
1. Avatar raised-arm pose, sniff/recoil, shrug, wave (front view; avatar's left armpit = viewer's right); armpit hollow and surrounding outline.
2. Armpit (axilla) skin cutaway: epidermis, dermis, fat, hair follicles with oil glands; real depths and layout.
3. Eccrine gland: coil, duct, surface pore.
4. Apocrine gland: bigger coil, wide lumen, about the same depth as the eccrine coil; duct opens into the hair follicle, never a surface pore.
5. Hair shaft and follicle: the route the thick sweat takes.
6. Bacteria on skin and hair: cocci in clusters, club-shaped rods; keep them on the surface and the hair shaft (inside the follicle is unverified).
7. Inside a Staphylococcus cell: thick Gram-positive wall, membrane, transporter, ribosomes, DNA tangle, no nucleus.
8. Two enzymes: clamp-like dipeptidase; lyase with a glowing PLP dot. No enzyme codes on screen.
9. Wrapped molecule (Cys-Gly-3M3SH) and freed 3M3SH: schematic curl + sulphur dot + two beads. Which bead is cut first, and where the sulphur goes.

## Changed after the anatomist's flags (2026-12-12)
Bacteria don't move toward the cream; ducts carry a liquid column, not loose drops; apocrine coil bigger/wider, not deeper; gate is a two-lobed rocker in the membrane only; PepV named in the sources; W arm pose; HUD word changes at 30.6; the raised arm's own hand waves. The yellow sulphur dot stays on the curl in every stage (curl–S–Cys–Gly; Gly leaves first, then the curl leaves with the S). Captions unchanged.

## Changed after review (2026-12-12)
C5 and its label reworded (owner's choice) so "wrapped" isn't given away before the twist. C10 starts at 38.9, the hook caption is out by 3.7, and there are no SUSPECT/STEP chips.
