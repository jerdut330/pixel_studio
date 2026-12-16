---
tags: [video, yt-channel]
status: done v1 (not posted)
length: 30s
made: 2026-12-02
---
# 02 Swallowing gum

**Hook:** "Swallowed gum? 7 years stuck?"
**Twist:** myth. The gum base isn't digested, but it travels with your food and is out in a day or two. The rare risk is a blockage, and only from lots at once.

**File:** `Projects/pixel-studio/out/gum.mp4` (1080×1920, 30 fps, loops seamlessly)
**Code:** `scenes_gum.py`, `audio_gum.py`, `render_gum.py`. Run `python render_gum.py --sheet` for a contact sheet, or `python render_gum.py <scene>` to re-render one scene.

![[gum-v1-frames.png]]

## Beat sheet (final)
| Time | On screen | Caption |
|---|---|---|
| 0–3 s | Faceless body silhouette with organs (ribs, lungs breathing, heart beating, liver, stomach, gut path). The gum drops into the mouth, the camera dives down the throat, white flash + bass boom, cut to the oesophagus tube (trachea in front) | Swallowed **gum**? / **7 years** stuck? |
| 3–6 s | Slice-wipe to a stomach cross-section: diaphragm on top, liver overlapping on the viewer's left, spleen top-right, transverse colon below. Acid swirls, the gum stays whole. Mini-map top-left | Stomach acid hits it |
| 6–10 s | Pixels peel off, the gum keeps its shape. "gum base: not digested". HUD ▶▶ HOUR 1 | Acids can't break / the **gum base**. |
| 10–13 s | Stomach squeeze waves push the gum through the PYLORUS ring into the duodenum with chyme (squish + pop SFX) | Next stop: / **small intestine** |
| 13–20 s | Small intestine. Walls squeeze and the gum rides with orange food pixels. Neighbouring loops, vessels, a few bacteria. HUD ▶▶ HOUR 6 | It rides along with / your **food** |
| 20–24 s | Fast-forward HUD: HOUR 6 → DAY 1 → DAY 2. Everything turns brown (colon), bacteria increase | **A day or two** later... |
| 24–28 s | Colon with haustra. The gum drops out of frame. "7 YEARS" cracks and shatters. **OUT OF BODY** stamp, the mini-map body is empty, DAY 2 HUD. Inset: several blobs blocking a tube, "RARE: large amounts" | **Myth** busted. / Rare risk: **lots** at once. |
| 28–30 s | Wipe + zoom out to the opening silhouette (loop) | same as 0–3 s |

## Facts + sources
- The 7-year claim is false. Gum base isn't digested and comes out in stool about 40 h later (adults). Daily gum or several pieces at once can cause a blockage. Cleveland Clinic: https://health.clevelandclinic.org/what-happens-when-you-swallow-gum/ (read)
- No enzymes break down gum base. It travels the same path as food and is excreted. A gastroenterologist has never found old gum in a stomach during endoscopy. Duke Health: https://dukehealth.org/blog/myth-or-fact-it-takes-seven-years-digest-chewing-gum (read)
- Very rarely, large amounts plus constipation have blocked children's intestines. Mayo Clinic FAQ: https://www.mayoclinic.org/digestive-system/expert-answers/faq-20058446 (⚠️ search summary only, site blocked the fetch)
- Gum bezoar case series in children. Milov et al., Pediatrics 1998: https://pubmed.ncbi.nlm.nih.gov/9685468/ (⚠️ abstract not read)
- Deliberately not on screen: an hour count like "40 hours", "sugar dissolves" (unsourced), children pass it in hours (Cleveland), any "see a doctor" line.

## Review log
- **Review 1:** cropped tube in the loop zoom, invisible peel, empty bottom third, sparse food, "7 YEARS" overlapping the gum, leader lines through sprites, glitchy streaks. All fixed.
- **Review 2:** gut band too high, "7 YEARS" on the tube walls, blocky fades. Fixed. (Its "broken loop" finding was wrong: the reviewer compared 29.5 s with 0 s.)
- **My feedback round:**
  - grander opening → body silhouette + dive
  - background too plain → organs, vessels and bacteria filling every scene
  - anatomy placement wrong → redrawn as a correct front view
  - DAY 2 + mini-map in the last scene
  - OUT OF BODY stamp
  - lungs inside the ribs
  - shorter stomach + new pylorus beat
- **Review 3 (new opening):** tiny gum, muddy flash, wipe leftovers, "eye" dashes on the gum, mini-map blink. All fixed.

## Status / to do
- [x] v1 rendered and approved
- [x] **Listen to the audio** (nobody in the pipeline can hear it): music level, boom at 2 s, squish/pop at 11 s, glass crack at 25.8 s
- [x] Check @8bit_sciences for a gum Short before posting (the ideator couldn't load their page)
- [ ] Open the Mayo + PubMed links by hand to confirm them
- [ ] Post

## Notes for further improvement
**Anatomy / accuracy**
- Put the anatomy study notes in the vault (planned) and have the animator read them before drawing any body or organ. Spec every organ's position in the animator brief from the start. This time the first body was schematic and wrong (stomach in the chest, heart on the wrong side).
- Always use a front view: the person's left = the viewer's right. Heart and stomach go toward the viewer's right, the liver to the viewer's left under the diaphragm. Colon order: caecum (lower viewer-left) → ascending → transverse → descending (viewer-right) → sigmoid → rectum.
- The stomach and colon are thin lines in the silhouette. Filled organ shapes would read better at phone size.
- Crop the silhouette at the hips so the organs are bigger.

**Look**
- From the first build, inside scenes should feel packed: neighbouring organs, vessels with flowing cells, and bacteria in the colon. Plain grid read as "too empty".
- The intestine scene is now the busiest. Check it on a real phone.
- The trachea rings in the oesophagus shot are a bit strong.
- The "GUM BASE" label only shows for ~1.3 s now. Consider keeping it longer.

**Process**
- Give the animator these style rules up front (packed background, correct anatomy, a grand opening that zooms from the body into the organ). That would have saved about 5 revision rounds.
- The reviewer's loop check should compare the true last frame (frame 899) with frame 0, not the 2 fps samples.
- Audio is still the blind spot. Listen before every post.
- Idea for later: a reusable `body.py` (silhouette + organs + mini-map) so future videos don't redraw the anatomy.

## Related
[[Channel idea]] · [[Style guide]] · [[Studio pipeline]] · [[01 Too much protein]]
